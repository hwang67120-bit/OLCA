#!/usr/bin/env python3
"""저장된 답안 본문을 과제의 다른 버전으로 다시 채점한다. 모델은 부르지 않는다.

  python3 scripts/experiments/rejudge.py --records <결과 폴더>... --tasks-dir coding-tasks-v2 --out <새 폴더>

- 결과 폴더(coding-runs/<실행 id>/result.json, attempt-N/body.txt)는 읽기만 한다.
- 새 과제 폴더에 있는 과제의 시도만 고르고, 같은 본문은 한 번만 채점한다.
- 본문을 그대로 실행기에 넣어(--inject) 1차 시도의 판정을 읽는다. 답안을 새로 쓰거나 고치지 않는다.
- 보고서에는 본문을 싣지 않고 SHA-256과 실행 id만 적는다.
"""
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import answer_scan  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
JUDGED = ("PASSED", "TESTS_FAILED", "TIMEOUT", "CRASHED", "COMPILE_ERROR", "OPERATION_BLOCKED", "RULE_VIOLATION")
PROMPT_FILES = ("task.md", "task.properties", "Solution.java", "solution.py")


def matrix():
    spec = importlib.util.spec_from_file_location("run_matrix", Path(__file__).with_name("run-matrix.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def task_names(tasks_dir):
    return sorted(p.name for p in Path(tasks_dir).iterdir() if (p / "task.properties").is_file())


def prompt_differences(original, changed, task):
    """모델 요청에 들어가는 것(요구사항, 선언, 템플릿, 공개 사례)이 두 버전에서 같은지."""
    rows = []
    for name in PROMPT_FILES:
        a, b = Path(original) / task / name, Path(changed) / task / name
        if a.is_file() != b.is_file() or (a.is_file() and a.read_bytes() != b.read_bytes()):
            rows.append(name)

    def cases(folder):
        path = Path(folder) / task / "cases.tsv"
        return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.is_file() else None

    a, b = cases(original), cases(changed)
    if a is None or b is None:
        rows.append("cases.tsv 없음")
        return rows, None
    public = lambda rows_: [r for r in rows_ if r.split("\t")[1] == "public"]
    if public(a) != public(b):
        rows.append("공개 사례")
    return rows, {"kept": sum(r in b for r in a), "removed": sum(r not in b for r in a),
                  "added": sum(r not in a for r in b), "original": len(a), "changed": len(b)}


def collect(records, tasks, only_outcomes=None):
    """(과제, 본문 해시) → 본문과 그 본문이 나온 시도들. only_outcomes를 주면 그 판정을 받은 적 있는 본문만 남긴다."""
    bodies, skipped = {}, Counter()
    for folder in records:
        for result_file in sorted(Path(folder).glob("coding-runs/*/result.json")):
            try:
                result = json.loads(result_file.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                skipped["result.json을 읽지 못함"] += 1
                continue
            if result.get("taskId") not in tasks:
                continue
            for attempt in result.get("attempts") or []:
                if attempt.get("outcome") not in JUDGED:
                    skipped["채점되지 않은 시도(%s)" % attempt.get("outcome")] += 1
                    continue
                body_file = result_file.parent / str(attempt.get("directory") or "") / "body.txt"
                if not body_file.is_file():
                    skipped["body.txt 없음"] += 1
                    continue
                body = body_file.read_text(encoding="utf-8").rstrip("\n")
                key = (result["taskId"], hashlib.sha256(body.encode("utf-8")).hexdigest())
                entry = bodies.setdefault(key, {"body": body, "attempts": []})
                entry["attempts"].append({"records": str(folder), "runId": result.get("runId"),
                                          "attempt": attempt.get("attempt"), "outcome": attempt.get("outcome"),
                                          "holdoutFailed": attempt.get("holdoutFailed"),
                                          "publicFailed": attempt.get("publicFailed")})
    if only_outcomes:
        kept = {key: entry for key, entry in bodies.items()
                if any(a["outcome"] in only_outcomes for a in entry["attempts"])}
        skipped["고른 판정을 받은 적 없는 본문"] += len(bodies) - len(kept)
        bodies = kept
    return bodies, skipped


def judge(args, class_path, task, body, work):
    work.mkdir(parents=True, exist_ok=True)
    fence = "java" if task.startswith("java-") else "python"
    response = work / "response.txt"
    response.write_text("```%s\n%s\n```\n" % (fence, body), encoding="utf-8")
    command = ["java", "-cp", class_path, "com.example.olca.coding.cli.CodingRunCli", "--task", task,
               "--inject-1", str(response), "--inject-2", str(response), "--no-evidence",
               "--runtime", args.runtime, "--quiet", "--root", str(ROOT),
               "--tasks-dir", str(Path(args.tasks_dir).resolve()), "--runs-dir", str(work / "coding-runs"),
               "--policy-version", args.policy_version]
    try:
        done = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=args.run_timeout)
        lines = [l for l in done.stdout.decode("utf-8", errors="replace").splitlines() if l.startswith("{")]
        if not lines:
            raise RuntimeError(done.stderr.decode("utf-8", errors="replace").strip()[-300:] or "결과가 없습니다.")
        first = (json.loads(lines[-1]).get("attempts") or [{}])[0]
        return {"outcome": first.get("outcome", "RUN_ERROR"), "publicFailed": first.get("publicFailed"),
                "holdoutFailed": first.get("holdoutFailed"), "detail": None}
    except (subprocess.TimeoutExpired, RuntimeError, ValueError, OSError) as error:
        return {"outcome": "RUN_ERROR", "publicFailed": None, "holdoutFailed": None, "detail": str(error)}


def summarize(rows, differences, skipped, args):
    out = ["# 저장된 답안의 재채점", "",
           "원본 기록: %s" % ", ".join("`%s`" % r for r in args.records),
           "새 과제 폴더: `%s` · 기준 과제 폴더: `%s` · 판정 환경: %s · 허용 연산 정책 %s판%s" % (
               args.tasks_dir, args.original_tasks_dir, args.runtime, args.policy_version,
               " · 고른 원래 판정: " + args.only_outcomes if args.only_outcomes else ""),
           "", "모델은 부르지 않았고, 저장된 본문을 그대로 넣어 1차 판정만 읽었습니다. 같은 본문은 한 번만 채점했습니다.", "",
           "## 과제 버전 대조", "",
           "| 과제 | 모델 요청에 들어가는 것 | 사례 수(기준 → 새) | 유지 | 삭제 | 추가 |", "|---|---|---|---:|---:|---:|"]
    for task, (changed, cases) in sorted(differences.items()):
        out.append("| %s | %s | %s | %s | %s | %s |" % (
            task, "같음" if not changed else "다름: " + ", ".join(changed),
            "%d → %d" % (cases["original"], cases["changed"]) if cases else "-",
            *( (cases["kept"], cases["removed"], cases["added"]) if cases else ("-", "-", "-"))))
    out += ["", "모델 요청에 들어가는 것이 다르면 저장된 답안은 다른 요청에 대한 답이므로, 재채점 결과를 새 측정 대신 쓸 수 없습니다.", "",
            "## 판정 변화 (고유 본문 수 / 그 본문이 나온 시도 수)", "",
            "| 과제 | 원래 판정 | 새 판정 | 고유 본문 | 시도 | 동일성 비교 후보가 있는 본문 |", "|---|---|---|---:|---:|---:|"]
    table = defaultdict(lambda: [0, 0, 0])
    for row in rows:
        for outcome, count in sorted(row["originalOutcomes"].items()):
            cell = table[(row["taskId"], outcome, row["outcome"])]
            cell[0] += 1
            cell[1] += count
            cell[2] += bool(row["identityComparisons"])
    for (task, old, new), (bodies, attempts, flagged) in sorted(table.items()):
        out.append("| %s | %s | %s | %d | %d | %d |" % (task, old, new, bodies, attempts, flagged))
    out += ["", "동일성 비교 후보: Java는 상자에 든 정수 둘을 `==`/`!=`로, Python은 None·참·거짓이 아닌 값을 `is`로 견주는 줄이 있는 본문입니다. "
            "타입 정보 없이 글자만 보고 고른 것이라 놓치거나 잘못 잡을 수 있습니다.", "",
            "## 원래 통과했다가 새 버전에서 통과하지 못한 본문", ""]
    lost = [r for r in rows if "PASSED" in r["originalOutcomes"] and r["outcome"] != "PASSED"]
    if lost:
        out += ["| 과제 | 본문 SHA-256 앞 12자 | 새 판정 | 공개 실패 | 비공개 실패 | 원래 통과한 시도 수 | 동일성 비교 후보 줄 수 | 예시 실행 id (시도) |",
                "|---|---|---|---:|---:|---:|---:|---|"]
        for r in lost:
            example = next(a for a in r["attempts"] if a["outcome"] == "PASSED")
            out.append("| %s | %s | %s | %s | %s | %d | %d | %s (%s) |" % (
                r["taskId"], r["sha256"][:12], r["outcome"], r["publicFailed"], r["holdoutFailed"],
                r["originalOutcomes"]["PASSED"], len(r["identityComparisons"] or []), example["runId"], example["attempt"]))
    else:
        out.append("없음.")
    out += ["", "## 원래 통과하지 못했다가 새 버전에서 통과한 본문", ""]
    gained = [r for r in rows if "PASSED" not in r["originalOutcomes"] and r["outcome"] == "PASSED"]
    out += ["%d개. 사례를 더하기만 했다면 0이어야 하고, 허용 연산을 넓혔다면 막혔던 본문이 여기에 나옵니다." % len(gained)]
    if gained:
        out += ["", "| 과제 | 본문 SHA-256 앞 12자 | 원래 판정별 시도 수 | 예시 실행 id (시도) |", "|---|---|---|---|"]
        out += ["| %s | %s | %s | %s (%s) |" % (
            r["taskId"], r["sha256"][:12], ", ".join("%s %d" % item for item in sorted(r["originalOutcomes"].items())),
            r["attempts"][0]["runId"], r["attempts"][0]["attempt"]) for r in gained]
    out += ["", "## 다시 채점하지 못한 것", ""]
    errors = [r for r in rows if r["outcome"] in ("RUN_ERROR", "ENVIRONMENT_ERROR")]
    out += ["재채점 중 환경 문제로 판정을 얻지 못한 본문 %d개." % len(errors)]
    out += ["- %s %s: %s" % (r["taskId"], r["sha256"][:12], (r["detail"] or r["outcome"]).replace("\n", " ")[:200]) for r in errors]
    out += ["- 건너뜀 · %s: %d" % item for item in sorted(skipped.items())]
    return "\n".join(out) + "\n"


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="저장된 답안을 과제의 다른 버전으로 재채점")
    parser.add_argument("--records", required=True, nargs="+", help="결과 폴더(coding-runs를 담은 폴더). 읽기만 함")
    parser.add_argument("--tasks-dir", required=True, help="다시 채점할 과제 버전의 폴더")
    parser.add_argument("--original-tasks-dir", default=str(ROOT / "coding-tasks"))
    parser.add_argument("--out", required=True, help="새 폴더. 결과 폴더 안이면 거부")
    parser.add_argument("--runtime", choices=("docker", "local"), default="docker")
    parser.add_argument("--classpath", default="")
    parser.add_argument("--run-timeout", type=int, default=600)
    parser.add_argument("--policy-version", choices=("1", "2"), default="1", help="허용 연산 정책의 판 (기본 1)")
    parser.add_argument("--tasks", default="", help="쉼표로 구분한 과제 id. 비우면 과제 폴더 전체")
    parser.add_argument("--only-outcomes", default="",
                        help="쉼표로 구분한 원래 판정. 주면 그 판정을 받은 적 있는 본문만 다시 채점 (예: OPERATION_BLOCKED,RULE_VIOLATION)")
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for folder in args.records:
        folder = Path(folder).resolve()
        if not (folder / "coding-runs").is_dir():
            print("coding-runs 폴더가 없습니다: %s" % folder, file=sys.stderr)
            return 2
        if out == folder or folder in out.parents:
            print("--out은 결과 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    if out.exists() and any(out.iterdir()):
        print("--out 폴더가 비어 있지 않습니다: %s" % out, file=sys.stderr)
        return 2
    tasks = task_names(args.tasks_dir)
    if args.tasks:
        chosen = [t.strip() for t in args.tasks.split(",") if t.strip()]
        unknown = [t for t in chosen if t not in tasks]
        if unknown:
            print("과제 폴더에 없는 과제: %s" % ", ".join(unknown), file=sys.stderr)
            return 2
        tasks = chosen
    only = set(o.strip() for o in args.only_outcomes.split(",") if o.strip())
    differences = {task: prompt_differences(args.original_tasks_dir, args.tasks_dir, task) for task in tasks}
    bodies, skipped = collect(args.records, set(tasks), only)
    class_path = args.classpath or matrix().classpath()
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for index, ((task, digest), entry) in enumerate(sorted(bodies.items()), 1):
        verdict = judge(args, class_path, task, entry["body"], out / "work" / task / digest[:12])
        row = {"taskId": task, "sha256": digest,
               "originalOutcomes": dict(Counter(a["outcome"] for a in entry["attempts"])),
               "identityComparisons": [line for line, _ in answer_scan.identity_comparisons(task, entry["body"]) or []],
               "attempts": entry["attempts"], **verdict}
        rows.append(row)
        print("[%d/%d] %s %s: %s → %s" % (index, len(bodies), task, digest[:12],
                                          "/".join(sorted(row["originalOutcomes"])), row["outcome"]), flush=True)
        with open(out / "rejudge.jsonl", "a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    text = summarize(rows, differences, skipped, args)
    (out / "rejudge.md").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
