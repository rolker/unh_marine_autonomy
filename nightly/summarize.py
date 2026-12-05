#!/usr/bin/env python3
"""Classify the nightly's test results and write its summaries (see nightly/README.md).

Standard library only: it runs on the host (``distro``, ``top``) and in the container
(``failing``).

    summarize.py failing RUN1_DIR
        Print the packages with a failure in run 1, one per line: the ones to rerun.
    summarize.py distro --dir OUT/<distro> --distro NAME [...]
        Write OUT/<distro>/summary.json and results.tsv, print one FAILED or FLAKY line per
        problem, and exit with the distro's code.
    summarize.py top --out OUT --distro NAME [--distro NAME ...] [--skip NAME=REASON ...]
        Write OUT/summary.json (schema 1) and OUT/summary.txt from the distros' summaries,
        and exit with the worst code.

A results directory (OUT/<distro>/junit/run<N>/) holds a directory per package with its
junit files and, for a CMake package with a failure, ctest's LastTestsFailed.log as
``ctest_failed.log``; and ``packages.tsv``, colcon's return code for each package.
"""

import argparse
import json
import os
import sys
import xml.etree.ElementTree as ET

SCHEMA = 1
# At most this many FAILED (and FLAKY) lines on stdout; summary.json and results.tsv have all.
MAX_PRINTED = 100

PASS, FAIL, FLAKY, SKIPPED = "pass", "fail", "flaky", "skipped"

# Result -> exit code. "error" is 2 (the branch) or 4 (the environment); see error_code.
EXIT_CODES = {"pass": 0, "fail": 1, "flaky": 3, "deadline": 124, "skipped": 0}
# The worst code wins when several distros or tiers run.
PRECEDENCE = [124, 4, 2, 1, 3, 0]

# The tiers each distro has, and whether a tier's result can change the exit code.
TIERS = [
    {"name": "1", "gating": True},
    # Known-failing on rolker/ben_project11#35; Part 3 of #457 adds it.
    {"name": "2", "gating": False},
]


def worst(codes):
    codes = list(codes)
    for code in PRECEDENCE:
        if code in codes:
            return code
    return 0


# ---------------------------------------------------------------------------
# Reading one run


def _case_status(case):
    for child in case:
        if child.tag in ("failure", "error"):
            return FAIL
    for child in case:
        if child.tag == "skipped":
            return SKIPPED
    return PASS


def _merge(tests, test_id, status):
    order = {FAIL: 2, PASS: 1, SKIPPED: 0}
    if test_id not in tests or order[status] > order[tests[test_id]]:
        tests[test_id] = status


def read_junit(path):
    """Test id -> status for one junit file. The id is <file stem>/<classname>.<name>."""
    stem = os.path.basename(path)
    if stem.endswith(".xml"):
        stem = stem[:-4]
    tests = {}
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        # An unreadable result file is a failure of that file, not something to skip.
        tests[f"{stem}/(unreadable: {exc.__class__.__name__})"] = FAIL
        return tests
    for case in root.iter("testcase"):
        name = case.get("name", "")
        classname = case.get("classname", "")
        test_id = f"{stem}/{classname}.{name}" if classname else f"{stem}/{name}"
        _merge(tests, test_id, _case_status(case))
    return tests


def read_ctest_failed(path):
    """ctest test names from LastTestsFailed.log ("<number>:<name>" lines)."""
    names = []
    with open(path) as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            names.append(line.split(":", 1)[1] if ":" in line else line)
    return names


def read_packages_tsv(path):
    rcs = {}
    if not os.path.isfile(path):
        return None
    with open(path) as handle:
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2 and parts[0]:
                rcs[parts[0]] = parts[1].strip()
    return rcs


