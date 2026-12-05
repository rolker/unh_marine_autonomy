#!/usr/bin/env bash
# Unit tests of nightly/run.sh: its arguments, the podman command lines (--dry-run), and
# the TERM trap (with a fake podman). Run: nightly/tests/test_run_sh.sh
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN="$HERE/../run.sh"
IN_CONTAINER="$HERE/../in_container.sh"
T="$(mktemp -d)"
XDG="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
# run.sh keys its runroot and tmpdir by the cache dir; the trap test makes one for $T/cache.
STATE_DIR="$XDG/project11-nightly/$(printf '%s' "$T/cache" | sha256sum | cut -c1-12)"
STATE_DIR2="$XDG/project11-nightly/$(printf '%s' "$T/cache2" | sha256sum | cut -c1-12)"
trap 'rm -rf "$T" "$STATE_DIR" "$STATE_DIR2"' EXIT
mkdir -p "$T/out" "$T/xdg"
GETENT_HOME="$(getent passwd "$(id -un)" | cut -d: -f6)"

FAILS=0
PASSES=0
ok() { PASSES=$((PASSES + 1)); echo "ok   $*"; }
bad() { FAILS=$((FAILS + 1)); echo "FAIL $*"; }
check() {  # check <description> <command...>
  local what="$1"; shift
  if "$@"; then ok "$what"; else bad "$what"; fi
}
has() { grep -qe "$2" <<< "$1"; }
hasnt() { ! grep -qe "$2" <<< "$1"; }

# Runs run.sh as the check would: env -i, a throwaway HOME, XDG_RUNTIME_DIR only.
run_env() {
  env -i PATH=/usr/local/bin:/usr/bin:/bin HOME="$T/home" XDG_RUNTIME_DIR="$XDG" "$@"
}

# --- arguments -------------------------------------------------------------
out="$(run_env "$RUN" rolling 1 2>&1)"; rc=$?
check "missing --out exits 4" test "$rc" -eq 4
check "missing --out says so" has "$out" "--out DIR is required"
out="$(run_env "$RUN" rolling 1 --out "$T/nonexistent" 2>&1)"; rc=$?
check "missing --out directory exits 4" test "$rc" -eq 4
out="$(run_env "$RUN" humble 1 --out "$T/out" 2>&1)"; rc=$?
check "unknown distro exits 4" test "$rc" -eq 4
out="$(run_env "$RUN" rolling 7 --out "$T/out" 2>&1)"; rc=$?
check "unknown tier exits 4" test "$rc" -eq 4
out="$(run_env "$RUN" rolling 1 --out "$T/out" --jobs 0 2>&1)"; rc=$?
check "bad --jobs exits 4" test "$rc" -eq 4
out="$(run_env "$RUN" rolling 1 --out "$T/out" --bogus 2>&1)"; rc=$?
check "unknown option exits 4" test "$rc" -eq 4
out="$(env -i PATH=/usr/bin:/bin HOME="$T/home" "$RUN" rolling 1 --out "$T/out" --dry-run 2>&1)"; rc=$?
check "no XDG_RUNTIME_DIR exits 4" test "$rc" -eq 4

# --- dry run: settings and podman command lines ----------------------------
before=$(date +%s)
out="$(run_env "$RUN" all all --out "$T/out" --jobs 3 --dry-run 2>&1)"; rc=$?
check "dry run exits 0" test "$rc" -eq 0
deadline="$(sed -n 's/.* deadline=\([0-9]*\).*/\1/p' <<< "$out")"
check "default deadline is now + 7200" test $((deadline - before)) -ge 7199 -a $((deadline - before)) -le 7202
check "default cache dir comes from getent, not HOME" \
  has "$out" "cache_dir=$GETENT_HOME/.cache/project11-nightly "
check "jazzy is not skipped" hasnt "$out" "jazzy skipped"
check "tier 2 is skipped" has "$out" "tier 2 skipped"
pods="$(grep '^+ ' <<< "$out")"
check "podman calls are printed" test "$(wc -l <<< "$pods")" -ge 4
cache="$GETENT_HOME/.cache/project11-nightly"
while read -r line; do
  [[ -n "$line" ]] || continue
  line="$(sed 's/^+ timeout --foreground --kill-after=10 [0-9]* /+ /' <<< "$line")"
  sub="$(awk '{for (i = 1; i <= NF; i++) if ($i == "overlay") { print $(i + 1); exit }}' <<< "$line")"
  check "[$sub] without the mark" has "$line" "^+ env -u TEST_SUITE_RUN_MARK podman "
  check "[$sub] --root under the cache dir" has "$line" "--root $cache/containers/storage "
  check "[$sub] --runroot and --tmpdir on the runtime dir" \
    has "$line" "--runroot $XDG/project11-nightly/[0-9a-f]*/run --tmpdir $XDG/project11-nightly/[0-9a-f]*/tmp "
  check "[$sub] --storage-driver overlay" has "$line" "--storage-driver overlay "
