"""Unit tests of nightly/summarize.py. Run: python3 -m pytest nightly/tests"""

import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import summarize  # noqa: E402


def junit(path, cases):
    """Write a junit file; cases is [(classname, name, status)]."""
    body = []
    for classname, name, status in cases:
        inner = {"fail": "<failure message='x'/>", "error": "<error message='x'/>",
                 "skip": "<skipped/>", "pass": ""}[status]
        body.append(f'<testcase classname="{classname}" name="{name}">{inner}</testcase>')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as handle:
        handle.write(f'<testsuites><testsuite name="s">{"".join(body)}</testsuite></testsuites>')


def packages_tsv(run_dir, rcs):
    os.makedirs(run_dir, exist_ok=True)
    with open(os.path.join(run_dir, "packages.tsv"), "w") as handle:
        for pkg, rc in rcs.items():
            handle.write(f"{pkg}\t{rc}\n")


def make_distro(tmp_path, run1, run2=None, tested=None):
    """run1/run2: {pkg: (rc, [(file, classname, name, status)], ctest_failed or None)}."""
    out = tmp_path / "rolling"
    for n, run in ((1, run1), (2, run2)):
        if run is None:
            continue
        run_dir = out / "junit" / f"run{n}"
        packages_tsv(str(run_dir), {pkg: spec[0] for pkg, spec in run.items()})
        for pkg, (rc, cases, ctest) in run.items():
            (run_dir / pkg).mkdir(parents=True, exist_ok=True)
            by_file = {}
            for fname, classname, name, status in cases:
                by_file.setdefault(fname, []).append((classname, name, status))
            for fname, file_cases in by_file.items():
                junit(str(run_dir / pkg / fname), file_cases)
            if ctest:
                (run_dir / pkg / "ctest_failed.log").write_text(
                    "".join(f"{i + 1}:{name}\n" for i, name in enumerate(ctest)))
    if tested is not None:
        (out / "packages_tested.txt").write_text("\n".join(tested) + "\n")
    return out


def run_distro(out, *extra):
    code = summarize.main(["distro", "--dir", str(out), "--distro", "rolling",
                           "--nightly-dir", str(out), "--uma-sha", "abc", *extra])
    with open(out / "summary.json") as handle:
        return code, json.load(handle)


def test_uma_sha_on_jazzy_is_the_pins_commit(tmp_path):
    out = make_distro(tmp_path, {"a": ("0", [("t.gtest.xml", "S", "x", "pass")], None)})
    (out / "repos.json").write_text(json.dumps([
        {"name": "unh_marine_autonomy", "layer": "core", "url": "u", "pin": "jazzy",
         "commit": "d62c4bb"}]))
    summarize.main(["distro", "--dir", str(out), "--distro", "jazzy",
                    "--nightly-dir", str(out), "--uma-sha", "head"])
    assert json.loads((out / "summary.json").read_text())["uma_sha"] == "d62c4bb"


def test_uma_sha_on_jazzy_before_the_sources_is_unknown(tmp_path):
    out = make_distro(tmp_path, {"a": ("0", [("t.gtest.xml", "S", "x", "pass")], None)})
    summarize.main(["distro", "--dir", str(out), "--distro", "jazzy",
                    "--nightly-dir", str(out), "--uma-sha", "head"])
    assert json.loads((out / "summary.json").read_text())["uma_sha"] is None


def test_pass(tmp_path, capsys):
    out = make_distro(tmp_path, {"a": ("0", [("t.gtest.xml", "S", "x", "pass")], None)})
    code, summary = run_distro(out)
    assert code == 0
    assert summary["result"] == "pass"
    assert summary["schema"] == 1
    assert summary["uma_sha"] == "abc"
    assert summary["counts"]["pass"] == 1
    assert "FAILED" not in capsys.readouterr().out
    assert (out / "results.tsv").read_text() == "a\tt.gtest/S.x\tpass\n"


def test_fail_then_pass_is_flaky(tmp_path, capsys):
    out = make_distro(
        tmp_path,
        {"a": ("1", [("t.gtest.xml", "S", "x", "fail"), ("t.gtest.xml", "S", "y", "pass")], ["t"])},
        {"a": ("0", [("t.gtest.xml", "S", "x", "pass"), ("t.gtest.xml", "S", "y", "pass")], None)},
    )
    code, summary = run_distro(out)
    assert code == 3
    assert summary["result"] == "flaky"
    assert summary["flaky"] == ["a/t.gtest/S.x"]
    assert summary["failed"] == []
    assert "===== FLAKY: rolling/a/t.gtest/S.x =====" in capsys.readouterr().out