def read_run(run_dir, requested=None):
    """Package -> {test id -> status} for one run.

    Besides the junit testcases:
    - a ctest test in ctest_failed.log with no failing testcase in a junit file of its own
      name (a crash, or a ctest timeout that left no junit) is the failed test
      ``ctest/<name>``;
    - a package whose colcon return code is not 0 and that has no failing test is the failed
      test ``colcon/rc=<rc>``;
    - a requested package with no colcon return code at all is the failed test
      ``colcon/not-run``.
    """
    packages = {}
    rcs = read_packages_tsv(os.path.join(run_dir, "packages.tsv")) or {}
    names = set(rcs)
    if os.path.isdir(run_dir):
        names |= {n for n in os.listdir(run_dir) if os.path.isdir(os.path.join(run_dir, n))}
    if requested is not None:
        names |= set(requested)
    for pkg in sorted(names):
        tests = {}
        failing_stems = set()
        pkg_dir = os.path.join(run_dir, pkg)
        files = sorted(os.listdir(pkg_dir)) if os.path.isdir(pkg_dir) else []
        for fname in files:
            if fname.endswith(".xml"):
                file_tests = read_junit(os.path.join(pkg_dir, fname))
                for test_id, status in file_tests.items():
                    _merge(tests, test_id, status)
                    if status == FAIL:
                        failing_stems.add(fname.split(".", 1)[0])
        if "ctest_failed.log" in files:
            for name in read_ctest_failed(os.path.join(pkg_dir, "ctest_failed.log")):
                if name not in failing_stems:
                    _merge(tests, f"ctest/{name}", FAIL)
        has_failure = any(s == FAIL for s in tests.values())
        if pkg in rcs:
            if rcs[pkg] != "0" and not has_failure:
                _merge(tests, f"colcon/rc={rcs[pkg]}", FAIL)
        elif requested is not None and pkg in requested:
            _merge(tests, "colcon/not-run", FAIL)
        packages[pkg] = tests
    return packages


def failing_packages(run):
    return sorted(pkg for pkg, tests in run.items() if any(s == FAIL for s in tests.values()))


# ---------------------------------------------------------------------------
# Classifying across the two runs


def classify(run1, run2):
    """(pkg, test) -> final status, from run 1 and the rerun.

    Only packages with a failure in run 1 are rerun (run2 holds those, or is None when the
    rerun did not happen). In a rerun package:
    - failed in run 1, passed in the rerun: flaky;
    - failed in run 1, failed again or missing from the rerun: fail;
    - passed (or skipped) in run 1, failed in the rerun: flaky;
    - only in the rerun and failed there: flaky.
    """
    results = {}
    rerun = run2 or {}
    for pkg in sorted(set(run1) | set(rerun)):
        tests1 = run1.get(pkg, {})
        tests2 = rerun.get(pkg)
        for test_id in sorted(set(tests1) | set(tests2 or {})):
            s1 = tests1.get(test_id)
            s2 = tests2.get(test_id) if tests2 is not None else None
            if tests2 is None:
                status = s1
            elif s1 == FAIL:
                status = FLAKY if s2 == PASS else FAIL
            elif s2 == FAIL:
                status = FLAKY
            elif s1 is None:
                status = PASS
            else:
                status = s1
            results[(pkg, test_id)] = status
    return results


def test_result(results):
    statuses = set(results.values())
    if FAIL in statuses:
        return FAIL
    if FLAKY in statuses:
        return FLAKY
    return PASS


# ---------------------------------------------------------------------------
# Files


def read_named_list(path):
    """[{name, reason}] from a skip-packages or skip-keys file."""
    entries = []
    if not os.path.isfile(path):
        return entries
    with open(path) as handle:
        for line in handle:
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split(None, 1)
            entries.append({"name": parts[0], "reason": parts[1] if len(parts) > 1 else ""})
    return entries


def read_timings(path):
    seconds = {}
    if os.path.isfile(path):
        with open(path) as handle:
            for line in handle:
                parts = line.rstrip("\n").split("\t")
                if len(parts) == 2:
                    try:
                        seconds[parts[0]] = seconds.get(parts[0], 0) + int(parts[1])
                    except ValueError:
                        pass
    return seconds


