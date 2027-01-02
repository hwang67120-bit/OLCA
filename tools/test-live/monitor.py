"""Open the developer-only viewer on the machine running this command."""
import argparse
import ctypes
import csv
import collections
import json
import re
from pathlib import Path
import secrets
import shlex
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


class Feed:
    def __init__(self):
        self.key = secrets.token_urlsafe(32)
        self.events = collections.deque(maxlen=30000)
        self.lock = threading.Lock()
        self.seq = 0
        self.paint = set()
        self.ack = self.number = self.interruptions = 0
        self.stats, self.samples = [], []
        self.visible = False
        self.poll = 0
        self.ready = threading.Event()

    def push(self, event):
        with self.lock:
            self.seq += 1
            self.events.append(dict(event, seq=self.seq, time=int(time.time() * 1000)))

    def after(self, index):
        with self.lock:
            if index == self.seq:
                return []
            return [e for e in self.events if e["seq"] > index]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            return self.send_error(403)
        feed = self.server.feed
        if self.path in ("/", "/app.js", "/style.css", "/audit.html", "/audit.js", "/audit.css"):
            name, mime = {"/audit.html": ("audit.html", "text/html"), "/audit.js": ("audit.js", "text/javascript"),
                          "/audit.css": ("audit.css", "text/css"), "/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                          "/style.css": ("style.css", "text/css")}[self.path]
            data = (HERE / name).read_bytes()
        elif self.path.startswith("/events/") and self.path[8:].isdigit() and len(self.path) < 24:
            if not secrets.compare_digest(self.headers.get("Authorization", ""), "Bearer " + feed.key):
                return self.send_error(403)
            values = self.headers.get("X-Live","").split(":")
            if len(values) == 4 and values[0].isdigit():
                feed.ack = int(values[0])
                feed.poll = time.monotonic()
                feed.visible = values[2] == "1"
                if feed.visible and values[1] == "1" and feed.ack >= 2:
                    feed.ready.set()
                for key in values[3].split(","):
                    if key and key not in feed.paint:
                        feed.paint.add(key)
                        if key.startswith("audit-"):
                            if key == "audit-1":
                                print("LIVE audit first event displayed", flush=True)
                        else:
                            print("DISPLAYED STREAM", key, flush=True)
            data = json.dumps(feed.after(int(self.path[8:]))).encode()
            mime = "application/json"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def command(args):
    if not args.matrix or "--out" not in args.matrix or "--summarize-only" in args.matrix:
        raise ValueError("-- 뒤에 --out을 포함한 run_matrix 실행 인자를 지정하세요.")
    cli = ["-B", "-u", "ml/run.py", "evaluation.run_matrix", "--dev-events", *args.matrix]
    if not args.ssh:
        return [sys.executable, *cli]
    if not args.repo or args.ssh.startswith("-"):
        raise ValueError("SSH 대상과 --repo 경로를 확인하세요.")
    remote = ("cd " + shlex.quote(args.repo) + " && export JAVA_HOME=$HOME/.sdkman/candidates/java/current "
              '&& export PATH="$JAVA_HOME/bin:$PATH" && export VERIFY_IMAGE_NAME=olca-rerun-verifier:local ')
    image = getattr(args, "judge_image_id", None)
    if image:
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
            raise ValueError("전체 Docker 이미지 ID가 필요합니다.")
        remote += '&& export OLCA_JUDGE_IMAGE_ID=' + image + ' && docker image inspect "$OLCA_JUDGE_IMAGE_ID" >/dev/null '
    use_gradle = not any(x == "--classpath" or x.startswith("--classpath=") for x in args.matrix)
    if use_gradle:
        remote += ("&& cp=$(cat ../classpath.txt | sed -n 's/^CODING_CLASSPATH=//p') "
                   '&& test -n "$cp" ')
    remote += "&& test ! -e " + shlex.quote(args.output) + " && exec " + shlex.join(["/usr/bin/python3.12", *cli])
    if use_gradle:
        remote += ' --classpath "$cp"'
    return ["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10",
            *(["-i", args.identity] if args.identity else []), args.ssh, remote]



class MemoryUsage(ctypes.Structure):
    _fields_ = [(name, ctypes.c_ulonglong) for name in ("total", "free", "used")]


def nvml_reader():
    nvml = ctypes.CDLL("C:/Windows/System32/nvml.dll")
    device = ctypes.c_void_p()
    if nvml.nvmlInit_v2() or nvml.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(device)):
        raise RuntimeError("GPU unavailable")
    def read():
        info = MemoryUsage()
        if nvml.nvmlDeviceGetMemoryInfo(device, ctypes.byref(info)):
            raise RuntimeError("GPU sample failed")
        return info.used // 1048576
    return read


