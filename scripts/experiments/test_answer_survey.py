import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import answer_scan  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


survey = load("survey-answers")
rejudge = load("rejudge")


def record(root, run_id, task, status, attempts):
    """attempts: [(판정, 본문, 막힌 연산 또는 None)]"""
    run = Path(root) / "coding-runs" / run_id
    rows = []
    for number, (outcome, body, denied) in enumerate(attempts, 1):
        folder = run / ("attempt-%d" % number)
        (folder / "judge" / "run").mkdir(parents=True)
        if body is not None:
            (folder / "body.txt").write_text(body + "\n", encoding="utf-8")
        if denied:
            (folder / "judge" / "run" / "policy.log").write_text("Unsupported answer operation: %s\n" % denied, encoding="utf-8")
        rows.append({"attempt": number, "outcome": outcome, "directory": folder.name, "publicFailed": 0, "holdoutFailed": 0})
    (run / "result.json").write_text(json.dumps({"runId": run_id, "taskId": task, "status": status, "attempts": rows}),
                                     encoding="utf-8")


class AnswerScanTest(unittest.TestCase):
    def test_java_flags_only_comparisons_between_two_boxed_values(self):
        flagged = ["if (input.get(i) == input.get(n - 1 - i)) c++;",
                   "if (i == j && input.get(i) != input.get(j)) x++;",
                   "Integer prev = null;\nfor (Integer v : input) { if (prev != v) x++; }",
                   "return (map.get(a)) == (map.get(b));"]
        clean = ["if (input.get(i) == 3) x++;",
                 "int a = input.get(i); if (a == input.get(j)) x++;",
                 "if (input.get(i).equals(input.get(j))) x++;",
                 "// input.get(i) == input.get(j)\nreturn true;",
                 "String s = \"a.get(0) == b.get(0)\"; return false;",
                 "Integer prev = null; if (prev == null) x++;",
                 "if (input.get(i) + 0 == input.get(j)) x++;",
                 "if (input.get(i) <= input.get(j)) x++;"]
        for body in flagged:
            self.assertEqual(1, len(answer_scan.java_identity_comparisons(body)), body)
        for body in clean:
            self.assertEqual([], answer_scan.java_identity_comparisons(body), body)

    def test_java_reports_the_line_number_in_the_body(self):
        body = "int n = input.size();\n// note\nreturn input.get(0) == input.get(n - 1);"
        self.assertEqual([(3, "return input.get(0) == input.get(n - 1);")], answer_scan.java_identity_comparisons(body))

    def test_python_flags_is_between_values_but_not_none_checks(self):
        body = "if a is b:\n    return 1\nif a is None:\n    return 2\nreturn a is not c"
        self.assertEqual([1, 5], [line for line, _ in answer_scan.python_identity_comparisons(body)])
        self.assertIsNone(answer_scan.python_identity_comparisons("return ((("))


class SurveyTest(unittest.TestCase):
    def test_counts_flagged_bodies_once_and_blocked_operations_by_language(self):
        with tempfile.TemporaryDirectory() as root:
            same = "return input.get(0) == input.get(1);"
            record(root, "r1", "java-sum", "PASS_FIRST_TRY", [("PASSED", same, None)])
            record(root, "r2", "java-sum", "PASS_AFTER_FIX", [("TESTS_FAILED", "return 0;", None), ("PASSED", same, None)])
            record(root, "r3", "python-sum", "PASS_AFTER_FIX",
                   [("OPERATION_BLOCKED", "raise ValueError()", "Raise"), ("PASSED", "return sum(values)", None)])
            record(root, "r4", "python-sum", "RULE_VIOLATION", [("RULE_VIOLATION", "raise ValueError()", "Raise")])
            record(root, "r5", "python-sum", "FAIL_AFTER_RETRY", [("OPERATION_BLOCKED", None, None)])
            report = survey.build([root])
        java = next(r for r in report["identityByTask"] if r["taskId"] == "java-sum")
        self.assertEqual((1, 1, 2, 1, 0), (java["passBodies"], java["passFlagged"], java["passAttemptsFlagged"],
                                           java["otherBodies"], java["otherFlagged"]))
        self.assertEqual([[1]], [row["lines"] for row in report["identityBodies"]])
        blocked = {row["operation"]: row for row in report["blockedOperations"]}
        self.assertEqual((2, 2, 1), (blocked["Raise"]["attempts"], blocked["Raise"]["runs"], blocked["Raise"]["runsPassedInTheEnd"]))
        self.assertEqual({"OPERATION_BLOCKED": 1, "RULE_VIOLATION": 1}, blocked["Raise"]["outcomes"])
        self.assertEqual(1, blocked["기록 없음"]["attempts"])
        text = survey.text(report)
        self.assertNotIn("input.get(0)", text)

    def test_refuses_to_write_inside_the_records(self):
        with tempfile.TemporaryDirectory() as root:
            record(root, "r1", "java-sum", "PASS_FIRST_TRY", [("PASSED", "return 0;", None)])
            self.assertEqual(2, survey.main(["--records", root, "--out", str(Path(root) / "x")]))


