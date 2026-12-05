#!/usr/bin/env bash
# project11's nightly local CI: build and test the manifest's closure in rootless podman.
# See nightly/README.md for the outputs, the exit codes and the contract with the
# workspace's test_suite check (rolker/agent_workspace#694).
#
# Usage: nightly/run.sh <distro|all> <tier|all> --out DIR [--deadline EPOCH] [--jobs N]
#                       [--cache-dir PATH] [--role ROLE] [--dry-run]
#
# Settings come from arguments only: the check runs this under `env -i`, and only
# XDG_RUNTIME_DIR (with PATH, LANG and a throwaway HOME) is passed in.
set -uo pipefail

PATH="${PATH:-/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin}"
export PATH LANG="${LANG:-C.UTF-8}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# The agent_workspace commit repos-manifest is installed from, in the image.
RM_SHA=dd826b68b555de7a0ae0bae72807edf56aba16e1
KNOWN_DISTROS=(rolling jazzy)
# Distros and tiers this version runs; the others are reported as skipped.
SUPPORTED_DISTROS=(rolling jazzy)
KNOWN_TIERS=(1 2)
SUPPORTED_TIERS=(1)
declare -A NOT_YET=([2]="not implemented yet (#457 Part 3)")
# The containers' --timeout ends this many seconds before --deadline, and run.sh's own
# exit 124 comes after its cleanup, still before --deadline (the moment the check TERMs).
DEADLINE_MARGIN=120
# A stage is not started with less time than this left before the margin.
MIN_STAGE_SECONDS=60
CONTAINER_MEMORY=32g
CONTAINER_PIDS=8192

usage() {
  sed -n '6,7p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//' >&2
}
# Exit 4: the environment or the runner, not the branch (see README, "Exit codes"). Once
# --out is known, the cause also goes into its summary.json as the top-level reason.
OUT_OK=0
fail_env() {
  echo "run.sh: $*" >&2
  if [[ $OUT_OK -eq 1 && ${DRY:-0} -eq 0 ]]; then
    local -a args=() d
    for d in "${DISTROS[@]}"; do
      if in_list "$d" "${SUPPORTED_DISTROS[@]}"; then args+=(--distro "$d")
      else args+=(--skip "$d=${NOT_YET[$d]:-not supported}"); fi
    done
    python3 "$SCRIPT_DIR/summarize.py" top --out "$OUT" --env-error "$*" "${args[@]}" > /dev/null
  fi
  exit 4
}

# ---------------------------------------------------------------------------
# Arguments

DISTRO_ARG="" TIER_ARG="" OUT="" DEADLINE="" JOBS=4 CACHE="" ROLE=simulator DRY=0
positional=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --out) OUT="${2:-}"; shift 2 || { usage; fail_env "--out needs a value"; } ;;
    --deadline) DEADLINE="${2:-}"; shift 2 || { usage; fail_env "--deadline needs a value"; } ;;
    --jobs) JOBS="${2:-}"; shift 2 || { usage; fail_env "--jobs needs a value"; } ;;
    --cache-dir) CACHE="${2:-}"; shift 2 || { usage; fail_env "--cache-dir needs a value"; } ;;
    --role) ROLE="${2:-}"; shift 2 || { usage; fail_env "--role needs a value"; } ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) usage; exit 0 ;;
    -*) usage; fail_env "unknown option: $1" ;;
    *) positional+=("$1"); shift ;;
  esac
