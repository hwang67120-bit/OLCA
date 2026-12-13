import support  # noqa: F401  (olca_ml을 찾을 경로를 잡는다)
import json
import tempfile
import unittest
from pathlib import Path

from olca_ml.analysis import time_breakdown as mod


def write(folder, run_id, task, seconds, requests, stages, flow="select3"):
    run_dir = folder / "coding-runs" / run_id
    run_dir.mkdir(parents=True)
    (run_dir / "model-requests.json").write_text(json.dumps({"requests": requests}), encoding="utf-8")
    for number, marks in enumerate(stages, 1):
        judge = run_dir / ("attempt-%d" % number) / "judge"
        judge.mkdir(parents=True)
        (judge / "stage-times.txt").write_text("".join("%s %d\n" % mark for mark in marks), encoding="utf-8")
    return {"model": "m", "evidence": False, "selfCheck": flow, "taskId": task, "seed": 1, "status": "PASS_FIRST_TRY",
            "runId": run_id, "attempts": len(requests), "seconds": seconds}


def request(unload, wall, load, prompt, generate):
    return {"unloadMillis": unload, "requestMillis": wall,
            "response": {"loadMillis": load, "promptEvalMillis": prompt, "evalMillis": generate}}


class TimeBreakdownTest(unittest.TestCase):
    def test_splits_run_time_into_model_judge_and_the_rest(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "runs"
            folder.mkdir()
            runs = [
                # 답 2개: 첫 답은 형식 오류로 판정이 없고, 둘째만 판정됐다.
                write(folder, "r1", "java-sum", 20.0, [request(500, 3000, 1000, 200, 1500), request(500, 2000, 1000, 100, 800)],
                      [[], [("image", 1000), ("prepare", 2000), ("run", 2500), ("compare", 9500), ("end", 10000)]]),
                write(folder, "r2", "python-sum", 8.0, [request(400, 2600, 900, 100, 1500)],
                      [[("image", 0), ("prepare", 500), ("run", 1000), ("compare", 2000), ("end", 2400)]]),
                # 시간 기록을 남기기 전의 실행
                write(folder, "r3", "python-sum", 9.0, [{"purpose": "answer-1"}], [], flow="retry2")]
            (folder / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
            out = Path(root) / "out"
            self.assertEqual(0, mod.main(["--runs", str(folder), "--out", str(out)]))
            report = json.loads((out / "time.json").read_text(encoding="utf-8"))
            rows = {(row["flow"], row["language"]): row for row in report["rows"]}
            java = rows[("select3", "java")]
            self.assertEqual((1, 2, 2, 1), (java["runs"], java["answers"], java["requests"], java["judged"]))
            self.assertEqual((20.0, 6.0, 9.0, 5.0), (java["totalSeconds"], java["modelSeconds"], java["judgeSeconds"], java["otherSeconds"]))
            self.assertEqual({"unloadMillis": 0.5, "requestMillis": 2.5, "loadMillis": 1.0, "promptEvalMillis": 0.15, "evalMillis": 1.15},
                             java["perRequest"])
            self.assertEqual({"image": 1.0, "prepare": 0.5, "run": 7.0, "compare": 0.5}, java["perJudge"])
            self.assertEqual((0, 1), (rows[("retry2", "python")]["runs"], rows[("retry2", "python")]["runsWithoutTimes"]))
            self.assertEqual((28.0, 9.0, 11.4, 1), (report["totalSeconds"], report["modelSeconds"], report["judgeSeconds"],
                                                   report["runsWithoutTimes"]))
            self.assertEqual(2, mod.main(["--runs", str(folder), "--out", str(folder / "x")]))


if __name__ == "__main__":
    unittest.main()
