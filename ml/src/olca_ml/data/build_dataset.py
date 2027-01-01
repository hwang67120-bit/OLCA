#!/usr/bin/env python3
"""이전 실험 기록에서 LoRA 학습 예시를 뽑고, 문제를 묶음(fold)으로 나눈다.

정답 본문은 사람이 쓰지 않는다. OLCA가 모델에게 받아 Docker 판정까지 통과한 본문만 쓴다.
- 통과한 실행(PASS_FIRST_TRY, PASS_AFTER_FIX)에서 판정을 통과한 시도의 본문만 고른다.
- 주입 답안이 섞인 실행, 하드코딩이 의심된 시도는 뺀다.
- 입력 프롬프트는 그 과제의 근거 없는 1차 프롬프트다(attempt-1/prompt.txt).

묶음은 과제가 아니라 문제 단위로 나눈다. java-is-sorted와 python-is-sorted는 같은 문제라서
한쪽으로 학습하고 다른 쪽으로 평가하면 답을 본 셈이 된다.

사용:
  python ml/run.py data.build_dataset --sources experiments/seventh experiments/ninth --out experiments/finetune/data

결과(<out>):
  examples.jsonl      예시 한 줄씩 (taskId, problem, fold, system, user, body, 출처 실행)
  folds.json          문제 → 묶음 번호
  fold-<k>-tasks.txt  묶음 k에 속한 과제 id(쉼표 구분). run-matrix.py --tasks에 그대로 넣는다
  summary.md          문제별 예시 수
"""
from olca_ml.paths import DEFAULT_TASKS_DIR
import argparse
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from olca_ml.domain.status import PASS_STATUSES_FOR_TRAINING_DATA as PASS_STATUSES



def problem_of(task_id):
    """java-is-sorted → is-sorted. 언어만 다른 과제는 같은 문제다."""
    return task_id.split("-", 1)[1] if "-" in task_id else task_id


def language_of(task_id):
    return task_id.split("-", 1)[0]


def split_prompt(text):
    """prompt.txt('[system]\\n…\\n[user]\\n…')를 (system, user)로 나눈다. 형식이 다르면 None."""
    if not text.startswith("[system]\n") or "\n[user]\n" not in text:
        return None
    system, user = text[len("[system]\n"):].split("\n[user]\n", 1)
    return system, user


def assign_folds(problems, folds, split_seed):
    """문제를 이름순으로 놓고 시드로 섞은 뒤 차례로 묶음에 넣는다. 같은 입력이면 항상 같은 결과다."""
    ordered = sorted(problems)
    random.Random(split_seed).shuffle(ordered)
    return {problem: index % folds for index, problem in enumerate(ordered)}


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


def run_metadata(source):
    """이전 Java 결과에서 빠진 흐름·검색 조건만 실행 ID로 보완한다."""
    index = Path(source) / "runs.jsonl"
    rows = {}
    if index.is_file():
        with index.open(encoding="utf-8") as lines:
            for line in lines:
                if line.strip():
                    row = json.loads(line)
                    if row.get("runId"):
                        rows[row["runId"]] = {k: row[k] for k in
                                              ("selfCheck", "evidence", "evidenceCount", "memoryIds") if k in row}
    return rows


def plain_prompt(run_dir, result, row):
    """기억이 붙지 않은 첫 요청만 사용한다. 손상된 검색 기록을 0건으로 간주하지 않는다."""
    if (run_dir / "fixed-start.json").exists() or row.get("memoryIds"):
        return None
    trace = run_dir / "memory.json"
    counts = [data["evidenceCount"] for data in (result, row) if "evidenceCount" in data]
    if trace.exists():
        data = read_json(trace)
        if not isinstance(data, dict) or not isinstance(data.get("hits"), list):
            return None
        counts.append(len(data["hits"]))
    if any(count != 0 for count in counts):
        return None
    if not counts and (result.get("memoryEnabled") or row.get("evidence")):
        return None
    prompt = read_text(run_dir / "attempt-1" / "prompt.txt") or ""
    if "[참고 사항 · 과제 요구사항 우선]" in prompt:
        return None
    return split_prompt(prompt)


