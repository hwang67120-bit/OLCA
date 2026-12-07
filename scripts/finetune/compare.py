#!/usr/bin/env python3
"""LoRA 학습 전후를 과제 단위로 견준다.

기반 모델 실험 폴더 하나와 LoRA 실험 폴더들(run-matrix.py의 결과)을 읽는다.
LoRA 쪽 실행은 '그 과제의 문제를 학습에서 뺀 묶음의 LoRA'로 돌린 것만 센다.
모델 이름이 <접두어><묶음 번호>(기본 lora-fold0 …)여야 하고, 과제의 묶음과 다르면 '답을 본 실행'으로 따로 적고 뺀다.

사용:
  python scripts/finetune/compare.py --folds experiments/finetune/data/folds.json \
      --base experiments/finetune/eval-base --tuned experiments/finetune/eval-fold-0 experiments/finetune/eval-fold-1 \
      --out experiments/finetune/compare.md
"""
import argparse
import json
import sys
from math import comb
from pathlib import Path

PASS_STATUSES = ("PASS_FIRST_TRY", "PASS_AFTER_FIX")
NOT_COUNTED = ("ENV_UNVERIFIABLE", "RUN_ERROR")
LABEL = {"PASS_FIRST_TRY": "1차 통과", "PASS_AFTER_FIX": "수정 후 통과", "FAIL_AFTER_RETRY": "실패",
         "RULE_VIOLATION": "규칙 위반", "ENV_UNVERIFIABLE": "환경 문제", "RUN_ERROR": "실행 오류"}


def problem_of(task_id):
    return task_id.split("-", 1)[1] if "-" in task_id else task_id


def read_runs(directory):
    path = Path(directory) / "runs.jsonl"
    if not path.is_file():
        sys.exit("runs.jsonl이 없습니다: %s" % directory)
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def condition(run):
    """모델만 빼고 같아야 하는 조건."""
    return (run["taskId"], bool(run.get("evidence")), run.get("selfCheck") or False, run.get("seed"))


def sign_test(wins, losses):
    """양쪽 부호 검정의 p값(정확 계산). 갈린 쌍이 없으면 None."""
    total = wins + losses
    if total == 0:
        return None
    tail = sum(comb(total, k) for k in range(0, min(wins, losses) + 1)) / 2**total
    return min(1.0, 2 * tail)


def compare(base_runs, tuned_runs, fold_of, base_name, prefix):
    base = {}
    for run in base_runs:
        if run.get("model") == base_name:
            base[condition(run)] = run                     # 같은 조건을 다시 돌렸으면 나중 것
    tuned, leaked, unknown = {}, [], []
    for run in tuned_runs:
        model = run.get("model") or ""
        if not model.startswith(prefix) or not model[len(prefix):].isdigit():
            unknown.append(run)
            continue
        problem = problem_of(run["taskId"])
        if fold_of.get(problem) != int(model[len(prefix):]):
            leaked.append(run)
            continue
        tuned[condition(run)] = run

    pairs, unpaired, not_counted = [], [], []
    for key in sorted(set(base) | set(tuned), key=lambda item: tuple(str(part) for part in item)):
        before, after = base.get(key), tuned.get(key)
        if not before or not after:
            unpaired.append((key, before, after))
        elif before["status"] in NOT_COUNTED or after["status"] in NOT_COUNTED:
            not_counted.append((key, before, after))
        else:
            pairs.append((key, before, after))

    def tally(test):
        both = sum(1 for _, before, after in pairs if test(before) and test(after))
        only_base = sum(1 for _, before, after in pairs if test(before) and not test(after))
        only_tuned = sum(1 for _, before, after in pairs if not test(before) and test(after))
        return dict(base=both + only_base, tuned=both + only_tuned, onlyBase=only_base, onlyTuned=only_tuned,
                    p=sign_test(only_tuned, only_base))

    return dict(pairs=pairs, unpaired=unpaired, notCounted=not_counted, leaked=leaked, unknown=unknown,
                final=tally(lambda run: run["status"] in PASS_STATUSES),
                first=tally(lambda run: run["status"] == "PASS_FIRST_TRY"))