def test_fail_twice(tmp_path, capsys):
    out = make_distro(
        tmp_path,
        {"a": ("1", [("t.gtest.xml", "S", "x", "fail")], ["t"])},
        {"a": ("1", [("t.gtest.xml", "S", "x", "error")], ["t"])},
    )
    code, summary = run_distro(out)
    assert code == 1
    assert summary["result"] == "fail"
    assert summary["failed"] == ["a/t.gtest/S.x"]
    assert "===== FAILED: rolling/a/t.gtest/S.x =====" in capsys.readouterr().out


def test_missing_from_rerun_is_failed(tmp_path):
    out = make_distro(
        tmp_path,
        {"a": ("1", [("t.gtest.xml", "S", "x", "fail")], None)},
        {"a": ("0", [("u.gtest.xml", "S", "z", "pass")], None)},
    )
    code, summary = run_distro(out)
    assert code == 1
    assert summary["failed"] == ["a/t.gtest/S.x"]


def test_pass_then_fail_is_flaky(tmp_path):
    out = make_distro(
        tmp_path,
        {"a": ("1", [("t.gtest.xml", "S", "x", "fail"), ("t.gtest.xml", "S", "y", "pass")], None)},
        {"a": ("1", [("t.gtest.xml", "S", "x", "fail"), ("t.gtest.xml", "S", "y", "fail")], None)},
    )
    code, summary = run_distro(out)
    assert code == 1  # x failed twice; y is only flaky
    assert summary["failed"] == ["a/t.gtest/S.x"]
    assert summary["flaky"] == ["a/t.gtest/S.y"]


def test_ctest_failure_without_xml(tmp_path):
    # A crash or a ctest timeout: ctest lists the test, but no junit file says it failed.
    out = make_distro(
        tmp_path,
        {"a": ("0", [("other.xunit.xml", "a.other", "f", "pass")], ["test_node"])},
        {"a": ("0", [("other.xunit.xml", "a.other", "f", "pass")], ["test_node"])},
    )
    code, summary = run_distro(out)
    assert code == 1
    assert summary["failed"] == ["a/ctest/test_node"]


def test_ctest_failure_with_failing_xml_is_not_doubled(tmp_path):
    out = make_distro(
        tmp_path,
        {"a": ("1", [("test_node.gtest.xml", "S", "x", "fail")], ["test_node"])},
        {"a": ("1", [("test_node.gtest.xml", "S", "x", "fail")], ["test_node"])},
    )
    _, summary = run_distro(out)
    assert summary["failed"] == ["a/test_node.gtest/S.x"]


def test_colcon_rc_without_failing_test(tmp_path):
    out = make_distro(tmp_path, {"a": ("1", [], None)}, {"a": ("1", [], None)})
    code, summary = run_distro(out)
    assert code == 1
    assert summary["failed"] == ["a/colcon/rc"]


def test_package_not_run(tmp_path):
    out = make_distro(tmp_path, {"a": ("0", [], None)}, None, tested=["a", "b"])
    code, summary = run_distro(out)
    assert code == 1
    assert summary["failed"] == ["b/colcon/not-run"]


def test_skipped_test(tmp_path):
    out = make_distro(tmp_path, {"a": ("0", [("t.xml", "S", "x", "skip"),
                                             ("t.xml", "S", "y", "pass")], None)})
    code, summary = run_distro(out)
    assert code == 0
    assert summary["counts"]["skipped"] == 1
    assert "a\tt/S.x\tskipped" in (out / "results.tsv").read_text()


def test_unreadable_junit_fails(tmp_path):
    out = make_distro(tmp_path, {"a": ("0", [], None)})
    (out / "junit" / "run1" / "a" / "bad.xml").write_text("<testsuite")
    code, summary = run_distro(out)
    assert code == 1
    assert summary["failed"][0].startswith("a/bad/(unreadable")


def test_no_results_is_environment_error(tmp_path):
    out = tmp_path / "rolling"
    out.mkdir()
    code, summary = run_distro(out)
    assert code == 4
    assert summary["result"] == "error"


@pytest.mark.parametrize("result,error_code,expected", [
    ("error", "2", 2), ("error", "4", 4), ("deadline", "2", 124)])
def test_result_override(tmp_path, result, error_code, expected):
    out = tmp_path / "rolling"
    out.mkdir()
    code, summary = run_distro(out, "--result", result, "--error-code", error_code,
                               "--reason", "why")
    assert code == expected
    assert summary["result"] == result
    assert summary["reason"] == "why"


