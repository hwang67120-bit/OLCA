import support  # noqa: F401  (olca_ml을 찾을 경로를 잡는다)
import json
import tempfile
import unittest
from pathlib import Path

from olca_ml.analysis import unsolved_tasks as mod


def run(task, seed, status, outcomes, first=0, last=0, hidden=0, detail=None, flow="select3", model="m", evidence=False):
    return {"model": model, "evidence": evidence, "selfCheck": flow, "taskId": task, "seed": seed, "status": status,
            "attempts": len(outcomes), "outcomes": outcomes, "firstPublicFailed": first, "lastPublicFailed": last,
            "lastHoldoutFailed": hidden, "detail": detail, "repeatedAnswer": False}


class UnsolvedTasksTest(unittest.TestCase):
    def test_sorts_never_passed_cells_by_where_the_runs_ended(self):
        failed3 = ["TESTS_FAILED"] * 3
        runs = [
            # 값이 틀림: 사례 실패와 공개만 통과
            run("java-max", 1, "FAIL_AFTER_RETRY", failed3, 2, 1), run("java-max", 2, "FAIL_AFTER_RETRY", ["TESTS_FAILED"], 0, 0, 3),
            # 실행된 답 없음: 형식만 반복, 연산 제한, 형식 위반
            run("java-min", 1, "FAIL_AFTER_RETRY", ["FORMAT_ERROR", "COMPILE_ERROR", "ANSWER_ABORTED"]),
            run("java-min", 2, "RULE_VIOLATION", ["RULE_VIOLATION"], detail="Unsupported answer operation: SECRET LINE"),
            run("java-min", 3, "RULE_VIOLATION", ["RULE_VIOLATION"], detail="선언이 바뀌었습니다."),
            # 섞임
            run("python-max", 1, "FAIL_AFTER_RETRY", ["FORMAT_ERROR", "TESTS_FAILED", "TESTS_FAILED"], 4, 4),
            run("python-max", 2, "RULE_VIOLATION", ["RULE_VIOLATION"]),
            # 섞임: 모든 실행이 규칙 위반으로 끝났어도 그 전에 사례를 돈 답이 있으면 "실행된 답 없음"이 아니다
            run("python-min", 1, "RULE_VIOLATION", ["TESTS_FAILED", "RULE_VIOLATION"], 2, 0),
            # 한 번이라도 통과하면 못 푼 칸이 아니다
            run("java-sum", 1, "PASS_SELECTED", ["TESTS_FAILED", "PASSED"], 1), run("java-sum", 2, "FAIL_AFTER_RETRY", failed3, 1, 1),
            # 세지 않는 것: 환경 문제, 다른 흐름, 근거 있는 실행
            run("java-max", 3, "ENV_UNVERIFIABLE", []), run("java-max", 1, "PASS_FIRST_TRY", ["PASSED"], flow="retry2"),
            run("java-max", 1, "PASS_FIRST_TRY", ["PASSED"], evidence=True)]
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "runs"
            folder.mkdir()
            (folder / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
            out = Path(root) / "out"
            self.assertEqual(0, mod.main(["--runs", str(folder), "--out", str(out)]))
            report = json.loads((out / "unsolved.json").read_text(encoding="utf-8"))
            cells = {c["task"]: c for c in report["unsolved"]}
            self.assertEqual({"java-max": "값이 틀림", "java-min": "실행된 답 없음", "python-max": "섞임", "python-min": "섞임"},
                             {task: c["label"] for task, c in cells.items()})
            self.assertEqual({"공개만 통과": 1, "사례 실패": 1}, cells["java-max"]["endings"])
            self.assertEqual({"연산 제한 위반": 1, "한 번도 실행 안 됨": 1, "형식 위반": 1}, cells["java-min"]["endings"])
            self.assertEqual(([2, 0], [1, 0], 4), (cells["java-max"]["firstPublicFailed"], cells["java-max"]["lastPublicFailed"],
                                                  cells["java-max"]["candidates"]))
            self.assertEqual({"값이 틀림": 1, "섞임": 2, "실행된 답 없음": 1}, report["unsolvedByModel"]["m"])
            self.assertEqual(10, report["runs"])
            # 사례를 돌지 못한 답의 0은 틀린 사례 수로 적지 않는다
            self.assertEqual(([2], [None]), (cells["python-min"]["firstPublicFailed"], cells["python-min"]["lastPublicFailed"]))
            self.assertEqual([None, None, None], cells["java-min"]["lastPublicFailed"])
            self.assertEqual([None, None], cells["python-max"]["firstPublicFailed"][:1] + cells["python-max"]["lastPublicFailed"][1:])
            self.assertEqual("1/2", next(row for row in report["passes"] if row["task"] == "java-sum")["m"])
            self.assertEqual("0/4", next(row for row in report["passesByProblem"] if row["problem"] == "max")["m"])
            written = (out / "unsolved.md").read_text(encoding="utf-8") + (out / "unsolved.json").read_text(encoding="utf-8")
            self.assertNotIn("SECRET LINE", written)   # 기록의 detail 글은 결과에 쓰지 않는다
            self.assertEqual(2, mod.main(["--runs", str(folder), "--out", str(folder / "x")]))
            self.assertEqual(2, mod.main(["--runs", str(folder), "--flow", "select9", "--out", str(Path(root) / "none")]))


if __name__ == "__main__":
    unittest.main()
