#!/usr/bin/env python3
"""같은 조건을 두 번 돌린 두 결과 폴더를 실행 단위로 대조한다(A/A).

두 폴더는 읽기만 하고, 결과는 --out 폴더(두 폴더 밖)에 쓴다.
조건 간 차이를 읽기 전에, 같은 조건끼리 얼마나 달라지는지 재는 용도다.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

PASSED = ("PASS_FIRST_TRY", "PASS_AFTER_FIX")
SETUP_KEYS = ("commit", "uncommittedChanges", "models", "ollamaVersion", "temperature",
              "runtime", "seeds", "freshModel", "selfCheckFixes", "tasksDir", "taskDigests", "policyVersion")


def flow_of(run):
    return str(run.get("selfCheck") or "off")


def key_of(run):
    return (run["model"], bool(run.get("evidence")), flow_of(run), run["taskId"], run.get("seed"))


def load(folder):
    runs, duplicates = {}, 0
    with open(Path(folder) / "runs.jsonl", encoding="utf-8") as lines:
        for line in lines:
            if not line.strip():
                continue
            run = json.loads(line)
            key = key_of(run)
            duplicates += key in runs
            runs[key] = run
    conditions = {}
    path = Path(folder) / "conditions.json"
    if path.is_file():
        conditions = json.loads(path.read_text(encoding="utf-8"))
    return runs, duplicates, conditions


def setup_differences(a, b):
    rows = []
    for name in SETUP_KEYS:
        if a.get(name) != b.get(name):
            rows.append({"field": name, "a": a.get(name), "b": b.get(name)})
    return rows


def compare(a, b):
    groups = defaultdict(lambda: {"both": 0, "onlyA": 0, "onlyB": 0, "firstDiffers": 0,
                                  "outcomesDiffer": 0, "statusDiffers": 0, "passA": 0, "passB": 0,
                                  "passOnlyA": [], "passOnlyB": [], "firstPassA": 0, "firstPassB": 0,
                                  "firstDifferTasks": []})
    for key in sorted(set(a) | set(b), key=str):
        group = groups[(key[0], key[1], key[2])]
        if key not in a or key not in b:
            group["onlyA" if key in a else "onlyB"] += 1
            continue
        x, y = a[key], b[key]
        task = key[3] if key[4] is None else "%s@%s" % (key[3], key[4])
        group["both"] += 1
        px, py = x["status"] in PASSED, y["status"] in PASSED
        group["passA"] += px
        group["passB"] += py
        group["firstPassA"] += x["status"] == "PASS_FIRST_TRY"
        group["firstPassB"] += y["status"] == "PASS_FIRST_TRY"
        if x.get("firstOutcome") != y.get("firstOutcome"):
            group["firstDiffers"] += 1
            group["firstDifferTasks"].append(task)
        group["outcomesDiffer"] += x.get("outcomes") != y.get("outcomes")
        group["statusDiffers"] += x["status"] != y["status"]
        if px and not py:
            group["passOnlyA"].append(task)
        if py and not px:
            group["passOnlyB"].append(task)
    return [dict(model=k[0], evidence=k[1], flow=k[2], **v) for k, v in sorted(groups.items(), key=str)]


def text(report):
    out = ["# 같은 조건 반복 대조 (A/A)", "",
           "A: `%s` (기록 %d, 중복 %d)" % (report["a"], report["runsA"], report["duplicatesA"]),
           "B: `%s` (기록 %d, 중복 %d)" % (report["b"], report["runsB"], report["duplicatesB"]), ""]
    out += ["## 실행 조건 대조", ""]
    if not report["conditionsFound"]:
        out += ["conditions.json이 한쪽 이상에 없어 확인 불가.", ""]
    elif report["setupDifferences"]:
        out += ["| 항목 | A | B |", "|---|---|---|"]
        out += ["| %s | %s | %s |" % (r["field"], json.dumps(r["a"], ensure_ascii=False),
                                      json.dumps(r["b"], ensure_ascii=False)) for r in report["setupDifferences"]]
        out += ["", "조건이 다르므로 아래 차이는 반복 흔들림만으로 읽을 수 없습니다.", ""]
    else:
        out += ["대조한 항목(%s)이 모두 같음." % ", ".join(SETUP_KEYS), ""]
    out += ["## 조건별 차이", "",
            "| 모델 | 근거 | 흐름 | 양쪽 기록 | A만 | B만 | 1차 통과 A/B | 최종 통과 A/B | 1차 결과 다름 | 시도 결과열 다름 | 상태 다름 | A만 통과 | B만 통과 |",
            "|---|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|"]
    for g in report["groups"]:
        out.append("| %s | %s | %s | %d | %d | %d | %d / %d | %d / %d | %d | %d | %d | %d | %d |" % (
            g["model"], "있음" if g["evidence"] else "없음", g["flow"], g["both"], g["onlyA"], g["onlyB"],
            g["firstPassA"], g["firstPassB"], g["passA"], g["passB"], g["firstDiffers"],
            g["outcomesDiffer"], g["statusDiffers"], len(g["passOnlyA"]), len(g["passOnlyB"])))
    out += ["", "## 통과 여부가 갈린 과제", ""]
    rows = [(g, s, t) for g in report["groups"] for s, t in (("A만 통과", g["passOnlyA"]), ("B만 통과", g["passOnlyB"])) if t]
    if rows:
        out += ["| 모델 | 흐름 | 쪽 | 과제 |", "|---|---|---|---|"]
        out += ["| %s | %s | %s | %s |" % (g["model"], g["flow"], s, ", ".join(t)) for g, s, t in rows]
    else:
        out.append("없음.")
    out += ["", "## 1차 결과가 달라진 과제", ""]
    rows = [g for g in report["groups"] if g["firstDifferTasks"]]
    if rows:
        out += ["| 모델 | 흐름 | 과제 |", "|---|---|---|"]
        out += ["| %s | %s | %s |" % (g["model"], g["flow"], ", ".join(g["firstDifferTasks"])) for g in rows]
    else:
        out.append("없음.")
    return "\n".join(out) + "\n"


def build(a_dir, b_dir):
    a, dup_a, cond_a = load(a_dir)
    b, dup_b, cond_b = load(b_dir)
    return {"a": str(a_dir), "b": str(b_dir), "runsA": len(a), "runsB": len(b),
            "duplicatesA": dup_a, "duplicatesB": dup_b,
            "conditionsFound": bool(cond_a) and bool(cond_b),
            "setupDifferences": setup_differences(cond_a, cond_b),
            "groups": compare(a, b)}


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="같은 조건을 두 번 돌린 결과 폴더 대조")
    parser.add_argument("--a", required=True)
    parser.add_argument("--b", required=True)
    parser.add_argument("--out", required=True, help="결과를 쓸 폴더. --a, --b 폴더 안이면 거부")
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for source in (args.a, args.b):
        source = Path(source).resolve()
        if out == source or source in out.parents:
            print("--out은 대조할 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    report = build(args.a, args.b)
    out.mkdir(parents=True, exist_ok=True)
    (out / "repeat-compare.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "repeat-compare.md").write_text(text(report), encoding="utf-8")
    print(text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
