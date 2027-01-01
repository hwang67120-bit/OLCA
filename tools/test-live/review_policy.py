"""Display public-spec checks as they run. Never load model outputs or test cases."""
import argparse
import csv
import json
import re
from pathlib import Path
import shlex
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_job import live_job
from monitor import ROOT

DOC = ROOT / "docs/experiments"


def reference():
    with (DOC / "2027-01-01-coding-memory-requirements-reference.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 25 or len({r["problem"] for r in rows}) != 25:
        raise ValueError("expected 25 distinct reference problems")
    ref = {}
    for row in rows:
        for lang in ("java", "python"):
            key = lang + "-" + row["problem"]
            java = lang == "java"
            extra = row["secondInput"]
            arg = "List<Integer> input" if java else "values: list[int]"
            if extra:
                arg += ", " + ("int " + extra if java else extra + ": int")
            returns = {"list": "List<Integer>" if java else "list[int]",
                       "int": "int", "bool": "boolean" if java else "bool"}
            ref[key] = (lang, arg, returns[row["returns"]], {"IMMUTABLE", *row["expectedSignals"].split()})
    return ref


def verify_spec(row, expected):
    lang, arg, returns, wanted = expected
    actual = row["facts"]
    evidence = actual["evidence"]
    seen = set(evidence)
    errors = []
    if actual["language"] != lang or actual["declaration"] != {"input":arg, "returns":returns}:
        errors.append("선언 불일치")
    if wanted - seen:
        errors.append("누락 " + ",".join(sorted(wanted - seen)))
    if seen - wanted:
        errors.append("추가 " + ",".join(sorted(seen - wanted)))
    if not all(evidence.values()):
        errors.append("근거 없음")
    return errors


def previous_reviews():
    with (DOC / "2027-01-01-coding-memory-relevance.csv").open(encoding="utf-8-sig") as f:
        labels = {}
        for r in csv.DictReader(f):
            task = r["과제 ID"]
            labels[task] = {r[f"기억 {n} ID"]: r[f"기억 {n} 적합성"]
                            for n in (1, 2) if r[f"기억 {n} ID"]}
            missed = r["검토한 기존 누락 ID"]
            if missed:
                labels[task][missed] = "누락 후보"
    with (DOC / "2027-01-01-coding-memory-retrieval-v2.csv").open(encoding="utf-8-sig") as f:
        baseline = {r["과제 ID"]: re.findall(r"([a-z0-9-]+) \(", r["개선 후 ID (점수·기존 검토 여부)"])
                    for r in csv.DictReader(f)}
    return labels, baseline


def verify_policy(row, labels, baseline, errors):
    task = row["task"]
    decisions = row["decisions"]
    used = [d["id"] for d in decisions if d["action"] == "USE"]
    if row["before"] != baseline[task] or not row["sameCandidates"] or not row["sameFacts"]:
        errors.append("기준 검색 또는 분석 불일치")
    if (row["controlIds"] != row["before"] or not row["sameFields"]
            or row["samePrefix"] != (used == row["controlIds"])):
        errors.append("6단계 대조 조건 불일치")
    if len({d["id"] for d in decisions}) != len(decisions) or len(decisions) != row["candidateCount"]:
        errors.append("후보 수 또는 ID 중복")
    if used != row["selected"] or len(used) > 2 or row["totalChars"] > 240:
        errors.append("실제 요청 구성 불일치")
    if not used and row["memoryChars"]:
        errors.append("기억 미사용인데 문구가 남음")
    row["labels"] = labels[task]
    groups = {"USE":"사용", "DEFER":"보류", "EXCLUDE":"제외"}
    items = []
    for d in decisions:
        if not d["reason"] or d["action"] not in groups:
            errors.append("판단 사유 또는 분류 누락")
        else:
            items.append(f"{d['id']} {groups[d['action']]} · {d['reason']}")
    return " / ".join(items) or "검색 후보 없음"


def command(args):
    job = """set -eu
cd {repo}
export JAVA_HOME="$HOME/.sdkman/candidates/java/current"
export PATH="$JAVA_HOME/bin:$PATH"
tmp=$(mktemp -d)
./gradlew --offline -q codingClasspath > "$tmp/classpath.txt"
cp=$(sed -n 's/^CODING_CLASSPATH=//p' "$tmp/classpath.txt")
test -n "$cp"
javac -proc:none -encoding UTF-8 -cp "$cp" -d "$tmp" tools/test-live/MemoryAudit.java
java -cp "$tmp:$cp" com.example.olca.coding.core.MemoryAudit {stage} "$tmp"
""".format(repo=shlex.quote(args.repo), stage=args.policy_stage)
    return ["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
            "-o", "ConnectTimeout=10", "-i", args.identity, args.ssh, job]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ssh", required=True)
    p.add_argument("--identity", required=True)
    p.add_argument("--repo", required=True)
    p.add_argument("--policy-stage", type=int, choices=(9, 10), required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    if args.ssh.startswith("-"):
        p.error("invalid destination")
    args.out.mkdir(parents=True, exist_ok=False)
    decide = args.policy_stage == 10
    title = "10단계 · 기억 사용·보류·제외 판단" if decide else "9단계 · 공개 요구사항 분석"
    with live_job(title, "Java 25개와 Python 25개 · 모델 호출 없음",
                  50, args.out/"live.json") as ui:
        ref = reference()
        if decide:
            labels, baseline = previous_reviews()
            if labels.keys() != ref.keys() or baseline.keys() != ref.keys():
                raise ValueError("reference task mismatch")
        ui.phase("노트북의 Java 분석기 준비 중")
        with (args.out/"review.jsonl").open("x", encoding="utf8") as log, subprocess.Popen(
                command(args), stdout=subprocess.PIPE, encoding="utf8", text=True) as proc:
            for line in proc.stdout:
                row = json.loads(line)
                task = row["task"]
                errors = verify_spec(row, ref.pop(task))
                detail = ", ".join(row["facts"]["evidence"])
                if decide:
                    detail = verify_policy(row, labels, baseline, errors)
                row["errors"] = errors
                print(json.dumps(row, ensure_ascii=False), file=log, flush=True)
                if errors:
                    print(task, errors, flush=True)
                ui.checked(task, " / ".join(errors) if errors else detail, not errors)
        if proc.returncode or ref or ui.errors:
            raise SystemExit("incomplete or mismatched review")


if __name__ == "__main__":
    main()
