import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("cut_requests", Path(__file__).with_name("cut-requests.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def request(purpose, limit, reason, count):
    return {"purpose": purpose, "options": {"num_predict": limit},
            "response": {"doneReason": reason, "evalCount": count}}


class CutRequestsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "records"
        self.root.mkdir()
        runs = [{"runId": "r1", "model": "m", "selfCheck": "diagnose", "taskId": "java-sum", "status": "FAIL_AFTER_RETRY"},
                {"runId": "r2", "model": "m", "selfCheck": "diagnose", "taskId": "java-max", "status": "PASS_AFTER_FIX"},
                {"runId": "r3", "model": "m", "selfCheck": False, "taskId": "java-sum", "status": "PASS_FIRST_TRY"}]
        (self.root / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
        files = {"r1": [request("answer-1", 1024, "stop", 80), request("analysis-1", 400, "length", 400),
                        request("answer-2", 1024, "stop", 90)],
                 "r2": [request("answer-1", 1024, "stop", 70), request("analysis-1", 400, "stop", 120),
                        {"purpose": "answer-2", "options": {"num_predict": 1024}, "error": "x"}]}
        for run_id, requests in files.items():
            folder = self.root / "coding-runs" / run_id
            folder.mkdir(parents=True)
            (folder / "model-requests.json").write_text(json.dumps({"requests": requests}), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_separates_answer_and_analysis_requests_and_lists_the_cut_ones(self):
        report = mod.build(self.root)
        kinds = {(g["flow"], g["kind"]): g for g in report["byKind"]}
        self.assertEqual(1, kinds[("diagnose", "analysis")]["cut"])
        self.assertEqual(1, kinds[("diagnose", "analysis")]["atLimit"])
        self.assertEqual(0, kinds[("diagnose", "answer")]["cut"])
        self.assertEqual(4, kinds[("diagnose", "answer")]["requests"])
        self.assertEqual(3, kinds[("diagnose", "answer")]["recorded"])
        self.assertEqual(["analysis-1"], [r["purpose"] for r in report["cutRequests"]])
        self.assertEqual(["r3"], report["runsWithoutRequestFile"])
        runs = {g["hadCut"]: g for g in report["byRun"]}
        self.assertEqual((1, 0), (runs[True]["runs"], runs[True]["passed"]))
        self.assertEqual((1, 1), (runs[False]["runs"], runs[False]["passed"]))
        self.assertIn("analysis-1", mod.text(report))

    def test_refuses_to_write_inside_the_records_folder(self):
        self.assertEqual(2, mod.main(["--records", str(self.root), "--out", str(self.root / "x")]))


if __name__ == "__main__":
    unittest.main()
