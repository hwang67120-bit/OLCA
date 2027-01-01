"""저장 형식과 조건별 분리의 회귀 시험. 모델이나 판정기는 호출하지 않는다."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import support  # noqa: F401
from olca_ml.analysis import (blocked_reasons, compare_repeats, select_flow_report,
                              temperature_compare, time_breakdown, unsolved_tasks)
from olca_ml.data import build_dataset, build_repair_dataset
from olca_ml.evaluation import run_matrix as matrix


class OrchestrationTest(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.source = Path(root.name) / "records"
        self.source.mkdir()
        self.out = Path(root.name) / "report"

    def record(self, name, memory, status="PASS_FIRST_TRY", **extra):
        row = dict(runId=name, taskId="java-" + name, model="stub", selfCheck="select3",
                   evidence=memory, seed=201, temperature=0.8, status=status, seconds=1,
                   firstOutcome="PASSED", runtime="docker", attempts=1, outcomes=["PASSED"])
        row.update(extra)
        with (self.source / "runs.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        return row

    def test_paths_are_exhaustive_and_hidden_failures_stay_separate(self):
        self.record("a", False, "PASS_SELECTED", sentSeeds=[201, 202], attempts=2)
        self.record("b", False, "FAIL_AFTER_RETRY", lastPublicFailed=1)
        self.record("c", False, "FAIL_AFTER_RETRY", lastPublicFailed=0, lastHoldoutFailed=1)
        summary, _, _ = matrix.summarize(matrix.read_runs(self.source / "runs.jsonl"))
        paths = summary["conditions"][0]["paths"]
        self.assertEqual(sum(paths.values()), 3)
        for label in ("후보 선택 후 통과", "후보 선택 실패", "공개 사례만 통과"):
            self.assertEqual(paths[label], 1)
        self.assertEqual(summary["setup"]["seedMismatches"], 0)

    def test_seeds_preserve_order_and_repetition(self):
        path = self.source / "model-requests.json"
        path.write_text(json.dumps({"requests": [{"options": {"seed": s}} for s in (202, 201, 201)]}))
        self.assertEqual(matrix.sent_seeds(self.source), [202, 201, 201])
        run = dict(seed=201, attempts=3, selfCheck="select3", orderedSeeds=True)
        self.assertFalse(matrix.seed_mismatch(dict(run, sentSeeds=[201, 202, 203])))
        for sent in ([201, 203, 202], [201, 202], [201, 201, 203]):
            self.assertTrue(matrix.seed_mismatch(dict(run, sentSeeds=sent)))
        run.update(selfCheck="retry2")
        self.assertFalse(matrix.seed_mismatch(dict(run, sentSeeds=[201, 201, 201])))
        self.assertFalse(matrix.seed_mismatch(dict(run, sentSeeds=[201], orderedSeeds=False)))

    def test_training_collectors_check_legacy_traces_and_index(self):
        for name in ("plain", "trace", "broken", "index", "current"):
            folder = self.source / "coding-runs" / name
            (folder / "attempt-1").mkdir(parents=True)
            (folder / "attempt-1/prompt.txt").write_text("[system]\ns\n[user]\nu", encoding="utf-8")
            result = {"taskId": "java-sum", "status": "FAIL_AFTER_RETRY", "startedAt": name}
            if name == "trace":
                (folder / "memory.json").write_text('{"hits":[{"id":"hint"}]}')
            if name == "broken":
                (folder / "memory.json").write_text("{")
            if name == "index":
                self.record(name, True, evidenceCount=1)
            if name == "current":
                result.update(memoryEnabled=True, evidenceCount=1)
            (folder / "result.json").write_text(json.dumps(result))
        for module in (build_dataset, build_repair_dataset):
            prompts, _, _ = module.collect([self.source])
            self.assertEqual(prompts["java-sum"], [("plain", "s", "u")])

    def test_reports_separate_conditions_even_if_no_note_matched(self):
        self.record("a", False)
        self.record("b", True, taskId="java-a", evidenceCount=0)
        self.record("c", True, evidenceCount=1)
        for module, name in ((select_flow_report, "select-flow"), (time_breakdown, "time"),
                             (unsolved_tasks, "unsolved"), (blocked_reasons, "blocked"),
                             (temperature_compare, "temperature-compare")):
            folder = str(self.source)
            if module == temperature_compare:
                folder = "t=" + folder
            args = ["--runs", folder, "--out", str(self.out)]
            if module not in (select_flow_report, time_breakdown):
                args += ["--flow", "select3"]
            with self.subTest(module=name), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(module.main(args), 0)
                result = self.out / (name + ".json")
                report = json.loads(result.read_text(encoding="utf-8"))
                self.assertEqual((report["runs"], report["memoryOn"]["runs"]), (1, 2))
                self.assertEqual(module.main(args + ["--memory", "on"]), 0)
                self.assertEqual(json.loads(result.read_text(encoding="utf-8")), report["memoryOn"])

    def test_matrix_rejects_disagreeing_java_metadata(self):
        args = SimpleNamespace(ollama_url="stub", runtime="docker", tasks_dir="tasks", policy_version="2",
                               fresh_model=True, temperature=0.8, run_timeout=5)
        trace = dict(sha256="expected", hits=[], characters=0, lookupNanos=0)
        (self.source / "memory.json").write_text(json.dumps(trace))
        base = dict(runDirectory=str(self.source), runId="stub", status="FAIL_AFTER_RETRY", detail="",
                    attempts=[], selfCheckMode="select3", memoryEnabled=True, evidenceCount=0)
        for changed in ({}, {"selfCheckMode": "retry2"}, {"memoryEnabled": False}, {"evidenceCount": 1}):
            response = SimpleNamespace(returncode=0, stdout=json.dumps({**base, **changed}).encode())
            with self.subTest(changed=changed), patch.object(matrix.subprocess, "run", return_value=response):
                row = matrix.run_one(args, "cp", "stub", "java-sum", 201, self.source,
                                     dict(commit="c", models={"stub": "m"}, memorySha256="expected"),
                                     "select3", evidence=True)
                self.assertEqual(row["status"], "RUN_ERROR" if changed else "FAIL_AFTER_RETRY")

    def test_preflight_respects_declared_server_limits(self):
        tags = {"models": [{"name": "stub", "digest": "d"}]}
        limited = {"version": "v", "olcaLimits": {"stream": False, "temperature": 0}}
        for options in ({"live": True}, {"temperature": 0.8}):
            with patch.object(matrix, "fetch_json", side_effect=[tags, limited]), self.assertRaises(SystemExit):
                matrix.model_conditions("stub", ["stub"], **options)
        with patch.object(matrix, "fetch_json", side_effect=[tags, limited]):
            self.assertEqual(matrix.model_conditions("stub", ["stub"]), ({"stub": "d"}, "v"))
        with patch.object(matrix, "fetch_json", side_effect=[tags, {"version": "ollama"}]):
            self.assertEqual(matrix.model_conditions("stub", ["stub"], live=True, temperature=0.8),
                             ({"stub": "d"}, "ollama"))

    def test_comparison_detects_memory_and_stream_changes(self):
        diff = compare_repeats.setup_differences(dict(memorySha256="a", liveStream=False),
                                                 dict(memorySha256="b", liveStream=True))
        self.assertEqual({item["field"] for item in diff}, {"memorySha256", "liveStream"})