def markdown(result, base_name, prefix):
    pairs = result["pairs"]
    lines = ["# LoRA 학습 전후 비교", "",
             "- 같은 과제·근거 조건·흐름·시드끼리 짝지었습니다. 짝 %d개." % len(pairs),
             "- 학습 전: `%s`. 학습 후: `%s<묶음>` 가운데 그 과제의 문제를 학습에서 뺀 묶음." % (base_name, prefix), ""]
    if result["leaked"]:
        lines += ["- **뺀 실행 %d개**: 그 문제를 학습에 쓴 LoRA로 돌렸습니다(답을 본 실행)." % len(result["leaked"]), ""]
    if result["unknown"]:
        lines += ["- 모델 이름에서 묶음을 읽지 못해 뺀 실행 %d개." % len(result["unknown"]), ""]
    if result["unpaired"]:
        lines += ["- 한쪽에만 있어 짝짓지 못한 조건 %d개." % len(result["unpaired"]), ""]
    if result["notCounted"]:
        lines += ["- 환경 문제·실행 오류로 뺀 짝 %d개." % len(result["notCounted"]), ""]
    lines += ["| 기준 | 학습 전 | 학습 후 | 학습 후에만 통과 | 학습 전에만 통과 | 부호 검정 p |", "|---|---|---|---|---|---|"]
    for name, key in (("최종 통과", "final"), ("1차 통과", "first")):
        row = result[key]
        lines.append("| %s | %d/%d | %d/%d | %d | %d | %s |" % (
            name, row["base"], len(pairs), row["tuned"], len(pairs), row["onlyTuned"], row["onlyBase"],
            "-" if row["p"] is None else "%.3f" % row["p"]))
    for language in sorted({key[0].split("-", 1)[0] for key, _, _ in pairs}):
        chosen = [(before, after) for key, before, after in pairs if key[0].startswith(language + "-")]
        lines.append("| 최종 통과 · %s | %d/%d | %d/%d | %d | %d | |" % (
            language, sum(before["status"] in PASS_STATUSES for before, _ in chosen), len(chosen),
            sum(after["status"] in PASS_STATUSES for _, after in chosen), len(chosen),
            sum(before["status"] not in PASS_STATUSES and after["status"] in PASS_STATUSES for before, after in chosen),
            sum(before["status"] in PASS_STATUSES and after["status"] not in PASS_STATUSES for before, after in chosen)))
    changed = [(key, before, after) for key, before, after in pairs if before["status"] != after["status"]]
    lines += ["", "## 결과가 달라진 짝 (%d개)" % len(changed), ""]
    if changed:
        lines += ["| 과제 | 근거 | 흐름 | 시드 | 학습 전 | 학습 후 | 학습 후 모델 |", "|---|---|---|---|---|---|---|"]
        for (task, evidence, flow, seed), before, after in changed:
            lines.append("| %s | %s | %s | %s | %s | %s | %s |" % (
                task, "있음" if evidence else "없음", flow or "기존", seed,
                LABEL.get(before["status"], before["status"]), LABEL.get(after["status"], after["status"]), after["model"]))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="LoRA 학습 전후 비교")
    parser.add_argument("--folds", required=True, help="build-dataset.py가 쓴 folds.json")
    parser.add_argument("--base", required=True, help="기반 모델로 돌린 실험 폴더")
    parser.add_argument("--tuned", nargs="+", required=True, help="LoRA로 돌린 실험 폴더들")
    parser.add_argument("--base-name", default="base")
    parser.add_argument("--tuned-prefix", default="lora-fold")
    parser.add_argument("--out", required=True, help="결과 Markdown 파일")
    args = parser.parse_args()
    fold_of = json.loads(Path(args.folds).read_text(encoding="utf-8"))["problems"]
    tuned_runs = [run for directory in args.tuned for run in read_runs(directory)]
    result = compare(read_runs(args.base), tuned_runs, fold_of, args.base_name, args.tuned_prefix)
    if not result["pairs"]:
        sys.exit("짝지을 실행이 없습니다.")
    text = markdown(result, args.base_name, args.tuned_prefix)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글과 일부 기호를 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
