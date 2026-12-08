#!/usr/bin/env python3
"""모델이 코드를 따라가 반환값을 맞히는지 잰다(12차). 코드를 쓰게 하지 않고, 적힌 코드와 입력 하나를 주고 반환값만 묻는다.

정답은 사람이 쓰지 않는다. 이전 실험의 판정 기록(judge-result.json)에 남은, 그 본문을 그 입력으로 실제 실행한 값이다.
모델 요청에는 공개 사례의 입력만 넣는다. 비공개 사례와 기대값은 넣지 않는다. 요구사항 문장도 넣지 않는다
(요구사항을 보고 '나와야 할 값'을 답하는지와 섞이지 않게 하기 위해서다. 함수 이름과 선언은 들어간다).

문항 세 종류:
  wrong-bug   틀린 본문 × 그 본문이 기대값과 다른 값을 낸 공개 입력
  wrong-ok    같은 틀린 본문 × 기대값대로 낸 공개 입력
  pass        판정을 통과한 본문 × 공개 입력(가능하면 같은 과제의 wrong-bug와 같은 입력)

답 분류:
  실제값      그 코드가 실제로 낸 값과 같다
  기대값      실제값과 다르고, 요구사항대로라면 나와야 할 값과 같다(코드를 따라가지 않고 '옳은 답'을 말한 것. wrong-bug에서만 가능)
  그 밖       둘 다 아니다
  형식 없음   '반환값:' 줄이 없다

사용:
  python3 scripts/experiments/trace-outputs.py build --sources experiments/first … --out experiments/twelfth
  python3 scripts/experiments/trace-outputs.py run --out experiments/twelfth --models qwen2.5,qwen2.5:3b,llama3.2:3b --fresh-model
  python3 scripts/experiments/trace-outputs.py summary --out experiments/twelfth
결과(<out>): items.jsonl, build.md, answers.jsonl, conditions.json, summary.md, summary.json
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SYSTEM_PROMPT = """당신은 주어진 코드를 적힌 그대로 한 단계씩 따라가 반환값을 구하는 보조입니다.

