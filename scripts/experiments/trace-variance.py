#!/usr/bin/env python3
"""같은 요청에 응답이 달라지는 원인을 좁힌다. 표준 라이브러리만 쓴다.

온도 0에 같은 시드로 같은 요청을 보냈는데도 실험 사이에 응답이 달라졌다(4차와 5차의 기존 흐름: 요청 50개는
모두 같았고 응답은 34개만 같았다). 이 스크립트는 이전 실험에 남은 1차 요청을 그대로 다시 보내, 어떤 상황에서
응답이 갈리는지 잰다. 답안을 판정하지 않고 응답 글만 비교한다.

  python3 scripts/experiments/trace-variance.py --source experiments/fifth --compare experiments/fourth \\
      --model qwen2.5 --out experiments/variance
  python3 scripts/experiments/trace-variance.py --summarize-only --out experiments/variance

요청은 원본 실행의 attempt-1/prompt.txt와 model-requests.json의 옵션(온도, 시드, 토큰 수)을 그대로 쓴다.
--compare를 주면 두 실험에서 1차 응답 원문이 달랐던 과제만 고른다(--tasks로 직접 고를 수도 있다).

상황(--scenarios, 기본은 전부):
  repeat      같은 요청을 연달아 보낸다. 여기서 갈리면 아무 조건 없이도 흔들린다는 뜻이다.
  interleave  사이에 다른 과제의 요청을 끼워 보낸다. 직전 요청이 남긴 상태(프롬프트 캐시)의 영향을 본다.
  reload      매번 모델을 내렸다가 다시 올린 뒤 보낸다. 모델을 올릴 때마다 달라지는지 본다.

--logprobs를 주면 토큰별 확률도 요청한다. Ollama가 돌려주면, 응답이 처음 갈린 토큰 위치와 그 자리에서
1위와 2위 후보의 확률 차이를 적는다. 차이가 아주 작으면 계산 오차 수준의 동률에서 갈린 것이다.
확률을 요청하는 것 자체가 응답을 바꾸는지는 알 수 없으므로, 확률 없이 잰 결과와 따로 적는다.

결과는 <out>/trace.jsonl(요청 하나에 한 줄)과 <out>/summary.md에 남는다.
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SCENARIOS = ("repeat", "interleave", "reload")
SCENARIO_LABEL = {"repeat": "연달아", "interleave": "다른 요청을 끼워", "reload": "모델을 다시 올려"}


def read_json(path, fallback=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return fallback


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return None


def base_runs(experiment):
    """실험 폴더에서 기존 흐름(자체 검증 없음, 근거 없음)의 과제별 실행 폴더를 찾는다."""
    experiment = Path(experiment)
    found = {}
    runs_file = experiment / "runs.jsonl"
    for line in (runs_file.read_text(encoding="utf-8").splitlines() if runs_file.is_file() else []):
        if not line.strip():
            continue
        run = json.loads(line)
        if run.get("runId") and not run.get("selfCheck") and not run.get("evidence"):
            found[run["taskId"]] = experiment / "coding-runs" / run["runId"]
    return found


def request_of(run_directory):
    """원본 실행의 1차 요청(system, user)과 그때 보낸 옵션. 없으면 None."""
    prompt = read_text(Path(run_directory) / "attempt-1" / "prompt.txt")
    if prompt is None or not prompt.startswith("[system]\n") or "\n[user]\n" not in prompt:
        return None
    system, user = prompt[len("[system]\n"):].split("\n[user]\n", 1)
    sent = (read_json(Path(run_directory) / "model-requests.json", {}) or {}).get("requests", [])
    options = next((request.get("options") for request in sent if request.get("purpose") == "answer-1"), None)
    return {"system": system, "user": user, "options": options,
            "promptSha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest()}


def post(url, payload, timeout):
    request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def ask(args, entry, logprobs):
    payload = {"model": args.model, "stream": False, "options": entry["options"],
               "messages": [{"role": "system", "content": entry["system"]},
                            {"role": "user", "content": entry["user"]}]}
    if logprobs:
        payload.update(logprobs=True, top_logprobs=5)
    started = time.time()
    reply = post(args.ollama_url.rstrip("/") + "/api/chat", payload, args.timeout)
    tokens = reply.get("logprobs") or (reply.get("message") or {}).get("logprobs")
    return {"content": (reply.get("message") or {}).get("content", ""), "evalCount": reply.get("eval_count"),
            "promptEvalCount": reply.get("prompt_eval_count"), "loadDuration": reply.get("load_duration"),
            "seconds": round(time.time() - started, 1), "tokens": tokens if isinstance(tokens, list) else None}


def unload(args):
    """모델을 메모리에서 내린다. 다음 요청에서 다시 올라온다."""
    post(args.ollama_url.rstrip("/") + "/api/chat", {"model": args.model, "messages": [], "keep_alive": 0}, args.timeout)
    time.sleep(args.unload_wait)


def first_difference(left, right):
    """두 열이 처음 달라지는 위치. 같으면 None."""
    for index, (a, b) in enumerate(zip(left, right)):
        if a != b:
            return index
    return None if len(left) == len(right) else min(len(left), len(right))


def margin_at(tokens, index):
    """그 자리에서 1위와 2위 후보의 로그 확률 차이. 알 수 없으면 None."""
    if not tokens or index is None or index >= len(tokens):
        return None
    top = sorted((item.get("logprob") for item in tokens[index].get("top_logprobs") or []
                  if isinstance(item.get("logprob"), (int, float))), reverse=True)
    return round(top[0] - top[1], 6) if len(top) >= 2 else None


def compare(samples):
    """한 과제·한 상황에서 받은 응답들을 첫 응답과 비교한다."""
    contents = [sample["content"] for sample in samples]
    distinct = sorted(set(contents), key=contents.index)
    result = {"samples": len(samples), "distinct": len(distinct),
              "counts": [contents.count(content) for content in distinct],
              "loads": sum(1 for sample in samples if (sample.get("loadDuration") or 0) > 100_000_000)}
    other = next((sample for sample in samples if sample["content"] != contents[0]), None)
    if other:
        result["firstDifferentChar"] = first_difference(contents[0], other["content"])
        first_tokens, other_tokens = samples[0].get("tokens"), other.get("tokens")
        if first_tokens and other_tokens:
            index = first_difference([token.get("token") for token in first_tokens],
                                     [token.get("token") for token in other_tokens])
            result.update(firstDifferentToken=index, tokenA=(first_tokens[index] or {}).get("token") if index is not None and index < len(first_tokens) else None,
                          tokenB=(other_tokens[index] or {}).get("token") if index is not None and index < len(other_tokens) else None,
                          marginA=margin_at(first_tokens, index), marginB=margin_at(other_tokens, index))
    return result


def choose_tasks(args):
    source = base_runs(args.source)
    if not source:
        sys.exit("%s 에서 기존 흐름(근거 없음)의 실행을 찾지 못했습니다. runs.jsonl과 coding-runs가 있어야 합니다." % args.source)
    if args.tasks:
        wanted = [task.strip() for task in args.tasks.split(",") if task.strip()]
        missing = [task for task in wanted if task not in source]
        if missing:
            sys.exit("원본 실험에 없는 과제입니다: " + ", ".join(missing))
        return source, wanted, None
    if not args.compare:
        return source, sorted(source), None
    other = base_runs(args.compare)
    changed, same_prompt = [], 0
    for task in sorted(set(source) & set(other)):
        left = read_text(source[task] / "attempt-1" / "raw-response.txt")
        right = read_text(other[task] / "attempt-1" / "raw-response.txt")
        prompts_equal = read_text(source[task] / "attempt-1" / "prompt.txt") == read_text(other[task] / "attempt-1" / "prompt.txt")
        same_prompt += prompts_equal
        if left is not None and right is not None and prompts_equal and left != right:
            changed.append(task)
    return source, changed, {"shared": len(set(source) & set(other)), "samePrompt": same_prompt, "changed": changed}


STATES = ("연달아 1번째", "연달아 2번째부터", "다른 요청을 끼워", "모델을 다시 올려")


def state_of(record):
    if record["scenario"] == "repeat":
        return STATES[0] if record["index"] == 1 else STATES[1]
    return STATES[2] if record["scenario"] == "interleave" else STATES[3]


def states_table(tasks, records):
    """직전에 무엇을 보냈는지에 따라 응답이 정해지는지 본다. 같은 글자는 같은 응답이다."""
    if len({record["scenario"] for record in records}) < 2:
        return []
    lines = ["### 직전 상태별 응답", "",
             "과제마다 응답에 처음 나온 순서대로 A, B, C를 붙였습니다. 같은 글자는 글자 하나까지 같은 응답입니다. "
             "\"연달아 1번째\"는 같은 요청 묶음의 첫 요청이고(직전은 대개 다른 과제의 요청, 전체 측정의 맨 처음은 알 수 없음), "
             "\"2번째부터\"는 직전 요청이 똑같은 요청이었습니다.", "",
             "| 과제 | " + " | ".join(STATES) + " | 원본 실험의 응답과 같은 상태 |", "|---|" + "---|" * (len(STATES) + 1)]
    cells = {}
    for task in tasks:
        own = [record for record in records if record["taskId"] == task and "content" in record]
        names = {}
        for record in own:
            names.setdefault(record["content"], chr(ord("A") + len(names)) if len(names) < 26 else "?")
        row = {state: sorted({names[record["content"]] for record in own if state_of(record) == state}) for state in STATES}
        cells[task] = row
        original = [state for state in STATES if any(state_of(record) == state and record.get("sameAsOriginal") for record in own)]
        lines.append("| %s | %s | %s |" % (task, " | ".join("/".join(row[state]) or "-" for state in STATES),
                                         ", ".join(original) or "없음"))
    single = lambda task, state: cells[task][state][0] if len(cells[task][state]) == 1 else None
    count = lambda test: sum(1 for task in tasks if test(task))
    same = lambda a, b: count(lambda task: single(task, a) is not None and single(task, a) == single(task, b))
    measured = lambda a, b: count(lambda task: cells[task][a] and cells[task][b])
    lines += ["", "- 상태 안에서 응답이 하나로 모인 과제: " + ", ".join(
        "%s %d/%d" % (state, count(lambda task: len(cells[task][state]) == 1), count(lambda task: cells[task][state]))
        for state in STATES)]
    lines += ["- 두 상태의 응답이 같은 과제: " + ", ".join(
        "%s = %s %d/%d" % (a, b, same(a, b), measured(a, b))
        for index, a in enumerate(STATES) for b in STATES[index + 1:] if measured(a, b))]
    return lines + [""]


def summary_text(args, tasks, comparison, records, conditions):
    lines = ["# 같은 요청에 응답이 달라지는지", "",
             "이전 실험의 1차 요청을 옵션까지 그대로 다시 보내고 응답 글만 비교했습니다. 답안을 판정하지는 않았습니다.", "",
             "- 모델: %s (%s) · Ollama %s" % (args.model, conditions.get("digest") or "digest 확인 못 함", conditions.get("ollamaVersion") or "버전 확인 못 함"),
             "- 원본: %s · 상황마다 과제당 %d회" % (args.source, args.repeats)]
    if comparison:
        lines.append("- %s 와 비교: 함께 있는 과제 %d개 중 1차 요청이 같은 과제 %d개, 그중 1차 응답이 달랐던 과제 %d개(이번 대상)" % (
            args.compare, comparison["shared"], comparison["samePrompt"], len(comparison["changed"])))
    lines += ["- 대상 과제 %d개: %s" % (len(tasks), ", ".join(tasks) or "없음"), ""]
    for logprobs in sorted({record["logprobs"] for record in records}):
        chosen = [record for record in records if record["logprobs"] == logprobs]
        lines += ["## " + ("토큰 확률을 함께 요청했을 때" if logprobs else "토큰 확률 없이"), ""]
        if logprobs and not any(record.get("tokens") for record in chosen):
            lines += ["Ollama가 토큰 확률을 돌려주지 않았습니다. 이 버전은 지원하지 않거나 요청 형식이 다릅니다.", ""]
        lines += ["| 상황 | 과제 수 | 응답이 갈린 과제 | 갈린 과제 |", "|---|---|---|---|"]
        details = []
        for scenario in [name for name in SCENARIOS if any(record["scenario"] == name for record in chosen)]:
            split = []
            for task in tasks:
                samples = [record for record in chosen if record["scenario"] == scenario and record["taskId"] == task
                           and "content" in record]
                if len(samples) < 2:
                    continue
                result = compare(samples)
                if result["distinct"] > 1:
                    split.append(task)
                    text = "- %s · %s: 응답 %d가지(%s회씩), 처음 달라진 글자 위치 %s" % (
                        SCENARIO_LABEL[scenario], task, result["distinct"], "·".join(map(str, result["counts"])),
                        result.get("firstDifferentChar"))
                    if result.get("firstDifferentToken") is not None:
                        text += ", 처음 달라진 토큰 %d번째(%r 대 %r), 그 자리의 1·2위 로그 확률 차이 %s 대 %s" % (
                            result["firstDifferentToken"], result.get("tokenA"), result.get("tokenB"),
                            result.get("marginA"), result.get("marginB"))
                    details.append(text)
            measured = len({record["taskId"] for record in chosen if record["scenario"] == scenario and "content" in record})
            lines.append("| %s | %d | %d | %s |" % (SCENARIO_LABEL[scenario], measured, len(split), ", ".join(split) or "-"))
        lines += [""] + (details + [""] if details else [])
        # 상황 사이: 같은 과제의 응답이 상황에 따라 달랐는지.
        across = [task for task in tasks
                  if len({record["content"] for record in chosen if record["taskId"] == task and "content" in record}) > 1]
        original = [task for task in tasks if any(
            record["taskId"] == task and "content" in record and record.get("sameAsOriginal") is False for record in chosen)]
        lines += states_table(tasks, chosen)
        lines += ["- 상황을 통틀어 응답이 두 가지 이상 나온 과제: %d개%s" % (len(across), " (" + ", ".join(across) + ")" if across else ""),
                  "- 원본 실험의 1차 응답과 다른 응답이 한 번이라도 나온 과제: %d개%s" % (len(original), " (" + ", ".join(original) + ")" if original else ""), ""]
    failed = [record for record in records if "error" in record]
    if failed:
        lines += ["## 요청 실패", ""] + ["- %s · %s · %d번째: %s" % (SCENARIO_LABEL[record["scenario"]], record["taskId"],
                                                                 record["index"], record["error"]) for record in failed] + [""]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="같은 요청에 응답이 달라지는 원인 추적")
    parser.add_argument("--summarize-only", action="store_true",
                        help="새로 보내지 않고 <out>의 trace.jsonl과 conditions.json으로 summary.md만 다시 만든다")
    parser.add_argument("--source", default="", help="요청을 가져올 실험 폴더 (예: experiments/fifth)")
    parser.add_argument("--compare", default="", help="1차 응답이 달랐던 과제를 고르기 위해 비교할 실험 폴더 (예: experiments/fourth)")
    parser.add_argument("--tasks", default="", help="쉼표로 구분한 과제 id. 주면 --compare로 고르지 않는다")
    parser.add_argument("--out", required=True, help="결과 폴더 (예: experiments/variance)")
    parser.add_argument("--model", default="")
    parser.add_argument("--repeats", type=int, default=5, help="상황마다 과제당 보낼 횟수 (기본 5)")
    parser.add_argument("--scenarios", default=",".join(SCENARIOS))
    parser.add_argument("--logprobs", action="store_true", help="토큰 확률을 함께 요청하는 측정을 추가로 한다")
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"))
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--unload-wait", type=float, default=3.0, help="모델을 내린 뒤 기다릴 시간(초)")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    scenarios = [name.strip() for name in args.scenarios.split(",") if name.strip()]
    if not scenarios or any(name not in SCENARIOS for name in scenarios) or args.repeats < 2:
        sys.exit("--scenarios는 %s 중에서 고르고, --repeats는 2 이상이어야 합니다." % ", ".join(SCENARIOS))
    out = Path(args.out)
    if args.summarize_only:
        conditions = read_json(out / "conditions.json")
        trace = read_text(out / "trace.jsonl")
        if not conditions or trace is None:
            sys.exit("%s 에 conditions.json과 trace.jsonl이 있어야 합니다." % out)
        records = [json.loads(line) for line in trace.splitlines() if line.strip()]
        args.model, args.source, args.compare = conditions.get("model"), conditions.get("source"), conditions.get("compare")
        args.repeats = conditions.get("repeats", args.repeats)
        text = summary_text(args, conditions.get("tasks", []), conditions.get("comparison"), records, conditions)
        (out / "summary.md").write_text(text, encoding="utf-8")
        print(text)
        return 0
    if not args.source or not args.model:
        sys.exit("--source와 --model이 필요합니다.")
    if out.resolve() in (Path(args.source).resolve(), Path(args.compare or args.source).resolve()):
        sys.exit("--out은 원본 실험 폴더와 달라야 합니다.")
    source, tasks, comparison = choose_tasks(args)
    entries = {}
    for task in tasks:
        entry = request_of(source[task])
        if entry is None or not entry["options"]:
            print("건너뜀(요청 기록 없음): " + task)
            continue
        entry["original"] = read_text(source[task] / "attempt-1" / "raw-response.txt")
        entries[task] = entry
    tasks = [task for task in tasks if task in entries]
    conditions = {"model": args.model, "source": str(args.source), "compare": str(args.compare), "repeats": args.repeats,
                  "scenarios": scenarios, "logprobs": args.logprobs, "tasks": tasks, "comparison": comparison}
    try:
        base = args.ollama_url.rstrip("/")
        with urllib.request.urlopen(base + "/api/tags", timeout=15) as response:
            tags = json.loads(response.read().decode("utf-8")).get("models", [])
        with urllib.request.urlopen(base + "/api/version", timeout=15) as response:
            conditions["ollamaVersion"] = json.loads(response.read().decode("utf-8")).get("version")
        conditions["digest"] = next((tag.get("digest") for tag in tags
                                     if tag.get("name") in (args.model, args.model + ":latest")), None)
    except (OSError, ValueError) as error:
        sys.exit("Ollama에 연결하지 못했습니다(%s): %s" % (args.ollama_url, error))
    out.mkdir(parents=True, exist_ok=True)
    (out / "conditions.json").write_text(json.dumps(conditions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    records = []
    with (out / "trace.jsonl").open("w", encoding="utf-8") as trace:
        for logprobs in ([False, True] if args.logprobs else [False]):
            for scenario in scenarios:
                for position, task in enumerate(tasks):
                    filler = entries[tasks[(position + 1) % len(tasks)]] if len(tasks) > 1 else None
                    if scenario == "interleave" and filler is None:
                        continue
                    for index in range(1, args.repeats + 1):
                        record = {"scenario": scenario, "taskId": task, "index": index, "logprobs": logprobs,
                                  "promptSha256": entries[task]["promptSha256"], "options": entries[task]["options"]}
                        try:
                            if scenario == "reload":
                                unload(args)
                            if scenario == "interleave":
                                ask(args, filler, False)
                            sample = ask(args, entries[task], logprobs)
                            record.update(sample, contentSha256=hashlib.sha256(sample["content"].encode("utf-8")).hexdigest(),
                                          sameAsOriginal=None if entries[task]["original"] is None
                                          else sample["content"] == entries[task]["original"])
                        except (OSError, ValueError, urllib.error.URLError) as error:
                            record["error"] = str(error)
                        records.append(record)
                        trace.write(json.dumps(record, ensure_ascii=False) + "\n")
                        trace.flush()
                    print("%s%s · %s 끝" % (SCENARIO_LABEL[scenario], " · 확률 요청" if logprobs else "", task))
    text = summary_text(args, tasks, comparison, records, conditions)
    (out / "summary.md").write_text(text, encoding="utf-8")
    print("\n" + text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
