# project11 nightly local CI

`nightly/run.sh` builds project11's manifest closure for a ROS distro in rootless podman and
runs the tests of project11's own packages. The workspace's nightly `test_suite` check
(rolker/agent_workspace#694) calls it; it can also be run by hand. Issue: #457.

What this version runs:

| | Tier 1: build and package tests | Tier 2: ben sim smoke test |
|---|---|---|
| Rolling | yes | skipped: #457 Part 3 |
| Jazzy | yes | skipped: #457 Part 3 |

A skipped distro or tier is reported as `result: "skipped"`, never as an error.

## Running it by hand

```
mkdir -p /tmp/nightly-out
nightly/run.sh rolling 1 --out /tmp/nightly-out --jobs 4
```

It tests the **committed HEAD** of the checkout it lives in (`git archive HEAD`), not
uncommitted changes. Requirements: rootless podman (5.x), network access, and about 25 GB
free under the cache directory.

| Argument | Meaning |
|---|---|
| `<distro\|all>` | `rolling`, `jazzy` or `all` |
| `<tier\|all>` | `1`, `2` or `all` |
| `--out DIR` | Required. An existing, writable directory for the results. |
| `--deadline EPOCH` | The moment the caller will send TERM. Default: now + 7200 s. The containers' `--timeout` ends 120 s before it, and run.sh's own exit 124 comes after its cleanup, before it. |
| `--jobs N` | Default 4. At most N compile jobs: `colcon --parallel-workers N`, `MAKEFLAGS=-j1`, and the containers get `--cpus N`. |
| `--cache-dir PATH` | Default `<home from the passwd entry>/.cache/project11-nightly`, never taken from `HOME`. Kept between runs. |
| `--role ROLE` | The manifest role. Default `simulator`. |
| `--dry-run` | Print the podman command lines and run nothing. |

Settings come from arguments only. Of the environment, run.sh uses `PATH` and
`XDG_RUNTIME_DIR`. The DBus address is always derived as `unix:path=$XDG_RUNTIME_DIR/bus`,
for podman's systemd cgroup manager; with no bus socket, podman runs with
`--cgroup-manager=cgroupfs`.

## What it does

For each distro, under a lock (`flock` on `<cache>/lock`):

1. **Image.** `nightly/Containerfile`, `FROM docker.io/library/ros:<distro>-ros-base`, plus
   ros-dev-tools, ccache, and repos-manifest from agent_workspace at `RM_SHA` (in
   `run.sh`), and the ROS package.xml schemas, mapped by the XML catalog so that
   ament_xmllint works with no network. Tagged `p11-nightly:<distro>-<hash of the Containerfile and both build
   arguments>`, built with `--pull=newer`.
2. **Prepare** (one container, default network, `--cpus N --memory 32g --pids-limit 8192`):
   `rosdep update`; `repos-manifest resolve --role simulator`; `vcs import` of each layer into
   `src/<layer>/`; on Rolling, unh_marine_autonomy replaced by the archive of HEAD (on
   Jazzy it is the manifest's `jazzy` pin, as are the other repositories);
   `<distro>.skip-packages` get a COLCON_IGNORE; strict `rosdep install` (no `-r`; skipped
   keys in `<distro>.skip-keys`); the underlay built with `BUILD_TESTING=OFF`, then the rest.
   The workspace is `<cache>/work/<distro>/ws`, mounted at `/ws` so that ccache hits.
3. **Hand-off.** The prepare container is committed to a per-run image, so the rosdep
   packages reach the tests, and removed.
4. **Tests** (`--network none`, `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`, `--shm-size 2g`,
   no `ROS_DOMAIN_ID`): `colcon test` over the packages of the core, platforms, site,
   sensors, simulation and ui layers, one package at a time. Packages with a failure are
   rerun once.
5. **Summary** by `summarize.py`, then the workspace and the per-run image are removed.

Mounted read-only: `nightly/` at `/nightly`, and the HEAD archive and manifest at `/input`.
Nothing is copied into the image, so the image hash covers all it contains.

The flaky rule, for each test of a package that was rerun: failed then passed is **flaky**;
failed twice, or missing from the rerun, is **fail**; passed then failed is **flaky**. A
ctest test that failed with no junit (a crash or a ctest timeout) counts as the failed test
`ctest/<name>`; a package whose `colcon test` failed with no failing test counts as
`colcon/rc`.

Linters report but do not gate (owner: "Report, don't gate"). A linter test is a ctest test
labelled exactly `linter` (`ctest -L '^linter$'`; every ament_cmake_* linter sets it). When
that label list is missing, and for pytest results, it is one of ament's standard linters
(cpplint, uncrustify, flake8, pep257, copyright, xmllint, lint_cmake, ...): for pytest, by
the module's own (file) name only, such as `test_flake8.py`, so a functional test function
called `test_flake8`, or a test under a directory of that name, still gates; a module that
fails to import (a collection error) is judged by its name the same way. Linter results are counted apart (`lint` in
summary.json; `lint-<status>` in results.tsv; one `LINT (not gating)` line on stdout), never
change the exit code, and are not rerun. The `lint` block keeps its counts and
`packages_failing` whole but lists at most 50 failing linter tests in `failed`, with the
number left out in `failed_truncated` (host decision: a full list made the file 534 KB);
results.tsv has every one.

## Outputs

Under `--out DIR`:

- `summary.json`: `schema: 1`, the overall `status` and `exit_code`, `reason` (for exit 4:
  the cause, one line, with no distro names, since the caller names the distros),
  and `distros[]`, each with `name`, `result` (`pass|fail|flaky|error|deadline|skipped`),
  `failed[]`, `flaky[]`, `repos[]` (`name`, `layer`, `url`, `pin`, `commit`), `tiers[]`
  (`name`, `gating`, `result`), `uma_sha` (on Rolling the archived HEAD; on Jazzy the commit
  of its `jazzy` pin), `counts`, `excluded_packages`, `excluded_keys`, `seconds` per stage, `packages_built` and `image_id`.
- `summary.txt`: one line per distro and tier.
- `<distro>/` (cleared when that distro starts, so a reused `--out` keeps nothing stale):
  the same distro summary, `results.tsv` (`<pkg>\t<test>\t<status>`),
  `junit/run1`, `junit/run2`, `build.log`, `test.log`, `sources.repos`, `timings.tsv`.

stdout carries one `===== FAILED: <distro>/<pkg>/<test> =====` or
`===== FLAKY: ... =====` line per problem, at most 100 of each, then one
`===== FAILED: <distro>: N more, see <distro>/summary.json =====` line. A linter reports
each violation as a test, so a package can have hundreds.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Pass. A non-gating tier (tier 2 while it is known-failing) never changes the code. |
| 1 | Tests failed. |
| 2 | The branch is broken: its manifest does not resolve, a pin names a ref the remote does not have, rosdep cannot resolve a key a package.xml declares, or colcon build fails. |
| 3 | Flaky tests only. It counts as a failure (owner). |
| 4 | The environment or the runner, not the branch: the lock is held, podman is missing or broken, `XDG_RUNTIME_DIR` is unusable, the cache dir cannot be written, bad arguments, no network (base image pull, apt, rosdep update, an unreachable git remote), or the image build fails. `summary.json` has the `reason`. |
| 124 | The `--deadline` margin was reached. |
| 143 | Stopped by TERM (or INT, HUP). |

With several distros, the worst code wins: 124 > 4 > 2 > 1 > 3 > 0.

A failed `vcs import` is the branch's (2) when every remote of the layer answers
`git ls-remote`, and the environment's (4) when one does not.

## Stopping and cleanup

Builds, caches and the podman store live under the cache directory, never in the checkout
the script runs from: the caller's copy holds only the clone.

The caller's time limit (`test_suite_timeout`) must be well above 2 × the grace + 50 s,
that is more than 170 s with a 60 s grace, and in practice set from the measured times
below.

The test_suite check sends TERM to the whole process group, then KILL after its grace
(60 s). Every podman call runs as `env -u TEST_SUITE_RUN_MARK podman ... & wait`, so:

- the TERM trap runs while podman does: it TERMs the podman child, removes this run's
  containers by label (`podman rm -f -t 10`) and its per-run image, and exits 143, well
  within the grace;
- conmon, which does not carry the check's process mark, is not reaped, so each container's
  `--timeout` still holds if run.sh is killed outright. The test container also has `--rm`;
  the prepare container, which must survive to be committed, is left stopped in that case.
- At start, under the lock, containers and per-run images left by an earlier run are
  removed.

podman's store is `<cache>/containers/storage` (`--root`, overlay driver), with its runroot and
tmpdir under `$XDG_RUNTIME_DIR/project11-nightly/<key>/`, so it never touches the owner's
interactive store. The rootless pause process (`$XDG_RUNTIME_DIR/libpod/tmp/pause.pid`) is
the user's, shared by every store, so run.sh leaves it alone.

To remove the cache, with no run going: unmount the store's overlay directory inside podman's
user namespace (it stays mounted there), then remove the directory:

```
podman unshare sh -c 'umount <cache>/containers/storage/overlay; rm -rf <cache>'
```


## Measured times

Rolling, tier 1, `--jobs 4`, 2026-12-04, on the development machine while other measurement
runs shared it. Seconds per stage (`seconds` in summary.json):

| Stage | Cold (empty ccache and apt cache) | Warm (straight after) |
|---|---|---|
| image | 22 (base pull and build) | 18 (rebuilt: Containerfile changed) |
| rosdep update, sources | 13 | 12 |
| rosdep install | 387 | 291 |
| build underlay (BUILD_TESTING=OFF) | 982 | 121 |
| build project | 829 | 410 |
| commit | 20 | 23 |
| tests, run 1 (58 packages, serial) | 1284 | 1274 |
| tests, rerun of failing packages | 68 | 69 |
| **whole run** | **3590** | **2223** |

122 packages are built, the same set as the host's Rolling build. ccache hit 99.95 % warm.
The tests dominate a warm night; launch_manager_proto (5 min 30 s) and cube_bathymetry
(5 min 13 s) take a third of them.

Jazzy, tier 1, `--jobs 4`, 2026-12-04, after the 21:00 nightly had finished, with a
fresh cache directory (cold), then the same one straight after (warm). Seconds:

| Stage | Cold | Warm |
|---|---|---|
| image | 23 (base pull and build) | 0 (cached) |
| rosdep update, sources | 15 | 13 |
| rosdep install (navigation2 and grid_map from apt) | 299 | 249 |
| build underlay (BUILD_TESTING=OFF) | 40 | 14 |
| build project | 873 | 452 |
| commit | 14 | 13 |
| tests, run 1 (55 packages, serial; nothing to rerun) | 1135 | 1136 |
| **whole run** | **2405** | **1883** |

63 packages are built. Both runs passed: 7175 tests pass, 0 fail, 0 flaky, 72 skipped;
lint, not gating, 3548 findings in 10 packages. ccache hit 91 % warm.

The first `all all` nightly (2026-12-04, Rolling only, Jazzy still skipped) took 54 min
and passed. With Jazzy, `all all` takes about 1 h 25 min warm (Rolling about 54 min, Jazzy
about 31 min) and up to about 1 h 40 min cold. The default `--deadline` (now + 7200 s) and
a `test_suite_timeout` of 7200 s fit, with less margin on a cold night.
