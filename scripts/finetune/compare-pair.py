#!/usr/bin/env python3
"""11차: 학습 조건 A(정답 코드)와 B(수정 과정)를 과제 단위로 짝지어 견주고, 누출과 학습량 일치를 확인한다.

모델 이름은 a-fold<묶음>, b-fold<묶음>이어야 한다. 과제의 문제가 속한 묶음의 모델로 돌린 실행만 센다.

확인하는 것(하나라도 어긋나면 표 위에 적고 종료 코드 5):
- 학습에 쓴 사례가 모두 평가 묶음 밖의 문제인가 (train.json의 caseIds ↔ cases.jsonl ↔ folds.json)
- 묶음마다 두 조건이 같은 사례를 썼는가
- 묶음마다 두 조건의 업데이트 수가 같은가, 손실 대상 토큰 수 차이가 허용 범위 안인가
- 열 번의 학습이 같은 기반 모델·양자화·LoRA 설정·시드·길이 상한·라이브러리 버전을 썼는가
- 평가 실행이 모두 근거 없음, 기존 흐름(재시도 1회), 같은 커밋, 같은 시드인가
- 평가에 쓴 모델의 digest가 학습 결과 파일과 같은가 (어댑터 파일이 이 환경에 있을 때만)

사용:
  python scripts/finetune/compare-pair.py --data experiments/eleventh/data --train-root experiments/eleventh \
      --evals experiments/eleventh/eval-fold-0 … experiments/eleventh/eval-fold-4 --out experiments/eleventh/compare.md
"""
import argparse
import hashlib
import json
import sys
from math import comb
from pathlib import Path

UNVERIFIABLE = ("ENV_UNVERIFIABLE", "RUN_ERROR")


def problem_of(task_id):
    return task_id.split("-", 1)[1] if "-" in task_id else task_id


def read_jsonl(path):
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def state(run):
    """판단표의 네 상태."""
    if run["status"] == "PASS_FIRST_TRY":
        return "1차 통과"
    if run["status"] == "PASS_AFTER_FIX":
        return "재시도 통과"
    if run["status"] in UNVERIFIABLE:
        return "확인 불가"
    return "최종 실패"


def first_passed(run):
    return run["status"] == "PASS_FIRST_TRY"


def final_passed(run):
    return run["status"] in ("PASS_FIRST_TRY", "PASS_AFTER_FIX")


def retried(run):
    """1차가 통과하지 못했고 실제로 두 번째 답안을 냈다."""
    return not first_passed(run) and (run.get("attempts") or 0) >= 2


def sign_test(wins, losses):
    total = wins + losses
    if total == 0:
        return None
    return min(1.0, 2 * sum(comb(total, k) for k in range(0, min(wins, losses) + 1)) / 2**total)


