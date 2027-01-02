"""run-matrix.py의 집계 시험. 모델과 판정을 부르지 않고 기록만으로 확인한다.

  python3 -m unittest discover -s ml/tests -p "test_*.py"
"""
import support  # noqa: F401  (olca_ml을 찾을 경로를 잡는다)
import json
import subprocess
from olca_ml.paths import module_command
import tempfile
import unittest
from pathlib import Path

from olca_ml.evaluation import run_matrix as matrix


def run(task, status="PASS_FIRST_TRY", model="m", self_check=False, evidence=False, digest="D1", outcomes=None, **more):
    record = dict(model=model, evidence=evidence, taskId=task, seed=42, runtime="docker", commit="c1", modelDigest=digest,
                  selfCheck=self_check, freshModel=True, status=status, outcomes=outcomes or [], detail=more.pop("detail", None))
    record.update(more)
    return record


def prepared(records):
    """read_runs가 하는 것처럼 흐름을 모델 이름에 붙인다."""
    for record in records:
        record["baseModel"] = record["model"]
        record["model"] = matrix.variant(record["model"], matrix.mode_of(record))
    return records


class RunMatrixSummaryTest(unittest.TestCase):
    def test_first_answer_only_is_not_a_retry(self):
        self.assertEqual(matrix.runnable_flows("first,off"), ["first", None])
        records = [run("java-a", "FAIL_AFTER_RETRY", self_check="first", outcomes=["TESTS_FAILED"])]
        summary, rows, conditions = matrix.summarize(prepared(records))
        entry = summary["conditions"][0]
        self.assertEqual(entry["paths"]["첫 답 실패"], 1)
        self.assertEqual(entry["all"]["failAfterRetry"], 0)
        self.assertIn("첫 답 실패", matrix.markdown(summary, rows, conditions))
        self.assertEqual(matrix.paths_for([run("java-a")]), matrix.PATHS)

    def test_plan_lists_completed_excluded_missing_duplicate_and_unplanned_runs(self):
        plan = [tuple(item) for item in matrix.plan_keys(["m"], ["java-a", "java-b", "java-c"], [42], [False], [None, "basic"])]
        self.assertEqual(len(plan), 6)
        records = prepared([
            run("java-a"), run("java-a", self_check="basic"),
            run("java-b", status="ENV_UNVERIFIABLE", detail="docker 없음"), run("java-b", status="FAIL_AFTER_RETRY"),
            run("java-b", self_check="basic", status="RUN_ERROR", detail="시간 초과"),
            run("java-z")])
        summary, _, _ = matrix.summarize(records, plan, "시험")
        done = summary["completion"]
        self.assertEqual((done["planned"], done["completed"], done["plannedExcluded"], done["missing"], done["unplanned"]),
                         (6, 3, 1, 2, 1))
        self.assertEqual([(item["model"], item["taskId"]) for item in done["missingRuns"]],
                         [("m", "java-c"), ("m · 자체 검증", "java-c")])
        self.assertEqual(done["unplannedRuns"][0]["taskId"], "java-z")
        self.assertEqual(done["duplicates"], [dict(model="m", evidence=False, taskId="java-b", seed="42",
                                                   statuses=["ENV_UNVERIFIABLE", "FAIL_AFTER_RETRY"])])
        self.assertEqual(done["excludedRuns"][0]["detail"], "시간 초과")
        # 실행이 하나도 없는 과제도 과제별 표에 남는다.
        self.assertIn("java-c", summary["tasks"])
        text = matrix.markdown(summary, list({matrix.key(r): r for r in records}.values()),
                               sorted({(r["model"], r["evidence"]) for r in records}))
        self.assertIn("예상 실행 6회 = 완료 3 + 제외 1 + 누락 2. 예상 목록에 없는 기록(계획 밖) 1회.", text)
        self.assertIn("- 누락: m · 근거 없음 · java-c · 시드 42", text)
        self.assertIn("| java-c | - | - |", text)

    def test_the_old_missing_count_hid_pairs_that_never_ran(self):
        # 기존 방식: 기본 흐름 3개를 돌린 뒤 자체 검증으로 바꿔 1개만 돌리면 계획 3, 기록 4라 '누락 0'이었다.
        conditions = dict(models={"m": "D1"}, tasks=["java-a", "java-b", "java-c"], seeds=[42], evidence="off", selfCheck="basic")
        plan, source = matrix.planned_from(conditions)
        self.assertIn("추정", source)
        records = prepared([run("java-a"), run("java-b"), run("java-c"), run("java-a", self_check="basic")])
        done = matrix.summarize(records, plan, source)[0]["completion"]
        self.assertEqual((done["planned"], done["completed"], done["missing"], done["unplanned"]), (3, 1, 2, 3))
        self.assertEqual(matrix.planned_from(None)[0], None)
        self.assertIn("확인 불가", matrix.planned_from(None)[1])
        self.assertIn("확인 불가", matrix.planned_from(dict(models={"m": "D"}))[1])

    def test_mixed_digests_show_up_even_when_several_flows_share_a_folder(self):
        records = prepared([run("java-a", digest="OLD"), run("java-a", self_check="basic", digest="NEW"),
                            run("java-a", self_check="guided", digest="NEW"), run("java-b", model="other", digest="X")])
        summary, latest, conditions = matrix.summarize(records)
        self.assertEqual(summary["setup"]["digestsByModel"], {"m": ["NEW", "OLD"], "other": ["X"]})
        text = matrix.markdown(summary, latest, conditions)
        self.assertIn("같은 모델에 서로 다른 digest가 섞여 있습니다", text)
        self.assertIn("m → NEW, OLD", text)

        same = prepared([run("java-a"), run("java-a", self_check="basic")])
        summary, latest, conditions = matrix.summarize(same)
        self.assertNotIn("서로 다른 digest", matrix.markdown(summary, latest, conditions))

        old = prepared([run("java-a"), run("java-b")])
        del old[0]["modelDigest"]
        summary, latest, conditions = matrix.summarize(old)
        self.assertIn("모델 digest가 기록되지 않은 실행 1회 — 모델이 같았는지 확인 불가", matrix.markdown(summary, latest, conditions))

    def test_pair_tables_show_the_shared_denominator_and_one_sided_records(self):
        records = prepared([
            run("java-a"), run("java-a", self_check="basic", status="PASS_AFTER_FIX"),
            run("java-b", status="FAIL_AFTER_RETRY"), run("java-b", self_check="basic", status="ENV_UNVERIFIABLE"),
            run("java-c"),
            run("java-d", self_check="basic")])
        summary, latest, conditions = matrix.summarize(records)
        pair = summary["selfCheckPairs"][0]
        self.assertEqual(pair["pairs"], 1)
        self.assertEqual(pair["sides"], dict(onlyConditionRecorded=1, onlyReferenceRecorded=1, bothRecordedButExcluded=["java-b"]))
        text = matrix.markdown(summary, latest, conditions)
        self.assertIn("| m · 자체 검증 | m | 근거 없음 | 1 | 최종 통과 | 1 | 0 | 0 | 0 | 1 | 1 | 1 |", text)

        both = prepared([run("java-a", evidence=True), run("java-a"), run("java-b", evidence=True),
                         run("java-c", evidence=True, status="RUN_ERROR"), run("java-c")])
        summary, latest, conditions = matrix.summarize(both)
        self.assertEqual(summary["pairs"][0]["sides"],
                         dict(onlyWithRecorded=1, onlyWithoutRecorded=0, bothRecordedButExcluded=["java-c"]))
        self.assertIn("근거 있음만 기록된 조건 1개, 근거 없음만 기록된 조건 0개", matrix.markdown(summary, latest, conditions))

    def test_language_table_separates_failure_kinds_and_shows_both_denominators(self):
        records = prepared([
            run("java-a"), run("java-b", status="FAIL_AFTER_RETRY", outcomes=["TESTS_FAILED", "COMPILE_ERROR"]),
            run("java-c", status="RULE_VIOLATION", outcomes=["OPERATION_BLOCKED"], detail="Unsupported answer operation: x"),
            run("java-d", status="RULE_VIOLATION", outcomes=["RULE_VIOLATION"], detail="선언 변경"),
            run("java-e", status="ENV_UNVERIFIABLE"),
            run("python-a", status="FAIL_AFTER_RETRY", outcomes=["TESTS_FAILED", "TESTS_FAILED"]),
            run("python-b", status="FAIL_AFTER_RETRY", outcomes=["TESTS_FAILED", "TIMEOUT"]),
            run("python-c", status="FAIL_AFTER_RETRY")])
        summary, latest, conditions = matrix.summarize(records)
        java, python = summary["languages"]
        self.assertEqual((java["judged"], java["finalPass"], java["ruleViolations"], java["judgedWithoutViolations"]), (4, 1, 2, 2))
        self.assertEqual(java["failures"]["컴파일 오류"], 1)
        self.assertEqual((java["failures"]["연산 제한"], java["failures"]["형식"]), (1, 1))
        self.assertEqual(python["failures"], {"컴파일 오류": 0, "실행 중단(시간 초과·비정상 종료)": 1,
                                              "사례 실패(값 불일치·사례 안의 예외)": 1, "형식": 0, "연산 제한": 0, "확인 불가": 1})
        self.assertIn("| m | 근거 없음 | java | 1/4 (25%) | 1/2 (50%) | 1 | 0 | 0 | 1 | 1 | 0 |",
                      matrix.markdown(summary, latest, conditions))

    def test_flow_changes_and_response_signals_are_shown_and_old_records_are_marked_unknown(self):
        signals = dict(requests=3, answered=3, doneReasonProvided=2, cutByLength=1, emptyContent=1, numCtxSpecified=0)
        records = prepared([
            run("java-a", self_check="diagnose", effectiveSelfCheck="guided", analysisFailures=["시간 초과"], responseSignals=signals),
            run("java-b", self_check="diagnose", effectiveSelfCheck="diagnose", analysisFailures=[], responseSignals=signals),
            run("java-c", self_check="diagnose")])
        summary, latest, conditions = matrix.summarize(records)
        self.assertEqual([change["taskId"] for change in summary["setup"]["flowChanged"]], ["java-a"])
        self.assertEqual((summary["setup"]["flowUnknown"], summary["setup"]["runsWithoutResponseSignals"]), (1, 1))
        text = matrix.markdown(summary, latest, conditions)
        self.assertIn("java-a · 시드 42 — 요청 diagnose, 실제 guided (사유: 시간 초과)", text)
        self.assertIn("기록이 없는 diagnose 실행 1회 — 확인 불가", text)
        self.assertIn("모델 요청 6개 중 응답 기록 6개: 서버가 종료 사유를 준 응답 4개, 그중 길이 제한으로 끝난 응답 2개, 빈 응답 2개.", text)
        self.assertIn("기록이 없는 실행 1회 — 잘린 응답이 있었는지 확인 불가", text)

        with tempfile.TemporaryDirectory() as temp:
            write = lambda payload: (Path(temp) / "model-requests.json").write_text(json.dumps(payload), encoding="utf-8")
            self.assertIsNone(matrix.response_signals(temp))                                    # 파일 없음
            write(dict(requests=[dict(purpose="answer-1", options=dict(seed=1))]))
            self.assertIsNone(matrix.response_signals(temp))                                    # 응답 기록 이전의 실행기
            write(dict(requests=[
                dict(numCtxSpecified=False, response=dict(doneReasonProvided=True, doneReason="length", emptyContent=False, evalCount=120)),
                dict(numCtxSpecified=False, response=dict(doneReasonProvided=False, doneReason=None, emptyContent=True)),
                dict(numCtxSpecified=False, error="timeout")]))
            self.assertEqual(matrix.response_signals(temp), dict(requests=3, answered=2, doneReasonProvided=1, cutByLength=1,
                                                                 emptyContent=1, outputTokens=120, numCtxSpecified=0))

    def test_summarize_only_can_write_outside_the_record_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            source, target = Path(temp) / "ninth", Path(temp) / "recount"
            source.mkdir()
            (source / "runs.jsonl").write_text(json.dumps(run("java-a")) + "\n", encoding="utf-8")
            script = [*module_command("evaluation.run_matrix"), "--summarize-only", "--out", str(source)]
            done = subprocess.run(script + ["--summary-out", str(target)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
            self.assertEqual(sorted(path.name for path in source.iterdir()), ["runs.jsonl"])
            self.assertEqual(sorted(path.name for path in target.iterdir()), ["summary.json", "summary.md"])
            self.assertIn("conditions.json 없음", (target / "summary.md").read_text(encoding="utf-8"))
            inside = subprocess.run(script + ["--summary-out", str(source / "x")], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertNotEqual(inside.returncode, 0)


class TaskDigestTest(unittest.TestCase):
    def test_a_task_version_with_more_cases_gets_a_different_digest_and_line_endings_do_not_matter(self):
        with tempfile.TemporaryDirectory() as root:
            for version, cases in (("a", b"1\tpublic\t[1]\t1\n"), ("b", b"1\tpublic\t[1]\t1\n2\tholdout\t[128]\t1\n"),
                                   ("c", b"1\tpublic\t[1]\t1\r\n")):
                folder = Path(root) / version / "java-sum"
                folder.mkdir(parents=True)
                (folder / "cases.tsv").write_bytes(cases)
                (folder / "task.md").write_bytes(b"x\n")
            digest = {v: matrix.task_digests(Path(root) / v, ["java-sum"])["java-sum"] for v in "abc"}
        self.assertNotEqual(digest["a"], digest["b"])
        self.assertEqual(digest["a"], digest["c"])


if __name__ == "__main__":
    unittest.main()