done
[[ ${#positional[@]} -eq 2 ]] || { usage; fail_env "expected <distro|all> <tier|all>"; }
DISTRO_ARG="${positional[0]}"
TIER_ARG="${positional[1]}"

in_list() { local x="$1"; shift; local y; for y in "$@"; do [[ "$x" == "$y" ]] && return 0; done; return 1; }

if [[ "$DISTRO_ARG" == all ]]; then
  DISTROS=("${KNOWN_DISTROS[@]}")
elif in_list "$DISTRO_ARG" "${KNOWN_DISTROS[@]}"; then
  DISTROS=("$DISTRO_ARG")
else
  usage; fail_env "unknown distro: $DISTRO_ARG (known: ${KNOWN_DISTROS[*]} all)"
fi
if [[ "$TIER_ARG" == all ]]; then
  TIERS=("${KNOWN_TIERS[@]}")
elif in_list "$TIER_ARG" "${KNOWN_TIERS[@]}"; then
  TIERS=("$TIER_ARG")
else
  usage; fail_env "unknown tier: $TIER_ARG (known: ${KNOWN_TIERS[*]} all)"
fi
[[ "$JOBS" =~ ^[1-9][0-9]*$ ]] || fail_env "--jobs must be a positive integer: $JOBS"
[[ "$ROLE" =~ ^[a-z][a-z0-9_-]*$ ]] || fail_env "bad --role: $ROLE"
NOW=$(date +%s)
if [[ -z "$DEADLINE" ]]; then
  DEADLINE=$((NOW + 7200))
fi
[[ "$DEADLINE" =~ ^[0-9]+$ ]] || fail_env "--deadline must be an epoch in seconds: $DEADLINE"
[[ -n "$OUT" ]] || { usage; fail_env "--out DIR is required"; }
[[ -d "$OUT" && -w "$OUT" ]] || fail_env "--out $OUT is not a writable directory"
OUT="$(cd "$OUT" && pwd)"
OUT_OK=1

# The cache comes from the passwd entry, never from HOME, which the check makes throwaway.
if [[ -z "$CACHE" ]]; then
  user_home="$(getent passwd "$(id -un)" | cut -d: -f6)"
  [[ -n "$user_home" ]] || fail_env "no home directory in the passwd entry of $(id -un)"
  CACHE="$user_home/.cache/project11-nightly"
fi
case "$CACHE" in /*) ;; *) CACHE="$PWD/$CACHE" ;; esac

# ---------------------------------------------------------------------------
# podman

[[ -n "${XDG_RUNTIME_DIR:-}" ]] || fail_env "XDG_RUNTIME_DIR is not set"
[[ -d "$XDG_RUNTIME_DIR" && -w "$XDG_RUNTIME_DIR" ]] \
  || fail_env "XDG_RUNTIME_DIR $XDG_RUNTIME_DIR is not a writable directory"
export XDG_RUNTIME_DIR
# The bus address is always derived, for podman's systemd cgroup manager; without the bus
# socket podman falls back to cgroupfs.
CGROUP_ARGS=()
if [[ -S "$XDG_RUNTIME_DIR/bus" ]]; then
  export DBUS_SESSION_BUS_ADDRESS="unix:path=$XDG_RUNTIME_DIR/bus"
else
  unset DBUS_SESSION_BUS_ADDRESS
  CGROUP_ARGS=(--cgroup-manager=cgroupfs)
fi

# Runtime state lives on the runtime tmpfs, so that it is wiped at a reboot as podman
# expects; it is keyed by the cache directory, so two stores never share it.
STATE_KEY="$(printf '%s' "$CACHE" | sha256sum | cut -c1-12)"
RUNROOT="$XDG_RUNTIME_DIR/project11-nightly/$STATE_KEY/run"
PODMAN_TMPDIR="$XDG_RUNTIME_DIR/project11-nightly/$STATE_KEY/tmp"
PODMAN_GLOBAL=(--root "$CACHE/containers/storage" --runroot "$RUNROOT"
  --tmpdir "$PODMAN_TMPDIR" --storage-driver overlay "${CGROUP_ARGS[@]}")

# The script's own stderr, for the trap: a signal can arrive while a podman call's output
# is redirected to a log.
exec 8>&2

RUN_ID="$(date +%Y%m%d-%H%M%S)-$$"
RUN_LABEL="project11.nightly.run=$RUN_ID"
CHILD=""

# Every podman call: without the check's process mark (so its reaper never kills conmon,
# which enforces --timeout and --rm), with the lock's fd closed (so a container that
# outlives run.sh does not hold the lock), in the background and waited for (so the TERM
# trap runs while podman does).
pod() {
  # POD_LIMIT, when set, bounds a call that has no --timeout of its own (the image build).
  local -a limit=()
  [[ -n "${POD_LIMIT:-}" ]] && limit=(timeout --foreground --kill-after=10 "$POD_LIMIT")  # stays in run.sh's group
  if [[ $DRY -eq 1 ]]; then
    printf '+'; printf ' %q' "${limit[@]}" env -u TEST_SUITE_RUN_MARK podman "${PODMAN_GLOBAL[@]}" "$@"; printf '\n'
    return 0
  fi
  "${limit[@]}" env -u TEST_SUITE_RUN_MARK podman "${PODMAN_GLOBAL[@]}" "$@" 8>&- 9>&- &
  CHILD=$!
  wait "$CHILD"
  local rc=$?
  CHILD=""
  return $rc
}
# The same, in the foreground, for short queries and for the cleanup inside the trap.
pod_fg() {
  [[ $DRY -eq 1 ]] && { pod "$@"; return 0; }
  env -u TEST_SUITE_RUN_MARK podman "${PODMAN_GLOBAL[@]}" "$@" 8>&- 9>&-
}

now() { date +%s; }
# Seconds a container may run: up to the margin before the deadline.
container_timeout() { echo $((DEADLINE - DEADLINE_MARGIN - $(now))); }
deadline_reached() { [[ $(container_timeout) -lt $MIN_STAGE_SECONDS ]]; }

# Removes what this run made in the store: its containers (by label) and its per-run image.
cleanup_run() {
  pod_fg rm -f -t 10 --filter "label=$RUN_LABEL" > /dev/null 2>&1
  local images
  images="$(pod_fg images -q --filter "label=$RUN_LABEL" 2>/dev/null)"
  if [[ -n "$images" ]]; then
    # shellcheck disable=SC2086
    pod_fg rmi -f $images > /dev/null 2>&1
  fi
}

on_signal() {
  local sig="$1"
  trap '' TERM INT HUP
  echo "run.sh: $sig received, removing this run's containers" >&8
  # A podman child (run, build or commit) is stopped directly, then the containers by label.
  [[ -n "$CHILD" ]] && kill -TERM "$CHILD" 2>/dev/null
  cleanup_run
  echo "run.sh: stopped by $sig, exit 143" >&8
  trap - EXIT
  exit 143
}

on_exit() {
  [[ $DRY -eq 1 ]] && return
  cleanup_run
}

# ---------------------------------------------------------------------------
# Setup

echo "run.sh: run $RUN_ID: distros ${DISTROS[*]}, tiers ${TIERS[*]}, jobs $JOBS, role $ROLE"
echo "run.sh: out=$OUT cache_dir=$CACHE deadline=$DEADLINE ($(date -d "@$DEADLINE" '+%F %T %z'))"

REPO_DIR="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null)" \
  || fail_env "$SCRIPT_DIR is not in a git checkout"
UMA_SHA="$(git -C "$REPO_DIR" rev-parse HEAD)" || fail_env "cannot read HEAD of $REPO_DIR"

if [[ $DRY -eq 0 ]]; then
  command -v podman > /dev/null || fail_env "podman is not installed"
  mkdir -p "$CACHE/containers" "$CACHE/work" "$RUNROOT" "$PODMAN_TMPDIR" 2>/dev/null \
    || fail_env "cannot create $CACHE or $RUNROOT"
  [[ -w "$CACHE" ]] || fail_env "cache dir $CACHE is not writable"
  exec 9> "$CACHE/lock" || fail_env "cannot open $CACHE/lock"
  flock -n 9 || fail_env "another nightly run holds $CACHE/lock"
fi
trap 'on_signal TERM' TERM
trap 'on_signal INT' INT
trap 'on_signal HUP' HUP
trap on_exit EXIT

if [[ $DRY -eq 0 ]]; then
  pod_fg info > /dev/null 2>"$OUT/podman-info.err" \
    || fail_env "podman does not work with this store: $(tail -n 3 "$OUT/podman-info.err")"
  rm -f "$OUT/podman-info.err"
  # Leftovers of runs that ended without their cleanup, under the lock.
  leftovers="$(pod_fg ps -a -q --filter label=project11.nightly 2>/dev/null)"
  if [[ -n "$leftovers" ]]; then
    echo "run.sh: removing containers left by earlier runs: $(echo $leftovers)"
    # shellcheck disable=SC2086
    pod_fg rm -f -t 10 $leftovers > /dev/null
  fi
  # An interrupted image build leaves buildah's working containers, which `ps` without
  # --external does not show. The store is this script's alone, so all of them are leftovers.
  leftovers="$(pod_fg ps -a -q --external 2>/dev/null)"
  if [[ -n "$leftovers" ]]; then
    echo "run.sh: removing build containers left by an interrupted image build"
    # shellcheck disable=SC2086
    pod_fg rm -f $leftovers > /dev/null 2>&1
  fi
  leftovers="$(pod_fg images -q --filter label=project11.nightly.run 2>/dev/null)"
  if [[ -n "$leftovers" ]]; then
    echo "run.sh: removing per-run images left by earlier runs"
    # shellcheck disable=SC2086
    pod_fg rmi -f $leftovers > /dev/null
  fi
fi

# ---------------------------------------------------------------------------
# One distro, tier 1

STAGE_FILE=""
timed() {  # timed <stage> <command...>: appends the stage's wall time to the distro's timings
  local stage="$1" start rc; shift
  start=$(now)
  "$@"; rc=$?
  [[ -n "$STAGE_FILE" && $DRY -eq 0 ]] && printf '%s\t%s\n' "$stage" "$(( $(now) - start ))" >> "$STAGE_FILE"
  return $rc
}

# Sets DISTRO_CODE (2, 4 or 124) and DISTRO_REASON for a run that ended before the tests.
DISTRO_CODE=0
DISTRO_REASON=""
stage_failed() {  # stage_failed <rc> <what>
  local rc="$1" what="$2"
  if deadline_reached; then
    DISTRO_CODE=124; DISTRO_REASON="the deadline was reached during $what"
  elif [[ $rc -eq 2 ]]; then
    DISTRO_CODE=2; DISTRO_REASON="$what failed"
  else
    DISTRO_CODE=4; DISTRO_REASON="$what failed (exit $rc)"
  fi
  if [[ -n "${D_OUT:-}" && -s "$D_OUT/reason.txt" ]]; then
    DISTRO_REASON="$DISTRO_REASON: $(head -n 1 "$D_OUT/reason.txt")"
  fi
}

run_tier1() {
  local d="$1"
  local work="$CACHE/work/$d" image run_image hash rc
  D_OUT="$OUT/$d"
  STAGE_FILE="$D_OUT/timings.tsv"
  DISTRO_CODE=0 DISTRO_REASON=""
  local build_log="$D_OUT/build.log" test_log="$D_OUT/test.log"
  if [[ $DRY -eq 1 ]]; then build_log=/dev/stdout test_log=/dev/stdout; fi
  # A reused --out must not lend this run an earlier run's files (repos.json, reason.txt).
  if [[ $DRY -eq 0 && -e "$D_OUT" ]]; then
    rm -rf -- "$D_OUT" 2>/dev/null || pod_fg unshare rm -rf -- "$D_OUT" > /dev/null 2>&1
  fi
  [[ $DRY -eq 1 ]] || mkdir -p "$D_OUT" || { DISTRO_CODE=4; DISTRO_REASON="cannot create the distro's output directory"; return; }

  if deadline_reached; then
    DISTRO_CODE=124; DISTRO_REASON="the deadline was reached before this distro started"; return
  fi

  # The image: rebuilt when the Containerfile or a build argument changes.
  hash="$( { cat "$SCRIPT_DIR/Containerfile"; echo "ROS_DISTRO=$d"; echo "RM_SHA=$RM_SHA"; } \
    | sha256sum | cut -c1-12)"
  image="localhost/p11-nightly:$d-$hash"
  run_image="localhost/p11-nightly-run:$d-$RUN_ID"
  local context="$CACHE/context"
  [[ $DRY -eq 1 ]] || mkdir -p "$context"
  echo "run.sh: [$d] image $image"
  POD_LIMIT="$(container_timeout)" timed image pod build --pull=newer --layers --label project11.nightly.image="$d" \
    --build-arg ROS_DISTRO="$d" --build-arg RM_SHA="$RM_SHA" \
    -t "$image" -f "$SCRIPT_DIR/Containerfile" "$context" >> "$build_log" 2>&1
  rc=$?
  # A failed image build is the environment's: a base image pull or an apt mirror. One cut
  # by its time limit ends at the deadline margin, which stage_failed reports as 124.
  if [[ $rc -ne 0 ]]; then stage_failed 4 "the image build"; return; fi
  if [[ $DRY -eq 0 ]]; then
    pod_fg image inspect --format '{{.Id}}' "$image" > "$D_OUT/image_id" 2>/dev/null
    # Older images of this distro, and the layers nothing uses any more.
    local old
    for old in $(pod_fg images --format '{{.Repository}}:{{.Tag}}' --filter "reference=localhost/p11-nightly:$d-*" 2>/dev/null); do
      [[ "$old" == "$image" ]] || pod_fg rmi "$old" > /dev/null 2>&1
    done
    pod_fg image prune -f > /dev/null 2>&1
  fi

  # The inputs, mounted read-only: the committed HEAD of this checkout and its manifest.
  if [[ $DRY -eq 0 ]]; then
    if [[ -d "$work" ]]; then
      pod_fg unshare rm -rf "$work" || { stage_failed 4 "removing the previous workspace"; return; }
    fi
    mkdir -p "$work/ws" "$work/input" || { stage_failed 4 "creating the workspace"; return; }
    git -C "$REPO_DIR" archive --format=tar -o "$work/input/uma.tar" HEAD \
      && git -C "$REPO_DIR" show HEAD:project11.manifest.yaml > "$work/input/project11.manifest.yaml" \
      && echo "$UMA_SHA" > "$work/input/uma_sha" \
      || { stage_failed 4 "archiving $REPO_DIR"; return; }
  fi

  local -a common=(--init --label project11.nightly=1 --label "$RUN_LABEL"
    --cpus "$JOBS" --memory "$CONTAINER_MEMORY" --pids-limit "$CONTAINER_PIDS"
    -e "DISTRO=$d" -e "ROLE=$ROLE" -e "JOBS=$JOBS"
    -v "$SCRIPT_DIR:/nightly:ro" -v "$work/ws:/ws" -v "$D_OUT:/out")

  # Prepare: sources, rosdep, build. No --rm: the container is committed for the tests.
  echo "run.sh: [$d] prepare and build"
  timed prepare_container pod run --name "p11n-$RUN_ID-$d-prepare" "${common[@]}" \
    --timeout "$(container_timeout)" \
    -v "$work/input:/input:ro" \
    -v "p11n-ccache-$d:/ccache" -v "p11n-apt-cache-$d:/var/cache/apt" \
    -v "p11n-apt-lists-$d:/var/lib/apt/lists" \
    "$image" /nightly/in_container.sh prepare >> "$build_log" 2>&1
  rc=$?
  if [[ $rc -ne 0 ]]; then stage_failed "$rc" "prepare and build"; return; fi

  timed commit pod commit --quiet --change "LABEL $RUN_LABEL" \
    "p11n-$RUN_ID-$d-prepare" "$run_image" >> "$build_log" 2>&1
  rc=$?
  if [[ $rc -ne 0 ]]; then stage_failed 4 "podman commit"; return; fi
  pod_fg rm "p11n-$RUN_ID-$d-prepare" > /dev/null 2>&1

  if deadline_reached; then
    DISTRO_CODE=124; DISTRO_REASON="the deadline was reached before the tests"; return
  fi
  # Tests: no network, discovery on localhost, a private /dev/shm, no ROS_DOMAIN_ID.
  echo "run.sh: [$d] tests"
  timed test_container pod run --rm --name "p11n-$RUN_ID-$d-test" "${common[@]}" \
    --timeout "$(container_timeout)" \
    --network none --shm-size 2g -e ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST \
    "$run_image" /nightly/in_container.sh test >> "$test_log" 2>&1
  rc=$?
  if [[ $rc -ne 0 ]]; then stage_failed "$rc" "the test step"; return; fi
  pod_fg rmi -f "$run_image" > /dev/null 2>&1
}

finish_distro() {  # writes the distro's summary.json; returns its exit code
  local d="$1"
  local -a extra=()
  if [[ $DISTRO_CODE -eq 124 ]]; then
    extra=(--result deadline --reason "$DISTRO_REASON")
  elif [[ $DISTRO_CODE -ne 0 ]]; then
    extra=(--result error --error-code "$DISTRO_CODE" --reason "$DISTRO_REASON")
  fi
  local tiers_run
  tiers_run="$(IFS=,; echo "${RUN_TIERS[*]}")"
  python3 "$SCRIPT_DIR/summarize.py" distro --dir "$OUT/$d" --distro "$d" \
    --nightly-dir "$SCRIPT_DIR" --uma-sha "$UMA_SHA" --tiers "$tiers_run" "${extra[@]}"
}

# ---------------------------------------------------------------------------
# Main

RUN_TIERS=()
for t in "${TIERS[@]}"; do
  if in_list "$t" "${SUPPORTED_TIERS[@]}"; then RUN_TIERS+=("$t"); else
    echo "run.sh: tier $t skipped: ${NOT_YET[$t]:-not supported}"; fi
done

top_args=()
for d in "${DISTROS[@]}"; do
  if ! in_list "$d" "${SUPPORTED_DISTROS[@]}"; then
    echo "run.sh: $d skipped: ${NOT_YET[$d]:-not supported}"
    top_args+=(--skip "$d=${NOT_YET[$d]:-not supported}")
    continue
  fi
  if [[ ${#RUN_TIERS[@]} -eq 0 ]]; then
    top_args+=(--skip "$d=no supported tier requested")
    continue
  fi
  run_tier1 "$d"
  if [[ $DRY -eq 1 ]]; then continue; fi
  # The prepare container has no --rm (it is committed); after a failed prepare or commit
  # it is still there. The names carry the distro, and it is removed on every path anyway.
  pod_fg rm -f -t 10 "p11n-$RUN_ID-$d-prepare" > /dev/null 2>&1
  pod_fg rmi -f "localhost/p11-nightly-run:$d-$RUN_ID" > /dev/null 2>&1
  finish_distro "$d"
  # The scratch workspace is not kept; files made under subuids need the user namespace.
  # Past the deadline there is no time for it: the next run removes it before it starts.
  if [[ $DISTRO_CODE -ne 124 ]]; then
    pod_fg unshare rm -rf "$CACHE/work/$d" > /dev/null 2>&1
  fi
  top_args+=(--distro "$d")
done

[[ $DRY -eq 1 ]] && exit 0
python3 "$SCRIPT_DIR/summarize.py" top --out "$OUT" "${top_args[@]}"
code=$?
echo "run.sh: exit $code"
cat "$OUT/summary.txt" 2>/dev/null
exit $code
