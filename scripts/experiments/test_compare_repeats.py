import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("compare_repeats", Path(__file__).with_name("compare-repeats.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def run(task, status, flow=False, first="PASSED", outcomes=None):
    return {"model": "m", "evidence": False, "selfCheck": flow, "taskId": task, "seed": 101,
            "status": status, "firstOutcome": first, "outcomes": outcomes or [first]}


def folder(root, name, runs, conditions=None):
    path = Path(root) / name
    path.mkdir()
    (path / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
    if conditions is not None:
        (path / "conditions.json").write_text(json.dumps(conditions), encoding="utf-8")
    return path


class CompareRepeatsTest(unittest.TestCase):
    def test_counts_differences_per_condition_and_names_the_tasks(self):
        with tempfile.TemporaryDirectory() as root:
            a = folder(root, "a", [run("java-sum", "PASS_FIRST_TRY"),
                                   run("java-max", "FAIL_AFTER_RETRY", first="TESTS_FAILED"),
                                   run("java-min", "PASS_AFTER_FIX", first="TESTS_FAILED", outcomes=["TESTS_FAILED", "PASSED"]),
                                   run("java-only-a", "PASS_FIRST_TRY")], {"ollamaVersion": "1"})
            b = folder(root, "b", [run("java-sum", "PASS_FIRST_TRY"),
                                   run("java-max", "PASS_FIRST_TRY"),
                                   run("java-min", "FAIL_AFTER_RETRY", first="TESTS_FAILED", outcomes=["TESTS_FAILED", "TESTS_FAILED"]),
                                   run("java-sum", "PASS_FIRST_TRY")], {"ollamaVersion": "2"})
            report = mod.build(a, b)
        group = report["groups"][0]
        self.assertEqual(3, group["both"])
        self.assertEqual(1, group["onlyA"])
        self.assertEqual(1, group["firstDiffers"])
        self.assertEqual(2, group["outcomesDiffer"])
        self.assertEqual(["java-min@101"], group["passOnlyA"])
        self.assertEqual(["java-max@101"], group["passOnlyB"])
        self.assertEqual(1, report["duplicatesB"])
        self.assertEqual(["ollamaVersion"], [r["field"] for r in report["setupDifferences"]])
        self.assertIn("조건이 다르므로", mod.text(report))

    def test_flows_are_kept_apart_and_missing_conditions_are_reported(self):
        with tempfile.TemporaryDirectory() as root:
            a = folder(root, "a", [run("java-sum", "PASS_FIRST_TRY"), run("java-sum", "PASS_FIRST_TRY", flow="basic")])
            b = folder(root, "b", [run("java-sum", "PASS_FIRST_TRY"), run("java-sum", "PASS_FIRST_TRY", flow="basic")])
            report = mod.build(a, b)
        self.assertEqual(["basic", "off"], [g["flow"] for g in report["groups"]])
        self.assertFalse(report["conditionsFound"])
        self.assertIn("확인 불가", mod.text(report))

    def test_refuses_to_write_inside_a_source_folder(self):
        with tempfile.TemporaryDirectory() as root:
            a = folder(root, "a", [run("java-sum", "PASS_FIRST_TRY")])
            b = folder(root, "b", [run("java-sum", "PASS_FIRST_TRY")])
            self.assertEqual(2, mod.main(["--a", str(a), "--b", str(b), "--out", str(a / "x")]))


if __name__ == "__main__":
    unittest.main()