def test_failing_lists_packages_to_rerun(tmp_path, capsys):
    out = make_distro(tmp_path, {
        "a": ("0", [("t.xml", "S", "x", "pass")], None),
        "b": ("1", [("t.xml", "S", "x", "fail")], None),
        "c": ("0", [], ["crash"]),
    })
    summarize.main(["failing", str(out / "junit" / "run1")])
    assert capsys.readouterr().out.split() == ["b", "c"]


def test_tiers_and_repos(tmp_path):
    out = make_distro(tmp_path, {"a": ("0", [("t.xml", "S", "x", "pass")], None)})
    (out / "repos.json").write_text(json.dumps([{"name": "r", "commit": "c1"}]))
    _, summary = run_distro(out)
    assert summary["repos"] == [{"name": "r", "commit": "c1"}]
    tiers = {t["name"]: t for t in summary["tiers"]}
    assert tiers["1"] == {"name": "1", "gating": True, "result": "pass"}
    assert tiers["2"]["gating"] is False and tiers["2"]["result"] == "skipped"


@pytest.mark.parametrize("codes,expected", [
    ([0, 3], 3), ([3, 1], 1), ([1, 2], 2), ([2, 4], 4), ([4, 124], 124),
    ([0, 0], 0), ([], 0), ([3, 0, 1, 2, 4, 124], 124)])
def test_exit_precedence(codes, expected):
    assert summarize.worst(codes) == expected


def test_top_summary(tmp_path):
    top = tmp_path / "out"
    for name, code, result in (("rolling", 4, "error"),):
        (top / name).mkdir(parents=True)
        (top / name / "summary.json").write_text(json.dumps({
            "name": name, "result": result, "exit_code": code, "reason": "no network",
            "repos": [], "tiers": [{"name": "1", "gating": True, "result": result}]}))
    code = summarize.main(["top", "--out", str(top), "--distro", "rolling",
                           "--skip", "jazzy=not implemented yet"])
    assert code == 4
    summary = json.loads((top / "summary.json").read_text())
    assert summary["schema"] == 1
    assert summary["reason"] == "no network"
    names = {d["name"]: d for d in summary["distros"]}
    assert names["jazzy"]["result"] == "skipped"
    assert names["rolling"]["result"] == "error"
    assert "jazzy: skipped" in (top / "summary.txt").read_text()


def write_distro_summary(top, name, code, result, reason=None):
    (top / name).mkdir(parents=True)
    (top / name / "summary.json").write_text(json.dumps({
        "name": name, "result": result, "exit_code": code, "reason": reason,
        "counts": {"pass": 1, "fail": 1 if code == 1 else 0}, "repos": [],
        "tiers": [{"name": "1", "gating": True, "result": result},
                  {"name": "2", "gating": False, "result": "skipped"}]}))


@pytest.mark.parametrize("rolling, jazzy, expected", [
    ((1, "fail", None), (4, "error", "apt-get update failed"), 4),
    ((2, "error", "project build failed"), (0, "pass", None), 2),
    ((0, "pass", None), (3, "flaky", None), 3),
    ((124, "deadline", "the deadline was reached"), (1, "fail", None), 124),
])
def test_top_with_two_distros(tmp_path, rolling, jazzy, expected):
    top = tmp_path / "out"
    write_distro_summary(top, "rolling", *rolling)
    write_distro_summary(top, "jazzy", *jazzy)
    code = summarize.main(["top", "--out", str(top), "--distro", "rolling", "--distro", "jazzy"])
    assert code == expected
    summary = json.loads((top / "summary.json").read_text())
    assert summary["exit_code"] == expected
    # Both distros are kept, in order, with their own results.
    assert [(d["name"], d["exit_code"], d["result"]) for d in summary["distros"]] == [
        ("rolling", rolling[0], rolling[1]), ("jazzy", jazzy[0], jazzy[1])]
    if expected == 4:
        # The top-level reason is the failing distro's, and does not name it.
        assert summary["reason"] == jazzy[2]
        assert "jazzy" not in summary["reason"]
    else:
        assert "reason" not in summary
    text = (top / "summary.txt").read_text()
    assert text.startswith("rolling tier 1: ") and "\njazzy tier 1: " in text
    assert "jazzy tier 2: skipped [non-gating]" in text


def test_top_missing_distro_summary_is_error(tmp_path):
    code = summarize.main(["top", "--out", str(tmp_path), "--distro", "rolling"])
    assert code == 4


def test_printed_lines_are_capped(tmp_path, capsys):
    cases = [("t.gtest.xml", "S", f"f{i}", "fail") for i in range(150)]
    out = make_distro(tmp_path, {"a": ("0", cases, None)}, {"a": ("0", cases, None)})
    code, summary = run_distro(out)
    assert code == 1
    assert len(summary["failed"]) == 150
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == summarize.MAX_PRINTED + 1
    assert lines[-1] == "===== FAILED: rolling: 50 more, see rolling/summary.json ====="


