#!/usr/bin/env bash
# The part of the nightly that runs inside the container (see nightly/README.md).
#
#   in_container.sh prepare   rosdep update, resolve and import the sources, rosdep install,
#                             build the underlay (tests off), then the rest (tests on)
#   in_container.sh test      test the project's layers, rerun the packages that failed once
#
# run.sh starts it with these mounts and variables:
#   /nightly  this directory, read-only        /input  uma.tar and the manifest, read-only
#   /ws       the scratch workspace            /out    the distro's output directory
#   DISTRO, ROLE, JOBS
set -uo pipefail

: "${DISTRO:?}" "${JOBS:?}"
mkdir -p /out || exit 4
ROLE="${ROLE:-simulator}"
WS=/ws
OUT=/out
# The layers whose packages are tested. The underlay is built with BUILD_TESTING=OFF and
# never tested (owner, Q1).
TEST_LAYERS=(core platforms site sensors simulation ui)

log() { printf '[in_container %s] %s\n' "$(date +%H:%M:%S)" "$*"; }
# Two kinds of failure, told apart for run.sh's exit code. The reason goes to /out/reason.txt.
#   die      exit 2: the branch is broken (its manifest, its pins, its package.xml, its build)
#   env_fail exit 4: the environment is (network, apt mirror, the runner's inputs)
die() { log "ERROR (branch): $*"; printf '%s\n' "$*" > "$OUT/reason.txt"; exit 2; }
env_fail() { log "ERROR (environment): $*"; printf '%s\n' "$*" > "$OUT/reason.txt"; exit 4; }

