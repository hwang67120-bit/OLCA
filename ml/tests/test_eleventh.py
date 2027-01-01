"""11차 스크립트(build-repair-dataset, train-pair, compare-pair)의 GPU 없이 확인할 수 있는 부분.

  python3 -m unittest discover -s ml/tests -p "test_*.py"

과제는 시험 전용 이름만 쓰고, 본문은 뜻 없는 글이다.
"""
import support  # noqa: F401  (olca_ml을 찾을 경로를 잡는다)
import json
import random
import subprocess
from olca_ml.paths import module_command
import tempfile
import unittest
from pathlib import Path





from olca_ml.data import build_repair_dataset as repair
from olca_ml.training import train_pair as pair
from olca_ml.analysis import compare_pair as compare
from olca_ml.analysis import collect_report as collect

PUBLIC_WRONG = dict(name="c1", visibility="public", passed=False, input="[1]", expected="1", actual="0", inputMutated=False, error=None)
PUBLIC_ERROR = dict(name="c2", visibility="public", passed=False, input="[2]", expected="2", actual=None, inputMutated=False, error="boom")
HIDDEN_WRONG = dict(name="h1", visibility="holdout", passed=False, input="[9]", expected="9", actual="0", inputMutated=False, error=None)
PUBLIC_OK = dict(name="c0", visibility="public", passed=True, input="[]", expected="0", actual="0", inputMutated=False, error=None)


def write_run(root, run_id, task, outcomes, bodies=None, judged=None, status="PASS_AFTER_FIX", mode=None, evidence=0,
              injected=False, hardcoded=False):
    run = root / "coding-runs" / run_id
    for number, outcome in enumerate(outcomes, start=1):
        attempt = run / ("attempt-%d" % number)
        attempt.mkdir(parents=True)
        (attempt / "prompt.txt").write_text("[system]\n규칙\n[user]\n과제 %s 시도 %d" % (task, number), encoding="utf-8")
        body = (bodies or {}).get(number, "body %d of %s" % (number, run_id))
        (attempt / "body.txt").write_text(body + "\n", encoding="utf-8")
        if judged and number in judged:
            (attempt / "judge").mkdir()
            (attempt / "judge" / "judge-result.json").write_text(json.dumps(dict(cases=judged[number])), encoding="utf-8")
    (run / "result.json").write_text(json.dumps(dict(
        runId=run_id, taskId=task, status=status, containsInjectedAnswer=injected, evidenceCount=evidence,
        selfCheckMode=mode, startedAt="2026-12-01T00:00:00Z",
        attempts=[dict(attempt=number, outcome=outcome, hardcodingSuspected=hardcoded and outcome == "PASSED")
                  for number, outcome in enumerate(outcomes, start=1)])), encoding="utf-8")
    (run / "model-requests.json").write_text(json.dumps(dict(requests=[dict(model="m")])), encoding="utf-8")


class RepairDatasetTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "source"

    def tearDown(self):
        self.temp.cleanup()

    def test_legacy_result_uses_the_recorded_matrix_flow(self):
        write_run(self.root, "fixed", "java-sum", ["TESTS_FAILED", "PASSED"],
                  {1: "wrong", 2: "right"}, {1: [PUBLIC_WRONG]})
        (self.root / "runs.jsonl").write_text(json.dumps({"runId": "fixed", "selfCheck": "retry2"}))
        _, rows, _ = repair.collect([self.root])
        self.assertEqual([row["flow"] for row in rows], ["retry2"])

    def test_takes_only_wrong_value_fixes_and_counts_the_rest(self):
        failed = {1: [PUBLIC_OK, PUBLIC_WRONG, PUBLIC_ERROR, HIDDEN_WRONG]}
        write_run(self.root, "good", "java-sum", ["TESTS_FAILED", "PASSED"], {1: "wrong", 2: "right"}, failed)
        write_run(self.root, "format", "java-sum", ["FORMAT_ERROR", "PASSED"])
        write_run(self.root, "compile", "java-sum", ["COMPILE_ERROR", "PASSED"])
        write_run(self.root, "hidden", "java-sum", ["TESTS_FAILED", "PASSED"], judged={1: [PUBLIC_OK, HIDDEN_WRONG]})
        write_run(self.root, "exception", "java-sum", ["TESTS_FAILED", "PASSED"], judged={1: [PUBLIC_ERROR]})
        write_run(self.root, "guided", "java-sum", ["TESTS_FAILED", "PASSED"], judged=failed, mode="guided")
        write_run(self.root, "injected", "java-sum", ["TESTS_FAILED", "PASSED"], judged=failed, injected=True)
        write_run(self.root, "nojudge", "java-sum", ["TESTS_FAILED", "PASSED"])
        write_run(self.root, "first", "java-sum", ["PASSED"], status="PASS_FIRST_TRY")
        write_run(self.root, "failed", "java-sum", ["TESTS_FAILED", "TESTS_FAILED"], judged=failed, status="FAIL_AFTER_RETRY")
        built = repair.build([self.root], folds=2, split_seed=1, max_per_task=3)
        self.assertEqual(len(built["cases"]), 1)
        case = built["cases"][0]
        self.assertEqual((case["wrongBody"], case["passBody"], case["runId"], case["wrongAttempt"], case["passAttempt"]),
                         ("wrong", "right", "good", 1, 2))
        self.assertEqual(case["counterexamples"], [dict(name="c1", input="[1]", expected="1", actual="0")])
        self.assertTrue(case["judgeResultFile"].endswith("good/attempt-1/judge/judge-result.json"))
        self.assertEqual(case["user"], "과제 java-sum 시도 1")
        self.assertEqual(built["other"], {
            "직전 시도가 틀린 값이 아님: FORMAT_ERROR": 1, "직전 시도가 틀린 값이 아님: COMPILE_ERROR": 1,
            "공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패)": 2,
            "guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음)": 1, "주입 답안이 섞인 실행": 1, "직전 시도의 판정 기록 없음": 1})

    def test_uses_the_attempt_right_before_the_pass(self):
        write_run(self.root, "three", "java-sum", ["TESTS_FAILED", "TESTS_FAILED", "PASSED"], {1: "w1", 2: "w2", 3: "ok"},
                  {1: [PUBLIC_WRONG], 2: [PUBLIC_WRONG]}, mode="basic")
        case = repair.build([self.root], 2, 1, 3)["cases"][0]
        self.assertEqual((case["wrongBody"], case["wrongAttempt"], case["flow"]), ("w2", 2, "basic"))

    def test_stops_with_code_3_when_data_is_short_but_still_writes_the_summary(self):
        write_run(self.root, "good", "java-sum", ["TESTS_FAILED", "PASSED"], {1: "wrong", 2: "right"}, {1: [PUBLIC_WRONG]})
        out = Path(self.temp.name) / "data"
        command = [*module_command("data.build_repair_dataset"), "--sources", str(self.root), "--out", str(out),
                   "--folds", "2", "--tasks-dir", str(Path(self.temp.name) / "none")]
        done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 3)
        summary = (out / "summary.md").read_text(encoding="utf-8")
        self.assertIn("자료 부족", summary)
        self.assertIn("사례 1개 (기준 40개 이상)", summary)
        done = subprocess.run(command + ["--min-cases", "1", "--min-problems", "1", "--min-train-cases", "0"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
        self.assertIn("기준을 채웠습니다.", (out / "summary.md").read_text(encoding="utf-8"))


class CollectReportTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.tasks = self.root / "tasks"
        for task in ("java-sum", "python-sum", "java-max", "java-min"):
            (self.tasks / task).mkdir(parents=True)
            (self.tasks / task / "task.properties").write_text("language=java\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def report(self, batches, *extra):
        out = self.root / "report"
        command = [*module_command("analysis.collect_report"), "--base-sources", str(self.root / "old"),
                   "--batches"] + [str(self.root / batch) for batch in batches] + [
                   "--out", str(out), "--tasks-dir", str(self.tasks), "--folds", "2"] + list(extra)
        done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
        return ((out / "report.md").read_text(encoding="utf-8"), json.loads((out / "report.json").read_text(encoding="utf-8")),
                (out / "next-tasks.txt").read_text(encoding="utf-8").strip())

    def test_funnel_net_gain_and_next_tasks(self):
        wrong = {1: [PUBLIC_WRONG]}
        write_run(self.root / "old", "o1", "java-sum", ["TESTS_FAILED", "PASSED"], {1: "w", 2: "r"}, wrong)
        write_run(self.root / "old", "o2", "java-max", ["PASSED"], status="PASS_FIRST_TRY")
        batch = self.root / "b1"
        write_run(batch, "n1", "java-sum", ["TESTS_FAILED", "PASSED"], {1: "w", 2: "r"}, wrong)        # 기존 사례와 같은 쌍
        write_run(batch, "n2", "java-sum", ["TESTS_FAILED", "PASSED"], {1: "w2", 2: "r"}, wrong)       # 새 쌍
        write_run(batch, "n3", "java-max", ["PASSED"], status="PASS_FIRST_TRY")
        write_run(batch, "n4", "java-max", ["TESTS_FAILED", "TESTS_FAILED"], judged={1: [PUBLIC_WRONG], 2: [PUBLIC_WRONG]},
                  status="FAIL_AFTER_RETRY")
        write_run(batch, "n5", "java-min", ["FORMAT_ERROR", "PASSED"])
        text, data, next_tasks = self.report(["b1"])
        self.assertEqual((data["verdict"], data["addedPerBatch"], data["cases"]), ("계속", [1], 2))
        self.assertEqual(data["stages"]["java-sum"], dict(runs=2, publicWrong=2, fixedNext=2))
        self.assertEqual(data["stages"]["java-max"], dict(runs=2, firstTryPass=1, publicWrong=1, neverFixed=1))
        self.assertEqual(data["stages"]["java-min"], dict(runs=1, failedOtherwise=1))
        fold = collect.repair.base.assign_folds({"sum", "max", "min"}, 2, 1)
        self.assertIn("| java-sum | %d | 2 | 0 | 2 | 2 | 0 | 0 | 2 | 1 | 2 | +1 | 1 |" % fold["sum"], text)
        self.assertIn("| java-max | %d | 2 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | +0 | 3 |" % fold["max"], text)
        self.assertIn("| 기존 기록 | - | - | - | - | 1 | 1 |", text)
        self.assertIn("| 배치 1 | 5 | 1 | 1 | 0 | 2 | 1 |", text)
        # 한 번도 돌리지 않은 과제가 남아 있으면 그것이 다음 배치다.
        self.assertEqual(next_tasks, "python-sum")
        write_run(self.root / "b2", "n6", "python-sum", ["PASSED"], status="PASS_FIRST_TRY")
        text, data, next_tasks = self.report(["b1", "b2"])
        # 다 돌려 본 뒤에는 고친 기록이 있는 과제가 먼저, 틀리기만 한 과제가 다음. 처음부터 맞히기만 한 과제는 빠진다.
        self.assertEqual(sorted(next_tasks.split(",")), ["java-max", "java-sum"])
        self.assertIn("- 아직 한 번도 돌리지 않은 과제 — 없음", text)
        self.assertIn("- 먼저: 공개 오답 뒤 바로 통과한 기록이 있고 자리가 남은 과제 — java-sum", text)

    def test_a_new_batch_can_push_out_a_case_and_the_report_counts_it(self):
        wrong = {1: [PUBLIC_WRONG]}
        for number, body in enumerate(("w-a", "w-b", "w-c")):
            write_run(self.root / "old", "o%d" % number, "java-sum", ["TESTS_FAILED", "PASSED"], {1: body, 2: "r"}, wrong)
        before = {case["wrongBody"]: case["caseId"] for case in
                  collect.repair.build([self.root / "old"], 2, 1, 3)["cases"]}
        self.assertEqual(sorted(before), ["w-a", "w-b", "w-c"])
        # 새 수정이 두 번 나오면 상한 3개 안에서 앞 순위가 되고, 한 번씩만 나온 기존 사례 하나가 밀려난다.
        for number in range(2):
            write_run(self.root / "b1", "n%d" % number, "java-sum", ["TESTS_FAILED", "PASSED"], {1: "w-new", 2: "r"}, wrong)
        after = {case["wrongBody"]: case["caseId"] for case in
                 collect.repair.build([self.root / "old", self.root / "b1"], 2, 1, 3)["cases"]}
        self.assertIn("w-new", after)
        gone = sorted(set(before.values()) - set(after.values()))
        self.assertEqual(len(gone), 1)
        text, data, _ = self.report(["b1"])
        change = data["changesPerBatch"][0]
        self.assertEqual((change["added"], change["dropped"], len(change["kept"])), ([after["w-new"]], gone, 2))
        self.assertEqual((data["addedPerBatch"], data["cases"]), ([1], 3))          # 전체 수는 그대로 3이다
        self.assertIn("| 배치 1 | 2 | 1 | 2 | 1 | 3 | 1 |", text)
        self.assertIn("- 배치 1에서 탈락: %s" % gone[0], text)

    def test_stops_after_two_empty_batches_or_when_the_bar_is_met(self):
        wrong = {1: [PUBLIC_WRONG]}
        write_run(self.root / "old", "o1", "java-sum", ["TESTS_FAILED", "PASSED"], {1: "w", 2: "r"}, wrong)
        for batch in ("b1", "b2"):
            write_run(self.root / batch, "n1", "java-max", ["PASSED"], status="PASS_FIRST_TRY")
        text, data, next_tasks = self.report(["b1", "b2"])
        self.assertEqual((data["verdict"], data["addedPerBatch"], next_tasks), ("두 배치 연속 0개", [0, 0], ""))
        self.assertIn("두 배치 연속 새 사례 0개", text)
        text, data, next_tasks = self.report(["b1"], "--min-cases", "1", "--min-problems", "1", "--min-train-cases", "0")
        self.assertEqual((data["verdict"], next_tasks), ("기준 충족", ""))


class FakeTokenizer:
    """글자 하나가 토큰 하나."""
    eos_token_id = 0

    def apply_chat_template(self, messages, add_generation_prompt, tokenize):
        return "".join("<%s>%s" % (message["role"], message["content"]) for message in messages) + "<assistant>"

    def __call__(self, text, add_special_tokens=False):
        return {"input_ids": [ord(char) for char in text]}


def case_of(number, fold, wrong="x = 1\nreturn x", right="x = 2\nreturn x", user="요구"):
    return dict(caseId="case%02d" % number, taskId="java-p%d" % number, problem="p%d" % number, language="java", fold=fold,
                system="규칙", user=user, wrongBody=wrong, passBody=right,
                counterexamples=[dict(name="c1", input="[1]", expected="2", actual="1")])


class PairPlanTest(unittest.TestCase):
    def test_repair_example_contains_only_recorded_material(self):
        example = pair.repair_example(case_of(1, 0))
        self.assertIn("[틀린 본문]\nx = 1\nreturn x", example["user"])
        self.assertIn("- c1\n  입력: [1]\n  기대값: 2\n  실제값: 1", example["user"])
        self.assertTrue(example["user"].startswith("요구\n\n"))
        self.assertEqual(example["target"], "[바뀐 줄]\n- x = 1\n+ x = 2\n\n```java\nx = 2\nreturn x\n```")
        self.assertNotEqual(example["system"], "규칙")              # 평가 때의 제출 규칙과 섞이지 않게 따로 둔다
        self.assertEqual(pair.code_example(case_of(1, 0)),
                         dict(kind="code", caseId="case01", system="규칙", user="요구", target="```java\nx = 2\nreturn x\n```"))

    def test_changed_lines_keep_indentation(self):
        self.assertEqual(pair.changed_lines("if a:\n  return 1", "if a:\n    return 1"), "-   return 1\n+     return 1")

    def test_plan_excludes_the_fold_and_matches_updates_and_loss_tokens(self):
        cases = [case_of(number, number % 3) for number in range(9)]
        plan = pair.make_plan(cases, 0, FakeTokenizer(), 2000, 4)
        self.assertEqual(plan["caseIds"], ["case01", "case02", "case04", "case05", "case07", "case08"])
        a, b = plan["stats"]["A"], plan["stats"]["B"]
        self.assertEqual(b["examples"], 12)
        self.assertEqual(plan["updatesPerEpoch"], 3)
        self.assertGreater(plan["extraCodeExamplesInA"], 0)          # 수정 설명만큼 A에 예시를 더 넣는다
        self.assertEqual(a["examples"], 12 + plan["extraCodeExamplesInA"])
        code_size = pair.loss_tokens(pair.encode(FakeTokenizer(), pair.code_example(cases[1]), 2000))
        self.assertLessEqual(abs(a["lossTokens"] - b["lossTokens"]), code_size / 2)
        self.assertGreater(b["inputTokens"], a["inputTokens"] - plan["extraCodeExamplesInA"] * 100)
        again = pair.make_plan(list(reversed(cases)), 0, FakeTokenizer(), 2000, 4)
        self.assertEqual(again["stats"], plan["stats"])              # 입력 순서와 무관하다

    def test_too_long_case_is_dropped_from_both_conditions(self):
        cases = [case_of(1, 1), case_of(2, 1, wrong="w" * 900)]
        plan = pair.make_plan(cases, 0, FakeTokenizer(), 800, 4)
        self.assertEqual((plan["caseIds"], plan["dropped"]), (["case01"], ["case02"]))
        self.assertTrue(all(example["caseId"] == "case01" for condition in "AB" for example, _ in plan["items"][condition]))

    def test_groups_cover_every_item_once_in_the_given_number_of_updates(self):
        parts = pair.groups(list(range(14)), 3, random.Random(1))
        self.assertEqual([len(part) for part in parts], [5, 5, 4])
        self.assertEqual(sorted(item for part in parts for item in part), list(range(14)))


class ComparePairTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        data = self.root / "data"
        data.mkdir()
        (data / "folds.json").write_text(json.dumps(dict(folds=2, splitSeed=1, problems={"sum": 0, "max": 1, "min": 1})), encoding="utf-8")
        cases = [dict(caseId="c-max", problem="max"), dict(caseId="c-sum", problem="sum")]
        (data / "cases.jsonl").write_text("\n".join(json.dumps(case) for case in cases) + "\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def train(self, condition, fold, case_ids, updates=6, loss_tokens=1000, seed=1):
        directory = self.root / ("%s-fold-%d" % (condition.lower(), fold))
        directory.mkdir(exist_ok=True)
        held = ["sum"] if fold == 0 else ["max", "min"]
        (directory / "train.json").write_text(json.dumps(dict(
            condition=condition, fold=fold, heldOutProblems=held, baseModel="m", baseRevision="r", quantization="q",
            settings=dict(seed=seed, tokenTolerance=0.03), versions={}, caseIds=case_ids,
            plan=dict(droppedForLength=[]), meanLossPerEpoch=[0.5], peakReservedGib=5.0,
            trained=dict(updates=updates, examples=12, inputTokens=5000, lossTokens=loss_tokens, passBodyExposures=12))),
            encoding="utf-8")

    def good_training(self):
        for condition in "AB":
            self.train(condition, 0, ["c-max"])
            self.train(condition, 1, ["c-sum"])

    @staticmethod
    def run_of(model, task, status, attempts=1, first="PASSED", evidence=False):
        return dict(model=model, taskId=task, status=status, attempts=attempts, firstOutcome=first, evidence=evidence,
                    selfCheck=False, seed=42, commit="abc", modelDigest="d", detail="도커가 없습니다" if status == "ENV_UNVERIFIABLE" else None)

    def evals(self, runs):
        directory = self.root / "eval"
        directory.mkdir(exist_ok=True)
        (directory / "runs.jsonl").write_text("\n".join(json.dumps(run, ensure_ascii=False) for run in runs) + "\n", encoding="utf-8")
        return directory

    def test_clean_training_passes_and_leaks_and_mismatches_are_reported(self):
        self.good_training()
        problems, notes, rows, fold_of, _ = compare.verify_training(self.root / "data", self.root)
        self.assertEqual(problems, [])
        self.assertEqual(len(rows), 2)
        self.train("A", 0, ["c-sum"])                       # 평가할 문제로 학습, B와 사례도 다름
        self.train("B", 1, ["c-sum"], updates=7, loss_tokens=1200, seed=2)
        problems = compare.verify_training(self.root / "data", self.root)[0]
        text = "\n".join(problems)
        self.assertIn("a-fold0: 평가할 문제의 사례로 학습했습니다: sum", text)
        self.assertIn("묶음 0: 두 조건이 쓴 사례가 다릅니다.", text)
        self.assertIn("묶음 1: 업데이트 수가 다릅니다(A 6, B 7).", text)
        self.assertIn("묶음 1: 손실 대상 토큰 수 차이 16.7%가 허용 3.0%를 넘습니다.", text)
        self.assertIn("학습마다 기반 모델·양자화·설정·버전이 같지 않습니다", text)

    def test_judgment_table(self):
        self.good_training()
        runs = [
            self.run_of("a-fold0", "java-sum", "PASS_FIRST_TRY"), self.run_of("b-fold0", "java-sum", "FAIL_AFTER_RETRY", 2, "TESTS_FAILED"),
            self.run_of("a-fold0", "python-sum", "FAIL_AFTER_RETRY", 2, "TESTS_FAILED"),
            self.run_of("b-fold0", "python-sum", "PASS_AFTER_FIX", 2, "TESTS_FAILED"),
            self.run_of("a-fold1", "java-max", "PASS_AFTER_FIX", 2, "TESTS_FAILED"), self.run_of("b-fold1", "java-max", "PASS_FIRST_TRY"),
            self.run_of("a-fold1", "python-max", "RULE_VIOLATION", 1, "RULE_VIOLATION"),
            self.run_of("b-fold1", "python-max", "PASS_FIRST_TRY"),
            self.run_of("a-fold1", "java-min", "ENV_UNVERIFIABLE", 1, None), self.run_of("b-fold1", "java-min", "PASS_FIRST_TRY"),
            self.run_of("a-fold0", "python-min", "PASS_FIRST_TRY"),       # 답을 본 실행
        ]
        problems, notes, by_task = compare.gather([self.evals(runs)], {"sum": 0, "max": 1, "min": 1}, {})
        self.assertEqual(problems, ["그 문제를 학습에 쓴 모델로 돌린 실행 1개를 뺐습니다(답을 본 실행)."])
        result = compare.tally(by_task)
        self.assertEqual(len(result["valid"]), 4)
        self.assertEqual([task for task, _, _ in result["excluded"]], ["java-min"])
        self.assertEqual(result["first"], dict(A=1, B=2, onlyA=1, onlyB=2, p=1.0))
        self.assertEqual(result["final"]["A"], 2)
        self.assertEqual(result["final"]["B"], 3)
        self.assertEqual(result["retry"]["A"], dict(retried=2, recovered=1, firstFailed=3))   # 규칙 위반은 재시도하지 않았다
        self.assertEqual(result["retry"]["B"], dict(retried=2, recovered=1, firstFailed=2))
        self.assertEqual(result["sharedRetry"], dict(tasks=1, both=0, onlyA=0, onlyB=1, neither=0))
        text = compare.markdown(problems, notes, [], result)
        self.assertIn("| **1차 통과 (주지표)** | 유효 과제 4 | 1 | 2 | 1 | 2 | 1.000 |", text)
        self.assertIn("| 재시도로 추가 통과 | 실제 재시도한 과제 A 2 · B 2 (1차 실패 A 3 · B 2) | 1 | 1 | | | |", text)
        self.assertIn("둘 다 재시도한 과제 1개: A만 복구 0, B만 복구 1, 둘 다 복구 0, 둘 다 실패 0.", text)
        self.assertIn("| java-min | 확인 불가 (ENV_UNVERIFIABLE: 도커가 없습니다) | 1차 통과 |", text)
        self.assertIn("| python-max | fold1 | 최종 실패 (규칙 위반) | 1차 통과 |", text)
        self.assertIn("자기 첫 답안에 대한 것", text)

    def test_command_exits_5_when_a_check_fails(self):
        self.good_training()
        runs = [self.run_of("a-fold0", "java-sum", "PASS_FIRST_TRY", evidence=True), self.run_of("b-fold0", "java-sum", "PASS_FIRST_TRY"),
                self.run_of("a-fold0", "python-sum", "PASS_FIRST_TRY"), self.run_of("b-fold0", "python-sum", "PASS_FIRST_TRY")]
        command = [*module_command("analysis.compare_pair"), "--data", str(self.root / "data"), "--train-root", str(self.root),
                   "--evals", str(self.evals(runs)), "--out", str(self.root / "compare.md")]
        done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 5)
        self.assertIn("근거 없음·기존 흐름이 아닌 실행", (self.root / "compare.md").read_text(encoding="utf-8"))
        runs[0]["evidence"] = False
        self.evals(runs)
        done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
        self.assertIn("어긋난 항목이 없습니다.", (self.root / "compare.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
