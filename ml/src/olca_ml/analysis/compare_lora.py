#!/usr/bin/env python3
"""LoRA 학습 전후를 과제 단위로 견준다.

기반 모델 실험 폴더 하나와 LoRA 실험 폴더들(run-matrix.py의 결과)을 읽는다.
LoRA 쪽 실행은 '그 과제의 문제를 학습에서 뺀 묶음의 LoRA'로 돌린 것만 센다.
모델 이름이 <접두어><묶음 번호>(기본 lora-fold0 …)여야 하고, 과제의 묶음과 다르면 '답을 본 실행'으로 따로 적고 뺀다.

사용:
  python ml/run.py analysis.compare_lora --folds experiments/finetune/data/folds.json \
      --base experiments/finetune/eval-base --tuned experiments/finetune/eval-fold-0 experiments/finetune/eval-fold-1 \
      --train-root experiments/finetune --out experiments/finetune/compare.md

--train-root를 주면 평가 기록에 남은 모델 digest를 그 묶음의 어댑터 가중치 파일과 대조한다(이름만 맞고 다른 어댑터로
돌린 실행을 가려내기 위해서다). 불일치가 있으면 표는 쓰되 종료 코드 5로 끝난다.
"""
import argparse
import hashlib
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
                repeated=dict(base=len([run for run in base_runs if run.get("model") == base_name]) - len(base),
                              tuned=len(tuned_runs) - len(leaked) - len(unknown) - len(tuned)),
                final=tally(lambda run: run["status"] in PASS_STATUSES),
                first=tally(lambda run: run["status"] == "PASS_FIRST_TRY"))


def file_digest(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        while block := stream.read(1 << 22):
            digest.update(block)
    return digest.hexdigest()


def adapter_digests(train_root, folds):
    """묶음 → 어댑터 가중치 파일의 SHA-256(serve-hf.py가 모델 digest로 알리는 값).

    가중치 파일이 없으면 학습 기록(train.json)의 adapterSha256을 쓴다(학습과 평가를 다른 기계에서 할 때
    기록만 옮겨도 대조할 수 있게). 둘 다 없으면 None.
    """
    found = {}
    for fold in folds:
        found[fold] = None
        for name in ("adapter_model.safetensors", "adapter_model.bin"):
            path = Path(train_root) / ("fold-%d" % fold) / "adapter" / name
            if path.is_file():
                found[fold] = file_digest(path)
                break
        record = Path(train_root) / ("fold-%d" % fold) / "train.json"
        if found[fold] is None and record.is_file():
            try:
                found[fold] = json.loads(record.read_text(encoding="utf-8")).get("adapterSha256")
            except ValueError:
                pass
    return found


def verify(result, prefix, train_root):
    """짝에 들어간 학습 후 실행이 그 묶음의 어댑터 파일로 돌았는지, 짝의 양쪽 실행 조건이 같은지 대조한다.

    돌려주는 값: dict(matched, mismatched=[…], unverifiable=[…], conditions=[…]). 어긋난 것이 있으면 결론에 쓰면 안 된다.
    """
    tuned = [after for _, _, after in result["pairs"]]
    folds = sorted({int(run["model"][len(prefix):]) for run in tuned})
    digests = adapter_digests(train_root, folds) if train_root else {}
    matched, mismatched, unverifiable = 0, [], []
    for run in tuned:
        fold = int(run["model"][len(prefix):])
        if not train_root:
            unverifiable.append((run, "--train-root를 주지 않음"))
        elif not digests.get(fold):
            unverifiable.append((run, "묶음 %d의 어댑터 파일이 없음" % fold))
        elif not run.get("modelDigest"):
            unverifiable.append((run, "평가 기록에 모델 digest가 없음"))
        elif run["modelDigest"] != digests[fold]:
            mismatched.append((run, "평가 기록 %s… ≠ 어댑터 파일 %s…" % (run["modelDigest"][:12], digests[fold][:12])))
        else:
            matched += 1
    conditions = []
    for name, title in (("commit", "커밋"), ("runtime", "판정 환경"), ("freshModel", "요청마다 모델 새로 올림"), ("temperature", "온도")):
        value = lambda run: "기록 없음" if run.get(name) is None else str(run.get(name))
        before, after = sorted({value(b) for _, b, _ in result["pairs"]}), sorted({value(a) for _, _, a in result["pairs"]})
        if before != after or len(before) > 1:
            conditions.append("%s: 학습 전 %s / 학습 후 %s" % (title, ", ".join(before), ", ".join(after)))
        elif before == ["기록 없음"]:
            conditions.append("%s: 양쪽 모두 기록 없음(확인 불가)" % title)
    return dict(matched=matched, mismatched=mismatched, unverifiable=unverifiable, conditions=conditions,
                digests={str(fold): digest for fold, digest in digests.items()})


def verification_lines(check):
    total = check["matched"] + len(check["mismatched"]) + len(check["unverifiable"])
    lines = ["", "## 평가 실행과 어댑터 대조", "",
             "- 짝에 들어간 학습 후 실행 %d개: 모델 digest가 그 묶음의 어댑터 파일과 일치 %d, 불일치 %d, 확인 불가 %d."
             % (total, check["matched"], len(check["mismatched"]), len(check["unverifiable"]))]
    if check["mismatched"]:
        lines.append("- **불일치가 있습니다. 다른 어댑터로 돌린 실행이 섞였을 수 있어 이 표를 결론의 근거로 쓰면 안 됩니다.**")
    for title, rows in (("불일치", check["mismatched"]), ("확인 불가", check["unverifiable"])):
        for reason, count in sorted(__import__("collections").Counter(
                "%s · %s" % (run["model"], why) for run, why in rows).items()):
            lines.append("  - %s: %s (%d개)" % (title, reason, count))
    lines.append("- 짝의 양쪽 실행 조건: " + ("기록된 항목은 모두 같음" if not check["conditions"] else "다르거나 확인할 수 없는 항목이 있음"))
    lines += ["  - " + text for text in check["conditions"]]
    return lines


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
    if result.get("repeated") and (result["repeated"]["base"] or result["repeated"]["tuned"]):
        lines += ["- 같은 조건이 두 번 이상 기록된 실행: 학습 전 %d개, 학습 후 %d개(마지막 기록을 씀)."
                  % (result["repeated"]["base"], result["repeated"]["tuned"]), ""]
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
    parser.add_argument("--train-root", default="",
                        help="학습 결과 폴더(fold-<k>/adapter가 있는 곳, 예: experiments/finetune). 주면 평가 기록의 모델 digest를 "
                             "어댑터 파일과 대조한다. 주지 않으면 '확인 불가'로 적는다")
    parser.add_argument("--out", required=True, help="결과 Markdown 파일")
    args = parser.parse_args()
    fold_of = json.loads(Path(args.folds).read_text(encoding="utf-8"))["problems"]
    tuned_runs = [run for directory in args.tuned for run in read_runs(directory)]
    result = compare(read_runs(args.base), tuned_runs, fold_of, args.base_name, args.tuned_prefix)
    if not result["pairs"]:
        sys.exit("짝지을 실행이 없습니다.")
    check = verify(result, args.tuned_prefix, args.train_root)
    text = markdown(result, args.base_name, args.tuned_prefix) + "\n".join(verification_lines(check)) + "\n"
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    if check["mismatched"]:
        sys.exit(5)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글과 일부 기호를 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
