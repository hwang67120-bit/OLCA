"""Compare two existing Qwen measurements on the laptop with the Windows records."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess
import sys

# Embedded Windows Python may omit the script directory from sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_job import live_job
from monitor import HERE, ROOT


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def audit(args, base, live, label):
    local = ROOT / "experiments" / base.parent.name
    previous = read(local / "checked-full-qwen.json")
    by_id = {r["runId"]: r for r in previous}
    conditions = read(local / "full-qwen/conditions.json")
    live.phase(label + " · 노트북 원본과 Windows 대조 기록 연결 중")
    remote = shlex.join(["/usr/bin/python3.12","-B","-u","-",base.as_posix()])
    cmd = ["ssh","-T","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes","-o","ConnectTimeout=10",
           "-i",args.identity,args.ssh,remote]
    rows = []
    with (HERE / "read_attempts.py").open("rb") as worker, subprocess.Popen(
            cmd, stdin=worker, stdout=subprocess.PIPE, text=True, encoding="utf8") as proc:
        meta = json.loads(proc.stdout.readline())
        if any(conditions[k]!=v for k,v in meta.items()):
            raise ValueError("conditions mismatch")
        for line in proc.stdout:
            r = json.loads(line)
            old = by_id.pop(r["runId"])
            attempts = r["attempts"]
            r["checks"]["windows"] = (
                all(r[k]==old[k] for k in ("taskId","model","seed","selfCheck","temperature","modelDigest","evidence","status"))
                and r["ids"]==(old.get("memoryIds") or []) and r["seeds"]==old["sentSeeds"]
                and [a["outcome"] for a in attempts]==old["outcomes"]
                and [a["failures"] for a in attempts]==old["failCounts"])
            rows.append(r)
            desc = ", ".join(r["ids"]) or "기억 없음"
            blocked = sum(a["outcome"]=="RULE_VIOLATION" for a in attempts)
            live.checked(label + (" 켬 · " if r["evidence"] else " 끔 · ") + r["taskId"],
                         f"{desc} / 후보 {len(attempts)}개 / 규칙 위반 {blocked}건", all(r["checks"].values()))
        if proc.wait():
            raise RuntimeError("remote audit failed")
    expected={(t,e) for t in conditions["tasks"] for e in (False,True)}
    if by_id or len(rows)!=len(previous) or len(rows)!=len(expected) or {(r["taskId"],r["evidence"]) for r in rows}!=expected:
        raise ValueError("incomplete run set")
    return meta,rows


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--ssh",required=True)
    p.add_argument("--identity",required=True)
    p.add_argument("--sources",type=Path,nargs=2,required=True,help="두 측정의 Linux full-qwen 절대 경로")
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    if args.ssh.startswith("-"):
        p.error("invalid SSH destination")
    args.out.mkdir(parents=True,exist_ok=False)
    with live_job("RAG 3단계 · 기억 전달과 판정 기록 대조",
                  "현재 작업은 저장된 200회 기록의 검증입니다. 모델을 호출하거나 과거 응답을 재생하지 않습니다.",
                  200,args.out/"live.json") as live:
        results=[audit(args,base,live,label) for base,label in zip(args.sources,("기존","2단계"))]
        one,two=[r[0] for r in results]
        if {k for k in one.keys()|two.keys() if one.get(k)!=two.get(k)}-{"commit","memorySha256"}:
            raise ValueError("different measurement conditions")
        with (args.out/"usage.json").open("x",encoding="utf8") as f:
            json.dump([r[1] for r in results],f,ensure_ascii=False,indent=2)
        if live.errors or live.done!=200:
            raise SystemExit("incomplete or mismatched records")


if __name__=="__main__":
    main()
