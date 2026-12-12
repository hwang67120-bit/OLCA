import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("select_flow_report", Path(__file__).with_name("select-flow-report.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
matrix_spec = importlib.util.spec_from_file_location("run_matrix", Path(__file__).with_name("run-matrix.py"))
matrix = importlib.util.module_from_spec(matrix_spec)
matrix_spec.loader.exec_module(matrix)


def run(task, seed, flow, status, attempts=1, public=0, hidden=0, evidence=False):
    return {"model": "m", "evidence": evidence, "selfCheck": flow, "taskId": task, "seed": seed, "temperature": 0.8,
            "commit": "abcdef0123", "status": status, "attempts": attempts, "lastPublicFailed": public,
            "lastHoldoutFailed": hidden}


class SelectFlowReportTest(unittest.TestCase):
    def test_compares_select_with_other_flows_on_the_same_task_and_seed(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "runs"
            folder.mkdir()
            runs = [
                run("java-sum", 201, "select3", "PASS_SELECTED", 3), run("java-sum", 201, "retry2", "FAIL_AFTER_RETRY", 3, 1),
                run("python-sum", 201, "select3", "PASS_FIRST_TRY"), run("python-sum", 201, "retry2", "PASS_FIRST_TRY"),
                run("java-max", 201, "select3", "FAIL_AFTER_RETRY", 2, 0, 2), run("java-max", 201, "retry2", "PASS_AFTER_FIX", 2),
                run("java-min", 201, "select3", "ENV_UNVERIFIABLE"), run("java-min", 201, "retry2", "PASS_FIRST_TRY"),
                run("java-sum", 201, "select3", "PASS_FIRST_TRY", evidence=True)]
            (folder / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
            out = Path(root) / "out"
            self.assertEqual(0, mod.main(["--runs", str(folder), "--out", str(out)]))
            report = json.loads((out / "select-flow.json").read_text(encoding="utf-8"))
            select = next(c for c in report["cells"] if c["flow"] == "select3")
            self.assertEqual((4, 1, [2], 1, 1, 2.0), (select["runs"], select["notJudged"], select["finalPassPerSeed"],
                                                      select["firstTryPass"], select["submittedButHiddenFailed"],
                                                      select["answersPerRunMean"]))
            self.assertEqual({"1": 1, "3": 1}, select["passedAtAttempt"])
            pair = report["pairs"][0]
            self.assertEqual(("select3", "retry2", 3, 1, 1, 1), (pair["first"], pair["second"], pair["shared"],
                                                                 pair["bothPass"], pair["onlyFirst"], pair["onlySecond"]))
            self.assertEqual(2, mod.main(["--runs", str(folder), "--out", str(folder / "x")]))

    def test_run_matrix_knows_the_select_mode(self):
        self.assertEqual(3, matrix.candidates_of("select3"))
        self.assertIsNone(matrix.candidates_of("select1"))
        self.assertEqual("m · 후보 3개", matrix.variant("m", "select3"))
        self.assertEqual(["select3", "retry2"], matrix.options_of("off", "select3,retry2")[1])
        self.assertIn("PASS_SELECTED", matrix.PASS_STATUSES)
        self.assertEqual("후보 선택 실패", matrix.path({"status": "FAIL_AFTER_RETRY", "selfCheck": "select3", "outcomes": ["TESTS_FAILED"]}))


if __name__ == "__main__":
    unittest.main()
