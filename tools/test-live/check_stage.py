"""Audit a completed model stage against a matched no-memory measurement."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess
import sys

# Embedded Windows Python may omit the script directory from sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_job import live_job
from monitor import HERE


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stage", type=int, required=True)
    p.add_argument("--ssh", required=True)
    p.add_argument("--identity", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--control", required=True)
    p.add_argument("--local-control", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    if args.ssh.startswith("-"):
        p.error("invalid destination")
    def read(path):
        return json.loads(path.read_text(encoding="utf8"))
    live = read(args.out / "live-full-qwen/live.json")
    rows = []
    with live_job(f"RAG {args.stage}단계 · 실행 기록 검증", "후보별 요청·판정과 사전 조건을 대조합니다.",
                  len(live["runs"]),args.out/"audit-live.json") as ui:
        reference = read(args.local_control / "full-qwen/conditions.json")
        previous = {r["taskId"]:r for r in read(args.local_control/"checked-full-qwen.json") if r["evidence"]}
        command = ["ssh","-T","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes","-i",args.identity,
                   args.ssh, shlex.join(["/usr/bin/python3.12","-B","-u","-",args.source,args.control])]
        ui.phase("실험 조건과 노트북 원본 연결")
        with (HERE/"read_attempts.py").open("rb") as worker, subprocess.Popen(
                command,stdin=worker,stdout=subprocess.PIPE,text=True,encoding="utf8") as proc:
            meta = json.loads(proc.stdout.readline())
            fixed = ("models","ollamaVersion","selfCheck","freshModel","runtime","policyVersion",
                     "liveStream","temperature","seeds","tasksDir")
            if any(meta[k]!=reference[k] for k in fixed) or meta["evidence"]!="on":
                raise ValueError("measurement conditions differ")
            for line in proc.stdout:
                r = json.loads(line)
                t = r["taskId"]
                screen = live["runs"][len(rows)]
                checks = r["checks"]
                checks["live"] = screen["task"]==t and screen["status"]==r["status"] and screen["memory"]
                checks["task"] = meta["taskDigests"][t]==reference["taskDigests"][t]
                checks["ids"] = r["ids"]==previous[t]["memoryIds"]
                if args.stage>=5:
                    checks["context"] = all("context" in a for a in r["attempts"])
                rows.append(r)
                ui.checked(t,"기억 "+str(len(r["ids"]))+"개 / 후보 "+str(len(r["attempts"]))+"개 / "+r["status"],
                           all(checks.values()))
        if proc.returncode or not len(rows)==len(set(r["taskId"] for r in rows))==len(meta["tasks"])==len(live["runs"]):
            raise ValueError("incomplete stage")
        with (args.out/"audit.json").open("x",encoding="utf8") as f:
            json.dump(dict(conditions=meta,rows=rows),f,ensure_ascii=False,indent=2)
        if ui.errors or live["exit"]:
            raise SystemExit("mismatch")


if __name__ == "__main__":
    main()