def file_digest(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        while block := stream.read(1 << 22):
            digest.update(block)
    return digest.hexdigest()


def verify_training(data_dir, train_root):
    """(문제 목록, 정보 목록, 묶음별 학습량 행)."""
    folds = json.loads((Path(data_dir) / "folds.json").read_text(encoding="utf-8"))
    fold_of = folds["problems"]
    case_problem = {case["caseId"]: case["problem"] for case in read_jsonl(Path(data_dir) / "cases.jsonl")}
    problems, notes, rows, fixed, digests = [], [], [], {}, {}
    for fold in range(folds["folds"]):
        records = {}
        for condition in ("A", "B"):
            directory = Path(train_root) / ("%s-fold-%d" % (condition.lower(), fold))
            try:
                record = json.loads((directory / "train.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                problems.append("묶음 %d 조건 %s: train.json이 없습니다(%s)." % (fold, condition, directory))
                continue
            records[condition] = record
            name = "%s-fold%d" % (condition.lower(), fold)
            if record.get("condition") != condition or record.get("fold") != fold:
                problems.append("%s: train.json의 조건·묶음이 폴더 이름과 다릅니다." % name)
            unknown = [case for case in record.get("caseIds", []) if case not in case_problem]
            leaked = sorted({case_problem[case] for case in record.get("caseIds", [])
                             if case in case_problem and fold_of.get(case_problem[case]) == fold})
            if unknown:
                problems.append("%s: cases.jsonl에 없는 사례 %d개로 학습했습니다." % (name, len(unknown)))
            if leaked:
                problems.append("%s: 평가할 문제의 사례로 학습했습니다: %s" % (name, ", ".join(leaked)))
            expected_held = sorted(problem for problem, value in fold_of.items() if value == fold)
            if record.get("heldOutProblems") != expected_held:
                problems.append("%s: 빼 둔 문제 목록이 folds.json과 다릅니다." % name)
            fixed[name] = json.dumps(dict(model=record.get("baseModel"), revision=record.get("baseRevision"),
                                          quantization=record.get("quantization"), settings=record.get("settings"),
                                          versions=record.get("versions")), ensure_ascii=False, sort_keys=True)
            for file_name in ("adapter_model.safetensors", "adapter_model.bin"):
                if (directory / "adapter" / file_name).is_file():
                    digests[name] = file_digest(directory / "adapter" / file_name)
                    break
        if len(records) < 2:
            continue
        a, b = records["A"], records["B"]
        if a.get("caseIds") != b.get("caseIds"):
            problems.append("묶음 %d: 두 조건이 쓴 사례가 다릅니다." % fold)
        if a["trained"]["updates"] != b["trained"]["updates"]:
            problems.append("묶음 %d: 업데이트 수가 다릅니다(A %d, B %d)." % (fold, a["trained"]["updates"], b["trained"]["updates"]))
        tolerance = a["settings"]["tokenTolerance"]
        difference = abs(a["trained"]["lossTokens"] - b["trained"]["lossTokens"]) / b["trained"]["lossTokens"]
        if difference > tolerance:
            problems.append("묶음 %d: 손실 대상 토큰 수 차이 %.1f%%가 허용 %.1f%%를 넘습니다."
                            % (fold, difference * 100, tolerance * 100))
        rows.append(dict(fold=fold, cases=len(a.get("caseIds", [])), dropped=len(a["plan"]["droppedForLength"]),
                         difference=difference, tolerance=tolerance, A=a["trained"], B=b["trained"],
                         peak=(a.get("peakReservedGib"), b.get("peakReservedGib")),
                         lastLoss=(a["meanLossPerEpoch"][-1], b["meanLossPerEpoch"][-1])))
    if len(set(fixed.values())) > 1:
        problems.append("학습마다 기반 모델·양자화·설정·버전이 같지 않습니다: " + ", ".join(sorted(fixed)))
    elif fixed:
        notes.append("학습 %d번이 같은 기반 모델·양자화·LoRA 설정·시드·길이 상한·라이브러리 버전을 썼습니다." % len(fixed))
    return problems, notes, rows, fold_of, digests


def gather(eval_dirs, fold_of, digests):
    """평가 실행을 과제별 A·B 짝으로 모은다."""
    problems, notes, by_task, wrong_fold = [], [], {}, 0
    commits, seeds, checked = set(), set(), 0
    for directory in eval_dirs:
        for run in read_jsonl(Path(directory) / "runs.jsonl"):
            model = run.get("model") or ""
            condition, _, fold_text = model.partition("-fold")
            if condition not in ("a", "b") or not fold_text.isdigit():
                problems.append("모델 이름에서 조건·묶음을 읽지 못했습니다: %s" % model)
                continue
            if fold_of.get(problem_of(run["taskId"])) != int(fold_text):
                wrong_fold += 1
                continue
            if run.get("evidence") or run.get("selfCheck"):
                problems.append("%s · %s: 근거 없음·기존 흐름이 아닌 실행입니다." % (model, run["taskId"]))
                continue
            commits.add(run.get("commit"))
            seeds.add(run.get("seed"))
            if model in digests:
                checked += 1
                if run.get("modelDigest") != digests[model]:
                    problems.append("%s · %s: 평가에 쓴 모델의 digest가 학습 결과 파일과 다릅니다." % (model, run["taskId"]))
            by_task.setdefault(run["taskId"], {})[condition.upper()] = run        # 다시 돌렸으면 나중 것
    if wrong_fold:
        problems.append("그 문제를 학습에 쓴 모델로 돌린 실행 %d개를 뺐습니다(답을 본 실행)." % wrong_fold)
    if len(commits) > 1:
        problems.append("평가 실행의 커밋이 여러 개입니다: %s" % ", ".join(sorted(str(commit) for commit in commits)))
    if len(seeds) > 1:
        problems.append("평가 실행의 시드가 여러 개입니다: %s" % ", ".join(sorted(str(seed) for seed in seeds)))
    notes.append("모델 digest를 학습 결과 파일과 대조한 실행 %d개." % checked if checked
                 else "어댑터 파일이 이 환경에 없어 모델 digest는 대조하지 않았습니다.")
    return problems, notes, by_task


def tally(by_task):
    rows, valid, excluded = [], [], []
    for task in sorted(by_task):
        a, b = by_task[task].get("A"), by_task[task].get("B")
        rows.append((task, a, b))
        if a is None or b is None or state(a) == "확인 불가" or state(b) == "확인 불가":
            excluded.append((task, a, b))
        else:
            valid.append((task, a, b))

    def both(test):
        return dict(A=sum(test(a) for _, a, _ in valid), B=sum(test(b) for _, _, b in valid),
                    onlyA=sum(test(a) and not test(b) for _, a, b in valid),
                    onlyB=sum(test(b) and not test(a) for _, a, b in valid))

    first, final = both(first_passed), both(final_passed)
    first["p"] = sign_test(first["onlyB"], first["onlyA"])
    final["p"] = sign_test(final["onlyB"], final["onlyA"])
    retry = {name: dict(retried=sum(retried(run) for run in runs), recovered=sum(retried(run) and final_passed(run) for run in runs),
                        firstFailed=sum(not first_passed(run) for run in runs))
             for name, runs in (("A", [a for _, a, _ in valid]), ("B", [b for _, _, b in valid]))}
    shared = [(a, b) for _, a, b in valid if retried(a) and retried(b)]
    shared_retry = dict(tasks=len(shared), both=sum(final_passed(a) and final_passed(b) for a, b in shared),
                        onlyA=sum(final_passed(a) and not final_passed(b) for a, b in shared),
                        onlyB=sum(final_passed(b) and not final_passed(a) for a, b in shared),
                        neither=sum(not final_passed(a) and not final_passed(b) for a, b in shared))
    first_outcomes = {name: {} for name in ("A", "B")}
    for _, a, b in valid:
        for name, run in (("A", a), ("B", b)):
            outcome = run.get("firstOutcome") or "-"
            first_outcomes[name][outcome] = first_outcomes[name].get(outcome, 0) + 1
    return dict(rows=rows, valid=valid, excluded=excluded, first=first, final=final, retry=retry,
                sharedRetry=shared_retry, firstOutcomes=first_outcomes)


def detail(run):
    if run is None:
        return "실행 없음"
    text = state(run)
    if run["status"] == "RULE_VIOLATION":
        text += " (규칙 위반)"
    if text.startswith("확인 불가"):
        text += " (%s: %s)" % (run["status"], (run.get("detail") or "").strip().splitlines()[0][:80] if run.get("detail") else "사유 기록 없음")
    return text


def markdown(problems, notes, training, result):
    valid = len(result["valid"])
    p = lambda value: "-" if value is None else "%.3f" % value
    lines = ["# 11차: 정답 코드 학습(A)과 수정 과정 학습(B) 비교", "", "## 누출과 학습량 확인", ""]
    lines += ["**어긋난 항목이 있습니다. 아래 결과는 그대로 믿으면 안 됩니다.**", ""] + ["- " + item for item in problems] \
        if problems else ["어긋난 항목이 없습니다."]
    lines += [""] + ["- " + item for item in notes] + [""]
    lines += ["| 묶음 | 사례 | 길이 초과로 뺀 사례 | 업데이트 A / B | 손실 대상 토큰 A / B | 차이 (허용) | 입력 토큰 A / B | 통과 본문 노출 A / B | 마지막 에포크 손실 A / B | GPU 예약 최고 A / B |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for row in training:
        a, b = row["A"], row["B"]
        lines.append("| %d | %d | %d | %d / %d | %d / %d | %.1f%% (%.0f%%) | %d / %d | %d / %d | %s / %s | %s / %s |" % (
            row["fold"], row["cases"], row["dropped"], a["updates"], b["updates"], a["lossTokens"], b["lossTokens"],
            row["difference"] * 100, row["tolerance"] * 100, a["inputTokens"], b["inputTokens"],
            a["passBodyExposures"], b["passBodyExposures"], row["lastLoss"][0], row["lastLoss"][1], row["peak"][0], row["peak"][1]))
    lines += ["", "토큰과 노출 수는 학습 전체(모든 에포크)에서 실제로 손실 계산에 들어간 값입니다. "
              "A는 손실 대상 토큰을 B에 맞추려고 같은 예시를 더 넣으므로 통과 본문 노출이 많고, 그만큼 입력 토큰도 달라집니다. "
              "B의 수정 예시 입력에 들어가는 틀린 본문과 반례는 손실 대상이 아닙니다.", "",
              "## 판단표", "",
              "유효 평가 과제 %d개(두 조건 모두 판정까지 끝난 과제). 두 모델은 같은 1차 프롬프트를 받았고, "
              "재시도에서 각 모델이 받은 피드백은 자기 첫 답안에 대한 것입니다." % valid, "",
              "| 지표 | 분모 | A | B | A만 | B만 | 부호 검정 p |", "|---|---|---|---|---|---|---|"]
    first, final, retry = result["first"], result["final"], result["retry"]
    lines.append("| **1차 통과 (주지표)** | 유효 과제 %d | %d | %d | %d | %d | %s |" % (
        valid, first["A"], first["B"], first["onlyA"], first["onlyB"], p(first["p"])))
    lines.append("| 재시도로 추가 통과 | 실제 재시도한 과제 A %d · B %d (1차 실패 A %d · B %d) | %d | %d | | | |" % (
        retry["A"]["retried"], retry["B"]["retried"], retry["A"]["firstFailed"], retry["B"]["firstFailed"],
        retry["A"]["recovered"], retry["B"]["recovered"]))
    lines.append("| 최종 통과 | 유효 과제 %d | %d | %d | %d | %d | %s |" % (
        valid, final["A"], final["B"], final["onlyA"], final["onlyB"], p(final["p"])))
    shared = result["sharedRetry"]
    lines += ["", "둘 다 1차에 실패했고 둘 다 재시도한 과제 %d개: A만 복구 %d, B만 복구 %d, 둘 다 복구 %d, 둘 다 실패 %d."
              % (shared["tasks"], shared["onlyA"], shared["onlyB"], shared["both"], shared["neither"]), "",
              "1차 답안의 판정 결과(유효 과제): " + " / ".join(
                  "%s — %s" % (name, ", ".join("%s %d" % item for item in sorted(result["firstOutcomes"][name].items())))
                  for name in ("A", "B")), ""]
    for language in sorted({task.split("-", 1)[0] for task, _, _ in result["valid"]}):
        chosen = [(a, b) for task, a, b in result["valid"] if task.startswith(language + "-")]
        lines.append("- %s %d개: 1차 통과 A %d · B %d, 최종 통과 A %d · B %d" % (
            language, len(chosen), sum(first_passed(a) for a, _ in chosen), sum(first_passed(b) for _, b in chosen),
            sum(final_passed(a) for a, _ in chosen), sum(final_passed(b) for _, b in chosen)))
    lines += ["", "## 성적 비교에서 뺀 과제 (%d개)" % len(result["excluded"]), ""]
    lines += ["| 과제 | A | B |", "|---|---|---|"] + ["| %s | %s | %s |" % (task, detail(a), detail(b))
                                                     for task, a, b in result["excluded"]] if result["excluded"] else ["없음"]
    lines += ["", "## 과제별", "", "| 과제 | 묶음 모델 | A | B |", "|---|---|---|---|"]
    for task, a, b in result["rows"]:
        model = (a or b)["model"].split("-", 1)[1]
        lines.append("| %s | %s | %s | %s |" % (task, model, detail(a), detail(b)))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="11차 A/B 비교와 확인")
    parser.add_argument("--data", required=True)
    parser.add_argument("--train-root", required=True, help="a-fold-<k>, b-fold-<k> 폴더가 있는 곳")
    parser.add_argument("--evals", nargs="+", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    problems, notes, training, fold_of, digests = verify_training(args.data, args.train_root)
    eval_problems, eval_notes, by_task = gather(args.evals, fold_of, digests)
    if not by_task:
        sys.exit("짝지을 평가 실행이 없습니다.")
    problems += eval_problems
    text = markdown(problems, notes + eval_notes, training, tally(by_task))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    if problems:
        sys.exit(5)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글과 일부 기호를 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