def read_text(path):
    if os.path.isfile(path):
        with open(path) as handle:
            return handle.read().strip()
    return ""


def read_lines(path):
    return [line for line in read_text(path).splitlines() if line.strip()]


def write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w") as handle:
        json.dump(data, handle, indent=2, sort_keys=False)
        handle.write("\n")
    os.replace(tmp, path)


# ---------------------------------------------------------------------------
# Commands


def cmd_failing(args):
    for pkg in failing_packages(read_run(args.run1)):
        print(pkg)
    return 0


def distro_summary(args):
    """The summary dict for one distro, and its exit code."""
    out = args.dir
    junit = os.path.join(out, "junit")
    result = args.result
    error_code = args.error_code
    reason = args.reason or read_text(os.path.join(out, "reason.txt"))
    results = {}
    if result is None:
        run1_dir = os.path.join(junit, "run1")
        if read_packages_tsv(os.path.join(run1_dir, "packages.tsv")) is None:
            result, error_code = "error", 4
            reason = reason or "the test step left no results (junit/run1/packages.tsv)"
        else:
            requested = read_lines(os.path.join(out, "packages_tested.txt")) or None
            run1 = read_run(run1_dir, requested)
            run2_dir = os.path.join(junit, "run2")
            run2 = None
            if os.path.isdir(run2_dir):
                run2 = read_run(run2_dir, failing_packages(run1))
            results = classify(run1, run2)
            result = test_result(results)
    code = error_code if result == "error" else EXIT_CODES[result]

    failed = [f"{pkg}/{test}" for (pkg, test), s in sorted(results.items()) if s == FAIL]
    flaky = [f"{pkg}/{test}" for (pkg, test), s in sorted(results.items()) if s == FLAKY]
    counts = {s: sum(1 for v in results.values() if v == s) for s in (PASS, FAIL, FLAKY, SKIPPED)}
    counts["packages"] = len({pkg for pkg, _ in results})

    repos = []
    repos_json = os.path.join(out, "repos.json")
    if os.path.isfile(repos_json):
        with open(repos_json) as handle:
            repos = json.load(handle)

    tiers = []
    for tier in TIERS:
        if tier["name"] in args.tiers:
            tiers.append(dict(tier, result=result))
        else:
            tiers.append(dict(tier, result="skipped",
                              reason="not run" if tier["name"] == "1"
                              else "not implemented yet (#457 Part 3)"))

    summary = {
        "schema": SCHEMA,
        "name": args.distro,
        "result": result,
        "exit_code": code,
        "reason": reason,
        "uma_sha": args.uma_sha,
        "image_id": args.image_id or read_text(os.path.join(out, "image_id")),
        "failed": failed,
        "flaky": flaky,
        "counts": counts,
        "excluded_packages": read_named_list(os.path.join(args.nightly_dir, f"{args.distro}.skip-packages")),
        "excluded_keys": read_named_list(os.path.join(args.nightly_dir, f"{args.distro}.skip-keys")),
        "seconds": read_timings(os.path.join(out, "timings.tsv")),
        "packages_built": len(read_lines(os.path.join(out, "packages_built.txt"))),
        "repos": repos,
        "tiers": tiers,
    }
    return summary, results, code


def cmd_distro(args):
    summary, results, code = distro_summary(args)
    os.makedirs(args.dir, exist_ok=True)
    write_json(os.path.join(args.dir, "summary.json"), summary)
    with open(os.path.join(args.dir, "results.tsv"), "w") as handle:
        for (pkg, test), status in sorted(results.items()):
            handle.write(f"{pkg}\t{test}\t{status}\n")
    for kind, items in (("FAILED", summary["failed"]), ("FLAKY", summary["flaky"])):
        for item in items[:MAX_PRINTED]:
            print(f"===== {kind}: {args.distro}/{item} =====")
        if len(items) > MAX_PRINTED:
            print(f"===== {kind}: {args.distro}: {len(items) - MAX_PRINTED} more, "
                  f"see {args.distro}/summary.json =====")
    return code


