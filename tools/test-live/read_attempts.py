"""Read-only SSH worker. Emit counts and check results, never code or case values."""
import hashlib
import json
from pathlib import Path
import re
import sys


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def inspect_attempt(folder, a):
    judge = folder / f"attempt-{a['attempt']}" / "judge"
    policy = judge / "run/policy.log"
    version = judge / "policy-version.txt"
    result = judge / "judge-result.json"
    checked = result.is_file()
    cases = read(result)["cases"] if checked else []
    blocked = re.search(r"Unsupported answer operation: *([^\r\n]*)", a.get("detail") or "")
    name = blocked.group(1).strip() if blocked else ""
    if not re.fullmatch(r"[A-Za-z_$<>][A-Za-z0-9_$<>./]{0,79}", name):
        name = ""
    fail = [a["publicFailed"], a["holdoutFailed"]]
    outcome = a["outcome"]
    verdict_ok = checked == (outcome in ("PASSED","TESTS_FAILED"))
    if checked:
        verdict_ok &= (all(c["passed"] for c in cases) == (outcome == "PASSED"))
        verdict_ok &= sum(not c["passed"] for c in cases) == sum(fail)
    return dict(outcome=outcome, failures=fail, operation=name, policyLog=policy.is_file(),
                policy=version.read_text().strip() if version.exists() else None, casesRun=checked,
                mutated=any(c.get("inputMutated") for c in cases) if checked else None,
                verdictOK=verdict_ok)


def main(base, baseline=None):
    root = base / "coding-runs"
    catalog = base.parents[2] / "memory/coding.tsv"
    notes = {f[0]:f[6] for line in catalog.read_text(encoding="utf8").splitlines()
             if line and not line.startswith("#") for f in [line.split("\t")]}
    digest = hashlib.sha256(catalog.read_bytes()).hexdigest()
    conditions = read(base / "conditions.json")
    if conditions["memorySha256"] != digest:
        raise ValueError("memory digest mismatch")
    print(json.dumps({k:v for k,v in conditions.items() if k not in ("plan","invocations")}),flush=True)
    off = {}
    if baseline:
        for line in (baseline / "runs.jsonl").read_text(encoding="utf8").splitlines():
            r = json.loads(line)
            if not r["evidence"]:
                prompt = baseline / "coding-runs" / r["runId"] / "attempt-1/prompt.txt"
                off[r["taskId"]] = prompt.read_text(encoding="utf8")
    for line in (base / "runs.jsonl").read_text(encoding="utf8").splitlines():
        r = json.loads(line)
        run_id, task = r["runId"], r["taskId"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+",run_id) or task not in conditions["tasks"]:
            raise ValueError("unknown run or task")
        folder = root / run_id
        res = read(folder / "result.json")
        reqs = read(folder / "model-requests.json")["requests"]
        attempts = [inspect_attempt(folder,a) for a in res["attempts"]]
        prompts = [p.read_text(encoding="utf8") for p in sorted(folder.glob("attempt-*/prompt.txt"))]
        trace = folder / "memory.json"
        ids = []
        if r["evidence"]:
            tr = read(trace)
            ids = [h["id"] for h in tr["hits"]]
            prefix = ("[참고 사항 · 과제 요구사항 우선]\n" + "".join("- "+notes[k]+"\n" for k in ids)+"\n") if ids else ""
            valid = (ids == r["memoryIds"] and tr["sha256"] == digest
                     and len(prefix) == tr["characters"] == r["memoryCharacters"])
            plain = off[task]
            expected = plain.replace("\n[user]\n", "\n[user]\n"+prefix, 1)
        else:
            off[task] = plain = expected = prompts[0]
            valid = not trace.exists()
        valid &= "\n[user]\n" in plain and len(prompts)==len(attempts)
        for index, prompt in enumerate(prompts):
            meta = folder / f"attempt-{index+1}/request-context.json"
            if meta.is_file():
                info = read(meta)
                start, rest = plain.split("\n[user]\n", 1)
                head = start + "\n[user]\n"
                added = prompt[len(head):len(prompt)-len(rest)]
                used = info["ids"]
                block = ("[참고 사항 · 과제 요구사항 우선]\n" + "".join("- "+notes[k]+"\n" for k in used)+"\n") if used else ""
                fields = info["fields"]
                context = "[요구사항 확인]\n"+" · ".join(fields)+"\n\n" if fields else ""
                declaration = rest.split("[고정된 선언]\n",1)[-1].splitlines()[0]
                requirement = rest.split("[고정된 선언]\n",1)[0]
                public = {"입력 변경 금지":"- 입력 목록은 변경하지 않는다.", "빈 입력 없음":"- 목록은 비어 있지 않다."}
                extracted = all((public[field] in requirement.splitlines() if field in public
                                 else field.split(" ",1)[-1] in declaration) for field in fields)
                valid &= (prompt==head+added+rest and added==block+context and extracted
                          and hashlib.sha256(added.encode()).hexdigest()==info["digest"]
                          and len(added)==info["characters"]<=240 and len(used)<=2)
                if index:
                    prior = attempts[index-1]
                    expected_trigger = {"FORMAT_ERROR":"FORMAT", "COMPILE_ERROR":"COMPILE",
                                        "TESTS_FAILED":"PUBLIC_FAILURE"}.get(prior["outcome"],"UNCHANGED")
                    if expected_trigger == "PUBLIC_FAILURE":
                        valid &= prior["failures"][0] > 0
                else:
                    expected_trigger = "FIRST"
                    valid &= used == ids
                valid &= info["trigger"] == expected_trigger and len(set(used)) == len(used)
                attempts[index]["context"] = info
            else:
                valid &= prompt==expected
            attempts[index]["promptDigest"] = hashlib.sha256(prompt.encode()).hexdigest()
        seeds = [q["options"]["seed"] for q in reqs]
        checks = dict(
            record=(res["runId"]==run_id and res["taskId"]==task and res["status"]==r["status"]
                    and r["outcomes"]==[a["outcome"] for a in attempts]),
            request=(len(reqs)==len(attempts) and seeds==list(range(r["seed"],r["seed"]+len(reqs)))
                     and all(q["freshModel"] and q["model"]==r["model"]
                             and q["options"]["temperature"]==r["temperature"] for q in reqs)),
            prompt=valid, judge=all(a["verdictOK"] and a["policy"] in (None,"2") for a in attempts))
        data = {k:r[k] for k in ("taskId","model","seed","selfCheck","temperature","modelDigest","evidence","status","runId")}
        for a, q in zip(attempts, reqs):
            response = q.get("response") or {}
            a["tokensIn"] = response.get("promptEvalCount")
            a["tokensOut"] = response.get("evalCount")
        print(json.dumps(dict(data, ids=ids, checks=checks, attempts=attempts, seeds=seeds)), flush=True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