def sample(feed, stop, read, output):
    last = 0
    stale = False
    while not stop.is_set():
        now = time.monotonic()
        usage = read()
        feed.samples.append((time.time_ns() // 1000000, feed.number, usage))
        if now-last > 0.5:
            feed.push(dict(type="gpu", mib=usage))
            last = now
        delayed = now - feed.poll > 5
        if delayed != stale:
            stale = delayed
            if stale:
                feed.interruptions += 1
            print("DISCONNECTED" if stale else "RECONNECTED", feed.number, flush=True)
        stop.wait(0.1)
    with (output/"gpu.csv").open("x", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["time_ms","condition","used_MiB"])
        w.writerows(feed.samples)


def open_view(server, path="/"):
    url = f"http://127.0.0.1:{server.server_port}{path}#{server.feed.key}"
    chrome = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
    if chrome.is_file():
        subprocess.Popen([str(chrome), "--new-window", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        webbrowser.open(url, new=1)


def gate(args, feed, output):
    read = nvml_reader()
    base = read()
    feed.push(dict(type="ready", name=getattr(args, "title", "OLCA · Qwen 2.5 3B · RAG 대조"),
                   total=getattr(args, "total", 100 if args.full else 12)))
    feed.push(dict(type="gpu", mib=base))
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.feed = feed
        threading.Thread(target=server.serve_forever, daemon=True).start()
        open_view(server)
        if not feed.ready.wait(60):
            sys.exit("LIVE window did not acknowledge. Matrix not started.")
        print("LIVE browser ready and visible; VRAM baseline MiB",base,flush=True)
        stop = threading.Event()
        sampler = threading.Thread(target=sample, args=(feed,stop,read,output), daemon=True)
        sampler.start()
        code = 1
        try:
            time.sleep(1)
            if time.monotonic()-feed.poll>0.8 or not feed.visible:
                sys.exit("Browser not live before start.")
            cmd=command(args)
            with subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, encoding="utf-8", errors="replace") as proc:
                for line in proc.stdout:
                    if not line.startswith("@live "):
                        continue
                    e=json.loads(line[6:])
                    kind=e["type"]
                    if kind=="start":
                        feed.number=e['number']
                        feed.stats.append(dict(number=feed.number, task=e["task"], memory=e["evidence"],
                                               start_ms=int(time.time()*1000), chunks=0, phases=0, attempts=[]))
                        print("LIVE start",feed.number,e["task"],"memory",e["evidence"],flush=True)
                    r=feed.stats[-1]
                    if kind=="phase":
                        r["phases"]+=1
                        if r["phases"]==1:
                            print("progress",feed.number,e['phase'],flush=True)
                    if kind=="chunk":
                        r["chunks"]+=1
                        if e["attempt"] not in r["attempts"]:
                            r["attempts"].append(e["attempt"])
                    if kind=="finish":
                        r.update(end_ms=int(time.time()*1000),status=e["status"],seconds=e["seconds"])
                        print("LIVE finish",feed.number,r["status"],r["seconds"],"chunks",r["chunks"],
                              "painted",sum(str(feed.number)+"."+str(i) in feed.paint for i in r["attempts"]),flush=True)
                    feed.push(e)
                code=proc.wait()
        finally:
            time.sleep(0.6)
            stop.set()
            sampler.join()
            feed.push(dict(type="end",code=code))
            summary=dict(exit=code,baselineMiB=base,runs=feed.stats,painted=sorted(feed.paint),
                         disconnects=feed.interruptions,lastAck=feed.ack,samples=len(feed.samples))
            (output/"live.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
            print("GATE COMPLETE",code,"disconnects",feed.interruptions,"painted",len(feed.paint),flush=True)
        time.sleep(120)
        server.shutdown()
        return code


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--ssh",required=True)
    parser.add_argument("--identity",required=True)
    parser.add_argument("--repo",required=True)
    parser.add_argument("--telemetry",required=True,type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--full", action="store_true", help="관문 6개 대신 과제 50개 전체를 검색 끔·켬으로 실행")
    mode.add_argument("--stage", type=int, choices=range(4,9), help="별도 실험 사본의 RAG 켬 조건만 실행")
    mode.add_argument("--pilot", action="store_true", help="별도 검증 과제 8개에 두 모델과 기억 끔·켬을 적용")
    parser.add_argument("--tasks", help="단계별 부분 대조에 쓸 과제 ID 목록")
    args=parser.parse_args()
    if args.tasks and not args.stage:
        parser.error("--tasks는 --stage에서만 사용합니다.")
    args.output = "experiments/coding-memory-2027-01-01/" + ("full-qwen" if args.full else "smoke-qwen")
    tasks = [] if args.full else ["--tasks",
        "python-smallest-missing-positive,java-rotate-left,python-rotate-left,java-is-palindrome,python-chunk-sums,java-count-distinct"]
    if args.stage:
        chosen = [t.strip() for t in args.tasks.split(",")] if args.tasks else []
        if any(not t for t in chosen) or len(chosen)!=len(set(chosen)):
            parser.error("빈 ID와 중복 ID는 사용할 수 없습니다.")
        tasks = ["--tasks", ",".join(chosen)] if chosen else []
        args.output = f"experiments/coding-memory-stage{args.stage}-2027-01-01/full-qwen"
        args.title = f"OLCA · RAG {args.stage}단계 · Qwen 2.5 3B"
        args.total = len(chosen) or 50
    if args.pilot:
        args.output = "experiments/coding-memory-stage9-2027-01-01/pilot"
        args.title = "OLCA · 새 과제 별도 검증 · Qwen과 Gemma"
        args.total = 32
        tasks = []
    models = "qwen2.5:3b,gemma2:2b" if args.pilot else "qwen2.5:3b"
    args.matrix=["--models",models,"--memory","on" if args.stage else "both","--flow","select3","--fresh-model",
                 "--temperature","0.8","--seeds","301" if args.pilot else "201",*tasks,
                 "--tasks-dir","coding-tasks-holdout" if args.pilot else "coding-tasks-v2","--policy-version","2","--runtime","docker",
                 "--ollama-url","http://192.168.0.6:11434","--out",args.output]
    args.telemetry.mkdir(parents=True,exist_ok=False)
    sys.exit(gate(args, Feed(), args.telemetry))
