#!/usr/bin/env python3
"""후보 선택 흐름(select<k>)을 같은 폴더의 다른 흐름과 나란히 놓는다. 폴더는 읽기만 한다.

사용:
  python3 ml/run.py analysis.select_flow_report --runs experiments/select-flow/qwen2.5-3b experiments/select-flow/gemma2-2b \
      --out experiments/select-flow/report
결과(<out>): select-flow.md, select-flow.json. 답안 본문은 읽지도 쓰지도 않는다.

- 근거 없는 실행만 센다. 흐름은 기록의 selfCheck 값(false=off, "retry2", "select3" 등) 그대로 나눈다.
- 같은 모델·과제·시드에서 두 흐름이 모두 판정된 실행만 짝지어 비교한다.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from olca_ml.domain.status import JUDGED_STATUSES as JUDGED, PASS_STATUSES as PASSED



def flow_of(run):
    return str(run.get("selfCheck") or "off")


def read(folders):
    latest = {}
    for folder in folders:
        with open(Path(folder) / "runs.jsonl", encoding="utf-8") as lines:
            for line in lines:
                if line.strip():
                    run = json.loads(line)
                    if not run.get("evidence"):   # 같은 조건이 다시 기록됐으면 마지막 것(환경 문제 뒤 재실행)
                        latest[(run["model"], flow_of(run), run["taskId"], str(run.get("seed")))] = run
    return list(latest.values())


def problem(task):
    return task.split("-", 1)[1]


def summarize(runs):
    seeds = sorted({str(run.get("seed")) for run in runs})
    per_seed = [sum(run["status"] in PASSED for run in runs if str(run.get("seed")) == seed) for seed in seeds]
    public_only = [run for run in runs if run["status"] == "FAIL_AFTER_RETRY"
                   and run.get("lastPublicFailed") == 0 and run.get("lastHoldoutFailed", 0) > 0]
    calls = [run.get("attempts", 0) for run in runs if run["status"] in JUDGED]
    return dict(
        runs=len(runs), seeds=seeds, tasks=len({run["taskId"] for run in runs}),
        notJudged=sum(run["status"] not in JUDGED for run in runs),
        statuses=dict(sorted(Counter(run["status"] for run in runs).items())),
        finalPassPerSeed=per_seed, finalPassMean=round(sum(per_seed) / len(per_seed), 2) if per_seed else None,
        firstTryPass=sum(run["status"] == "PASS_FIRST_TRY" for run in runs),
        passedAtAttempt=dict(sorted(Counter(str(run.get("attempts")) for run in runs if run["status"] in PASSED).items())),
        submittedButHiddenFailed=len(public_only),
        abortedAnswers=sum((run.get("outcomes") or []).count("ANSWER_ABORTED") for run in runs),
        answersPerRunMean=round(sum(calls) / len(calls), 2) if calls else None,
        **signals(runs))


def signals(runs):
    """모델 응답 쪽 기록: 길이 제한에 잘린 응답 수, 응답 하나의 평균 출력 토큰 수, 형식 오류가 한 번이라도 난 실행 수."""
    recorded = [run["responseSignals"] for run in runs if isinstance(run.get("responseSignals"), dict)]
    answered = sum(signal.get("answered", 0) for signal in recorded)
    tokens = [signal["outputTokens"] for signal in recorded if "outputTokens" in signal]
    return dict(
        cutByLength=sum(signal.get("cutByLength", 0) for signal in recorded),
        outputTokensPerAnswer=round(sum(tokens) / answered, 1) if tokens and answered else None,
        formatErrorAnswers=sum((run.get("outcomes") or []).count("FORMAT_ERROR") for run in runs),
        reasoningFirstRuns=sum(bool(run.get("reasoningFirst")) for run in runs),
        examplesShownRuns=sum(bool(run.get("examplesShown")) for run in runs),
        hardcodingSuspectedRuns=sum(bool(run.get("hardcodingSuspected")) for run in runs))


def pair(left, right):
    """같은 과제·시드에서 두 흐름이 모두 판정된 실행."""
    a = {(run["taskId"], str(run.get("seed"))): run for run in left if run["status"] in JUDGED}
    b = {(run["taskId"], str(run.get("seed"))): run for run in right if run["status"] in JUDGED}
    shared = sorted(set(a) & set(b))
    only_left = [key for key in shared if a[key]["status"] in PASSED and b[key]["status"] not in PASSED]
    only_right = [key for key in shared if b[key]["status"] in PASSED and a[key]["status"] not in PASSED]
    by_seed = defaultdict(lambda: [0, 0])
    for key in shared:
        by_seed[key[1]][0] += a[key]["status"] in PASSED
        by_seed[key[1]][1] += b[key]["status"] in PASSED
    first_only_left = [key for key in shared if a[key]["status"] == "PASS_FIRST_TRY" and b[key]["status"] != "PASS_FIRST_TRY"]
    first_only_right = [key for key in shared if b[key]["status"] == "PASS_FIRST_TRY" and a[key]["status"] != "PASS_FIRST_TRY"]
    return dict(firstTryBoth=sum(a[k]["status"] == "PASS_FIRST_TRY" and b[k]["status"] == "PASS_FIRST_TRY" for k in shared),
                firstTryOnlyFirst=len(first_only_left), firstTryOnlySecond=len(first_only_right),
                shared=len(shared), bothPass=sum(a[k]["status"] in PASSED and b[k]["status"] in PASSED for k in shared),
                onlyFirst=len(only_left), onlySecond=len(only_right),
                onlyFirstProblems=len({problem(key[0]) for key in only_left}),
                onlySecondProblems=len({problem(key[0]) for key in only_right}),
                passPerSeed={seed: "%d : %d" % tuple(counts) for seed, counts in sorted(by_seed.items())},
                onlyFirstTasks=dict(sorted(Counter(key[0] for key in only_left).items())),
                onlySecondTasks=dict(sorted(Counter(key[0] for key in only_right).items())))


def build(folders):
    runs = read(folders)
    groups = defaultdict(list)
    for run in runs:
        groups[(run["model"], flow_of(run))].append(run)
    models = sorted({model for model, _ in groups})
    flows = sorted({flow for _, flow in groups}, key=lambda flow: (not flow.startswith("select"), flow))
    pairs = []
    for model in models:
        for select in [flow for flow in flows if flow.startswith("select")]:
            for other in [flow for flow in flows if not flow.startswith(("select", "plan", "ex"))]:
                if (model, select) in groups and (model, other) in groups:
                    pairs.append(dict(model=model, first=select, second=other, **pair(groups[(model, select)], groups[(model, other)])))
        # 말로 먼저 쓴 흐름은 그것만 뺀 같은 흐름과 짝짓는다("plan-select3" 대 "select3", "plan" 대 "off").
        # 공개 사례를 첫 요청에 넣은 흐름도 같은 방식으로 짝짓는다("ex-select3" 대 "select3", "ex" 대 "off").
        for prefix in ("plan", "ex"):
            for changed in [flow for flow in flows if flow == prefix or flow.startswith(prefix + "-")]:
                base = changed[len(prefix) + 1:] or "off"
                if (model, changed) in groups and (model, base) in groups:
                    pairs.append(dict(model=model, first=changed, second=base,
                                      **pair(groups[(model, changed)], groups[(model, base)])))
    return dict(folders=[str(folder) for folder in folders], runs=len(runs),
                temperatures=sorted({run.get("temperature") for run in runs}, key=str),
                commits=sorted({str(run.get("commit")) for run in runs}),
                cells=[dict(model=model, flow=flow, **summarize(groups[(model, flow)]))
                       for model in models for flow in flows if (model, flow) in groups],
                pairs=pairs)


def text(report):
    out = ["# 후보 선택 흐름 대조", "", "근거 없는 실행 %d회. 온도 %s. 커밋 %s. 폴더는 읽기만 했습니다." % (
        report["runs"], ", ".join(map(str, report["temperatures"])), ", ".join(c[:7] for c in report["commits"])), "",
           "## 흐름별", "",
           "| 모델 | 흐름 | 실행 | 시드 | 최종 통과 평균 (시드별) | 1차 통과 | 통과한 시도 번호별 수 | 냈지만 비공개 실패 | 생성 중단된 후보 | 실행당 받은 답 평균 | 상태별 수 |",
           "|---|---|---:|---:|---|---:|---|---:|---:|---:|---|"]
    for c in report["cells"]:
        out.append("| %s | %s | %d%s | %d | %s (%s) | %d | %s | %d | %d | %s | %s |" % (
            c["model"], c["flow"], c["runs"], " (판정 안 됨 %d)" % c["notJudged"] if c["notJudged"] else "", len(c["seeds"]),
            c["finalPassMean"], ", ".join(map(str, c["finalPassPerSeed"])), c["firstTryPass"],
            ", ".join("%s번째 %d" % item for item in c["passedAtAttempt"].items()) or "-", c["submittedButHiddenFailed"],
            c["abortedAnswers"], c["answersPerRunMean"], ", ".join("%s %d" % item for item in c["statuses"].items())))
    out += ["",
            "- \"최종 통과 평균\"은 시드별 통과 수(과제 수 기준)의 평균입니다.",
            "- \"냈지만 비공개 실패\"는 마지막 답이 공개 사례를 모두 통과하고 비공개 사례에서 떨어진 실행입니다.",
            "- \"생성 중단된 후보\"는 모델 서버가 반복 생성을 감지해 끊은 요청 수입니다. 후보 선택 흐름은 그 후보를 버리고 다음을 받고, "
            "기존 흐름은 실행 전체가 ENV_UNVERIFIABLE로 끝나 짝에서 빠집니다.",
            "- \"실행당 받은 답 평균\"은 판정된 실행의 시도 수 평균입니다. 흐름마다 모델 호출 수가 얼마나 다른지 보여 줍니다.", "",
            "## 같은 과제·시드끼리", "",
            "| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 통과 | A만 통과 (문제 수) | B만 통과 (문제 수) | 시드별 통과 A : B |",
            "|---|---|---|---:|---:|---|---|---|"]
    for p in report["pairs"]:
        out.append("| %s | %s | %s | %d | %d | %d (%d) | %d (%d) | %s |" % (
            p["model"], p["first"], p["second"], p["shared"], p["bothPass"], p["onlyFirst"], p["onlyFirstProblems"],
            p["onlySecond"], p["onlySecondProblems"], ", ".join("%s → %s" % item for item in p["passPerSeed"].items())))
    out += ["", "## 1번째 답만 놓고 (같은 과제·시드끼리)", "",
            "| 모델 | 흐름 A | 흐름 B | 짝 | 둘 다 1차 통과 | A만 1차 통과 | B만 1차 통과 |", "|---|---|---|---:|---:|---:|---:|"]
    for p in report["pairs"]:
        out.append("| %s | %s | %s | %d | %d | %d | %d |" % (p["model"], p["first"], p["second"], p["shared"],
                                                          p["firstTryBoth"], p["firstTryOnlyFirst"], p["firstTryOnlySecond"]))
    out += ["", "## 응답 쪽 기록", "",
            "| 모델 | 흐름 | 길이 제한에 잘린 응답 | 응답 하나의 평균 출력 토큰 | 형식 오류가 난 답 | 말로 먼저로 기록된 실행 "
            "| 예시를 넣었다고 기록된 실행 | 사례 값을 베낀 것으로 의심된 실행 |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for c in report["cells"]:
        out.append("| %s | %s | %d | %s | %d | %d | %d | %d |" % (
            c["model"], c["flow"], c["cutByLength"],
            "-" if c["outputTokensPerAnswer"] is None else c["outputTokensPerAnswer"],
            c["formatErrorAnswers"], c["reasoningFirstRuns"], c["examplesShownRuns"], c["hardcodingSuspectedRuns"]))
    out += ["",
            "- 출력 토큰은 모델 서버가 알려 준 수(eval_count)입니다. 이 값을 기록하기 전의 실행은 \"-\"입니다.",
            "- Java와 Python 과제는 같은 문제를 공유합니다. 괄호 안은 문제 수(25개 기준)이고, 과제 수를 독립 표본으로 읽지 않습니다.",
            "- 다시 고치기(retry)와 여러 답 받기(select)를 비교할 때는 같은 시드에서 1번째 답이 같은 요청입니다(온도와 시드가 같음). "
            "갈리는 것은 2번째 이후입니다.",
            "- 풀이를 말로 먼저 쓰는 흐름(plan-)이나 공개 사례를 첫 요청에 넣는 흐름(ex-)을 그 기준 흐름과 비교할 때는 "
            "요청의 글이 달라 1번째 답부터 다른 요청입니다.",
            "- \"사례 값을 베낀 것으로 의심된 실행\"은 실행기가 남긴 표시(hardcodingSuspected)가 한 번이라도 붙은 실행입니다. "
            "예시를 넣은 흐름에서 이 수와 \"냈지만 비공개 실패\"가 함께 늘면 예시에 맞춰 쓴 답이 늘었다는 뜻입니다.", ""]
    return "\n".join(out)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="후보 선택 흐름 대조")
    parser.add_argument("--runs", required=True, nargs="+", help="run-matrix.py 결과 폴더들")
    parser.add_argument("--out", required=True, help="결과를 쓸 폴더. 읽는 폴더 안이면 거부")
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for folder in args.runs:
        source = Path(folder).resolve()
        if out == source or source in out.parents:
            print("--out은 읽는 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    report = build(args.runs)
    out.mkdir(parents=True, exist_ok=True)
    (out / "select-flow.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "select-flow.md").write_text(text(report), encoding="utf-8")
    print(text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
