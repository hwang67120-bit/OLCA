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



def item(item_id, task, kind, given, actual, expected):
    return dict(itemId=item_id, taskId=task, language=task.split("-", 1)[0], kind=kind, signature="s", body="b", input=given,
                actual=actual, expected=expected, authorModel="m1")


def answer(model, item_id, klass, response="반환값: 0", error=None):
    row = dict(model=model, itemId=item_id, response=response, answer="0")
    row.update(error=error) if error else row.update({"class": klass})
    return row


class CorrectionTest(unittest.TestCase):
    """기존 60쌍 방식은 통과 응답을 두 번 세고, 새 방식은 응답을 보지 않고 과제당 한 쌍을 정한다."""

    def setUp(self):
        self.items = [
            item("b2", "java-sum", "wrong-bug", "[1]", "2", "1"), item("b1", "java-sum", "wrong-bug", "[1]", "3", "1"),
            item("p1", "java-sum", "pass", "[1]", "1", "1"),
            item("b3", "python-sum", "wrong-bug", "[1]", "2", "1"), item("p3", "python-sum", "pass", "[1]", "1", "1"),
            item("b4", "java-max", "wrong-bug", "[5]", "0", "5"), item("p4", "java-max", "pass", "[]", "0", "0"),
            item("b5", "java-min", "wrong-bug", "[5]", "0", "5"),
            item("p6", "java-len", "pass", "[]", "0", "0"), item("o1", "java-sum", "wrong-ok", "[]", "0", "0")]
        self.answers = [answer("m", "p1", "actual"), answer("m", "b1", "expected"), answer("m", "b2", "expected"),
                        answer("m", "p3", "actual"), answer("m", "b3", "actual"), answer("m", "b4", "other"),
                        answer("m", "p4", "actual"), answer("m", "b5", "other"), answer("m", "p6", "actual"),
                        answer("m", "o1", "actual")]

    def test_legacy_table_is_kept_and_shows_reused_pass_answers(self):
        result = trace.correction(self.items, self.answers, None, "")
        legacy = result["legacy"]
        self.assertEqual((legacy["pairs"], legacy["passItemsUsed"], legacy["tasks"], legacy["problems"]), (3, 2, 2, 1))
        self.assertEqual(legacy["usage"], {"1": 1, "2": 1})
        self.assertEqual(legacy["reusedPassItems"], ["p1"])
        # 기존 표의 건수는 summary와 같다: 같은 통과 응답 p1이 두 짝에 들어가 '통과 본문만 맞힘'이 2로 세어진다.
        self.assertEqual(result["perModel"]["m"]["legacy"]["cells"], dict(both=1, passOnly=2, bugOnly=0, neither=0))
        old = trace.summarize(self.items, self.answers)["tables"]["m"]["pairs"]
        self.assertEqual(old, {"pass-right/bug-wrong": 2, "pass-right/bug-right": 1})

    def test_pairs_are_chosen_from_items_alone_one_per_task_in_item_id_order(self):
        selected, excluded = trace.choose_pairs(self.items)
        self.assertEqual([(pair["taskId"], pair["bugItemId"], pair["passItemId"]) for pair in selected],
                         [("java-sum", "b1", "p1"), ("python-sum", "b3", "p3")])
        reasons = {row["itemId"]: row["reason"] for row in excluded}
        self.assertEqual(reasons, {"b2": "같은 과제의 후보 중 문항 ID 순서가 뒤(과제당 한 쌍)", "b4": "통과 본문 문항과 입력이 다름",
                                   "p4": "같은 입력의 틀린 본문 문항이 없음", "b5": "과제에 통과 본문 문항이 없음",
                                   "p6": "과제에 틀린 값 문항이 없음"})
        # 응답이 달라져도, 문항 순서가 달라져도 짝은 같다.
        flipped = [dict(row, **{"class": "actual"}) for row in self.answers]
        self.assertEqual(trace.correction(list(reversed(self.items)), flipped, None, "")["selected"], selected)
        result = trace.correction(self.items, self.answers, None, "")
        self.assertEqual(result["perModel"]["m"]["selected"]["cells"], dict(both=1, passOnly=1, bugOnly=0, neither=0))
        self.assertEqual(result["chosen"], dict(pairs=2, tasks=2, problems=1, problemsInBothLanguages=1))
        text = trace.correction_text(result)
        self.assertNotIn("p =", text)
        self.assertIn("p값은 내지 않고", text)

    def test_missing_and_error_answers_leave_the_denominator_and_are_listed(self):
        answers = [row for row in self.answers if row["itemId"] != "p3"] + [answer("m", "b1", None, error="timeout")]
        result = trace.correction(self.items, answers, dict(models={"m": "d", "n": "d"}, itemsSha256="x"), "items")
        chosen = result["perModel"]["m"]["selected"]
        self.assertEqual((chosen["valid"], len(chosen["missing"])), (0, 2))
        self.assertIn("요청 오류", chosen["missing"][0]["reason"])
        self.assertIn("응답 없음", chosen["missing"][1]["reason"])
        numbers = result["denominators"]
        self.assertEqual((numbers["expectedAnswers"], numbers["recordedAnswers"], numbers["errorAnswers"],
                          numbers["repeatedAnswers"]), (20, 9, 1, 1))
        self.assertEqual(numbers["missingAnswers"], 11)
        self.assertTrue(any("해시" in text for text in result["mismatches"]))
        self.assertTrue(any("모델" in text for text in result["mismatches"]))
        self.assertTrue(any("확인 불가" in text for text in trace.correction(self.items, self.answers, None, "")["mismatches"]))

    def test_review_list_collects_readable_answers_without_changing_the_stored_class(self):
        items = [item("x%d" % number, "java-sum", "wrong-bug", "[1]", "3", "1") for number in range(8)]
        responses = ["반환값: 3.", "返回值: 3", "result: 3", "반환 값: 3", "반환값은 3입니다", "반환값: 1 입니다", "아무 말", "반환값: 7"]
        answers = []
        for number, response in enumerate(responses):
            answers.append(dict(model="m", itemId="x%d" % number, response=response, answer=trace.parse_answer(response),
                                **{"class": trace.classify(items[number], response)}))
        self.assertEqual([row["class"] for row in answers], ["other", "none", "none", "none", "none", "other", "none", "other"])
        result = trace.correction(items, answers, None, "")
        review = {row["itemId"]: (row["originalClass"], row["looseClass"]) for row in result["review"]}
        self.assertEqual(review, {"x0": ("other", "actual"), "x1": ("none", "actual"), "x2": ("none", "actual"),
                                  "x3": ("none", "actual"), "x4": ("none", "actual"), "x5": ("other", "expected")})
        self.assertEqual(result["unread"], {"m/none": 1})
        self.assertEqual(result["reclassified"], [])

    def test_command_reads_the_records_and_writes_only_to_another_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            records, out = Path(temp) / "records", Path(temp) / "fixed"
            records.mkdir()
            dump = lambda rows: "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
            (records / "items.jsonl").write_text(dump(self.items), encoding="utf-8")
            (records / "answers.jsonl").write_text(dump(self.answers), encoding="utf-8")
            before = sorted(path.name for path in records.iterdir())
            script = str(HERE / "trace-outputs.py")
            done = subprocess.run([sys.executable, script, "correct", "--records", str(records), "--out", str(out)],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
            self.assertEqual(sorted(path.name for path in records.iterdir()), before)
            self.assertEqual(sorted(path.name for path in out.iterdir()),
                             ["correction.json", "correction.md", "pairs.jsonl", "review.jsonl"])
            pairs = [json.loads(line) for line in (out / "pairs.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(sum(row["status"] == "selected" for row in pairs), 2)
            self.assertEqual(sum(row["status"] == "excluded" for row in pairs), 5)
            inside = subprocess.run([sys.executable, script, "correct", "--records", str(records), "--out", str(records / "x")],
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertNotEqual(inside.returncode, 0)


if __name__ == "__main__":
    unittest.main()