규칙:
1. 코드가 옳은지, 무엇을 하려던 코드인지는 판단하지 않습니다. 적힌 그대로 실행했을 때 나오는 값만 구합니다.
2. 코드를 고치거나 새로 쓰지 않습니다.
3. 따라간 과정을 짧게 적어도 됩니다. 마지막 줄은 반드시 `반환값: <값>` 한 줄입니다.
4. 값은 이렇게 적습니다: 목록은 [1, 2, 3], 빈 목록은 [], 참과 거짓은 true와 false, 정수는 숫자만."""
KINDS = ("wrong-bug", "wrong-ok", "pass")
KIND_LABEL = {"wrong-bug": "틀린 본문 · 틀린 값이 나온 입력", "wrong-ok": "틀린 본문 · 맞는 값이 나온 입력", "pass": "통과한 본문"}
CLASSES = ("actual", "expected", "other", "none")
CLASS_LABEL = {"actual": "실제값", "expected": "기대값", "other": "그 밖", "none": "형식 없음"}


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None


def read_jsonl(path):
    if not Path(path).is_file():
        return []
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def signature_of(tasks_dir, task_id):
    for line in (read_text(Path(tasks_dir) / task_id / "task.properties") or "").splitlines():
        if line.startswith("signature="):
            return line[len("signature="):].strip()
    return None


def normalize(value):
    """표기 차이(공백, 대소문자, 따옴표 종류, None/null)를 없앤 비교용 문자열."""
    text = re.sub(r"\s+", "", str(value).strip().strip("`")).lower().replace("'", '"')
    return {"none": "null"}.get(text, text)


def parse_answer(response):
    """응답에서 마지막 '반환값:' 줄의 값. 없으면 None."""
    found = None
    for line in (response or "").splitlines():
        match = re.search(r"반환값\s*[:：]\s*(.+)", line)
        if match:
            found = match.group(1).strip().strip("*").strip()
    return found or None


def classify(item, response):
    answer = parse_answer(response)
    if answer is None:
        return "none"
    if normalize(answer) == normalize(item["actual"]):
        return "actual"
    if normalize(answer) == normalize(item["expected"]):
        return "expected"
    return "other"


def user_prompt(item):
    separator = "입력에 ` | `가 있으면 인자를 순서대로 나눈 것입니다.\n" if " | " in item["input"] else ""
    return "[선언]\n%s\n\n[본문]\n%s\n\n[입력]\n%s\n%s\n이 입력으로 호출했을 때의 반환값을 구하세요. 마지막 줄은 `반환값: <값>`입니다." % (
        item["signature"], item["body"], item["input"], separator)


def public_cases(judge_result):
    """실행이 끝까지 됐고 값이 기록된 공개 사례만. 예외, 입력 변경, 비공개 사례는 넣지 않는다."""
    return [case for case in (judge_result or {}).get("cases") or []
            if case.get("visibility") == "public" and case.get("error") is None and case.get("actual") is not None
            and not case.get("inputMutated")]


def shortest(cases):
    return min(cases, key=lambda case: (len(case["input"]), case["name"]))


def collect(sources):
    """과제별 틀린 본문과 통과한 본문. 값: body → dict(count, first=출처, cases=공개 사례)."""
    wrong, passed = defaultdict(dict), defaultdict(dict)
    for source in sources:
        runs_dir = Path(source) / "coding-runs"
        if not runs_dir.is_dir():
            sys.exit("실행 기록 폴더가 없습니다: %s" % runs_dir)
        for run_dir in sorted(path for path in runs_dir.iterdir() if path.is_dir()):
            result = read_json(run_dir / "result.json")
            if not result or not result.get("taskId") or result.get("containsInjectedAnswer"):
                continue
            requests = (read_json(run_dir / "model-requests.json") or {}).get("requests") or []
            author = requests[0].get("model") if requests else None
            for attempt in result.get("attempts") or []:
                outcome, number = attempt.get("outcome"), attempt.get("attempt")
                if outcome not in ("TESTS_FAILED", "PASSED") or attempt.get("hardcodingSuspected"):
                    continue
                attempt_dir = run_dir / ("attempt-%d" % number)
                body = (read_text(attempt_dir / "body.txt") or "").rstrip("\n")
                cases = public_cases(read_json(attempt_dir / "judge" / "judge-result.json"))
                if not body.strip() or not cases:
                    continue
                if outcome == "TESTS_FAILED" and not any(not case.get("passed") for case in cases):
                    continue                                 # 공개 사례에서는 틀린 값이 없었다
                bucket = (wrong if outcome == "TESTS_FAILED" else passed)[result["taskId"]]
                entry = bucket.setdefault(body, dict(count=0, cases=cases, author=author, source=Path(source).as_posix(),
                                                     runId=result.get("runId", run_dir.name), attempt=number))
                entry["count"] += 1
    return wrong, passed


def build_items(sources, tasks_dir, wrong_per_task):
    wrong, passed = collect(sources)
    items, skipped = [], Counter()
    ranked = lambda bucket: sorted(bucket, key=lambda body: (-bucket[body]["count"], sha(body)))

    def item(task, kind, body, entry, case):
        return dict(itemId=sha("\0".join((task, kind, body, case["input"])))[:12], taskId=task, language=task.split("-", 1)[0],
                    kind=kind, signature=signature, body=body, bodySha256=sha(body), input=case["input"], caseName=case["name"],
                    actual=case["actual"], expected=case["expected"], authorModel=entry["author"], source=entry["source"],
                    runId=entry["runId"], attempt=entry["attempt"], seenInAttempts=entry["count"])

    for task in sorted(set(wrong) | set(passed)):
        signature = signature_of(tasks_dir, task)
        if not signature:
            skipped["선언을 찾지 못한 과제"] += 1
            continue
        shared_input = None
        for body in ranked(wrong[task])[:wrong_per_task]:
            entry = wrong[task][body]
            bug = shortest([case for case in entry["cases"] if not case.get("passed")])
            items.append(item(task, "wrong-bug", body, entry, bug))
            shared_input = shared_input or bug["input"]
            fine = [case for case in entry["cases"] if case.get("passed")]
            if fine:
                items.append(item(task, "wrong-ok", body, entry, shortest(fine)))
        if passed[task]:
            body = ranked(passed[task])[0]
            entry = passed[task][body]
            same = [case for case in entry["cases"] if case["input"] == shared_input]
            items.append(item(task, "pass", body, entry, same[0] if same else shortest(entry["cases"])))
    return items, skipped


def build_text(items, sources, skipped, wrong_per_task):
    lines = ["# 12차 문항: 코드와 입력 → 반환값", "", "- 출처: " + ", ".join(Path(source).as_posix() for source in sources),
             "- 문항 %d개, 과제 %d개. 과제당 틀린 본문은 최대 %d개, 통과한 본문은 1개." % (
                 len(items), len({item["taskId"] for item in items}), wrong_per_task),
             "- 정답은 판정 기록에 남은 실제 실행값입니다. 모델 요청에는 공개 사례의 입력만 들어갑니다.", ""]
    lines += ["- %s: %d" % pair for pair in sorted(skipped.items())]
    lines += ["", "| 종류 | 문항 | java | python |", "|---|---|---|---|"]
    for kind in KINDS:
        chosen = [item for item in items if item["kind"] == kind]
        lines.append("| %s | %d | %d | %d |" % (KIND_LABEL[kind], len(chosen), sum(item["language"] == "java" for item in chosen),
                                               sum(item["language"] == "python" for item in chosen)))
    authors = Counter(str(item["authorModel"]) for item in items)
    lines += ["", "본문을 쓴 모델별 문항 수: " + ", ".join("%s %d" % pair for pair in sorted(authors.items())), "",
              "| 문항 | 과제 | 종류 | 입력 | 실제값 | 기대값 | 본문을 쓴 모델 | 출처 실행 / 시도 |", "|---|---|---|---|---|---|---|---|"]
    for item in items:
        lines.append("| %s | %s | %s | `%s` | `%s` | `%s` | %s | %s / %s / %d |" % (
            item["itemId"], item["taskId"], item["kind"], item["input"], item["actual"], item["expected"], item["authorModel"],
            item["source"], item["runId"], item["attempt"]))
    return "\n".join(lines) + "\n"


def command_build(args):
    out = Path(args.out)
    if (out / "answers.jsonl").exists():
        sys.exit("이미 답을 받은 폴더입니다. 문항을 다시 만들려면 다른 --out을 쓰세요: %s" % out)
    items, skipped = build_items(args.sources, args.tasks_dir, args.wrong_per_task)
    if not items:
        sys.exit("문항이 하나도 없습니다.")
    out.mkdir(parents=True, exist_ok=True)
    with (out / "items.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for item in items:
            stream.write(json.dumps(item, ensure_ascii=False) + "\n")
    (out / "build.md").write_text(build_text(items, args.sources, skipped, args.wrong_per_task), encoding="utf-8")
    print(json.dumps(dict(items=len(items), kinds=Counter(item["kind"] for item in items), out=str(out)), ensure_ascii=False))


def post(url, payload, timeout):
    request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch(url):
    with urllib.request.urlopen(url, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def unload(base, model, timeout):
    """모델을 내리고 내려간 것을 확인한다. 직전 요청에 따라 응답이 달라지는 영향을 없앤다."""
    post(base + "/api/chat", {"model": model, "messages": [], "keep_alive": 0}, timeout)
    deadline = time.time() + 30
    while time.time() < deadline:
        names = [entry.get("name") for entry in fetch(base + "/api/ps").get("models", [])]
        if model not in names and model + ":latest" not in names:
            return
        time.sleep(0.2)
    sys.exit("모델이 30초 안에 내려가지 않았습니다: %s" % model)


def command_run(args):
    out = Path(args.out)
    items = read_jsonl(out / "items.jsonl")
    if not items:
        sys.exit("문항이 없습니다. 먼저 build를 실행하세요.")
    models = [model.strip() for model in args.models.split(",") if model.strip()]
    base = args.ollama_url.rstrip("/")
    try:
        tags, version = fetch(base + "/api/tags").get("models", []), fetch(base + "/api/version").get("version", "")
    except (OSError, ValueError) as error:
        sys.exit("모델 서버에 연결하지 못했습니다(%s): %s" % (base, error))
    digests = {}
    for model in models:
        found = [tag.get("digest", "") for tag in tags if tag.get("name") in (model, model + ":latest")]
        if not found or not found[0]:
            sys.exit("모델이 없습니다: %s" % model)
        digests[model] = found[0]
    fixed = dict(models=digests, serverVersion=version, seed=args.seed, temperature=0, numPredict=args.num_predict,
                 freshModel=bool(args.fresh_model), itemsSha256=sha((out / "items.jsonl").read_text(encoding="utf-8")),
                 systemPromptSha256=sha(SYSTEM_PROMPT))
    conditions_file = out / "conditions.json"
    before = read_json(conditions_file)
    if before:
        changed = [name for name in ("seed", "numPredict", "freshModel", "itemsSha256", "systemPromptSha256")
                   if before.get(name) != fixed[name]]
        changed += ["models"] if any(before.get("models", {}).get(model, digest) != digest for model, digest in digests.items()) else []
        if changed:
            sys.exit("이 폴더의 이전 실행과 조건이 다릅니다(%s). 다른 --out 폴더를 쓰세요." % ", ".join(changed))
        fixed["models"] = dict(before.get("models", {}), **digests)
    conditions_file.write_text(json.dumps(fixed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    done = {(row["model"], row["itemId"]) for row in read_jsonl(out / "answers.jsonl") if not row.get("error")}
    todo = [(model, item) for model in models for item in items if (model, item["itemId"]) not in done]
    print("보낼 요청 %d개 (이미 끝난 %d개는 건너뜀)" % (len(todo), len(models) * len(items) - len(todo)), file=sys.stderr)
    options = {"temperature": 0, "seed": args.seed, "num_predict": args.num_predict}
    with (out / "answers.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
        for number, (model, item) in enumerate(todo, start=1):
            row = dict(model=model, itemId=item["itemId"], options=options, freshModel=bool(args.fresh_model))
            started = time.time()
            try:
                if args.fresh_model:
                    unload(base, model, args.timeout)
                reply = post(base + "/api/chat", {"model": model, "stream": False, "options": options, "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_prompt(item)}]}, args.timeout)
                row["response"] = reply["message"]["content"]
                row["answer"] = parse_answer(row["response"])
                row["class"] = classify(item, row["response"])
            except (OSError, ValueError, KeyError) as error:
                row["error"] = "%s: %s" % (type(error).__name__, error)
            row["seconds"] = round(time.time() - started, 1)
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
            print("[%d/%d] %s · %s · %s → %s" % (number, len(todo), model, item["taskId"], item["kind"],
                                                 row.get("error") or CLASS_LABEL[row["class"]]), file=sys.stderr)


def summarize(items, answers):
    by_id = {item["itemId"]: item for item in items}
    latest = {}
    for row in answers:
        if row["itemId"] in by_id:
            latest[(row["model"], row["itemId"])] = row      # 다시 보냈으면 나중 것
    models = sorted({model for model, _ in latest})

    def count(model, test):
        tally = Counter()
        for (name, item_id), row in latest.items():
            if name == model and test(by_id[item_id]):
                tally["error" if row.get("error") else row["class"]] += 1
        return tally

    tables = {}
    for model in models:
        rows = {kind: count(model, lambda item, kind=kind: item["kind"] == kind) for kind in KINDS}
        rows["own-wrong-bug"] = count(model, lambda item: item["kind"] == "wrong-bug" and item["authorModel"] == model)
        rows["other-wrong-bug"] = count(model, lambda item: item["kind"] == "wrong-bug" and item["authorModel"] != model)
        for language in ("java", "python"):
            rows["wrong-bug-" + language] = count(model, lambda item, language=language: item["kind"] == "wrong-bug"
                                                  and item["language"] == language)
        # 같은 과제, 같은 입력에서 통과한 본문과 틀린 본문을 짝지은 것
        passes = {(item["taskId"], item["input"]): item for item in items if item["kind"] == "pass"}
        pairs = Counter()
        for item in items:
            partner = passes.get((item["taskId"], item["input"])) if item["kind"] == "wrong-bug" else None
            left, right = latest.get((model, item["itemId"])), partner and latest.get((model, partner["itemId"]))
            if left and right and not left.get("error") and not right.get("error"):
                pairs[("pass-right" if right["class"] == "actual" else "pass-wrong") + "/" +
                      ("bug-right" if left["class"] == "actual" else "bug-wrong")] += 1
        tables[model] = dict(rows={name: dict(tally) for name, tally in rows.items()}, pairs=dict(pairs))
    return dict(models=models, tables=tables, items=len(items), answers=len(latest),
                errors=sum(1 for row in latest.values() if row.get("error")))


def summary_text(summary, conditions):
    lines = ["# 12차: 코드와 입력을 주고 반환값을 맞히게 한 결과", "",
             "- 문항 %d개, 답 %d개(요청 오류 %d개). 온도 0, 시드 %s, 요청마다 모델 새로 올림: %s" % (
                 summary["items"], summary["answers"], summary["errors"], conditions.get("seed"),
                 "예" if conditions.get("freshModel") else "아니오"),
             "- 정답은 판정 기록의 실제 실행값입니다. 요청에는 선언, 본문, 공개 사례의 입력만 들어갔고 요구사항과 기대값은 들어가지 않았습니다.",
             "- '기대값'은 실제값과 다른데 요구사항대로라면 나와야 할 값을 답한 경우입니다. 틀린 값이 나온 입력에서만 생깁니다.", ""]
    names = [("wrong-bug", "틀린 본문 · 틀린 값이 나온 입력"), ("wrong-ok", "틀린 본문 · 맞는 값이 나온 입력"), ("pass", "통과한 본문"),
             ("own-wrong-bug", "틀린 값이 나온 입력 · 자기가 쓴 본문"), ("other-wrong-bug", "틀린 값이 나온 입력 · 다른 모델이 쓴 본문"),
             ("wrong-bug-java", "틀린 값이 나온 입력 · java"), ("wrong-bug-python", "틀린 값이 나온 입력 · python")]
    for model in summary["models"]:
        table = summary["tables"][model]
        lines += ["## %s" % model, "", "| 문항 | 수 | 실제값을 맞힘 | 기대값을 답함 | 그 밖 | 형식 없음 | 요청 오류 |", "|---|---|---|---|---|---|---|"]
        for key, label in names:
            row = table["rows"].get(key, {})
            total = sum(row.values())
            share = lambda name: "%d (%d%%)" % (row.get(name, 0), round(100 * row.get(name, 0) / total)) if total else "0"
            lines.append("| %s | %d | %s | %s | %s | %s | %d |" % (label, total, share("actual"), share("expected"), share("other"),
                                                                 share("none"), row.get("error", 0)))
        pairs = table["pairs"]
        lines += ["", "같은 과제·같은 입력에서 통과한 본문과 틀린 본문을 짝지은 %d쌍: 둘 다 맞힘 %d, 통과한 본문만 맞힘 %d, 틀린 본문만 맞힘 %d, 둘 다 못 맞힘 %d." % (
            sum(pairs.values()), pairs.get("pass-right/bug-right", 0), pairs.get("pass-right/bug-wrong", 0),
            pairs.get("pass-wrong/bug-right", 0), pairs.get("pass-wrong/bug-wrong", 0)), ""]
    return "\n".join(lines) + "\n"


def command_summary(args):
    out = Path(args.out)
    items, answers = read_jsonl(out / "items.jsonl"), read_jsonl(out / "answers.jsonl")
    if not items or not answers:
        sys.exit("문항이나 답이 없습니다.")
    summary = summarize(items, answers)
    text = summary_text(summary, read_json(out / "conditions.json") or {})
    (out / "summary.md").write_text(text, encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(text)


def main():
    parser = argparse.ArgumentParser(description="코드와 입력 → 반환값 맞히기")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="이전 실험 기록에서 문항을 만든다")
    build.add_argument("--sources", nargs="+", required=True)
    build.add_argument("--out", required=True)
    build.add_argument("--tasks-dir", default=str(ROOT / "coding-tasks"))
    build.add_argument("--wrong-per-task", type=int, default=2)
    run = commands.add_parser("run", help="모델에 문항을 보낸다. 끊겨도 같은 명령으로 이어 간다")
    run.add_argument("--out", required=True)
    run.add_argument("--models", required=True)
    run.add_argument("--ollama-url", default=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"))
    run.add_argument("--seed", type=int, default=42)
    run.add_argument("--num-predict", type=int, default=768)
    run.add_argument("--fresh-model", action="store_true")
    run.add_argument("--timeout", type=int, default=600)
    summary = commands.add_parser("summary", help="답을 집계한다")
    summary.add_argument("--out", required=True)
    args = parser.parse_args()
    {"build": command_build, "run": command_run, "summary": command_summary}[args.command](args)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