def test_top_env_error(tmp_path):
    code = summarize.main(["top", "--out", str(tmp_path), "--distro", "rolling",
                           "--skip", "jazzy=not implemented yet",
                           "--env-error", "another nightly run holds the lock\nsecond line"])
    assert code == 4
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["reason"] == "another nightly run holds the lock"
    rolling = summary["distros"][0]
    assert rolling["result"] == "error"
    assert all(isinstance(t["result"], str) for t in rolling["tiers"])


def test_top_reason_is_one_line_without_distro_name(tmp_path):
    (tmp_path / "rolling").mkdir()
    (tmp_path / "rolling" / "summary.json").write_text(json.dumps({
        "name": "rolling", "result": "error", "exit_code": 4,
        "reason": "rosdep update failed\nmore", "repos": [], "tiers": []}))
    summarize.main(["top", "--out", str(tmp_path), "--distro", "rolling"])
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["reason"] == "rosdep update failed"


# --- linters report, don't gate (owner) -------------------------------------


def test_linters_do_not_gate(tmp_path, capsys):
    out = make_distro(tmp_path, {
        "a": ("1", [("cpplint.xunit.xml", "a.cpplint", "x.cpp:1", "fail"),
                    ("t.gtest.xml", "S", "x", "pass")], ["cpplint"]),
    })
    code, summary = run_distro(out)
    assert code == 0
    assert summary["result"] == "pass"
    assert summary["failed"] == []
    assert summary["lint"]["result"] == "fail"
    assert summary["lint"]["gating"] is False
    assert summary["lint"]["failed"] == ["a/cpplint.xunit/a.cpplint.x.cpp:1"]
    assert summary["lint"]["packages_failing"] == ["a"]
    tsv = (out / "results.tsv").read_text()
    assert "a\tcpplint.xunit/a.cpplint.x.cpp:1\tlint-fail" in tsv
    printed = capsys.readouterr().out
    assert "FAILED" not in printed
    assert "LINT (not gating): rolling: 1 linter findings in 1 packages" in printed


def test_lint_list_is_capped(tmp_path, capsys):
    cases = [("cpplint.xunit.xml", "a.cpplint", f"x.cpp:{i}", "fail") for i in range(120)]
    out = make_distro(tmp_path, {"a": ("1", cases, ["cpplint"])})
    code, summary = run_distro(out)
    assert code == 0
    lint = summary["lint"]
    assert len(lint["failed"]) == summarize.MAX_LINT_LISTED == 50
    assert lint["failed_truncated"] == 70
    assert lint["counts"]["fail"] == 120
    assert lint["packages_failing"] == ["a"]
    # results.tsv keeps every finding.
    assert (out / "results.tsv").read_text().count("\tlint-fail") == 120
    printed = capsys.readouterr().out
    assert "LINT (not gating): rolling: 120 linter findings in 1 packages, see rolling/results.tsv" in printed


def test_lint_list_under_the_cap_is_not_truncated(tmp_path):
    out = make_distro(tmp_path, {
        "a": ("1", [("cpplint.xunit.xml", "a.cpplint", "x", "fail")], ["cpplint"]),
    })
    _, summary = run_distro(out)
    assert summary["lint"]["failed_truncated"] == 0


def test_linters_from_ctest_labels(tmp_path):
    # linters.txt (ctest -L linter) is exact: a custom linter counts, a test called
    # "copyright" that is not labelled does not.
    out = make_distro(tmp_path, {
        "a": ("1", [("mylint.xunit.xml", "a.mylint", "f", "fail"),
                    ("copyright.xunit.xml", "a.copyright", "f", "fail")], None),
    }, {
        "a": ("1", [("mylint.xunit.xml", "a.mylint", "f", "fail"),
                    ("copyright.xunit.xml", "a.copyright", "f", "fail")], None),
    })
    (out / "junit" / "run1" / "a" / "linters.txt").write_text("mylint\n")
    (out / "junit" / "run2" / "a" / "linters.txt").write_text("mylint\n")
    code, summary = run_distro(out)
    assert code == 1
    assert summary["failed"] == ["a/copyright.xunit/a.copyright.f"]
    assert summary["lint"]["failed"] == ["a/mylint.xunit/a.mylint.f"]


