"""OLCA-100-v1. Only first submissions, no timing or resource inputs."""
from collections import Counter, defaultdict

AXES = ("novel", "change", "compose", "wording")
LANGS = ("java", "python")


def score(manifest, rows, part):
    count = {"dev": 5, "final": 25}[part]
    tasks, groups = {}, defaultdict(set)
    for m in manifest:
        category, family = m["axis"], m["id"]
        if m["part"] != part or category not in AXES or m["task"] in tasks:
            raise ValueError("wrong split or duplicate task")
        tasks[m["task"]] = category, family, m["variant"]
        groups[category, family].add(m["variant"])
    if Counter(a for a, _ in groups) != Counter({a:count for a in AXES}):
        raise ValueError("incomplete categories")
    if len({g for _, g in groups}) != count*4 or len(tasks) != count*6:
        raise ValueError("bad family assignment")
    for (a, _), variants in groups.items():
        if variants != ({1, 2} if a in ("change","wording") else {1}):
            raise ValueError("variant missing")
    seen, result, errors = set(), defaultdict(list), Counter()
    for row in rows:
        name = row["taskId"]
        lang, task = name.split("-", 1)
        if lang not in LANGS or task not in tasks or name in seen:
            raise ValueError("duplicate or unexpected answer")
        seen.add(name)
        a, family, _ = tasks[task]
        if (row["attempts"] != 1 or row["evidence"] is not False or row["temperature"] != 0
                or row["selfCheck"] != "first" or row.get("evidenceCount",0)
                or row["status"] in ("RUN_ERROR", "ENV_UNVERIFIABLE")
                or row["firstOutcome"] in ("TIMEOUT", "ENV_UNVERIFIABLE", "RUN_ERROR", None)):
            raise ValueError("invalid first answer or setup: "+name)
        ok = row["status"] == "PASS_FIRST_TRY"
        if ok != (row["firstOutcome"] == "PASSED"):
            raise ValueError("status conflict: "+name)
        if not ok:
            fail = row["firstOutcome"]
            if fail == "TESTS_FAILED":
                fail = "public" if row["firstPublicFailed"] else "holdout" if row["firstHoldoutFailed"] else "unclassified"
            errors[fail] += 1
        result[a, family, lang].append(ok)
    if len(seen) != len(tasks)*2:
        raise ValueError("unpaired answers")
    points = {a:25*sum(all(v) for (axis,_,_),v in result.items() if axis==a)/(2*count) for a in AXES}
    return dict(total=sum(points.values()), points=points, answers=len(seen),
                passed=sum(sum(v) for v in result.values()), failures=dict(errors),
                units={lang:sum(all(v) for (_,_,l),v in result.items() if l==lang) for lang in LANGS})
