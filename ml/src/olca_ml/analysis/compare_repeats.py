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
from olca_ml.domain.status import PASS_STATUSES as PASSED

SETUP_KEYS = ("commit", "uncommittedChanges", "models", "ollamaVersion", "temperature",
              "runtime", "seeds", "freshModel", "selfCheckFixes", "tasksDir", "taskDigests", "policyVersion",
              "evidence", "memorySha256", "liveStream")


def flow_of(run):
    return str(run.get("selfCheck") or "off")


ANY_MODEL = "(모델 이름 무시)"


def key_of(run, ignore_model=False):
    return (ANY_MODEL if ignore_model else run["model"], bool(run.get("evidence")), flow_of(run),
            run["taskId"], run.get("seed"))


def load(folders, ignore_model=False):
    """한쪽의 결과 폴더들을 합쳐 읽는다(묶음마다 폴더를 나눠 돌린 평가를 한쪽으로 묶기 위해).

    조건은 항목별로 모은다. 모델 digest는 합치고, 그 밖의 항목이 폴더마다 다르면 값을 목록으로 남긴다.
    """
    runs, duplicates, found, values = {}, 0, 0, {}
    for folder in folders:
        with open(Path(folder) / "runs.jsonl", encoding="utf-8") as lines:
            for line in lines:
                if not line.strip():
                    continue
                run = json.loads(line)
                key = key_of(run, ignore_model)
                duplicates += key in runs
                runs[key] = run
        path = Path(folder) / "conditions.json"
        if not path.is_file():
            continue
        found += 1
        one = json.loads(path.read_text(encoding="utf-8"))
        for name in SETUP_KEYS:
            values.setdefault(name, []).append(one.get(name))
    conditions = {}
    for name, seen in values.items():
        if name in ("models", "taskDigests") and all(isinstance(v, dict) for v in seen):
            merged, clash = {}, False
            for v in seen:
                clash |= any(merged.get(k, x) != x for k, x in v.items())
                merged.update(v)
            conditions[name] = {"폴더마다 다름": seen} if clash else merged
        else:
            distinct = [v for i, v in enumerate(seen) if v not in seen[:i]]
            conditions[name] = distinct[0] if len(distinct) == 1 else {"폴더마다 다름": distinct}
    return runs, duplicates, conditions if found == len(folders) else {}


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
           "A: %s (기록 %d, 중복 %d)" % (", ".join("`%s`" % f for f in report["a"]), report["runsA"], report["duplicatesA"]),
           "B: %s (기록 %d, 중복 %d)" % (", ".join("`%s`" % f for f in report["b"]), report["runsB"], report["duplicatesB"]), ""]
    if report.get("ignoreModel"):
        out += ["모델 이름을 무시하고 과제끼리 짝지었습니다. 양쪽은 서로 다른 모델이므로 반복 측정이 아닙니다.", ""]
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


def build(a_dirs, b_dirs, ignore_model=False):
    a_dirs = [a_dirs] if isinstance(a_dirs, (str, Path)) else list(a_dirs)
    b_dirs = [b_dirs] if isinstance(b_dirs, (str, Path)) else list(b_dirs)
    a, dup_a, cond_a = load(a_dirs, ignore_model)
    b, dup_b, cond_b = load(b_dirs, ignore_model)
    return {"a": [str(f) for f in a_dirs], "b": [str(f) for f in b_dirs], "runsA": len(a), "runsB": len(b),
            "duplicatesA": dup_a, "duplicatesB": dup_b, "ignoreModel": ignore_model,
            "conditionsFound": bool(cond_a) and bool(cond_b),
            "setupDifferences": setup_differences(cond_a, cond_b),
            "groups": compare(a, b)}


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="같은 조건을 두 번 돌린 결과 폴더 대조")
    parser.add_argument("--a", required=True, nargs="+", help="한쪽의 결과 폴더. 여러 개를 주면 합쳐서 한쪽으로 본다")
    parser.add_argument("--b", required=True, nargs="+")
    parser.add_argument("--out", required=True, help="결과를 쓸 폴더. --a, --b 폴더 안이면 거부")
    parser.add_argument("--ignore-model", action="store_true",
                        help="모델 이름이 다른 두 쪽을 과제끼리 짝짓는다(서로 다른 어댑터의 대조용). "
                             "한쪽 안에서 같은 과제를 여러 모델이 돌렸으면 중복으로 센다")
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    for source in list(args.a) + list(args.b):
        source = Path(source).resolve()
        if out == source or source in out.parents:
            print("--out은 대조할 폴더 밖이어야 합니다: %s" % out, file=sys.stderr)
            return 2
    report = build(args.a, args.b, args.ignore_model)
    out.mkdir(parents=True, exist_ok=True)
    (out / "repeat-compare.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "repeat-compare.md").write_text(text(report), encoding="utf-8")
    print(text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
