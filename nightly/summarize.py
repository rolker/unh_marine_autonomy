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
# At most this many linter findings are listed in summary.json's lint block (host decision:
# a night with thousands made the file 534 KB); results.tsv keeps every one.
MAX_LINT_LISTED = 50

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


# Linter tests are reported but never gate the exit code (owner: "Report, don't gate").
# A CMake package's linters are the ctest tests labelled ``linter`` (every ament_cmake_*
# linter sets that label), listed by in_container.sh in linters.txt. With no linters.txt,
# the standard ament linter names are used; for pytest results, the module names of
# ament's linter tests (marked ``linter`` in their templates).
STANDARD_LINTERS = {
    "cppcheck", "cpplint", "clang_format", "clang_tidy", "copyright", "flake8",
    "lint_cmake", "mypy", "pclint", "pep257", "pycodestyle", "pyflakes", "uncrustify",
    "xmllint",
}
PYTEST_LINTER_MODULES = {f"test_{name}" for name in STANDARD_LINTERS}
PSEUDO_PREFIXES = ("ctest/", "colcon/")


class Run(dict):
    """Package -> {test id -> status}, with ``lint``: package -> set of linter test ids."""

    def __init__(self):
        super().__init__()
        self.lint = {}


def _module_name(dotted):
    """The module's own name in a dotted path that ends at a module or at classes in it."""
    parts = dotted.split(".")
    while parts and parts[-1][:1].isupper():
        parts.pop()
    return parts[-1] if parts else ""


def is_linter(test_id, linters, module=None):
    """Whether a test id (see read_junit) belongs to a linter, given the package's names.

    For a pytest id, ``module`` is its module's name when read_junit knows it; a testcase
    with no classname (a collection error) has the module's dotted path as its name.
    """
    if test_id.startswith("colcon/"):
        return False
    if test_id.startswith("ctest/"):
        return test_id[len("ctest/"):] in linters
    stem, _, rest = test_id.partition("/")
    first = stem.split(".", 1)[0]
    if first == "pytest":
        # The id is pytest/<classname>.<name>, the classname being the module's dotted path
        # (and a class, if any). Only the module's own name, that is its file, can mark a
        # linter: not a test function named test_flake8 in another module, nor a directory
        # named test_flake8/ on the path. The name is dropped, after cutting its
        # parameters, which may contain dots, and then any classes (capitalized).
        if module is None:
            module = _module_name(rest.split("[", 1)[0].rpartition(".")[0])
        return module in PYTEST_LINTER_MODULES
    return first in linters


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


