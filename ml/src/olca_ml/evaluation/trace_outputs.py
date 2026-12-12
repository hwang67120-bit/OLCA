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
  python3 ml/run.py evaluation.trace_outputs build --sources experiments/first … --out experiments/twelfth
  python3 ml/run.py evaluation.trace_outputs run --out experiments/twelfth --models qwen2.5,qwen2.5:3b,llama3.2:3b --fresh-model
  python3 ml/run.py evaluation.trace_outputs summary --out experiments/twelfth
  python3 ml/run.py evaluation.trace_outputs correct --records experiments/twelfth --out experiments/twelfth-correction
결과(<out>): items.jsonl, build.md, answers.jsonl, conditions.json, summary.md, summary.json
correct는 원본을 읽기만 하고 <out>에 correction.md, correction.json, pairs.jsonl, review.jsonl을 쓴다.
"""
from olca_ml.paths import REPO_ROOT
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

ROOT = REPO_ROOT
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
                # 기록만 한다. 서버가 주지 않으면 None이고, 요청에 컨텍스트 크기는 지정하지 않는다.
                row["doneReason"], row["emptyContent"] = reply.get("done_reason"), not row["response"].strip()
                row["numCtx"] = options.get("num_ctx")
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


# ---- 정정표(correct): 기존 기록을 읽기만 하고, 짝 비교를 다시 세어 다른 폴더에 쓴다 ----

def latest_answers(items, answers):
    by_id = {item["itemId"]: item for item in items}
    latest, seen = {}, Counter()
    for row in answers:
        if row.get("itemId") in by_id:
            latest[(row["model"], row["itemId"])] = row
            seen[(row["model"], row["itemId"])] += 1
    return latest, seen


def legacy_pairs(items):
    """기존 summary가 쓴 짝. 틀린 값 문항마다 같은 과제·같은 입력의 통과 문항을 붙였고, 통과 문항 하나가 여러 번 쓰일 수 있다."""
    passes = {(item["taskId"], item["input"]): item for item in items if item["kind"] == "pass"}
    return [(item, passes[(item["taskId"], item["input"])]) for item in items
            if item["kind"] == "wrong-bug" and (item["taskId"], item["input"]) in passes]


def choose_pairs(items):
    """응답과 정오를 보지 않고 문항만으로 짝을 정한다. 과제마다 같은 입력의 (틀린 본문, 통과 본문) 후보를 문항 ID 순으로 늘어놓고 첫 쌍만 쓴다."""
    bugs, passes = defaultdict(list), defaultdict(list)
    for item in items:
        if item["kind"] == "wrong-bug":
            bugs[item["taskId"]].append(item)
        elif item["kind"] == "pass":
            passes[item["taskId"]].append(item)
    selected, excluded = [], []
    out = lambda item, reason: excluded.append(dict(itemId=item["itemId"], taskId=item["taskId"], kind=item["kind"], reason=reason))
    for task in sorted(set(bugs) | set(passes)):
        candidates = sorted((bug["itemId"], good["itemId"]) for bug in bugs[task] for good in passes[task]
                            if bug["input"] == good["input"])
        chosen = candidates[0] if candidates else None
        if chosen:
            selected.append(dict(taskId=task, problem=task.split("-", 1)[1] if "-" in task else task,
                                 language=task.split("-", 1)[0], bugItemId=chosen[0], passItemId=chosen[1],
                                 input=next(item["input"] for item in bugs[task] if item["itemId"] == chosen[0]),
                                 candidates=len(candidates)))
        paired_inputs = {good["input"] for good in passes[task]}
        for bug in bugs[task]:
            if chosen and bug["itemId"] == chosen[0]:
                continue
            if not passes[task]:
                out(bug, "과제에 통과 본문 문항이 없음")
            elif bug["input"] not in paired_inputs:
                out(bug, "통과 본문 문항과 입력이 다름")
            else:
                out(bug, "같은 과제의 후보 중 문항 ID 순서가 뒤(과제당 한 쌍)")
        for good in passes[task]:
            if chosen and good["itemId"] == chosen[1]:
                continue
            if not bugs[task]:
                out(good, "과제에 틀린 값 문항이 없음")
            elif not any(bug["input"] == good["input"] for bug in bugs[task]):
                out(good, "같은 입력의 틀린 본문 문항이 없음")
            else:
                out(good, "같은 과제의 후보 중 문항 ID 순서가 뒤(과제당 한 쌍)")
    return selected, excluded


PAIR_CELLS = ("both", "passOnly", "bugOnly", "neither")


def pair_cell(pass_row, bug_row):
    good, bug = pass_row["class"] == "actual", bug_row["class"] == "actual"
    return "both" if good and bug else "passOnly" if good else "bugOnly" if bug else "neither"


def usable(row):
    return row is not None and not row.get("error") and row.get("class") in CLASSES


LOOSE_MARKER = re.compile(
    r"(반환\s*값|返回值|返回|결과\s*값|결과|출력|return\s*value|returns?|result|answer|output)\s*(?:은|는|이|가)?\s*(?:[:：=]|->|→|은|는)\s*(.+)",
    re.IGNORECASE)
LOOSE_VALUE = re.compile(r"\[[^\[\]]*\]|-?\d+|true|false|null|none|참|거짓", re.IGNORECASE)


def loose_answer(response):
    """지정한 형식이 아니어도 값으로 읽힐 만한 것을 찾는다. 검토 목록용이며 집계에는 쓰지 않는다. (값, 읽은 방법) 또는 (None, None)."""
    found = None
    for line in (response or "").splitlines():
        match = LOOSE_MARKER.search(line)
        if match:
            found = (match.group(1), match.group(2))
    if not found:
        return None, None
    marker, rest = found
    text = rest.strip().strip("*`").strip()
    value = LOOSE_VALUE.match(text)
    if not value:
        return None, None
    word = {"참": "true", "거짓": "false"}.get(value.group(0), value.group(0))
    tail = text[value.end():].strip().strip("*`").strip()
    how = "표지 '%s'" % marker.strip() if re.sub(r"\s+", "", marker) != "반환값" else "표지는 같음"
    if tail:
        how += " · 값 뒤에 글이 더 있음: %s" % tail[:40]
    return word, how


def review_rows(items, latest):
    """'그 밖'과 '형식 없음' 가운데, 느슨하게 읽으면 값이 읽히고 그 읽기가 원래 분류와 다른 응답."""
    by_id = {item["itemId"]: item for item in items}
    rows, unread = [], Counter()
    for (model, item_id), row in sorted(latest.items()):
        if row.get("error") or row.get("class") not in ("other", "none"):
            continue
        item = by_id[item_id]
        value, how = loose_answer(row.get("response"))
        if value is None:
            unread[(model, row["class"])] += 1
            continue
        loose = ("actual" if normalize(value) == normalize(item["actual"])
                 else "expected" if normalize(value) == normalize(item["expected"]) else "other")
        if row["class"] == "other" and loose == "other":
            continue                                           # 느슨하게 읽어도 같은 결론
        rows.append(dict(model=model, itemId=item_id, taskId=item["taskId"], kind=item["kind"], originalClass=row["class"],
                         originalAnswer=row.get("answer"), looseValue=value, looseClass=loose, how=how,
                         actual=item["actual"], expected=item["expected"], responseTail=(row.get("response") or "")[-300:]))
    return rows, unread


def correction(items, answers, conditions, items_text):
    latest, seen = latest_answers(items, answers)
    by_id = {item["itemId"]: item for item in items}
    models = sorted({model for model, _ in latest})
    old = legacy_pairs(items)
    usage = Counter(good["itemId"] for _, good in old)
    selected, excluded = choose_pairs(items)

    def tally(pairs, model):
        cells, missing = Counter(), []
        for bug_id, pass_id in pairs:
            bug_row, pass_row = latest.get((model, bug_id)), latest.get((model, pass_id))
            if usable(bug_row) and usable(pass_row):
                cells[pair_cell(pass_row, bug_row)] += 1
            else:
                state = lambda row: "응답 없음" if row is None else "요청 오류" if row.get("error") else "분류 없음"
                missing.append(dict(bugItemId=bug_id, passItemId=pass_id,
                                    reason="틀린 본문: %s / 통과 본문: %s" % ("있음" if usable(bug_row) else state(bug_row),
                                                                          "있음" if usable(pass_row) else state(pass_row))))
        return dict(cells={name: cells[name] for name in PAIR_CELLS}, valid=sum(cells.values()), missing=missing)

    old_ids = [(bug["itemId"], good["itemId"]) for bug, good in old]
    new_ids = [(pair["bugItemId"], pair["passItemId"]) for pair in selected]
    per_model = {}
    for model in models:
        chosen = tally(new_ids, model)
        by_language = {language: tally([(pair["bugItemId"], pair["passItemId"]) for pair in selected
                                        if pair["language"] == language], model)
                       for language in sorted({pair["language"] for pair in selected})}
        pass_rows = [row for (name, item_id), row in latest.items() if name == model and by_id[item_id]["kind"] == "pass"
                     and usable(row)]
        per_model[model] = dict(legacy=tally(old_ids, model), selected=chosen, selectedByLanguage=by_language,
                                passItems=dict(valid=len(pass_rows), actual=sum(row["class"] == "actual" for row in pass_rows)))

    # 조건 대조와 분모
    mismatches = []
    if not conditions:
        mismatches.append("conditions.json이 없어 문항·모델 조건을 확인할 수 없음(확인 불가)")
    else:
        if conditions.get("itemsSha256") and conditions["itemsSha256"] != sha(items_text):
            mismatches.append("items.jsonl의 해시가 conditions.json에 적힌 것과 다름")
        if not conditions.get("itemsSha256"):
            mismatches.append("conditions.json에 문항 해시가 없음(확인 불가)")
        recorded = sorted(conditions.get("models") or {})
        if recorded and recorded != models:
            mismatches.append("conditions.json의 모델(%s)과 답이 있는 모델(%s)이 다름" % (", ".join(recorded), ", ".join(models)))
    reclassified = [dict(model=model, itemId=item_id, stored=row.get("class"), now=classify(by_id[item_id], row.get("response")))
                    for (model, item_id), row in sorted(latest.items())
                    if not row.get("error") and row.get("class") != classify(by_id[item_id], row.get("response"))]
    if reclassified:
        mismatches.append("저장된 분류와 지금 분류 규칙으로 다시 매긴 분류가 다른 답 %d개" % len(reclassified))
    unknown = sum(1 for row in answers if row.get("itemId") not in by_id)
    if unknown:
        mismatches.append("문항 목록에 없는 문항의 답 %d줄" % unknown)
    expected_models = sorted((conditions or {}).get("models") or models)
    denominators = dict(
        items=len(items), models=expected_models, expectedAnswers=len(items) * len(expected_models),
        recordedAnswers=len(latest), usableAnswers=sum(1 for row in latest.values() if usable(row)),
        errorAnswers=sum(1 for row in latest.values() if row.get("error")),
        missingAnswers=sum(1 for model in expected_models for item in items if (model, item["itemId"]) not in latest),
        repeatedAnswers=sum(1 for count in seen.values() if count > 1),
        legacyPairs=len(old_ids), selectedPairs=len(new_ids))
    review, unread = review_rows(items, latest)
    return dict(
        models=models, perModel=per_model, selected=selected, excluded=excluded, mismatches=mismatches,
        reclassified=reclassified, denominators=denominators, review=review,
        unread={"%s/%s" % key: count for key, count in sorted(unread.items())},
        legacy=dict(pairs=len(old_ids), passItemsUsed=len(usage), tasks=len({bug["taskId"] for bug, _ in old}),
                    problems=len({bug["taskId"].split("-", 1)[-1] for bug, _ in old}),
                    usage={str(times): count for times, count in sorted(Counter(usage.values()).items())},
                    reusedPassItems=sorted(item_id for item_id, times in usage.items() if times > 1),
                    usagePerPassItem=dict(sorted(usage.items()))),
        chosen=dict(pairs=len(new_ids), tasks=len({pair["taskId"] for pair in selected}),
                    problems=len({pair["problem"] for pair in selected}),
                    problemsInBothLanguages=sum(1 for count in Counter(pair["problem"] for pair in selected).values() if count > 1)))


def correction_text(result):
    share = lambda part, whole: "%d (%d%%)" % (part, round(100 * part / whole)) if whole else "0"
    legacy, chosen, numbers = result["legacy"], result["chosen"], result["denominators"]
    lines = ["# 12차 짝 비교 정정표", "",
             "원본 기록(items.jsonl, answers.jsonl)은 읽기만 했습니다. 답의 분류는 기록에 저장된 것을 그대로 썼고, 모델을 다시 부르지 않았습니다.", "",
             "## 1. 기존 짝 표 (관측 건수로 보존)", "",
             "- 기존 표는 틀린 값 문항마다 같은 과제·같은 입력의 통과 본문 문항을 붙였습니다. 짝 %d개, 과제 %d개, 언어를 합친 문제 %d개."
             % (legacy["pairs"], legacy["tasks"], legacy["problems"]),
             "- 이 짝에 쓰인 서로 다른 통과 본문 문항(=통과 응답)은 모델마다 %d개입니다. 사용 횟수별: %s."
             % (legacy["passItemsUsed"], ", ".join("%s번 쓰인 문항 %d개" % pair for pair in legacy["usage"].items()) or "없음"),
             "- 같은 통과 응답이 두 번 이상 들어간 짝은 서로 독립이 아닙니다. 이 표의 건수에 부호 검정을 적용한 p값은 결론의 근거로 쓰지 않습니다.", "",
             "| 모델 | 유효 짝 | 둘 다 맞힘 | 통과 본문만 맞힘 | 틀린 본문만 맞힘 | 둘 다 틀림 | 누락 |", "|---|---|---|---|---|---|---|"]
    row = lambda model, entry: "| %s | %d | %s | %s | %s | %s | %d |" % (
        model, entry["valid"], *(share(entry["cells"][name], entry["valid"]) for name in PAIR_CELLS), len(entry["missing"]))
    lines += [row(model, result["perModel"][model]["legacy"]) for model in result["models"]]
    lines += ["", "## 2. 과제당 한 쌍으로 다시 센 표", "",
              "- 짝은 응답과 정오를 보지 않고 문항만으로 먼저 정했습니다. 같은 과제·같은 입력의 (틀린 본문, 통과 본문) 후보를 문항 ID 순으로 늘어놓고 과제마다 첫 쌍만 썼습니다. 세 모델에 같은 짝 목록을 씁니다(pairs.jsonl).",
              "- 짝 %d개 = 과제 %d개. 언어를 합친 문제는 %d개이고, 그중 %d개는 Java와 Python 짝이 모두 있습니다. 두 언어의 과제는 같은 알고리즘을 공유하므로 이 %d쌍을 서로 독립이라고 볼 수 없습니다. 검정 단위를 정하기 전이라 p값은 내지 않고 건수와 비율만 적습니다."
              % (chosen["pairs"], chosen["tasks"], chosen["problems"], chosen["problemsInBothLanguages"], chosen["pairs"]),
              "- 제외한 문항 %d개(사유별): %s" % (len(result["excluded"]), ", ".join(
                  "%s %d" % pair for pair in sorted(Counter(row["reason"] for row in result["excluded"]).items())) or "없음"), "",
              "| 모델 | 범위 | 예상 짝 | 유효 짝 | 둘 다 맞힘 | 통과 본문만 맞힘 | 틀린 본문만 맞힘 | 둘 다 틀림 | 누락 |",
              "|---|---|---|---|---|---|---|---|---|"]
    for model in result["models"]:
        entry = result["perModel"][model]
        for scope, part in [("전체", entry["selected"])] + sorted(entry["selectedByLanguage"].items()):
            lines.append("| %s | %s | %d | %d | %s | %s | %s | %s | %d |" % (
                model, scope, part["valid"] + len(part["missing"]), part["valid"],
                *(share(part["cells"][name], part["valid"]) for name in PAIR_CELLS), len(part["missing"])))
    lines += ["", "## 3. 통과한 본문 문항의 정답률 (관측값)", "",
              "통과한 본문에서는 그 코드가 낸 값과 요구사항대로의 값이 같습니다. 그래서 이 문항에서는 코드를 따라가서 맞힌 답과 의도를 짐작해서 맞힌 답을 구분할 수 없습니다. 아래 값은 이 문항군의 관측값이고, 추적 능력의 기준선으로 쓰지 않습니다.", "",
              "| 모델 | 유효 답 | 실제값을 맞힘 |", "|---|---|---|"]
    for model in result["models"]:
        entry = result["perModel"][model]["passItems"]
        lines.append("| %s | %d | %s |" % (model, entry["valid"], share(entry["actual"], entry["valid"])))
    lines += ["", "## 4. 형식이 달라 검토가 필요한 응답", "",
              "'그 밖'과 '형식 없음'의 원래 집계는 그대로 둡니다. 아래는 표지나 끝 문장부호가 달라도 값으로 읽힐 만한 것을 자동으로 뽑은 검토 후보입니다(review.jsonl). 자동 추출이라 확정이 아니며, 사람이 원문을 보고 판단해야 합니다. 검토 전에는 영향의 크기를 말할 수 없습니다.", "",
              "| 모델 | 원래 분류 | 느슨하게 읽으면 실제값 | 느슨하게 읽으면 기대값 | 느슨하게 읽어도 다른 값 | 값을 읽지 못함 |", "|---|---|---|---|---|---|"]
    counts = Counter((row["model"], row["originalClass"], row["looseClass"]) for row in result["review"])
    for model in result["models"]:
        for original in ("other", "none"):
            lines.append("| %s | %s | %d | %d | %s | %d |" % (
                model, CLASS_LABEL[original], counts[(model, original, "actual")], counts[(model, original, "expected")],
                "(검토 대상 아님)" if original == "other" else str(counts[(model, original, "other")]),
                result["unread"].get("%s/%s" % (model, original), 0)))
    lines += ["", "## 5. 조건 대조와 분모", "",
              "- 문항 %d개 × 모델 %d개 = 예상 답 %d개. 기록된 답 %d개(쓸 수 있는 답 %d, 요청 오류 %d), 없는 답 %d개, 두 번 이상 기록된 (모델, 문항) %d개(마지막 것을 씀)."
              % (numbers["items"], len(numbers["models"]), numbers["expectedAnswers"], numbers["recordedAnswers"],
                 numbers["usableAnswers"], numbers["errorAnswers"], numbers["missingAnswers"], numbers["repeatedAnswers"]),
              "- 기존 짝 %d개, 새 짝 %d개." % (numbers["legacyPairs"], numbers["selectedPairs"])]
    lines += ["- 조건 불일치: " + ("없음" if not result["mismatches"] else "")] + ["  - " + text for text in result["mismatches"]]
    for model in result["models"]:
        for kind, label in (("legacy", "기존 짝"), ("selected", "새 짝")):
            for gap in result["perModel"][model][kind]["missing"]:
                lines.append("- 누락 · %s · %s · %s / %s: %s" % (model, label, gap["bugItemId"], gap["passItemId"], gap["reason"]))
    return "\n".join(lines) + "\n"


def command_correct(args):
    records, out = Path(args.records).resolve(), Path(args.out).resolve()
    if out == records or records in out.parents:
        sys.exit("원본 기록 폴더 안에는 쓰지 않습니다. --out을 다른 폴더로 주세요: %s" % out)
    items_text = read_text(records / "items.jsonl")
    items, answers = read_jsonl(records / "items.jsonl"), read_jsonl(records / "answers.jsonl")
    if not items or not answers:
        sys.exit("문항이나 답이 없습니다: %s" % records)
    result = correction(items, answers, read_json(records / "conditions.json"), items_text)
    out.mkdir(parents=True, exist_ok=True)
    write = lambda name, text: (out / name).write_text(text, encoding="utf-8", newline="\n")
    lines = lambda rows: "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    text = correction_text(result)
    write("correction.md", text)
    write("pairs.jsonl", lines([dict(pair, status="selected") for pair in result["selected"]]
                               + [dict(row, status="excluded") for row in result["excluded"]]))
    write("review.jsonl", lines(result["review"]))
    write("correction.json", json.dumps({key: value for key, value in result.items() if key != "review"},
                                        ensure_ascii=False, indent=2) + "\n")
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
    correct = commands.add_parser("correct", help="기존 기록을 읽기만 하고 짝 비교 정정표를 다른 폴더에 쓴다")
    correct.add_argument("--records", required=True, help="items.jsonl과 answers.jsonl이 있는 원본 폴더(읽기 전용)")
    correct.add_argument("--out", required=True, help="정정표를 쓸 새 폴더")
    args = parser.parse_args()
    {"build": command_build, "run": command_run, "summary": command_summary, "correct": command_correct}[args.command](args)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
