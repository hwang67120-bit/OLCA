import support  # noqa: F401  (olca_ml을 찾을 경로를 잡는다)
import json
import tempfile
import unittest
from pathlib import Path

from olca_ml.analysis import blocked_reasons as mod

SECRET = "return SECRET_ANSWER_LINE;"


def write(folder, run_id, task, status, attempts, flow="select3", model="m", seed=1):
    run_dir = folder / "coding-runs" / run_id
    run_dir.mkdir(parents=True)
    (run_dir / "result.json").write_text(json.dumps({"attempts": [
        {"attempt": i + 1, "outcome": outcome, "detail": detail} for i, (outcome, detail) in enumerate(attempts)]}), encoding="utf-8")
    return {"model": model, "evidence": False, "selfCheck": flow, "taskId": task, "seed": seed, "status": status,
            "runId": run_id, "attempts": len(attempts), "outcomes": [outcome for outcome, _ in attempts]}


class BlockedReasonsTest(unittest.TestCase):
    def test_names_reasons_without_copying_the_recorded_text(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "runs"
            folder.mkdir()
            runs = [
                write(folder, "r1", "java-max", "FAIL_AFTER_RETRY", [
                    ("FORMAT_ERROR", "코드 블록이 2개입니다. 하나만 보내야 합니다."),
                    ("FORMAT_ERROR", "본문 구간 밖을 답안 파일과 다르게 보냈습니다. 시작 표시 위쪽에서 답안 파일과 다른 줄: " + SECRET
                     + " 끝 표시 아래쪽: 줄이 빠졌거나 순서가 다릅니다."),
                    ("COMPILE_ERROR", "Solution.java:7: error\n" + SECRET)]),
                write(folder, "r2", "java-max", "RULE_VIOLATION", [
                    ("RULE_VIOLATION", "Exception: Unsupported answer operation: java/lang/Math.floorMod\n\tat X")], seed=2),
                write(folder, "r3", "python-max", "RULE_VIOLATION", [
                    ("TESTS_FAILED", "기대값과 다른 사례가 있습니다."),
                    ("RULE_VIOLATION", "Unsupported answer operation: indirect or unsupported call")]),
                write(folder, "r4", "python-min", "RULE_VIOLATION", [
                    ("RULE_VIOLATION", "Unsupported answer operation: x = " + SECRET)]),          # 식별자 모양이 아니면 이름을 적지 않는다
                write(folder, "r5", "python-min", "RULE_VIOLATION", [("RULE_VIOLATION", "고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.")], seed=2),
                write(folder, "r6", "python-sum", "PASS_SELECTED", [("ANSWER_ABORTED", "중단"), ("FORMAT_ERROR", "처음 보는 글 " + SECRET), ("PASSED", "")]),
                write(folder, "r7", "java-max", "PASS_FIRST_TRY", [("FORMAT_ERROR", "응답이 비어 있습니다.")], flow="retry2"),   # 다른 흐름
            ]
            missing = dict(runs[0], runId="gone", seed=9, taskId="java-min")   # 시도 기록이 없는 실행
            (folder / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs + [missing]), encoding="utf-8")
            out = Path(root) / "out"
            self.assertEqual(0, mod.main(["--runs", str(folder), "--out", str(out)]))
            report = json.loads((out / "blocked.json").read_text(encoding="utf-8"))
            rows = {(row["model"], row["language"]): row for row in report["byModelLanguage"]}
            self.assertEqual({"형식: 코드 블록이 여러 개": 1, "형식: 본문 구간 밖을 다르게 보냄": 1, "컴파일 오류": 1,
                              "규칙: 허용되지 않은 연산": 1}, rows[("m", "java")]["reasons"])
            self.assertEqual((4, 4), (rows[("m", "java")]["answers"], rows[("m", "java")]["blocked"]))
            self.assertEqual({"규칙: 허용되지 않은 연산": 2, "규칙: 고정 선언을 바꿈": 1, "모델 서버가 생성을 중단": 1,
                              "기타 (FORMAT_ERROR)": 1}, rows[("m", "python")]["reasons"])
            names = {row["language"]: row["names"] for row in report["operations"]}
            self.assertEqual({"java/lang/Math.floorMod": 1}, names["java"])
            self.assertEqual({"indirect or unsupported call": 1, "(이름을 적지 않음)": 1}, names["python"])
            self.assertEqual(1, report["operationNamesNotShown"])
            self.assertEqual([{"model": "m", "language": "java", "answers": 1, "sides": {
                "끝 표시 아래쪽: 줄이 빠졌거나 순서가 다름": 1, "시작 표시 위쪽: 답안 파일에 없는 줄이 있음": 1}}], report["outsideChanged"])
            # 규칙 위반으로 끝난 실행 4회: 후보 3개 중 1, 2, 1, 1번째에서 끝나 2+1+2+2개를 못 받았다
            self.assertEqual([{"model": "m", "runs": 4, "unusedCandidates": 7}], report["stoppedByViolation"])
            self.assertEqual((["gone"], 7), (report["runsWithoutAttemptRecords"], report["runs"]))
            cell = next(c for c in report["cells"] if c["task"] == "python-sum")
            self.assertEqual((1, 1), (cell["passes"], cell["runs"]))
            written = (out / "blocked.md").read_text(encoding="utf-8") + (out / "blocked.json").read_text(encoding="utf-8")
            self.assertNotIn("SECRET_ANSWER_LINE", written)
            self.assertIsNone(mod.operation("Unsupported answer operation: total count items"))   # 정해진 문구가 아닌 여러 낱말
            self.assertEqual(2, mod.main(["--runs", str(folder), "--out", str(folder / "x")]))


if __name__ == "__main__":
    unittest.main()