def one_line(text):
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    return lines[0] if lines else ""


def cmd_top(args):
    distros = []
    codes = []
    reason = one_line(args.env_error)
    lines = []
    for name in args.distro:
        path = os.path.join(args.out, name, "summary.json")
        if args.env_error:
            # run.sh stopped before any distro ran: the environment, not the branch.
            entry = {"name": name, "result": "error", "exit_code": 4, "reason": reason,
                     "repos": [], "tiers": [dict(t, result="error" if t["gating"] else "skipped")
                                            for t in TIERS]}
        elif os.path.isfile(path):
            with open(path) as handle:
                entry = json.load(handle)
        else:
            entry = {"name": name, "result": "error", "exit_code": 4,
                     "reason": "no distro summary.json was written", "repos": [], "tiers": []}
        distros.append(entry)
        codes.append(entry.get("exit_code", 4))
        if entry.get("exit_code") == 4 and not reason:
            reason = one_line(entry.get("reason")) or "environment error"
        for tier in entry.get("tiers", []):
            counts = entry.get("counts", {})
            detail = ""
            if tier["name"] == "1" and tier["result"] not in ("skipped",):
                detail = (f" ({counts.get(PASS, 0)} pass, {counts.get(FAIL, 0)} fail, "
                          f"{counts.get(FLAKY, 0)} flaky, {counts.get(SKIPPED, 0)} skipped)")
                if entry.get("reason"):
                    detail += f" {entry['reason']}"
            gating = "" if tier.get("gating") else " [non-gating]"
            lines.append(f"{name} tier {tier['name']}: {tier['result']}{gating}{detail}")
    for spec in args.skip:
        name, _, why = spec.partition("=")
        distros.append({"name": name, "result": "skipped", "reason": why, "repos": [],
                        "tiers": [dict(t, result="skipped") for t in TIERS]})
        lines.append(f"{name}: skipped ({why})")
    code = worst(codes)
    status = {0: PASS, 1: FAIL, 3: FLAKY, 2: "error", 4: "error", 124: "deadline"}[code]
    if not codes:
        status = "skipped"
    summary = {"schema": SCHEMA, "status": status, "exit_code": code, "distros": distros}
    if code == 4:
        summary["reason"] = reason
    os.makedirs(args.out, exist_ok=True)
    write_json(os.path.join(args.out, "summary.json"), summary)
    with open(os.path.join(args.out, "summary.txt"), "w") as handle:
        handle.write("\n".join(lines) + "\n")
    return code


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("failing")
    p.add_argument("run1")
    p.set_defaults(func=cmd_failing)

    p = sub.add_parser("distro")
    p.add_argument("--dir", required=True)
    p.add_argument("--distro", required=True)
    p.add_argument("--nightly-dir", default=os.path.dirname(os.path.abspath(__file__)))
    p.add_argument("--uma-sha", default="")
    p.add_argument("--image-id", default="")
    p.add_argument("--tiers", default="1", help="comma-separated tiers that were run")
    p.add_argument("--result", choices=["error", "deadline"],
                   help="the run ended before the tests could be read")
    p.add_argument("--error-code", type=int, choices=[2, 4], default=2)
    p.add_argument("--reason", default="")
    p.set_defaults(func=cmd_distro)

    p = sub.add_parser("top")
    p.add_argument("--out", required=True)
    p.add_argument("--distro", action="append", default=[])
    p.add_argument("--skip", action="append", default=[], help="NAME=REASON")
    p.add_argument("--env-error", default="",
                   help="run.sh stopped before the distros ran (exit 4); the cause")
    p.set_defaults(func=cmd_top)

    args = parser.parse_args(argv)
    if args.command == "distro":
        args.tiers = [t for t in args.tiers.split(",") if t]
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