done <<< "$pods"
runs="$(grep ' overlay run ' <<< "$pods")"
check "two containers are run per distro" test "$(wc -l <<< "$runs")" -eq 4
while read -r line; do
  check "container has the run label" has "$line" "--label project11.nightly.run=[0-9-]* "
  check "container has --init" has "$line" " --init "
  check "container --timeout ends the margin before the deadline" \
    has "$line" "--timeout 70[78][0-9] "
  check "container has --cpus N" has "$line" "--cpus 3 "
  check "container has JOBS=N" has "$line" "-e JOBS=3 "
  check "scripts are mounted read-only" has "$line" ":/nightly:ro "
done <<< "$runs"
prep="$(grep 'in_container.sh prepare' <<< "$runs")"
test_line="$(grep 'in_container.sh test' <<< "$runs")"
check "prepare has no --rm (it is committed)" hasnt "$prep" " --rm "
check "inputs are mounted read-only" has "$prep" ":/input:ro "
check "test runs with --network none" has "$test_line" "--network none "
check "test runs with LOCALHOST discovery" has "$test_line" "ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST"
check "no ROS_DOMAIN_ID is passed" hasnt "$pods" "ROS_DOMAIN_ID"
check "rolling tests run from its committed image" has "$test_line" "p11-nightly-run:rolling-"
check "jazzy tests run from its committed image" has "$test_line" "p11-nightly-run:jazzy-"
check "the jazzy image is built for jazzy" has "$pods" "--build-arg ROS_DISTRO=jazzy "
check "the jazzy image has its own tag" has "$pods" " -t localhost/p11-nightly:jazzy-[0-9a-f]* "
check "jazzy prepare has its own volumes" has "$prep" "p11n-ccache-jazzy:/ccache "
check "the image build is bounded by the deadline margin" \
  has "$(grep ' build --pull' <<< "$pods")" "^+ timeout --foreground --kill-after=10 70[78][0-9] env -u TEST_SUITE_RUN_MARK podman "
check "the commit labels the per-run image" has "$pods" "commit --quiet --change LABEL\\\\ project11.nightly.run="

out="$(run_env "$RUN" rolling 1 --out "$T/out" --cache-dir "$T/cache" --dry-run 2>&1)"
check "--cache-dir is used for --root" has "$out" "--root $T/cache/containers/storage "
out="$(env -i PATH=/usr/bin:/bin HOME="$T/home" XDG_RUNTIME_DIR="$T/xdg" \
  "$RUN" rolling 1 --out "$T/out" --cache-dir "$T/cache" --dry-run 2>&1)"
check "no bus socket falls back to cgroupfs" has "$out" "--cgroup-manager=cgroupfs"
if [[ -S "$XDG/bus" ]]; then
  out="$(run_env "$RUN" rolling 1 --out "$T/out" --cache-dir "$T/cache" --dry-run 2>&1)"
  check "with the bus socket, the systemd cgroup manager stays" hasnt "$out" "cgroupfs"
fi

# --- the job bound and the test step, in in_container.sh ------------------
check "builds use --parallel-workers JOBS" grep -q -- '--parallel-workers "\$JOBS"' "$IN_CONTAINER"
check "builds use MAKEFLAGS=-j1" grep -q 'export MAKEFLAGS=-j1' "$IN_CONTAINER"
check "tests run one package at a time" grep -q -- '--parallel-workers 1' "$IN_CONTAINER"
check "the test step unsets ROS_DOMAIN_ID" grep -q 'unset ROS_DOMAIN_ID' "$IN_CONTAINER"
check "the underlay is built with BUILD_TESTING=OFF" grep -q 'BUILD_TESTING=OFF' "$IN_CONTAINER"
check "the linter label is matched exactly" grep -q -- "-L '^linter\\$'" "$IN_CONTAINER"

# --- a held lock: exit 4, with the cause in summary.json --------------------
mkdir -p "$T/cache2" "$T/out3"
flock "$T/cache2/lock" sleep 30 &
locker=$!
sleep 0.5
out="$(run_env "$RUN" all all --out "$T/out3" --cache-dir "$T/cache2" 2>&1)"; rc=$?
kill "$locker" 2>/dev/null; wait "$locker" 2>/dev/null
check "a held lock exits 4" test "$rc" -eq 4
check "a held lock writes summary.json with the reason" \
  python3 -c "import json, sys; s = json.load(open(sys.argv[1])); assert s['exit_code'] == 4 and 'holds' in s['reason'] and '\n' not in s['reason'], s" "$T/out3/summary.json"
check "the skipped tier is in that summary" grep -q '"skipped"' "$T/out3/summary.json"

