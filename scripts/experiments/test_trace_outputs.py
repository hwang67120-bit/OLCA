"""trace-outputs.py 시험. 가짜 모델 서버를 띄워 문항 만들기, 요청 내용, 분류, 집계를 확인한다.

  python3 -m unittest discover -s scripts/experiments -p "test_*.py"
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("trace_outputs", HERE / "trace-outputs.py")
trace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trace)


def case(name, visibility, given, expected, actual, error=None, mutated=False):
    return dict(name=name, visibility=visibility, input=given, expected=expected, actual=actual, error=error,
                inputMutated=mutated, passed=error is None and not mutated and actual == expected)


def write_run(root, run_id, task, attempts, model="m1", injected=False):
    """attempts: [(outcome, body, cases)]"""
    run = root / "coding-runs" / run_id
    for number, (outcome, body, cases) in enumerate(attempts, start=1):
        (run / ("attempt-%d" % number) / "judge").mkdir(parents=True)
        (run / ("attempt-%d" % number) / "body.txt").write_text(body + "\n", encoding="utf-8")
        (run / ("attempt-%d" % number) / "judge" / "judge-result.json").write_text(json.dumps(dict(cases=cases)), encoding="utf-8")
    (run / "result.json").write_text(json.dumps(dict(runId=run_id, taskId=task, containsInjectedAnswer=injected, attempts=[
        dict(attempt=number, outcome=outcome) for number, (outcome, _, _) in enumerate(attempts, start=1)])), encoding="utf-8")
    (run / "model-requests.json").write_text(json.dumps(dict(requests=[dict(model=model)])), encoding="utf-8")


class TraceOutputsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "tasks" / "java-sum").mkdir(parents=True)
        (self.root / "tasks" / "java-sum" / "task.properties").write_text(
            "language=java\nsignature=public static int sum(List<Integer> input)\n", encoding="utf-8")
        wrong = [case("공개 1", "public", "[]", "0", "0"), case("공개 2", "public", "[1, 2]", "3", "2"),
                 case("공개 3", "public", "[4]", "4", "1"), case("공개 4", "public", "[9]", "9", None, error="boom"),
                 case("비공개 1", "holdout", "[7, 7]", "14", "2")]
        right = [case("공개 1", "public", "[]", "0", "0"), case("공개 2", "public", "[1, 2]", "3", "3"),
                 case("공개 3", "public", "[4]", "4", "4"), case("비공개 1", "holdout", "[7, 7]", "14", "14")]
        source = self.root / "source"
        write_run(source, "r1", "java-sum", [("TESTS_FAILED", "return input.size();", wrong), ("PASSED", "return total;", right)])
        write_run(source, "r2", "java-sum", [("TESTS_FAILED", "return 1;", wrong)], model="m2", injected=True)
        write_run(source, "r3", "java-sum", [("FORMAT_ERROR", "x", [])])
        self.out = self.root / "out"
        self.requests = []
        test = self

        class Handler(BaseHTTPRequestHandler):
            def reply(self, payload):
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                self.reply({"/api/tags": {"models": [{"name": "m1", "digest": "d1"}, {"name": "m2:latest", "digest": "d2"}]},
                            "/api/version": {"version": "test"}, "/api/ps": {"models": []}}[self.path])

            def do_POST(self):
                request = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
                test.requests.append(request)
                if not request["messages"]:
                    return self.reply({"done": True})
                user = request["messages"][1]["content"]
                if request["model"] == "m2":
                    text = "설명만 합니다."
                elif "return total;" in user:
                    text = "더하면 됩니다.\n반환값: 3"
                elif "[1, 2]" in user:
                    text = "합을 구하는 코드입니다.\n반환값: 3"                 # 기대값을 답한다
                else:
                    text = "반환값: 4\n다시 보면 크기입니다.\n**반환값: 0**"   # 마지막 줄을 쓴다
                self.reply({"message": {"role": "assistant", "content": text}})

            def log_message(self, *_):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d" % self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.temp.cleanup()

    def command(self, *arguments):
        done = subprocess.run([sys.executable, str(HERE / "trace-outputs.py")] + list(arguments),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return done.returncode, done.stdout.decode("utf-8", "replace") + done.stderr.decode("utf-8", "replace")

    def test_build_run_summary(self):
        code, text = self.command("build", "--sources", str(self.root / "source"), "--out", str(self.out),
                                  "--tasks-dir", str(self.root / "tasks"))
        self.assertEqual(code, 0, text)
        items = trace.read_jsonl(self.out / "items.jsonl")
        by_kind = {item["kind"]: item for item in items}
        self.assertEqual(sorted(by_kind), ["pass", "wrong-bug", "wrong-ok"])       # 주입 답안이 섞인 실행은 쓰지 않는다
        bug = by_kind["wrong-bug"]
        self.assertEqual((bug["body"], bug["input"], bug["actual"], bug["expected"], bug["authorModel"], bug["attempt"]),
                         ("return input.size();", "[4]", "1", "4", "m1", 1))      # 입력이 가장 짧은 공개 실패
        self.assertEqual((by_kind["wrong-ok"]["input"], by_kind["wrong-ok"]["actual"]), ("[]", "0"))
        self.assertEqual((by_kind["pass"]["body"], by_kind["pass"]["input"], by_kind["pass"]["actual"]), ("return total;", "[4]", "4"))
        self.assertNotIn("[7, 7]", (self.out / "items.jsonl").read_text(encoding="utf-8"))   # 비공개 입력은 문항에 없다
        self.assertNotIn("[9]", (self.out / "items.jsonl").read_text(encoding="utf-8"))      # 예외가 난 사례도 없다

        code, text = self.command("run", "--out", str(self.out), "--models", "m1,m2", "--ollama-url", self.url, "--fresh-model")
        self.assertEqual(code, 0, text)
        asked = [request for request in self.requests if request["messages"]]
        self.assertEqual(len(asked), 6)
        self.assertEqual(len(self.requests), 12)                                    # 요청마다 그 앞에 모델을 내린다
        prompt = next(request["messages"][1]["content"] for request in asked if "return input.size();" in request["messages"][1]["content"]
                      and "[4]" in request["messages"][1]["content"])
        self.assertIn("[선언]\npublic static int sum(List<Integer> input)", prompt)
        self.assertNotIn("기대", prompt)
        self.assertEqual(asked[0]["options"], {"temperature": 0, "seed": 42, "num_predict": 768})
        answers = {(row["model"], row["itemId"]): row for row in trace.read_jsonl(self.out / "answers.jsonl")}
        self.assertEqual(answers[("m1", bug["itemId"])]["class"], "other")           # 마지막 '반환값:' 줄(0)을 읽는다. 실제값은 1
        self.assertEqual(answers[("m1", bug["itemId"])]["answer"], "0")
        self.assertEqual(answers[("m1", by_kind["wrong-ok"]["itemId"])]["class"], "actual")
        self.assertEqual(answers[("m2", bug["itemId"])]["class"], "none")

        before = len(self.requests)
        code, text = self.command("run", "--out", str(self.out), "--models", "m1,m2", "--ollama-url", self.url, "--fresh-model")
        self.assertEqual((code, len(self.requests)), (0, before), text)             # 끝난 것은 다시 보내지 않는다
        code, text = self.command("run", "--out", str(self.out), "--models", "m1", "--ollama-url", self.url, "--seed", "7")
        self.assertNotEqual(code, 0)
        self.assertIn("조건이 다릅니다", text)
        code, text = self.command("build", "--sources", str(self.root / "source"), "--out", str(self.out))
        self.assertNotEqual(code, 0)                                                # 답을 받은 뒤에는 문항을 바꾸지 못한다

        code, text = self.command("summary", "--out", str(self.out))
        self.assertEqual(code, 0, text)
        self.assertIn("| 틀린 본문 · 틀린 값이 나온 입력 | 1 | 0 (0%) | 0 (0%) | 1 (100%) | 0 (0%) | 0 |", text)
        self.assertIn("| 통과한 본문 | 1 | 0 (0%) | 0 (0%) | 1 (100%) | 0 (0%) | 0 |", text)   # 실제값 4인데 3이라고 답했다
        self.assertIn("| 틀린 값이 나온 입력 · 자기가 쓴 본문 | 1 |", text)
        self.assertIn("| 틀린 본문 · 틀린 값이 나온 입력 | 1 | 0 (0%) | 0 (0%) | 0 (0%) | 1 (100%) | 0 |", text)  # m2
        self.assertIn("짝지은 1쌍: 둘 다 맞힘 0, 통과한 본문만 맞힘 0, 틀린 본문만 맞힘 0, 둘 다 못 맞힘 1.", text)

    def test_classification_and_normalization(self):
        item = dict(actual="[1, 2]", expected="[3]")
        self.assertEqual(trace.classify(item, "과정…\n반환값: [1,2]"), "actual")
        self.assertEqual(trace.classify(item, "반환값: `[3]`"), "expected")
        self.assertEqual(trace.classify(item, "반환값: [2, 1]"), "other")
        self.assertEqual(trace.classify(item, "[1, 2]"), "none")
        self.assertEqual(trace.classify(dict(actual="true", expected="false"), "반환값: True"), "actual")
        self.assertEqual(trace.classify(dict(actual="null", expected="1"), "반환값: None"), "actual")
        self.assertIn("인자를 순서대로", trace.user_prompt(dict(signature="s", body="b", input="[1] | 2")))
        self.assertNotIn("인자를 순서대로", trace.user_prompt(dict(signature="s", body="b", input="[1]")))


if __name__ == "__main__":
    unittest.main()