class RejudgeTest(unittest.TestCase):
    def test_collects_each_body_once_and_only_for_tasks_in_the_new_version(self):
        with tempfile.TemporaryDirectory() as root:
            record(root, "r1", "java-sum", "PASS_FIRST_TRY", [("PASSED", "return 1;", None)])
            record(root, "r2", "java-sum", "PASS_AFTER_FIX", [("FORMAT_ERROR", None, None), ("PASSED", "return 1;", None)])
            record(root, "r3", "java-other", "PASS_FIRST_TRY", [("PASSED", "return 2;", None)])
            bodies, skipped = rejudge.collect([root], {"java-sum"})
        self.assertEqual(1, len(bodies))
        entry = next(iter(bodies.values()))
        self.assertEqual(["r1", "r2"], [a["runId"] for a in entry["attempts"]])
        self.assertEqual(1, skipped["채점되지 않은 시도(FORMAT_ERROR)"])

    def test_reports_whether_the_prompt_side_of_a_task_changed(self):
        with tempfile.TemporaryDirectory() as root:
            for version, extra, requirement in (("a", "", "요구"), ("b", "비공개 2\tholdout\t[128]\t1\n", "요구"),
                                                ("c", "", "다른 요구")):
                folder = Path(root) / version / "java-sum"
                folder.mkdir(parents=True)
                (folder / "task.md").write_text(requirement, encoding="utf-8")
                (folder / "task.properties").write_text("language=java\n", encoding="utf-8")
                (folder / "cases.tsv").write_text("공개 1\tpublic\t[1]\t1\n비공개 1\tholdout\t[2]\t2\n" + extra, encoding="utf-8")
            same, cases = rejudge.prompt_differences(Path(root) / "a", Path(root) / "b", "java-sum")
            changed, _ = rejudge.prompt_differences(Path(root) / "a", Path(root) / "c", "java-sum")
        self.assertEqual([], same)
        self.assertEqual({"kept": 2, "removed": 0, "added": 1, "original": 2, "changed": 3}, cases)
        self.assertEqual(["task.md"], changed)

    def test_summary_lists_lost_passes_without_printing_bodies(self):
        rows = [{"taskId": "java-sum", "sha256": "a" * 64, "originalOutcomes": {"PASSED": 3}, "identityComparisons": [2],
                 "attempts": [{"runId": "r1", "attempt": 1, "outcome": "PASSED"}], "outcome": "TESTS_FAILED",
                 "publicFailed": 0, "holdoutFailed": 2, "detail": None},
                {"taskId": "java-sum", "sha256": "b" * 64, "originalOutcomes": {"PASSED": 1}, "identityComparisons": [],
                 "attempts": [{"runId": "r2", "attempt": 1, "outcome": "PASSED"}], "outcome": "PASSED",
                 "publicFailed": 0, "holdoutFailed": 0, "detail": None}]

        class Args:
            records, tasks_dir, original_tasks_dir, runtime = ["x"], "v2", "v1", "docker"
            policy_version, only_outcomes = "1", ""

        text = rejudge.summarize(rows, {"java-sum": ([], {"kept": 2, "removed": 0, "added": 1, "original": 2, "changed": 3})},
                                 {}, Args)
        self.assertIn("| java-sum | PASSED | TESTS_FAILED | 1 | 3 | 1 |", text)
        self.assertIn("| java-sum | aaaaaaaaaaaa | TESTS_FAILED | 0 | 2 | 3 | 1 | r1 (1) |", text)
        self.assertIn("0개. 사례를 더하기만 했다면 0이어야 하고", text)

    def test_can_keep_only_bodies_that_once_got_a_chosen_outcome(self):
        with tempfile.TemporaryDirectory() as root:
            record(root, "r1", "python-sum", "FAIL_AFTER_RETRY", [("OPERATION_BLOCKED", "raise ValueError()", "Raise"),
                                                                 ("TESTS_FAILED", "return 0", None)])
            record(root, "r2", "python-sum", "RULE_VIOLATION", [("RULE_VIOLATION", "raise ValueError()", "Raise")])
            bodies, skipped = rejudge.collect([root], {"python-sum"}, {"OPERATION_BLOCKED", "RULE_VIOLATION"})
        self.assertEqual(1, len(bodies))
        self.assertEqual(2, len(next(iter(bodies.values()))["attempts"]))
        self.assertEqual(1, skipped["고른 판정을 받은 적 없는 본문"])


if __name__ == "__main__":
    unittest.main()