def read_junit(path, modules=None):
    """Test id -> status for one junit file. The id is <file stem>/<classname>.<name>.

    ``modules``, if given, gets test id -> the name of the test's module: the classname's
    module, or for a testcase with no classname (a pytest collection error), its name's.
    """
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
        if modules is not None:
            modules[test_id] = _module_name(classname if classname else name.split("[", 1)[0])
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
      test ``colcon/rc``;
    - a requested package with no colcon return code at all is the failed test
      ``colcon/not-run``.
    """
    packages = Run()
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
        linters = STANDARD_LINTERS
        if "linters.txt" in files:
            linters = set(read_text(os.path.join(pkg_dir, "linters.txt")).split())
        modules = {}
        for fname in files:
            if fname.endswith(".xml"):
                file_tests = read_junit(os.path.join(pkg_dir, fname), modules)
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
                _merge(tests, "colcon/rc", FAIL)
        elif requested is not None and pkg in requested:
            _merge(tests, "colcon/not-run", FAIL)
        packages[pkg] = tests
        packages.lint[pkg] = {t for t in tests if is_linter(t, linters, modules.get(t))}
    return packages


def _functional_failures(run, pkg):
    lint = getattr(run, "lint", {}).get(pkg, set())
    return [t for t, s in run.get(pkg, {}).items() if s == FAIL and t not in lint]


def failing_packages(run):
    """Packages with a failing functional test: the ones to rerun. Linters are not rerun."""
    return sorted(pkg for pkg in run if _functional_failures(run, pkg))


# ---------------------------------------------------------------------------
# Classifying across the two runs


def classify(run1, run2):
    """(pkg, test) -> final status, from run 1 and the rerun.

    Only packages with a failure in run 1 are rerun (run2 holds those, or is None when the
    rerun did not happen). In a rerun package:
    - failed in run 1, passed in the rerun: flaky;
    - failed in run 1, failed again or missing from the rerun: fail; except a pseudo-test
      (``ctest/...``, ``colcon/...``) missing from a rerun with no functional failure in the
      package, which is flaky: the crash or timeout did not happen again;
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
            elif s1 == FAIL and s2 is None and test_id.startswith(PSEUDO_PREFIXES):
                status = FAIL if _functional_failures(rerun, pkg) else FLAKY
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
    lint_ids = set()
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
            for run in (run1, run2 or Run()):
                for pkg, ids in run.lint.items():
                    lint_ids |= {(pkg, t) for t in ids}
            # Only functional tests gate; linters are reported apart.
            result = test_result({k: v for k, v in results.items() if k not in lint_ids})
    code = error_code if result == "error" else EXIT_CODES[result]

    functional = {k: v for k, v in sorted(results.items()) if k not in lint_ids}
    lint = {k: v for k, v in sorted(results.items()) if k in lint_ids}
    failed = [f"{pkg}/{test}" for (pkg, test), s in functional.items() if s == FAIL]
    flaky = [f"{pkg}/{test}" for (pkg, test), s in functional.items() if s == FLAKY]
    counts = {s: sum(1 for v in functional.values() if v == s) for s in (PASS, FAIL, FLAKY, SKIPPED)}
    counts["packages"] = len({pkg for pkg, _ in results})
    lint_failed = [f"{pkg}/{test}" for (pkg, test), s in lint.items() if s in (FAIL, FLAKY)]
    lint_summary = {
        "gating": False,
        "result": FAIL if lint_failed else PASS,
        "counts": {s: sum(1 for v in lint.values() if v == s) for s in (PASS, FAIL, FLAKY, SKIPPED)},
        "packages_failing": sorted({item.split("/", 1)[0] for item in lint_failed}),
        "failed": lint_failed[:MAX_LINT_LISTED],
        "failed_truncated": max(0, len(lint_failed) - MAX_LINT_LISTED),
    }

    repos = []
    repos_json = os.path.join(out, "repos.json")
    if os.path.isfile(repos_json):
        with open(repos_json) as handle:
            repos = json.load(handle)
    # The unh_marine_autonomy commit under test: on Rolling, the archived checkout (--uma-sha);
    # on other distros, the commit of the manifest's pin, unknown until the sources are in.
    uma_sha = args.uma_sha if args.distro == "rolling" else None
    for repo in repos:
        if repo.get("name") == "unh_marine_autonomy" and repo.get("commit"):
            uma_sha = repo["commit"]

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
        "uma_sha": uma_sha,
        "image_id": args.image_id or read_text(os.path.join(out, "image_id")),
        "failed": failed,
        "flaky": flaky,
        "counts": counts,
        "lint": lint_summary,
        "excluded_packages": read_named_list(os.path.join(args.nightly_dir, f"{args.distro}.skip-packages")),
        "excluded_keys": read_named_list(os.path.join(args.nightly_dir, f"{args.distro}.skip-keys")),
        "seconds": read_timings(os.path.join(out, "timings.tsv")),
        "packages_built": len(read_lines(os.path.join(out, "packages_built.txt"))),
        "repos": repos,
        "tiers": tiers,
    }
    return summary, results, lint_ids, code


def cmd_distro(args):
    summary, results, lint_ids, code = distro_summary(args)
    os.makedirs(args.dir, exist_ok=True)
    write_json(os.path.join(args.dir, "summary.json"), summary)
    with open(os.path.join(args.dir, "results.tsv"), "w") as handle:
        for (pkg, test), status in sorted(results.items()):
            if (pkg, test) in lint_ids:
                status = f"lint-{status}"
            handle.write(f"{pkg}\t{test}\t{status}\n")
    for kind, items in (("FAILED", summary["failed"]), ("FLAKY", summary["flaky"])):
        for item in items[:MAX_PRINTED]:
            print(f"===== {kind}: {args.distro}/{item} =====")
        if len(items) > MAX_PRINTED:
            print(f"===== {kind}: {args.distro}: {len(items) - MAX_PRINTED} more, "
                  f"see {args.distro}/summary.json =====")
    lint = summary["lint"]
    if lint["failed"]:
        total = len(lint["failed"]) + lint["failed_truncated"]
        print(f"===== LINT (not gating): {args.distro}: {total} linter findings in "
              f"{len(lint['packages_failing'])} packages, see {args.distro}/results.tsv =====")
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
                lint = entry.get("lint") or {}
                if sum(lint.get("counts", {}).values()):
                    detail += (f"; lint, not gating: {lint['counts'].get(FAIL, 0)} findings in "
                               f"{len(lint.get('packages_failing', []))} packages")
                if entry.get("reason"):
                    detail += f"; {entry['reason']}"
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
