"""scripts/finetune의 GPU 없이 확인할 수 있는 부분을 시험한다.

  python3 -m unittest discover -s scripts/finetune -p "test_*.py"

학습과 생성 자체(torch, 양자화)는 여기서 시험하지 않는다. 과제는 시험 전용 이름만 쓴다.
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dataset = load("build-dataset")
train = load("train-lora")
serve = load("serve-hf")
compare = load("compare")
leak = load("leak-check")
batch = load("generate-batch")
replay = load("serve-replay")
sweep = load("sweep")


def write_run(root, run_id, task, status, outcomes, body="return 0;", evidence=0, injected=False, hardcoded=False,
              started="2026-12-01T00:00:00Z", model="m"):
    run = root / "coding-runs" / run_id
    for number, outcome in enumerate(outcomes, start=1):
        attempt = run / ("attempt-%d" % number)
        attempt.mkdir(parents=True)
        (attempt / "prompt.txt").write_text("[system]\n규칙 %s\n[user]\n과제 %s 시도 %d" % (task.split("-")[0], task, number),
                                            encoding="utf-8")
        (attempt / "body.txt").write_text((body if outcome == "PASSED" else "틀린 본문") + "\n", encoding="utf-8")
    (run / "result.json").write_text(json.dumps(dict(
        runId=run_id, taskId=task, status=status, containsInjectedAnswer=injected, evidenceCount=evidence, startedAt=started,
        attempts=[dict(attempt=number, outcome=outcome, hardcodingSuspected=hardcoded)
                  for number, outcome in enumerate(outcomes, start=1)])), encoding="utf-8")
    (run / "model-requests.json").write_text(json.dumps(dict(requests=[dict(model=model)])), encoding="utf-8")


class DatasetTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "source"

    def tearDown(self):
        self.temp.cleanup()

    def test_only_judged_passing_bodies_become_examples(self):
        write_run(self.root, "r1", "java-sum", "PASS_FIRST_TRY", ["PASSED"], body="return a;")
        write_run(self.root, "r2", "java-sum", "PASS_AFTER_FIX", ["TESTS_FAILED", "PASSED"], body="return b;")
        write_run(self.root, "r3", "java-sum", "FAIL_AFTER_RETRY", ["TESTS_FAILED", "TESTS_FAILED"])
        write_run(self.root, "r4", "java-sum", "PASS_FIRST_TRY", ["PASSED"], body="return injected;", injected=True)
        write_run(self.root, "r5", "java-sum", "PASS_FIRST_TRY", ["PASSED"], body="return table;", hardcoded=True)
        built = dataset.build([self.root], folds=2, split_seed=1, max_per_task=5)
        self.assertEqual(sorted(example["body"] for example in built["examples"]), ["return a;", "return b;"])
        fixed = next(example for example in built["examples"] if example["body"] == "return b;")
        self.assertEqual(fixed["user"], "과제 java-sum 시도 1")       # 고친 답도 1차 프롬프트와 짝짓는다
        self.assertEqual(fixed["system"], "규칙 java")
        self.assertEqual(fixed["sourceAttempt"], 2)
        self.assertEqual(built["skipped"], {"주입 답안이 섞인 실행": 1, "하드코딩 의심": 1})

    def test_evidence_prompt_is_not_used_and_bodies_are_capped_by_frequency(self):
        write_run(self.root, "r1", "java-sum", "PASS_FIRST_TRY", ["PASSED"], body="rare", evidence=2)
        built = dataset.build([self.root], folds=2, split_seed=1, max_per_task=5)
        self.assertEqual(built["examples"], [])               # 근거 없는 프롬프트가 없으면 예시를 만들지 않는다
        write_run(self.root, "r2", "java-sum", "PASS_FIRST_TRY", ["PASSED"], body="common")
        write_run(self.root, "r3", "java-sum", "PASS_FIRST_TRY", ["PASSED"], body="common")
        built = dataset.build([self.root], folds=2, split_seed=1, max_per_task=1)
        self.assertEqual([(example["body"], example["seenInRuns"]) for example in built["examples"]], [("common", 2)])

    def test_same_problem_in_two_languages_shares_a_fold(self):
        tasks = ["%s-%s" % (language, name) for name in ("sum", "max", "min", "count", "sort") for language in ("java", "python")]
        for index, task in enumerate(tasks):
            write_run(self.root, "r%d" % index, task, "PASS_FIRST_TRY", ["PASSED"])
        built = dataset.build([self.root], folds=3, split_seed=7, max_per_task=1)
        for name in ("sum", "max", "min", "count", "sort"):
            folds = {example["fold"] for example in built["examples"] if example["problem"] == name}
            self.assertEqual(len(folds), 1)
        self.assertEqual(built["foldOf"], dataset.build([self.root], 3, 7, 1)["foldOf"])
        self.assertEqual(sorted(set(built["foldOf"].values())), [0, 1, 2])

    def test_command_writes_files_and_fold_task_lists(self):
        for index, task in enumerate(["java-sum", "python-sum", "java-max"]):
            write_run(self.root, "r%d" % index, task, "PASS_FIRST_TRY", ["PASSED"])
        out = Path(self.temp.name) / "data"
        done = subprocess.run([sys.executable, str(HERE / "build-dataset.py"), "--sources", str(self.root), "--out", str(out),
                               "--folds", "2", "--tasks-dir", str(Path(self.temp.name) / "none")],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
        folds = json.loads((out / "folds.json").read_text(encoding="utf-8"))
        listed = [(out / ("fold-%d-tasks.txt" % fold)).read_text(encoding="utf-8").strip().split(",") for fold in range(2)]
        self.assertEqual(sorted(task for tasks in listed for task in tasks if task), ["java-max", "java-sum", "python-sum"])
        sum_fold = folds["problems"]["sum"]
        self.assertIn("java-sum", listed[sum_fold])
        self.assertIn("python-sum", listed[sum_fold])
        self.assertIn("| 묶음 | 문제 |", (out / "summary.md").read_text(encoding="utf-8"))


class FakeTokenizer:
    eos_token_id = 0

    def apply_chat_template(self, messages, add_generation_prompt, tokenize):
        return "".join("<%s>%s" % (message["role"], message["content"]) for message in messages) + "<assistant>"

    def __call__(self, text, add_special_tokens=False):
        return {"input_ids": [ord(char) for char in text]}


class TrainTest(unittest.TestCase):
    EXAMPLE = dict(taskId="java-sum", language="java", fold=1, system="s", user="u", body="return 1;")

    def test_held_out_fold_is_excluded(self):
        examples = [dict(self.EXAMPLE, fold=fold) for fold in (0, 1, 1, 2)]
        self.assertEqual([example["fold"] for example in train.training_examples(examples, 1)], [0, 2])

    def test_per_task_cap_keeps_the_first_examples_of_each_task(self):
        examples = [dict(self.EXAMPLE, taskId=task, fold=0, body=body)
                    for task, body in (("java-sum", "a"), ("java-sum", "b"), ("python-sum", "c"), ("java-sum", "d"))]
        kept = train.training_examples(examples, 1, max_per_task=2)
        self.assertEqual([example["body"] for example in kept], ["a", "b", "c"])
        self.assertEqual(4, len(train.training_examples(examples, 1)))

    def test_leak_control_keeps_every_fold(self):
        examples = [dict(self.EXAMPLE, fold=fold) for fold in (0, 1, 2)]
        self.assertEqual([example["fold"] for example in train.training_examples(examples, None)], [0, 1, 2])

    def test_command_needs_exactly_one_of_fold_and_leak_control(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "folds.json").write_text(json.dumps(dict(folds=2, problems={"sum": 0})), encoding="utf-8")
            (Path(root) / "examples.jsonl").write_text("", encoding="utf-8")
            base = [sys.executable, str(HERE / "train-lora.py"), "--data", root, "--base-model", "x", "--out", root + "/out"]
            for extra in ([], ["--fold", "0", "--leak-control"]):
                done = subprocess.run(base + extra, capture_output=True, text=True, encoding="utf-8")
                self.assertNotEqual(0, done.returncode)
                self.assertIn("하나만", done.stderr)

    def test_target_matches_the_answer_format_and_only_answer_is_learned(self):
        self.assertEqual(train.target_text(self.EXAMPLE), "```java\nreturn 1;\n```")
        input_ids, labels = train.encode(FakeTokenizer(), self.EXAMPLE, 200)
        prompt_length = len("<system>s<user>u<assistant>")
        self.assertEqual(labels[:prompt_length], [-100] * prompt_length)
        self.assertEqual(labels[prompt_length:], input_ids[prompt_length:])
        self.assertEqual(input_ids[-1], 0)                     # 끝 토큰까지 학습한다
        self.assertIsNone(train.encode(FakeTokenizer(), self.EXAMPLE, 10))


class LeakCheckTest(unittest.TestCase):
    def test_counts_first_answers_identical_to_a_training_example_without_writing_bodies(self):
        import hashlib
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            data, records = root / "data", root / "eval"
            data.mkdir()
            learned = "return 1;"
            (data / "examples.jsonl").write_text(json.dumps(dict(
                taskId="java-sum", bodySha256=hashlib.sha256(learned.encode("utf-8")).hexdigest())) + "\n", encoding="utf-8")
            runs = [dict(taskId="java-sum", model="lora-leak", runId="r1", status="PASS_FIRST_TRY", firstOutcome="PASSED"),
                    dict(taskId="python-sum", model="lora-leak", runId="r2", status="FAIL_AFTER_RETRY", firstOutcome="TESTS_FAILED"),
                    dict(taskId="java-max", model="lora-leak", runId="r3", status="FAIL_AFTER_RETRY", firstOutcome="FORMAT_ERROR")]
            records.mkdir()
            (records / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
            for run_id, body in (("r1", learned + "\n"), ("r2", learned + "\n")):   # r2: 같은 글자지만 다른 과제의 예시
                attempt = records / "coding-runs" / run_id / "attempt-1"
                attempt.mkdir(parents=True)
                (attempt / "body.txt").write_text(body, encoding="utf-8")
            out = root / "out"
            self.assertEqual(0, leak.main(["--data", str(data), "--records", str(records), "--out", str(out)]))
            report = json.loads((out / "leak-check.json").read_text(encoding="utf-8"))
            written = (out / "leak-check.json").read_text(encoding="utf-8") + (out / "leak-check.md").read_text(encoding="utf-8")
            self.assertEqual(2, leak.main(["--data", str(data), "--records", str(records), "--out", str(records / "x")]))
        self.assertEqual((1, 1, 1, 0, 1), (report["sameAsExample"], report["sameAsExampleFirstPassed"],
                                           report["different"], report["differentFirstPassed"], report["bodyMissing"]))
        self.assertNotIn(learned, written)


class BatchAndReplayTest(unittest.TestCase):
    """GPU 없이: 작업 고르기, 이어 만들기, 그리고 만든 응답을 실행기 요청에 그대로 돌려주는지."""

    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.data = Path(self.root.name) / "data"
        self.data.mkdir()
        rows = [dict(taskId="java-sum", system="규칙 java", user="과제 java-sum"),
                dict(taskId="java-sum", system="규칙 java", user="과제 java-sum"),
                dict(taskId="python-sum", system="규칙 python", user="과제 python-sum"),
                dict(taskId="java-max", system="규칙 java", user="과제 java-max")]
        (self.data / "examples.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        self.fold_of = {"sum": 0, "max": 1}
        self.calls = []

    def tearDown(self):
        self.root.cleanup()

    def generate(self, pairs):
        self.calls.append(pairs)
        return [("```java\n답 %s\n```" % user, {"done_reason": "stop", "eval_count": 3, "prompt_eval_count": 5})
                for _, user in pairs]

    def test_jobs_pick_their_tasks_and_finished_answers_are_not_generated_again(self):
        self.assertEqual(dict(name="a", adapter="x/y@z/adapter", fold=0), batch.parse_job("a=x/y@z/adapter@0"))
        self.assertEqual(dict(name="base", adapter=None, fold=None), batch.parse_job("base=@all"))
        for bad in ("base", "base=", "a=dir@one", "=dir@0"):
            with self.assertRaises(Exception):
                batch.parse_job(bad)
        prompts = batch.read_prompts(self.data)
        jobs = [batch.parse_job("base=@all"), batch.parse_job("lora-fold0=some/adapter@0")]
        out = Path(self.root.name) / "gen"
        models = batch.run_jobs(jobs, prompts, self.fold_of, out, lambda job: "d-" + job["name"], self.generate, 2)
        self.assertEqual((3, 3, 2, 2), (models["base"]["tasks"], models["base"]["generatedNow"],
                                        models["lora-fold0"]["tasks"], models["lora-fold0"]["generatedNow"]))
        rows = [json.loads(line) for line in (out / "responses.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual({("base", "java-max"), ("base", "java-sum"), ("base", "python-sum"),
                          ("lora-fold0", "java-sum"), ("lora-fold0", "python-sum")},
                         {(row["model"], row["taskId"]) for row in rows})
        self.assertTrue(all(len(pairs) <= 2 for pairs in self.calls))
        again = batch.run_jobs(jobs, prompts, self.fold_of, out, lambda job: "d-" + job["name"], self.generate, 2)
        self.assertEqual((0, 0), (again["base"]["generatedNow"], again["lora-fold0"]["generatedNow"]))
        self.assertEqual(5, len((out / "responses.jsonl").read_text(encoding="utf-8").splitlines()))

    def test_replay_returns_the_stored_first_answer_and_marks_everything_else(self):
        prompts = batch.read_prompts(self.data)
        out = Path(self.root.name) / "gen"
        batch.run_jobs([batch.parse_job("base=@all")], prompts, self.fold_of, out, lambda job: "d0", self.generate, 1)
        (out / "generation.json").write_text(json.dumps(dict(version="olca-hf-server-2;do_sample=False")), encoding="utf-8")
        digests, responses, version = replay.load([out])
        self.assertTrue(version.endswith(";replay-first-answer-only"))
        server = replay.build_server(0, digests, responses, version)
        url = "http://127.0.0.1:%d" % server.server_address[1]
        threading.Thread(target=server.serve_forever, daemon=True).start()

        def chat(model, system, user, temperature=0):
            request = urllib.request.Request(url + "/api/chat", method="POST", data=json.dumps(dict(
                model=model, stream=False, options=dict(temperature=temperature, seed=101, num_predict=1024),
                messages=[dict(role="system", content=system), dict(role="user", content=user)])).encode("utf-8"))
            with urllib.request.urlopen(request) as response:
                return json.loads(response.read().decode("utf-8"))

        try:
            answer = chat("base", "규칙 java", "과제 java-sum")
            self.assertEqual("```java\n답 과제 java-sum\n```", answer["message"]["content"])
            self.assertEqual(("stop", 3), (answer["done_reason"], answer["eval_count"]))
            retry = chat("base", "규칙 java", "과제 java-sum\n\n[이전 답안] …")
            self.assertEqual(replay.MISSING, retry["message"]["content"])
            self.assertNotIn("```", replay.MISSING)
            with self.assertRaises(urllib.error.HTTPError) as refused:
                chat("base", "규칙 java", "과제 java-sum", temperature=0.8)
            self.assertEqual(400, refused.exception.code)
            with self.assertRaises(urllib.error.HTTPError) as unknown:
                chat("lora-fold0", "규칙 java", "과제 java-sum")
            self.assertEqual(404, unknown.exception.code)
            with urllib.request.urlopen(url + "/replay/stats") as response:
                stats = json.loads(response.read().decode("utf-8"))
            with urllib.request.urlopen(url + "/api/tags") as response:
                tags = json.loads(response.read().decode("utf-8"))
        finally:
            server.shutdown()
            server.server_close()
        self.assertEqual(({"base": 1}, {"base": 1}), (stats["served"], stats["missing"]))
        self.assertEqual([{"name": "base", "model": "base", "digest": "d0"}], tags["models"])


class SweepTest(unittest.TestCase):
    def test_set_names_become_training_options_and_model_names(self):
        one = sweep.parse_set("r4-lr5e-05-pt1")
        self.assertEqual((4, 8, 5e-05, 1), (one["rank"], one["alpha"], one["learningRate"], one["maxPerTask"]))
        for bad in ("r0-lr1e-4-pt1", "r4-pt1", "x"):
            with self.assertRaises(Exception):
                sweep.parse_set(bad)
        args = sweep.argparse.Namespace(data="D", base_model="M", root="R", seed=1, memory_cap_gib=10.0, batch_size=10)
        command = sweep.train_command(args, one, 2)
        for flag, value in (("--rank", "4"), ("--alpha", "8"), ("--learning-rate", "5e-05"), ("--max-per-task", "1"),
                            ("--fold", "2"), ("--out", str(Path("R") / "r4-lr5e-05-pt1" / "fold-2"))):
            self.assertEqual(value, command[command.index(flag) + 1])
        self.assertIn("--save-each-epoch", command)
        jobs = sweep.fold_jobs(args, one, 2)
        self.assertEqual(3, len(jobs))
        parsed = batch.parse_job(jobs[1])
        self.assertEqual(("r4-lr5e-05-pt1-e2-fold2", 2), (parsed["name"], parsed["fold"]))
        self.assertTrue(parsed["adapter"].endswith("adapter-epoch-2"))

    def test_dry_run_starts_nothing_and_a_passed_deadline_starts_nothing(self):
        with tempfile.TemporaryDirectory() as root:
            common = ["--data", "D", "--base-model", "M", "--root", root + "/sweep", "--sets", "r16-lr2e-4-pt3"]
            self.assertEqual(0, sweep.main(common + ["--dry-run"]))
            self.assertFalse((Path(root) / "sweep").exists())
            self.assertEqual(0, sweep.main(common + ["--deadline-minutes", "-1"]))
            status = json.loads((Path(root) / "sweep" / "sweep-status.json").read_text(encoding="utf-8"))["steps"]
        self.assertEqual({"기한이 지나 시작하지 않음"}, set(status.values()))


class JudgeSweepTest(unittest.TestCase):
    def test_report_reads_first_outcomes_only_and_pairs_single_axis(self):
        judge = load("judge-sweep")
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            tasks = root / "tasks"
            for task in ("java-a", "python-a", "java-b", "python-b"):
                (tasks / task).mkdir(parents=True)
                (tasks / task / "task.properties").write_text("", encoding="utf-8")
            (root / "folds.json").write_text(json.dumps({"problems": {"a": 0, "b": 1}}), encoding="utf-8")
            first = {"base": "PF PP", "r16-lr2e-4-pt3-e1": "PP FF", "r16-lr2e-4-pt3-e2": "PP PP", "r4-lr2e-4-pt3-e2": "FF"}
            for name, folds in first.items():
                models = {}
                for fold, marks in enumerate(folds.split()):
                    model = "%s-fold%d" % (name, fold)
                    models[model] = {"fold": fold}
                    runs = root / "out" / "runs" / model
                    runs.mkdir(parents=True)
                    (runs / "runs.jsonl").write_text("".join(json.dumps({
                        "taskId": task, "status": "PASS_FIRST_TRY" if mark == "P" else "FAIL_AFTER_RETRY",
                        "firstOutcome": "PASSED" if mark == "P" else "TESTS_FAILED"}) + "\n"
                        for task, mark in zip(("java-" + "ab"[fold], "python-" + "ab"[fold]), marks)), encoding="utf-8")
                gen = root / "sweep" / name.split("-e")[0] / "gen"
                gen.mkdir(parents=True, exist_ok=True)
                path = gen / "generation.json"
                old = json.loads(path.read_text(encoding="utf-8"))["models"] if path.is_file() else {}
                path.write_text(json.dumps({"models": {**old, **models}}), encoding="utf-8")
            code = judge.main(["--root", str(root / "sweep"), "--folds", str(root / "folds.json"), "--out", str(root / "out"),
                               "--tasks-dir", str(tasks), "--report-only"])
            self.assertEqual(0, code)
            report = json.loads((root / "out" / "sweep-judge.json").read_text(encoding="utf-8"))
            combos = {(c["set"], c["epoch"]): c for c in report["combos"]}
            self.assertEqual(3, combos[("base", None)]["firstPass"])
            self.assertEqual((2, 3, ["python-a"], ["java-b", "python-b"]), tuple(
                combos[("r16-lr2e-4-pt3", 1)][k] for k in ("firstPass", "baseFirstPassOnSameTasks", "gainedOverBase", "lostFromBase")))
            partial = combos[("r4-lr2e-4-pt3", 2)]
            self.assertEqual((False, 0, 1), (partial["complete"], partial["firstPass"], partial["baseFirstPassOnSameTasks"]))
            self.assertEqual([{"others": {"rank": 16, "learningRate": "2e-4", "perTask": 3},
                               "firstPassByLevel": {"1": 2, "2": 4}}], report["pairsByAxis"]["epoch"])
            self.assertEqual([], report["pairsByAxis"]["rank"])        # 일부 조합은 쌍에 넣지 않는다
            self.assertEqual([], report["tasksNeverFirstPassedAnywhere"])


class TrainRecordTest(unittest.TestCase):
    def test_order_fingerprint_changes_with_the_order_and_adapter_file_is_found(self):
        encoded = [([1, 2], [1, 2]), ([3], [3]), ([4, 5], [4, 5])]
        self.assertEqual(train.order_digest([0, 1, 2], encoded), train.order_digest([0, 1, 2], encoded))
        self.assertNotEqual(train.order_digest([0, 1, 2], encoded), train.order_digest([2, 1, 0], encoded))
        with tempfile.TemporaryDirectory() as root:
            self.assertIsNone(train.adapter_file(root))
            (Path(root) / "adapter_model.safetensors").write_bytes(b"abc")
            self.assertEqual("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
                             train.file_digest(train.adapter_file(root)))


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.calls = []

        def generate(model, messages, max_new_tokens):
            self.calls.append((model, messages, max_new_tokens))
            if messages[-1]["content"] == "boom":
                raise RuntimeError("메모리 부족")
            return "```java\nreturn 1;\n```"

        self.server = serve.build_server(0, {"base": "d0", "lora-fold0": "d1"}, generate)
        self.url = "http://127.0.0.1:%d" % self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def get(self, path):
        with urllib.request.urlopen(self.url + path, timeout=5) as response:
            return json.loads(response.read().decode("utf-8"))

    def post(self, payload):
        request = urllib.request.Request(self.url + "/api/chat", data=json.dumps(payload).encode("utf-8"),
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            return error.code, json.loads(error.read().decode("utf-8"))

    def test_answers_the_requests_the_runner_sends(self):
        self.assertEqual(self.get("/api/tags")["models"][1], {"name": "lora-fold0", "model": "lora-fold0", "digest": "d1"})
        self.assertTrue(self.get("/api/version")["version"])
        self.assertEqual(self.get("/api/ps"), {"models": []})
        messages = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]
        status, body = self.post({"model": "lora-fold0", "stream": False, "messages": messages,
                                  "options": {"temperature": 0.0, "seed": 42, "num_predict": 1024}})
        self.assertEqual(status, 200)
        self.assertEqual(body["message"]["content"], "```java\nreturn 1;\n```")
        self.assertEqual(self.calls, [("lora-fold0", messages, 1024)])

    def test_reports_generation_settings_and_how_each_answer_ended(self):
        def generate(model, messages, max_new_tokens):
            return "x", serve.finish_info([5, 6, 7], max_new_tokens, {2}, 11)

        server = serve.build_server(0, {"base": "d0"}, generate, generation={"do_sample": False, "repetition_penalty": 1.0})
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            url = "http://127.0.0.1:%d" % server.server_address[1]
            with urllib.request.urlopen(url + "/api/version", timeout=5) as response:
                version = json.loads(response.read().decode("utf-8"))
            self.assertEqual("olca-hf-server-2;do_sample=False;repetition_penalty=1.0", version["version"])
            self.assertEqual(1.0, version["generation"]["repetition_penalty"])
            request = urllib.request.Request(url + "/api/chat", headers={"Content-Type": "application/json"},
                                             data=json.dumps({"model": "base", "messages": [{"role": "user", "content": "u"}],
                                                              "options": {"num_predict": 3}}).encode("utf-8"))
            with urllib.request.urlopen(request, timeout=5) as response:
                body = json.loads(response.read().decode("utf-8"))
            self.assertEqual(("length", 3, 11), (body["done_reason"], body["eval_count"], body["prompt_eval_count"]))
        finally:
            server.shutdown()
            server.server_close()

    def test_an_answer_that_ends_with_the_stop_token_is_not_cut_even_at_the_limit(self):
        self.assertEqual("stop", serve.finish_info([5, 6, 2], 3, {2}, 1)["done_reason"])
        self.assertEqual("stop", serve.finish_info([5, 6], 3, {2}, 1)["done_reason"])
        self.assertEqual("length", serve.finish_info([5, 6, 7], 3, {2}, 1)["done_reason"])

    def test_unload_request_does_not_generate(self):
        status, _ = self.post({"model": "base", "messages": [], "keep_alive": 0})
        self.assertEqual(status, 200)
        self.assertEqual(self.calls, [])

    def test_rejects_what_it_cannot_honor(self):
        message = [{"role": "user", "content": "u"}]
        self.assertEqual(self.post({"model": "other", "messages": message})[0], 404)
        self.assertEqual(self.post({"model": "base", "messages": message, "options": {"temperature": 0.7}})[0], 400)
        self.assertEqual(self.post({"model": "base", "messages": message, "stream": True})[0], 400)
        status, body = self.post({"model": "base", "messages": [{"role": "user", "content": "boom"}]})
        self.assertEqual(status, 500)
        self.assertIn("메모리 부족", body["error"])


class CompareTest(unittest.TestCase):
    @staticmethod
    def run_of(model, task, status):
        return dict(model=model, taskId=task, status=status, evidence=False, selfCheck=False, seed=42)

    def test_pairs_by_condition_and_drops_runs_that_saw_the_problem(self):
        fold_of = {"sum": 0, "max": 1, "min": 1}
        base = [self.run_of("base", "java-sum", "FAIL_AFTER_RETRY"), self.run_of("base", "python-sum", "PASS_FIRST_TRY"),
                self.run_of("base", "java-max", "PASS_FIRST_TRY"), self.run_of("base", "java-min", "ENV_UNVERIFIABLE")]
        tuned = [self.run_of("lora-fold0", "java-sum", "PASS_AFTER_FIX"), self.run_of("lora-fold0", "python-sum", "PASS_FIRST_TRY"),
                 self.run_of("lora-fold0", "java-max", "PASS_FIRST_TRY"),      # max는 묶음 1 → 답을 본 실행
                 self.run_of("lora-fold1", "java-min", "PASS_FIRST_TRY"), self.run_of("other", "java-max", "PASS_FIRST_TRY")]
        result = compare.compare(base, tuned, fold_of, "base", "lora-fold")
        self.assertEqual(len(result["pairs"]), 2)
        self.assertEqual(len(result["leaked"]), 1)
        self.assertEqual(len(result["unknown"]), 1)
        self.assertEqual(len(result["notCounted"]), 1)
        self.assertEqual(len(result["unpaired"]), 1)           # java-max는 기반 쪽에만 남는다
        self.assertEqual(result["final"], dict(base=1, tuned=2, onlyBase=0, onlyTuned=1, p=1.0))
        self.assertEqual(result["first"]["tuned"], 1)
        text = compare.markdown(result, "base", "lora-fold")
        self.assertIn("| 최종 통과 | 1/2 | 2/2 | 1 | 0 | 1.000 |", text)
        self.assertIn("| java-sum | 없음 | 기존 | 42 | 실패 | 수정 후 통과 | lora-fold0 |", text)
        self.assertIn("답을 본 실행", text)

    def test_eval_runs_are_checked_against_the_adapter_file_of_their_fold(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for fold, content in ((0, b"weights-0"), (1, b"weights-1")):
                (root / ("fold-%d" % fold) / "adapter").mkdir(parents=True)
                (root / ("fold-%d" % fold) / "adapter" / "adapter_model.safetensors").write_bytes(content)
            digest = lambda content: __import__("hashlib").sha256(content).hexdigest()
            fold_of = {"sum": 0, "max": 1, "min": 2}
            more = dict(commit="c", runtime="docker", freshModel=True, temperature=0)
            base = [dict(self.run_of("base", task, "PASS_FIRST_TRY"), **more) for task in ("java-sum", "java-max", "python-max", "java-min")]
            tuned = [dict(self.run_of("lora-fold0", "java-sum", "PASS_FIRST_TRY"), modelDigest=digest(b"weights-0"), **more),
                     # 이름은 묶음 1인데 실제로는 묶음 0의 어댑터로 돌았다: 이름만 보는 검사는 통과시킨다.
                     dict(self.run_of("lora-fold1", "java-max", "PASS_FIRST_TRY"), modelDigest=digest(b"weights-0"), **more),
                     dict(self.run_of("lora-fold1", "python-max", "PASS_FIRST_TRY"), **more),
                     dict(self.run_of("lora-fold2", "java-min", "PASS_FIRST_TRY"), modelDigest="x", **dict(more, commit="other"))]
            result = compare.compare(base, tuned, fold_of, "base", "lora-fold")
            self.assertEqual((len(result["pairs"]), len(result["leaked"])), (4, 0))
            check = compare.verify(result, "lora-fold", str(root))
            self.assertEqual(check["matched"], 1)
            self.assertEqual([run["taskId"] for run, _ in check["mismatched"]], ["java-max"])
            self.assertEqual(sorted(why for _, why in check["unverifiable"]),
                             ["묶음 2의 어댑터 파일이 없음", "평가 기록에 모델 digest가 없음"])
            self.assertEqual(check["conditions"], ["커밋: 학습 전 c / 학습 후 c, other"])
            text = "\n".join(compare.verification_lines(check))
            self.assertIn("일치 1, 불일치 1, 확인 불가 2", text)
            self.assertIn("결론의 근거로 쓰면 안 됩니다", text)
            # 학습 폴더를 주지 않으면 맞다고도 틀리다고도 하지 않는다.
            none = compare.verify(result, "lora-fold", "")
            self.assertEqual((none["matched"], len(none["mismatched"]), len(none["unverifiable"])), (0, 0, 4))

    def test_adapter_digest_falls_back_to_the_training_record(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "fold-0" / "adapter").mkdir(parents=True)
            (Path(root) / "fold-0" / "adapter" / "adapter_model.safetensors").write_bytes(b"abc")
            (Path(root) / "fold-0" / "train.json").write_text(json.dumps({"adapterSha256": "from-record"}), encoding="utf-8")
            (Path(root) / "fold-1").mkdir()
            (Path(root) / "fold-1" / "train.json").write_text(json.dumps({"adapterSha256": "from-record"}), encoding="utf-8")
            found = compare.adapter_digests(root, [0, 1, 2])
        self.assertTrue(found[0].startswith("ba7816bf"))
        self.assertEqual("from-record", found[1])
        self.assertIsNone(found[2])

    def test_sign_test(self):
        self.assertIsNone(compare.sign_test(0, 0))
        self.assertAlmostEqual(compare.sign_test(5, 0), 0.0625)
        self.assertAlmostEqual(compare.sign_test(3, 3), 1.0)


if __name__ == "__main__":
    unittest.main()
