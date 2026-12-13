import support  # noqa: F401  (olca_ml을 찾을 경로를 잡는다)
import json
import tempfile
import unittest
from pathlib import Path

from olca_ml.analysis import select_flow_report as mod
from olca_ml.evaluation import run_matrix as matrix


def run(task, seed, flow, status, attempts=1, public=0, hidden=0, evidence=False):
    return {"model": "m", "evidence": evidence, "selfCheck": flow, "taskId": task, "seed": seed, "temperature": 0.8,
            "commit": "abcdef0123", "status": status, "attempts": attempts, "lastPublicFailed": public,
            "lastHoldoutFailed": hidden}


class SelectFlowReportTest(unittest.TestCase):
    def test_run_matrix_passes_reason_first_to_the_runner_and_records_it(self):
        import argparse
        import subprocess
        from unittest import mock
        args = argparse.Namespace(ollama_url="http://x", runtime="local", tasks_dir="t", evidence_dir="e", policy_version="2",
                                  fresh_model=False, temperature=0.8, run_timeout=5)
        fixed = {"commit": "abc", "models": {"m": "digest"}}
        reply = json.dumps({"status": "PASS_FIRST_TRY", "runId": "r", "reasoningFirst": True, "attempts": [{"outcome": "PASSED"}]})
        done = subprocess.CompletedProcess([], 0, stdout=(reply + "\n").encode(), stderr=b"")
        with mock.patch.object(matrix.subprocess, "run", return_value=done) as called:
            record = matrix.run_one(args, "cp", "m", False, "java-sum", 201, Path("runs"), fixed, "plan-select3")
            command = called.call_args[0][0]
            self.assertIn("--reason-first", command)
            self.assertEqual("3", command[command.index("--candidates") + 1])
            self.assertNotIn("--self-check", command)
            self.assertEqual(("plan-select3", True), (record["selfCheck"], record["reasoningFirst"]))
            matrix.run_one(args, "cp", "m", False, "java-sum", 201, Path("runs"), fixed, "plan")
            plain = called.call_args[0][0]
            self.assertIn("--reason-first", plain)
            self.assertTrue(all(flag not in plain for flag in ("--candidates", "--retries", "--self-check")))
            matrix.run_one(args, "cp", "m", False, "java-sum", 201, Path("runs"), fixed, "select3")
            self.assertNotIn("--reason-first", called.call_args[0][0])
            self.assertNotIn("--show-examples", called.call_args[0][0])
        # 공개 사례를 첫 요청에 넣는 흐름: 실행기에 --show-examples를 넘기고, 실행기가 남긴 값을 기록한다.
        shown = json.dumps({"status": "PASS_FIRST_TRY", "runId": "r", "publicExamplesShown": True, "attempts": [{"outcome": "PASSED"}]})
        done = subprocess.CompletedProcess([], 0, stdout=(shown + "\n").encode(), stderr=b"")
        with mock.patch.object(matrix.subprocess, "run", return_value=done) as called:
            record = matrix.run_one(args, "cp", "m", False, "java-sum", 201, Path("runs"), fixed, "ex-select3")
            command = called.call_args[0][0]
            self.assertIn("--show-examples", command)
            self.assertNotIn("--reason-first", command)
            self.assertEqual("3", command[command.index("--candidates") + 1])
            self.assertEqual(("ex-select3", True, False), (record["selfCheck"], record["examplesShown"], record["reasoningFirst"]))

    def test_pairs_a_reason_first_flow_with_the_same_flow_without_it(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "runs"
            folder.mkdir()
            def signal(tokens, cut=0):
                return {"answered": 1, "cutByLength": cut, "outputTokens": tokens}
            runs = [
                dict(run("java-sum", 201, "plan-select3", "PASS_FIRST_TRY"), responseSignals=signal(300), reasoningFirst=True),
                dict(run("java-sum", 201, "select3", "PASS_SELECTED", 2), responseSignals=signal(100)),
                dict(run("java-max", 201, "plan-select3", "FAIL_AFTER_RETRY", 3, 1), responseSignals=signal(500, 1), reasoningFirst=True,
                     outcomes=["FORMAT_ERROR", "TESTS_FAILED", "TESTS_FAILED"]),
                dict(run("java-max", 201, "select3", "PASS_FIRST_TRY"), responseSignals=signal(60)),
                dict(run("java-min", 201, "plan", "PASS_FIRST_TRY"), reasoningFirst=True), run("java-min", 201, "off", "FAIL_AFTER_RETRY", 2, 1)]
            for item in runs:
                if item["selfCheck"] == "off":
                    item["selfCheck"] = False
            (folder / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
            out = Path(root) / "out"
            self.assertEqual(0, mod.main(["--runs", str(folder), "--out", str(out)]))
            report = json.loads((out / "select-flow.json").read_text(encoding="utf-8"))
            pairs = {(p["first"], p["second"]): p for p in report["pairs"]}
            self.assertEqual({("plan-select3", "select3"), ("plan", "off"), ("select3", "off")}, set(pairs))
            pair = pairs[("plan-select3", "select3")]
            self.assertEqual((2, 1, 1, 0, 1, 1), (pair["shared"], pair["bothPass"], pair["firstTryOnlyFirst"], pair["firstTryBoth"],
                                                 pair["firstTryOnlySecond"], pair["onlySecond"]))
            plan = next(c for c in report["cells"] if c["flow"] == "plan-select3")
            self.assertEqual((1, 400.0, 1, 2), (plan["cutByLength"], plan["outputTokensPerAnswer"], plan["formatErrorAnswers"],
                                               plan["reasoningFirstRuns"]))
            self.assertIsNone(next(c for c in report["cells"] if c["flow"] == "plan")["outputTokensPerAnswer"])

    def test_pairs_an_examples_first_flow_with_the_same_flow_without_it(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "runs"
            folder.mkdir()
            runs = [dict(run("java-sum", 201, "ex-select3", "PASS_FIRST_TRY"), examplesShown=True),
                    run("java-sum", 201, "select3", "PASS_SELECTED", 2),
                    dict(run("java-max", 201, "ex-select3", "FAIL_AFTER_RETRY", 1, 1), examplesShown=True, hardcodingSuspected=True),
                    run("java-max", 201, "select3", "PASS_FIRST_TRY")]
            (folder / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
            out = Path(root) / "out"
            self.assertEqual(0, mod.main(["--runs", str(folder), "--out", str(out)]))
            report = json.loads((out / "select-flow.json").read_text(encoding="utf-8"))
            self.assertEqual([("ex-select3", "select3")], [(p["first"], p["second"]) for p in report["pairs"]])
            pair = report["pairs"][0]
            self.assertEqual((2, 1, 0, 1, 1), (pair["shared"], pair["bothPass"], pair["onlyFirst"], pair["onlySecond"],
                                              pair["firstTryOnlyFirst"]))
            shown = next(c for c in report["cells"] if c["flow"] == "ex-select3")
            self.assertEqual((2, 1, 0), (shown["examplesShownRuns"], shown["hardcodingSuspectedRuns"], shown["reasoningFirstRuns"]))
            self.assertIn("예시를 넣었다고 기록된 실행", (out / "select-flow.md").read_text(encoding="utf-8"))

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
        # 말로 먼저 쓰기는 기존 흐름, 재시도, 후보 선택 앞에 "plan"을 붙여 적는다.
        self.assertEqual((True, None, "select3", 3, 2), (matrix.plan_of("plan"), matrix.base_of("plan"), matrix.base_of("plan-select3"),
                                                        matrix.candidates_of("plan-select3"), matrix.retries_of("plan-retry2")))
        self.assertEqual(("m · 말로 먼저", "m · 후보 3개 · 말로 먼저", "m · 재시도 2회 · 말로 먼저"),
                         (matrix.variant("m", "plan"), matrix.variant("m", "plan-select3"), matrix.variant("m", "plan-retry2")))
        self.assertEqual([None, "plan", "select3", "plan-select3"], matrix.options_of("off", "off,plan,select3,plan-select3")[1])
        # 공개 사례를 첫 요청에 넣는 흐름은 앞에 "ex"를 붙여 적는다. "plan"과 겹쳐 쓰지 않는다.
        self.assertEqual((True, None, "select3", 3, 2, False),
                         (matrix.examples_of("ex"), matrix.base_of("ex"), matrix.base_of("ex-select3"),
                          matrix.candidates_of("ex-select3"), matrix.retries_of("ex-retry2"), matrix.examples_of("select3")))
        self.assertEqual("m · 후보 3개 · 예시 먼저", matrix.variant("m", "ex-select3"))
        self.assertEqual([None, "ex", "select3", "ex-select3"], matrix.options_of("off", "off,ex,select3,ex-select3")[1])
        for wrong in ("ex-basic", "ex-", "ex-off", "exx", "ex-plan-select3", "plan-ex-select3"):
            self.assertIsNone(matrix.options_of("off", wrong)[1], wrong)
        for wrong in ("plan-basic", "plan-", "plan-off", "planx"):
            self.assertIsNone(matrix.options_of("off", wrong)[1], wrong)
        self.assertEqual("후보 선택 후 통과", matrix.path({"status": "PASS_SELECTED", "selfCheck": "plan-select3", "outcomes": []}))
        self.assertEqual(["select3", "retry2"], matrix.options_of("off", "select3,retry2")[1])
        self.assertIn("PASS_SELECTED", matrix.PASS_STATUSES)
        self.assertEqual("후보 선택 실패", matrix.path({"status": "FAIL_AFTER_RETRY", "selfCheck": "select3", "outcomes": ["TESTS_FAILED"]}))


if __name__ == "__main__":
    unittest.main()