def collect(sources):
    """실험 폴더들을 훑어 (과제별 1차 프롬프트 후보, 통과 본문 목록, 건너뛴 이유별 수)를 돌려준다."""
    prompts = defaultdict(list)      # taskId → [(startedAt, system, user)]
    passed = []                      # dict(taskId, body, runId, source, model, attempt)
    skipped = Counter()
    for source in sources:
        runs_dir = Path(source) / "coding-runs"
        if not runs_dir.is_dir():
            sys.exit("실행 기록 폴더가 없습니다: %s" % runs_dir)
        metadata = run_metadata(source)
        for run_dir in sorted(path for path in runs_dir.iterdir() if path.is_dir()):
            result = read_json(run_dir / "result.json")
            if not result or not result.get("taskId"):
                skipped["result.json 없음"] += 1
                continue
            task_id = result["taskId"]
            row = metadata.get(result.get("runId") or run_dir.name, {})
            parts = plain_prompt(run_dir, result, row)
            if parts:
                prompts[task_id].append((result.get("startedAt") or "", parts[0], parts[1]))
            if result.get("status") not in PASS_STATUSES:
                continue
            if result.get("containsInjectedAnswer"):
                skipped["주입 답안이 섞인 실행"] += 1
                continue
            attempts = result.get("attempts") or []
            passing = [attempt for attempt in attempts if attempt.get("outcome") == "PASSED"]
            if not passing:
                skipped["통과한 시도를 찾지 못함"] += 1
                continue
            last = passing[-1]
            if last.get("hardcodingSuspected"):
                skipped["하드코딩 의심"] += 1
                continue
            body = read_text(run_dir / ("attempt-%d" % last.get("attempt", len(attempts))) / "body.txt")
            if not body or not body.strip():
                skipped["본문 파일 없음"] += 1
                continue
            requests = (read_json(run_dir / "model-requests.json") or {}).get("requests") or []
            passed.append(dict(taskId=task_id, body=body.rstrip("\n"), runId=result.get("runId", run_dir.name),
                               source=str(source), model=requests[0].get("model") if requests else None,
                               attempt=last.get("attempt", len(attempts))))
    return prompts, passed, skipped


def build(sources, folds, split_seed, max_per_task, all_tasks=None):
    prompts, passed, skipped = collect(sources)
    task_ids = set(all_tasks or []) | set(prompts) | {row["taskId"] for row in passed}
    fold_of = assign_folds({problem_of(task) for task in task_ids}, folds, split_seed)

    by_task = defaultdict(list)
    for row in passed:
        by_task[row["taskId"]].append(row)

    examples, prompt_variants = [], {}
    for task_id in sorted(by_task):
        if not prompts.get(task_id):
            skipped["근거 없는 1차 프롬프트를 찾지 못한 과제의 본문"] += len(by_task[task_id])
            continue
        prompt_variants[task_id] = len({(system, user) for _, system, user in prompts[task_id]})
        _, system, user = max(prompts[task_id])          # 가장 최근 실행의 프롬프트
        counts = Counter(row["body"] for row in by_task[task_id])
        first = {}
        for row in by_task[task_id]:
            first.setdefault(row["body"], row)
        # 여러 실행에서 자주 나온 본문부터, 같으면 해시순으로 고른다(실행 순서에 좌우되지 않게).
        chosen = sorted(counts, key=lambda body: (-counts[body], hashlib.sha256(body.encode("utf-8")).hexdigest()))
        for body in chosen[:max_per_task]:
            row = first[body]
            examples.append(dict(
                taskId=task_id, problem=problem_of(task_id), language=language_of(task_id),
                fold=fold_of[problem_of(task_id)], system=system, user=user, body=body,
                bodySha256=hashlib.sha256(body.encode("utf-8")).hexdigest(), seenInRuns=counts[body],
                sourceRunId=row["runId"], source=row["source"], sourceModel=row["model"], sourceAttempt=row["attempt"]))
    return dict(examples=examples, foldOf=fold_of, taskIds=sorted(task_ids), skipped=dict(skipped),
                promptVariants=prompt_variants, passedRuns=len(passed))