def test_pytest_linters(tmp_path):
    out = make_distro(tmp_path, {
        "p": ("1", [("pytest.xml", "test.test_flake8", "test_flake8", "fail"),
                    ("pytest.xml", "test.test_node", "test_x", "pass")], None),
    })
    code, summary = run_distro(out)
    assert code == 0
    assert summary["lint"]["failed"] == ["p/pytest/test.test_flake8.test_flake8"]


@pytest.mark.parametrize("test_id, expected", [
    ("pytest/test.test_flake8.test_flake8", True),
    ("pytest/test_copyright.test_copyright", True),
    ("pytest/test.test_pep257.TestX.test_it", True),
    # A functional test function named like a linter, in a module that is not one.
    ("pytest/test.test_parse.test_flake8", False),
    ("pytest/test.test_parse.TestX.test_copyright", False),
    ("pytest/test_flake8", False),
    # Parameters may contain dots; they are not part of the module path.
    ("pytest/test.test_parse.test_x[test_flake8.py]", False),
    ("pytest/test.test_xmllint.test_x[a.b]", True),
    # Only the module's own name: not a directory on its path.
    ("pytest/test_flake8.test_parse.test_x", False),
    ("pytest/test_flake8.test_parse.TestX.test_x", False),
])
def test_pytest_linter_by_module_only(test_id, expected):
    assert summarize.is_linter(test_id, set()) is expected


def test_pytest_collection_error_in_a_linter_module_is_lint(tmp_path):
    # pytest reports a module it cannot import as a testcase with no classname, named by
    # the module's dotted path.
    out = make_distro(tmp_path, {
        "p": ("1", [("pytest.xml", "", "test.test_flake8", "error"),
                    ("pytest.xml", "test.test_node", "test_x", "pass")], None),
    })
    code, summary = run_distro(out)
    assert code == 0
    assert summary["lint"]["failed"] == ["p/pytest/test.test_flake8"]


def test_pytest_collection_error_in_a_functional_module_gates(tmp_path):
    run = {"p": ("1", [("pytest.xml", "", "test.test_parse", "error")], None)}
    out = make_distro(tmp_path, run, run)
    code, summary = run_distro(out)
    assert code == 1
    assert summary["failed"] == ["p/pytest/test.test_parse"]


def test_pytest_function_named_like_a_linter_gates(tmp_path):
    out = make_distro(tmp_path, {
        "p": ("1", [("pytest.xml", "test.test_parse", "test_flake8", "fail")], None),
    }, {
        "p": ("1", [("pytest.xml", "test.test_parse", "test_flake8", "fail")], None),
    })
    code, summary = run_distro(out)
    assert code == 1
    assert summary["failed"] == ["p/pytest/test.test_parse.test_flake8"]
    assert summary["lint"]["failed"] == []


def test_linter_failures_are_not_rerun(tmp_path, capsys):
    out = make_distro(tmp_path, {
        "a": ("1", [("cpplint.xunit.xml", "a.cpplint", "x", "fail")], ["cpplint"]),
        "b": ("1", [("t.gtest.xml", "S", "x", "fail"),
                    ("cpplint.xunit.xml", "b.cpplint", "x", "fail")], ["t", "cpplint"]),
    })
    summarize.main(["failing", str(out / "junit" / "run1")])
    assert capsys.readouterr().out.split() == ["b"]


# --- pseudo-tests in the flaky rule ------------------------------------------


def test_ctest_pseudo_test_then_clean_rerun_is_flaky(tmp_path):
    # A ctest timeout in run 1 (no junit), and the package passes cleanly in the rerun.
    out = make_distro(
        tmp_path,
        {"a": ("0", [("other.xunit.xml", "a.other", "f", "pass")], ["test_launch"])},
        {"a": ("0", [("test_launch.xunit.xml", "S", "x", "pass")], None)},
    )
    code, summary = run_distro(out)
    assert code == 3
    assert summary["flaky"] == ["a/ctest/test_launch"]
    assert summary["failed"] == []


def test_colcon_pseudo_test_then_clean_rerun_is_flaky(tmp_path):
    out = make_distro(tmp_path, {"a": ("1", [], None)},
                      {"a": ("0", [("t.gtest.xml", "S", "x", "pass")], None)})
    code, summary = run_distro(out)
    assert code == 3
    assert summary["flaky"] == ["a/colcon/rc"]


def test_pseudo_test_with_failing_rerun_stays_failed(tmp_path):
    # The rerun fails again, now with junit: the crash is real, not flaky.
    out = make_distro(
        tmp_path,
        {"a": ("0", [], ["test_node"])},
        {"a": ("1", [("test_node.gtest.xml", "S", "x", "fail")], ["test_node"])},
    )
    code, summary = run_distro(out)
    assert code == 1
    assert "a/ctest/test_node" in summary["failed"]
