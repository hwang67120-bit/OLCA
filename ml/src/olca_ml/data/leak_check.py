#!/usr/bin/env python3
"""평가에서 모델이 낸 1차 답안이 학습 예시의 본문과 글자 그대로 같은지 센다(누출 대조용).

평가 문제를 학습에 넣은 어댑터(train-lora.py --leak-control)가 외운 답을 그대로 내는지,
문제를 빼고 학습한 어댑터와 기반 모델에서는 같은 일이 얼마나 일어나는지를 나란히 보기 위한 것이다.
본문은 읽어서 해시만 대조하고, 결과에는 본문을 쓰지 않는다.

사용:
  python3 ml/run.py data.leak_check --data experiments/lora-aa/data \
      --records experiments/lora-leak/eval/leak-s1 --out experiments/lora-leak/compare/leak-check/leak-s1

--records는 여러 폴더를 줄 수 있다(합쳐서 한 묶음으로 센다). 각 폴더에 runs.jsonl과 coding-runs/가 있어야 한다.
결과(<out>): leak-check.md, leak-check.json
"""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
from olca_ml.domain.status import PASS_STATUSES_FOR_TRAINING_DATA as PASSED



def example_hashes(data_dir):
    """과제 id → 그 과제의 학습 예시 본문 해시들."""
    found = defaultdict(set)
    with open(Path(data_dir) / "examples.jsonl", encoding="utf-8") as lines:
        for line in lines:
            if line.strip():
                example = json.loads(line)
                found[example["taskId"]].add(example["bodySha256"])
    return found


def body_hash(text):
    """build-dataset.py가 예시 본문에 쓰는 것과 같은 정리(끝의 줄바꿈만 뗀다) 뒤의 해시."""
    return hashlib.sha256(text.rstrip("\n").encode("utf-8")).hexdigest()


def check(data_dir, records):
    known = example_hashes(data_dir)
    rows = []
    for folder in records:
        folder = Path(folder)
        with open(folder / "runs.jsonl", encoding="utf-8") as lines:
            for line in lines:
                if not line.strip():
                    continue
                run = json.loads(line)
                path = folder / "coding-runs" / run["runId"] / "attempt-1" / "body.txt"
                digest = body_hash(path.read_text(encoding="utf-8")) if path.is_file() else None
                rows.append(dict(
                    taskId=run["taskId"], model=run["model"], runId=run["runId"], status=run["status"],
                    firstOutcome=run.get("firstOutcome"), firstBodySha256=digest,
                    examplesForTask=len(known.get(run["taskId"], ())),
                    sameAsExample=None if digest is None else digest in known.get(run["taskId"], ())))
    rows.sort(key=lambda row: (row["taskId"], row["model"], row["runId"]))
    same = [row for row in rows if row["sameAsExample"]]
    other = [row for row in rows if row["sameAsExample"] is False]
    first_passed = lambda group: sum(row["firstOutcome"] == "PASSED" for row in group)
    return dict(
        data=str(data_dir), records=[str(folder) for folder in records], runs=len(rows),
        bodyMissing=sum(row["sameAsExample"] is None for row in rows),
        sameAsExample=len(same), sameAsExampleFirstPassed=first_passed(same),
        different=len(other), differentFirstPassed=first_passed(other),
        differentFinalPassed=sum(row["status"] in PASSED for row in other),
        rows=rows)


def text(report):
    out = ["# 1차 답안과 학습 예시 본문의 대조", "",
           "- 학습 예시: `%s`" % report["data"],
           "- 평가 기록: %s" % ", ".join("`%s`" % folder for folder in report["records"]),
           "- 본문은 끝의 줄바꿈만 떼고 해시로 대조했습니다. 공백이나 이름이 조금만 달라도 다른 것으로 셉니다.", "",
           "| 구분 | 실행 | 1차 통과 |", "|---|---:|---:|",
           "| 학습 예시와 같은 본문 | %d | %d |" % (report["sameAsExample"], report["sameAsExampleFirstPassed"]),
           "| 다른 본문 | %d | %d |" % (report["different"], report["differentFirstPassed"]),
           "| 본문 파일 없음(형식 오류 등) | %d | - |" % report["bodyMissing"],
           "| 합계 | %d | |" % report["runs"], "",
           "## 실행별", "", "| 과제 | 모델 | 1차 결과 | 최종 상태 | 예시와 같음 | 그 과제의 예시 수 |", "|---|---|---|---|---|---:|"]
    mark = {True: "같음", False: "다름", None: "본문 없음"}
    out += ["| %s | %s | %s | %s | %s | %d |" % (row["taskId"], row["model"], row["firstOutcome"], row["status"],
                                              mark[row["sameAsExample"]], row["examplesForTask"])
            for row in report["rows"]]
    return "\n".join(out) + "\n"


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="1차 답안이 학습 예시와 같은지 대조")
    parser.add_argument("--data", required=True, help="build-dataset.py의 결과 폴더(examples.jsonl)")
    parser.add_argument("--records", required=True, nargs="+", help="평가 결과 폴더들")
    parser.add_argument("--out", required=True, help="결과를 쓸 폴더. 평가 폴더나 예시 폴더 안이면 거부")
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for source in list(args.records) + [args.data]:
        source = Path(source).resolve()
        if out == source or source in out.parents:
            print("--out은 읽는 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    report = check(args.data, args.records)
    out.mkdir(parents=True, exist_ok=True)
    (out / "leak-check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "leak-check.md").write_text(text(report), encoding="utf-8")
    print(text(report).split("## 실행별")[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