def markdown(built, folds, split_seed, max_per_task, sources):
    examples, fold_of = built["examples"], built["foldOf"]
    per_task = Counter(example["taskId"] for example in examples)
    lines = ["# LoRA 학습 예시", "",
             "- 출처: " + ", ".join(str(source) for source in sources),
             "- 통과한 실행 %d개에서 서로 다른 본문을 과제당 최대 %d개까지 골라 예시 %d개를 만들었습니다."
             % (built["passedRuns"], max_per_task, len(examples)),
             "- 묶음 %d개, 나눔 시드 %d. 묶음은 문제 단위입니다(언어만 다른 과제는 같은 묶음)." % (folds, split_seed), ""]
    changed = sorted(task for task, count in built["promptVariants"].items() if count > 1)
    if changed:
        lines += ["- 실험 사이에 1차 프롬프트가 달랐던 과제(가장 최근 것을 씀): " + ", ".join(changed), ""]
    if built["skipped"]:
        lines += ["뺀 것:", ""] + ["- %s: %d" % item for item in sorted(built["skipped"].items())] + [""]
    lines += ["| 묶음 | 문제 | 과제별 예시 수 |", "|---|---|---|"]
    for problem in sorted(fold_of, key=lambda name: (fold_of[name], name)):
        tasks = [task for task in built["taskIds"] if problem_of(task) == problem]
        lines.append("| %d | %s | %s |" % (fold_of[problem], problem,
                                           ", ".join("%s %d" % (language_of(task), per_task[task]) for task in tasks)))
    empty = [task for task in built["taskIds"] if not per_task[task]]
    lines += ["", "예시가 없는 과제 %d개: %s" % (len(empty), ", ".join(empty) or "-"), "",
              "| 묶음 | 이 묶음을 평가할 때 학습에 쓰는 예시 수 | 평가 과제 수 |", "|---|---|---|"]
    for fold in range(folds):
        lines.append("| %d | %d | %d |" % (fold, sum(1 for example in examples if example["fold"] != fold),
                                           sum(1 for task in built["taskIds"] if fold_of[problem_of(task)] == fold)))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="실험 기록에서 LoRA 학습 예시 만들기")
    parser.add_argument("--sources", nargs="+", required=True, help="실험 폴더들 (각각 coding-runs/가 있어야 한다)")
    parser.add_argument("--out", required=True)
    parser.add_argument("--tasks-dir", default=str(DEFAULT_TASKS_DIR),
                        help="전체 과제 목록을 읽을 폴더. 예시가 없는 과제도 묶음에 넣기 위해서다")
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--split-seed", type=int, default=1)
    parser.add_argument("--max-per-task", type=int, default=3, help="과제당 서로 다른 본문을 몇 개까지 쓸지 (기본 3)")
    args = parser.parse_args()
    if args.folds < 2:
        sys.exit("묶음은 2개 이상이어야 합니다.")
    out = Path(args.out)
    if any(out.resolve() == Path(source).resolve() for source in args.sources):
        sys.exit("결과 폴더가 출처 폴더와 같습니다.")
    tasks_dir = Path(args.tasks_dir)
    all_tasks = sorted(path.name for path in tasks_dir.iterdir() if (path / "task.properties").is_file()) if tasks_dir.is_dir() else []

    built = build(args.sources, args.folds, args.split_seed, args.max_per_task, all_tasks)
    if not built["examples"]:
        sys.exit("학습 예시가 하나도 없습니다.")
    out.mkdir(parents=True, exist_ok=True)
    with (out / "examples.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for example in built["examples"]:
            stream.write(json.dumps(example, ensure_ascii=False) + "\n")
    (out / "folds.json").write_text(json.dumps(dict(folds=args.folds, splitSeed=args.split_seed, problems=built["foldOf"]),
                                               ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for fold in range(args.folds):
        tasks = [task for task in built["taskIds"] if built["foldOf"][problem_of(task)] == fold]
        (out / ("fold-%d-tasks.txt" % fold)).write_text(",".join(tasks) + "\n", encoding="utf-8")
    (out / "summary.md").write_text(markdown(built, args.folds, args.split_seed, args.max_per_task, args.sources), encoding="utf-8")
    print(json.dumps(dict(examples=len(built["examples"]), out=str(out)), ensure_ascii=False))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글과 일부 기호를 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