# --- a failed Rolling prepare does not stop Jazzy (fake podman) -------------
# The fake keeps a container's name until `rm` removes it, as podman does without --rm,
# and refuses a name in use (exit 125). Rolling's prepare fails as a broken build does.
mkdir -p "$T/bin4" "$T/out4" "$T/names"
cat > "$T/bin4/podman" <<EOF
#!/usr/bin/env bash
echo "\$*" >> "$T/podman4.log"
args=("\$@")
for ((i = 0; i < \${#args[@]}; i++)); do
  case "\${args[i]}" in
    run)
      name="" rm=0
      for ((j = i + 1; j < \${#args[@]}; j++)); do
        [[ "\${args[j]}" == --name ]] && name="\${args[j + 1]}"
        [[ "\${args[j]}" == --rm ]] && rm=1
      done
      if [[ -e "$T/names/\$name" ]]; then echo "name \$name is in use" >&2; exit 125; fi
      [[ \$rm -eq 1 ]] || touch "$T/names/\$name"
      case "\$name" in *-rolling-prepare) exit 2 ;; esac
      if [[ "\$name" == *-test ]]; then  # a passing package, in the distro's /out
        for ((j = i + 1; j < \${#args[@]}; j++)); do
          if [[ "\${args[j]}" == *:/out ]]; then
            o="\${args[j]%:/out}"; mkdir -p "\$o/junit/run1"; printf 'a\\t0\\n' > "\$o/junit/run1/packages.tsv"
          fi
        done
      fi
      exit 0 ;;
    rm)
      for ((j = i + 1; j < \${#args[@]}; j++)); do rm -f "$T/names/\${args[j]}"; done
      exit 0 ;;
    info|ps|images|build|rmi|unshare|image|commit) exit 0 ;;
  esac
done
exit 0
EOF
chmod +x "$T/bin4/podman"
# Stale files of an earlier run in the same --out must not reach this run's summary.
mkdir -p "$T/out4/jazzy" "$T/out4/rolling"
echo '[{"name": "unh_marine_autonomy", "commit": "stale"}]' > "$T/out4/jazzy/repos.json"
echo "stale reason" > "$T/out4/rolling/reason.txt"
env -i PATH="$T/bin4:/usr/bin:/bin" HOME="$T/home" XDG_RUNTIME_DIR="$XDG" \
  "$RUN" all 1 --out "$T/out4" --cache-dir "$T/cache" > "$T/fail4.log" 2>&1
rc=$?
check "a failed rolling prepare exits 2 (the branch's), not 4" test "$rc" -eq 2
check "jazzy's prepare still ran" grep -q -- '--name p11n-[0-9-]*-jazzy-prepare ' "$T/podman4.log"
check "jazzy's tests still ran" grep -q -- '--name p11n-[0-9-]*-jazzy-test ' "$T/podman4.log"
check "no name was in use" bash -c "! grep -q 'is in use' '$T/fail4.log'"
check "rolling's prepare container was removed" bash -c "! ls '$T/names' | grep -q rolling-prepare"
check "a reused --out does not report a stale uma_sha" bash -c "! grep -q stale '$T/out4/jazzy/summary.json'"
check "a reused --out does not report a stale reason" bash -c "! grep -q 'stale reason' '$T/out4/summary.json'"
check "rolling is reported as error 2" python3 -c "import json, sys
d = {x['name']: x for x in json.load(open(sys.argv[1]))['distros']}
assert d['rolling']['result'] == 'error' and d['rolling']['exit_code'] == 2, d['rolling']
assert d['jazzy']['result'] != 'error', d['jazzy']" "$T/out4/summary.json"

# --- the TERM trap, with a fake podman --------------------------------------
mkdir -p "$T/bin" "$T/out2"
cat > "$T/bin/podman" <<EOF
#!/usr/bin/env bash
echo "\$* | mark=\${TEST_SUITE_RUN_MARK:-none}" >> "$T/podman.log"
for a in "\$@"; do
  case "\$a" in
    run) exec sleep 120 ;;
    info|ps|images|build|rm|rmi|unshare|image|commit) exit 0 ;;
  esac
done
exit 0
EOF
chmod +x "$T/bin/podman"
start=$(date +%s)
env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T/home" XDG_RUNTIME_DIR="$XDG" TEST_SUITE_RUN_MARK=t457 \
  setsid "$RUN" rolling 1 --out "$T/out2" --cache-dir "$T/cache" > "$T/trap.log" 2>&1 &
pid=$!
for _ in $(seq 100); do
  grep -q ' run --name ' "$T/podman.log" 2>/dev/null && break
  sleep 0.1
done
check "the fake podman run started" grep -q ' run --name ' "$T/podman.log"
# As the check does: TERM to the whole process group.
kill -TERM -- "-$pid"
wait "$pid"; rc=$?
check "TERM to the group exits 143" test "$rc" -eq 143
check "the trap ran within the grace" test $(( $(date +%s) - start )) -lt 30
check "the trap removed the run's containers by label" \
  grep -q 'rm -f -t 10 --filter label=project11.nightly.run=' "$T/podman.log"
check "the trap says so on run.sh's own output" grep -q 'TERM received' "$T/trap.log"
check "podman never carries the mark" bash -c "! grep -q 'mark=t457' '$T/podman.log'"

echo "$PASSES passed, $FAILS failed"
[[ $FAILS -eq 0 ]]
