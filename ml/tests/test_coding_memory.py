"""Memory flag, trace and resume tests. Neither Java nor an inference service runs here."""
import support  # noqa: F401
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from olca_ml.evaluation import run_matrix as matrix


class MemoryTest(unittest.TestCase):
    def test_input_tokens_distinguish_missing_from_zero(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "model-requests.json"
            for values, expected in [([3, 4], 7), ([3, None], None), ([0], 0)]:
                path.write_text(json.dumps({"requests": [
                    {"response": {"promptEvalCount": n}} for n in values]}))
                self.assertEqual(matrix.response_signals(temp, include_input=True)["inputTokens"], expected)
                self.assertNotIn("inputTokens", matrix.response_signals(temp))

    def test_resume_preserves_memory_and_baseline(self):
        matrix.check_memory_folder({}, {})
        on = dict(memorySha256="a", evidence="on")
        matrix.check_memory_folder(on, on)
        for previous in ({}, dict(on, memorySha256="b"), dict(on, evidence="both")):
            with self.assertRaises(SystemExit):
                matrix.check_memory_folder(previous, on)
        with self.assertRaises(SystemExit):
            matrix.check_memory_folder(on, {})

    def test_matrix_pairs_and_real_delivery(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            digest = matrix.hashlib.sha256((matrix.ROOT / "memory/coding.tsv").read_bytes()).hexdigest()
            calls = []

            def stub(cmd, **kwargs):
                calls.append(cmd)
                if "--memory" in cmd:
                    self.assertEqual(cmd[cmd.index("--memory-sha256") + 1], digest)
                    (out / "memory.json").write_text(json.dumps(dict(
                        sha256=digest, hits=[dict(id="example")], characters=12, lookupNanos=10)))
                data = dict(runDirectory=temp, runId="stub", status="FAIL_AFTER_RETRY", detail="", attempts=[])
                return SimpleNamespace(returncode=0, stdout=json.dumps(data).encode(), stderr=b"")

            args = ["run_matrix", "--memory", "both", "--models", "stub", "--out", temp,
                    "--classpath", "stub", "--tasks", "java-test", "--seeds", "201"]
            with patch.object(matrix.sys, "argv", args), patch.object(matrix, "check_bash"), \
                    patch.object(matrix, "task_ids", return_value=["java-test"]), \
                    patch.object(matrix, "task_digests", return_value={"java-test": "t"}), \
                    patch.object(matrix, "commit_conditions", return_value=("c", False)), \
                    patch.object(matrix, "model_conditions", return_value=({"stub": "m"}, "v")), \
                    patch.object(matrix.subprocess, "run", side_effect=stub):
                matrix.main()
                matrix.main()
            self.assertEqual(len(calls), 2)
            self.assertNotIn("--memory", calls[0])
            self.assertIn("--memory", calls[1])
            off, on = matrix.read_runs(out / "runs.jsonl")
            self.assertFalse(off["evidence"])
            self.assertTrue(on["evidence"])
            self.assertEqual(on["evidenceCount"], 1)
            self.assertEqual(on["memoryIds"], ["example"])
            self.assertEqual(on["memorySha256"], digest)

    def test_invalid_trace_is_not_a_model_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            args = SimpleNamespace(ollama_url="stub", runtime="docker", tasks_dir=temp, policy_version="2",
                                   fresh_model=True, temperature=0.8, run_timeout=5)
            reply = SimpleNamespace(returncode=0, stdout=json.dumps({"runDirectory": temp}).encode())
            (Path(temp) / "memory.json").write_text('{"sha256":"stale"}')
            with patch.object(matrix.subprocess, "run", return_value=reply):
                result = matrix.run_one(args, "cp", "stub", "java-test", 201, temp,
                                        dict(commit="c", models={"stub": "m"}, memorySha256="new"),
                                        "select3", evidence=True)
            self.assertEqual(result["status"], "RUN_ERROR")
