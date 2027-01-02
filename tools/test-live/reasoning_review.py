"""Audit the three dev batches under LIVE. Keep prompts and answer text on the judge host."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_job import live_job
from reasoning_score import score


def sha(data):
    return hashlib.sha256(data).hexdigest()


def collect():
    def load(path):
        return json.loads(path.read_text(encoding="utf-8"))

    def digest(path):
        return sha(path.read_bytes()) if path.is_file() else None

    results = {}
    fields = ("taskId runId model modelDigest runtime temperature seed evidence selfCheck freshModel "
              "status firstOutcome firstPublicFailed firstHoldoutFailed attempts outcomes judgeImages sentSeeds").split()
    for label in ("first1", "first2", "q7"):
        path = Path("experiments/reason13") / label
        rows = []
        for line in (path/"runs.jsonl").read_text(encoding="utf-8").splitlines():
            original = json.loads(line)
            r = {k: original.get(k) for k in fields}
            if r["runId"]:
                folder = path/"coding-runs"/r["runId"]
                attempt = folder/"attempt-1"
                reqs = load(folder/"model-requests.json")["requests"]
                r["requests"] = len(reqs)
                r["responses"] = digest(attempt/"raw-response.txt")
                r["prompt"] = digest(attempt/"prompt.txt")
                r["feedback"] = len(list(folder.glob("feedback-*.txt")))
                r["attemptDirs"] = len(list(folder.glob("attempt-*")))
                r["beforeJudge"] = not (attempt/"judge").exists() and not (attempt/"body.txt").exists()
                policy = attempt/"judge"/"policy-version.txt"
                r["policy"] = policy.read_text().strip() if policy.exists() else None
                if len(reqs) == 1:
                    q = reqs[0]
                    r["requestKey"] = sha(json.dumps([r["prompt"], q["purpose"], q["options"],
                        q["freshModel"], q["numCtxSpecified"], q["numCtx"]], sort_keys=True).encode())
                    r["purpose"], r["options"] = q["purpose"], q["options"]
                    r["finish"] = q["response"].get("doneReason")
            rows.append(r)
        conf = load(path/"conditions.json")
        results[label] = dict(rows=rows, config={k: conf.get(k) for k in
            ("models", "seeds", "selfCheck", "policyVersion", "judgeImageId", "temperature", "runtime",
             "commit", "taskDigests", "ollamaVersion", "freshModel", "evidence", "liveStream")})
    print(json.dumps(results))

def read_remote(root):
    import inspect
    remote = ("import hashlib, json\nfrom pathlib import Path\n"
              + inspect.getsource(sha) + inspect.getsource(collect) + "\ncollect()\n")
    cmd = ["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
           "-i", str(Path.home()/".ssh/id_ed25519_olca"), "mycom@192.168.0.109",
           "cd " + shlex.quote(root) + "/code && /usr/bin/python3.12 -B -"]
    return json.loads(subprocess.check_output(cmd, input=remote.encode()))


def valid(r, cfg, image):
    if not (r.get("requests") == r["attempts"] == r["attemptDirs"] == 1
            and not r["feedback"] and r["selfCheck"] == "first" and r["prompt"] and r["responses"]
            and r["modelDigest"] and cfg["models"].get(r["model"]) == r["modelDigest"]
            and r["outcomes"] == [r["firstOutcome"]] and r["sentSeeds"] == [201] and r["seed"] == 201
            and r["runtime"] == "docker" and r["freshModel"] is False and r["purpose"] == "answer-1"
            and r["options"] == {"num_predict": 1024, "seed": 201, "temperature": 0}
            and r["status"] not in {"RUN_ERROR", "ENV_UNVERIFIABLE"}
            and r["firstOutcome"] not in {None, "TIMEOUT", "ENV_UNVERIFIABLE", "RUN_ERROR"}):
        return False
    if not r["judgeImages"] and not r["policy"]:
        return r["beforeJudge"] and r["firstOutcome"] in ("FORMAT_ERROR", "RULE_VIOLATION")
    return r["judgeImages"] == [image] and r["policy"] == "2"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--remote", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--judge-image-id", required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    image = args.judge_image_id
    with live_job("13단계 · 첫 답 대조", "3B 두 차례 · 7B 참고선 · 과제별 요청과 판정", 60, args.out/"live.json") as ui:
        ui.phase("노트북에서 입력과 응답의 해시, 요청 수, 판정 메타데이터 집계")
        data = read_remote(args.remote)
        (args.out/"metadata.json").write_text(json.dumps(data, indent=2), encoding="utf8")
        manifest = json.loads((args.source/"manifest.json").read_text(encoding="utf8"))
        tasks = sorted(lang+"-"+m["task"] for m in manifest for lang in ("java","python"))
        findings = {}
        for key, block in data.items():
            cfg = block["config"]
            if (sorted(r["taskId"] for r in block["rows"]) != tasks
                    or cfg["judgeImageId"] != image or cfg["selfCheck"] != "first"
                    or cfg["evidence"] != "off" or cfg["runtime"] != "docker"
                    or cfg["policyVersion"] != "2" or cfg["seeds"] != [201]
                    or cfg["temperature"] != 0 or cfg["freshModel"]
                    or cfg["taskDigests"] != data["first1"]["config"]["taskDigests"]):
                raise ValueError(key + ": incompatible settings or incomplete records")
            block["byTask"] = {r["taskId"]:r for r in block["rows"]}
        if data["first1"]["config"] != data["first2"]["config"]:
            raise ValueError("F settings differ")
        diff = {k:[] for k in ("requestKey","attempts","status","firstOutcome","responses","q7Prompt")}
        invalid = []
        for t in tasks:
            a,b,c = (data[k]["byTask"][t] for k in ("first1","first2","q7"))
            bad = [k for k,g in data.items() if not valid(g["byTask"][t], g["config"], image)]
            if bad:
                invalid.append((t,bad))
            for field in diff:
                same = (a["prompt"] == c["prompt"] if field=="q7Prompt"
                        else a.get(field) == b.get(field))
                if not same:
                    diff[field].append(t)
            ui.checked(t," · ".join(str(r["firstOutcome"]) for r in (a,b,c)), not bad)
        print("invalid", invalid, "differences", diff)
        if invalid:
            raise ValueError("invalid first-answer records")
        for key, block in data.items():
            rows = block["rows"]
            item = score(manifest, rows, "dev")
            item.update(status=dict(Counter(r["status"] for r in rows)),
                        outcome=dict(Counter(r["firstOutcome"] for r in rows)),
                        stop=dict(Counter(r["finish"] for r in rows)),
                        judged=sum(bool(r["judgeImages"]) for r in rows),
                        languagePassed={l:sum(r["firstOutcome"]=="PASSED" and r["taskId"].startswith(l+"-")
                                      for r in rows) for l in ("java","python")})
            findings[key] = item
            print(key,json.dumps(item))
        results = dict(scores=findings, differences=diff,
                       reproducible=not any(diff[k] for k in ("requestKey","attempts","status","firstOutcome")))
        (args.out/"diagnostic.json").write_text(json.dumps(results, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