# After a failed vcs import: exit 4 if any url of the layer cannot be reached (a transport
# error), else exit 2 (every remote answers, so a pin names a ref it does not have).
import_failed() {
  local layer="$1" file="$2" url
  while read -r url; do
    if ! GIT_TERMINAL_PROMPT=0 timeout 60 git ls-remote "$url" HEAD > /dev/null 2>&1; then
      env_fail "vcs import of layer $layer: $url cannot be reached"
    fi
  done < <(python3 -c 'import sys, yaml
for e in ((yaml.safe_load(open(sys.argv[1])) or {}).get("repositories") or {}).values():
    print(e.get("url", ""))' "$file")
  die "vcs import of layer $layer failed with every remote reachable: a pin names a missing ref"
}

# A stage's wall time, appended to /out/timings.tsv for summarize.py.
STAGE_NAME=""
STAGE_START=0
stage() {
  local now; now=$(date +%s)
  if [[ -n "$STAGE_NAME" ]]; then
    printf '%s\t%s\n' "$STAGE_NAME" "$((now - STAGE_START))" >> "$OUT/timings.tsv"
  fi
  STAGE_NAME="${1:-}"
  STAGE_START=$now
  [[ -n "$STAGE_NAME" ]] && log "stage: $STAGE_NAME"
  return 0
}

# Names in a skip file: the first field of each line that is not blank or a comment.
skip_names() {
  local file="$1"
  [[ -f "$file" ]] || return 0
  sed -e 's/#.*//' "$file" | awk 'NF { print $1 }'
}

source_ros() {
  set +u
  # shellcheck disable=SC1090
  source "/opt/ros/$DISTRO/setup.bash"
  set -u
}

prepare() {
  source_ros
  mkdir -p "$WS/src" "$OUT"
  cd "$WS" || env_fail "no $WS"

  stage rosdep_update
  apt-get update -qq || env_fail "apt-get update failed"
  rosdep update --rosdistro "$DISTRO" || env_fail "rosdep update failed"

  stage sources
  repos-manifest resolve --manifest /input/project11.manifest.yaml \
    --role "$ROLE" --distro "$DISTRO" --out "$WS/resolved" || die "repos-manifest resolve failed"
  local layer
  while read -r layer; do
    [[ -n "$layer" && "$layer" != \#* ]] || continue
    mkdir -p "src/$layer"
    # On Rolling the commit under test is the archived checkout, not the manifest's pin.
    python3 - "$WS/resolved/$layer.repos" "$WS/resolved/$layer.import.repos" "$DISTRO" <<'PY' || die "cannot read $layer.repos"
import sys, yaml
src, dst, distro = sys.argv[1:]
data = yaml.safe_load(open(src)) or {}
repos = data.get("repositories") or {}
if distro == "rolling":
    repos.pop("unh_marine_autonomy", None)
yaml.safe_dump({"repositories": repos}, open(dst, "w"), default_flow_style=False)
PY
    GIT_TERMINAL_PROMPT=0 vcs import --retry 2 --input "$WS/resolved/$layer.import.repos" "src/$layer" \
      || import_failed "$layer" "$WS/resolved/$layer.import.repos"
  done < "$WS/resolved/layers.txt"
  if [[ "$DISTRO" == "rolling" ]]; then
    mkdir -p src/core/unh_marine_autonomy
    tar -x -f /input/uma.tar -C src/core/unh_marine_autonomy || env_fail "cannot extract uma.tar"
  fi
  vcs export --exact src > "$OUT/sources.repos" || env_fail "vcs export failed"
  python3 - "$WS/resolved" "$OUT/sources.repos" "$OUT/repos.json" "$(cat /input/uma_sha)" "$DISTRO" <<'PY' || env_fail "cannot write repos.json"
import json, os, sys, yaml
resolved, exported, out, uma_sha, distro = sys.argv[1:]
commits = {}
for path, entry in ((yaml.safe_load(open(exported)) or {}).get("repositories") or {}).items():
    commits[path] = entry.get("version")
repos = []
for layer in open(os.path.join(resolved, "layers.txt")).read().splitlines():
    layer = layer.strip()
    if not layer or layer.startswith("#"):
        continue
    data = yaml.safe_load(open(os.path.join(resolved, layer + ".repos"))) or {}
    for name, entry in (data.get("repositories") or {}).items():
        commit = commits.get(f"{layer}/{name}")
        if name == "unh_marine_autonomy" and distro == "rolling":
            commit = uma_sha
        repos.append({"name": name, "layer": layer, "url": entry.get("url"),
                      "pin": entry.get("version"), "commit": commit})
json.dump(repos, open(out, "w"), indent=2)
PY

  stage rosdep_install
  # Packages listed in <distro>.skip-packages get a COLCON_IGNORE, which rosdep and colcon
  # both honour.
  local name path found
  while read -r name; do
    found=0
    while read -r pkg path _; do
      if [[ "$pkg" == "$name" ]]; then
        touch "$path/COLCON_IGNORE"
        found=1
      fi
    done < <(colcon list --base-paths src)
    if [[ $found -eq 0 ]]; then
      log "WARNING: skip-packages names $name, which is not in the sources"
    fi
  done < <(skip_names "/nightly/$DISTRO.skip-packages")
  local -a skip_keys
  mapfile -t skip_keys < <(skip_names "/nightly/$DISTRO.skip-keys")
  local -a skip_args=()
  if [[ ${#skip_keys[@]} -gt 0 ]]; then
    skip_args=(--skip-keys "${skip_keys[*]}")
  fi
  # No -r: a key that cannot be installed stops the run until it is listed in skip-keys.
  # Resolving is the branch's (its package.xml keys); downloading is the environment's.
  rosdep install --simulate --from-paths src --ignore-src -y --rosdistro "$DISTRO" \
    "${skip_args[@]}" > /dev/null || die "rosdep cannot resolve every key the sources declare"
  rosdep install --from-paths src --ignore-src -y --rosdistro "$DISTRO" "${skip_args[@]}" \
    || env_fail "rosdep install failed (apt download or install)"

  # At most JOBS compile jobs: JOBS packages at once, one make job each.
  export MAKEFLAGS=-j1
  local -a colcon_common=(--parallel-workers "$JOBS"
    --event-handlers console_cohesion+ desktop_notification- status-)
  local -a launcher=(-DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache)
  ccache --zero-stats > /dev/null 2>&1 || true

  stage build_underlay
  local -a underlay
  mapfile -t underlay < <(colcon list --base-paths src/underlay --names-only)
  if [[ ${#underlay[@]} -gt 0 ]]; then
    colcon build --base-paths src --packages-select "${underlay[@]}" "${colcon_common[@]}" \
      --cmake-args "${launcher[@]}" -DBUILD_TESTING=OFF \
      || die "underlay build failed"
  fi

  stage build_project
  colcon build --base-paths src --packages-skip-build-finished "${colcon_common[@]}" \
    --cmake-args "${launcher[@]}" \
    || die "project build failed"
  stage ""

  colcon list --base-paths src --names-only | sort > "$OUT/packages_built.txt"
  ccache --show-stats > "$OUT/ccache_stats.txt" 2>&1 || true
  log "prepare done: $(wc -l < "$OUT/packages_built.txt") packages"
}

# Runs colcon test over the given packages and copies the results to /out/junit/run<N>/:
# each package's junit files, ctest's LastTestsFailed.log as ctest_failed.log, and a
# packages.tsv with colcon's return code for each package.
test_run() {
  local n="$1"; shift
  local dest="$OUT/junit/run$n" pkg
  mkdir -p "$dest"
  for pkg in "$@"; do
    rm -rf "$WS/build/$pkg/test_results" "$WS/build/$pkg/pytest.xml" \
      "$WS/build/$pkg/Testing/Temporary/LastTestsFailed.log"
  done
  colcon --log-base "$WS/log/test$n" test --base-paths src --packages-select "$@" \
    --parallel-workers 1 \
    --event-handlers console_cohesion+ desktop_notification- status-
  local rc=$?
  log "colcon test run $n: rc $rc"
  for pkg in "$@"; do
    mkdir -p "$dest/$pkg"
    if [[ -d "$WS/build/$pkg/test_results" ]]; then
      find "$WS/build/$pkg/test_results" -name '*.xml' -exec cp -t "$dest/$pkg" {} +
    fi
    [[ -f "$WS/build/$pkg/pytest.xml" ]] && cp "$WS/build/$pkg/pytest.xml" "$dest/$pkg/"
    [[ -f "$WS/build/$pkg/Testing/Temporary/LastTestsFailed.log" ]] \
      && cp "$WS/build/$pkg/Testing/Temporary/LastTestsFailed.log" "$dest/$pkg/ctest_failed.log"
    # The linters, which report but do not gate: every ament_cmake_* linter labels its ctest
    # test "linter". -L is a regex, so it is anchored to that exact label. summarize.py falls
    # back to the standard names without this file.
    if [[ -f "$WS/build/$pkg/CTestTestfile.cmake" ]]; then
      ctest --test-dir "$WS/build/$pkg" --show-only=json-v1 -L '^linter$' 2>/dev/null \
        | python3 -c 'import json, sys
for t in json.load(sys.stdin).get("tests", []):
    print(t["name"])' > "$dest/$pkg/linters.txt" 2>/dev/null || rm -f "$dest/$pkg/linters.txt"
    fi
  done
  # colcon's events.log: "[t] (pkg) JobEnded: {'identifier': 'pkg', 'rc': 0}".
  local events
  events=$(find "$WS/log/test$n" -name events.log | head -n 1)
  [[ -n "$events" ]] || env_fail "colcon test run $n wrote no events.log"
  sed -n "s/^.*JobEnded: {'identifier': '\([^']*\)', 'rc': \([^}]*\)}.*$/\1\t\2/p" "$events" \
    > "$dest/packages.tsv"
  colcon test-result --test-result-base "$WS/build" --all > "$dest/test-result.txt" 2>&1 || true
}

run_tests() {
  source_ros
  set +u
  # shellcheck disable=SC1091
  source "$WS/install/setup.bash"
  set -u
  # uma's integration tests pick their own domains (51-56) only when this is unset.
  unset ROS_DOMAIN_ID
  cd "$WS" || env_fail "no $WS"
  local -a paths=() pkgs failing
  local layer
  for layer in "${TEST_LAYERS[@]}"; do
    [[ -d "src/$layer" ]] && paths+=("src/$layer")
  done
  [[ ${#paths[@]} -gt 0 ]] || die "no project layers to test"
  mapfile -t pkgs < <(colcon list --base-paths "${paths[@]}" --names-only)
  [[ ${#pkgs[@]} -gt 0 ]] || die "no packages to test"
  printf '%s\n' "${pkgs[@]}" > "$OUT/packages_tested.txt"

  stage test_run1
  test_run 1 "${pkgs[@]}"
  stage ""
  mapfile -t failing < <(python3 /nightly/summarize.py failing "$OUT/junit/run1")
  if [[ ${#failing[@]} -gt 0 ]]; then
    log "rerunning ${#failing[@]} package(s): ${failing[*]}"
    stage test_run2
    test_run 2 "${failing[@]}"
    stage ""
  fi
}

case "${1:-}" in
  prepare) prepare ;;
  test) run_tests ;;
  *) echo "usage: in_container.sh prepare|test" >&2; exit 2 ;;
esac
