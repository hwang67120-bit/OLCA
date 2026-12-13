"""Open the developer-only viewer on the machine running this command."""
import argparse
import collections
import json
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
        if self.path in ("/", "/app.js", "/style.css"):
            name, mime = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                          "/style.css": ("style.css", "text/css")}[self.path]
            data = (HERE / name).read_bytes()
        elif self.path.startswith("/events/") and self.path[8:].isdigit() and len(self.path) < 24:
            if not secrets.compare_digest(self.headers.get("Authorization", ""), "Bearer " + feed.key):
                return self.send_error(403)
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
    use_gradle = not any(x == "--classpath" or x.startswith("--classpath=") for x in args.matrix)
    if use_gradle:
        remote += ("&& cp=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p') "
                   '&& test -n "$cp" ')
    remote += "&& exec " + shlex.join(["/usr/bin/python3.12", *cli])
    if use_gradle:
        remote += ' --classpath "$cp"'
    return ["ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
            *(["-i", args.identity] if args.identity else []), args.ssh, remote]


def watch(cmd, feed):
    with subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, encoding="utf-8", errors="replace") as proc:
        try:
            for line in proc.stdout:
                if line.startswith("@live "):
                    feed.push(json.loads(line[6:]))
            return proc.wait()
        finally:
            if proc.poll() is None:
                proc.terminate()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ssh")
    parser.add_argument("--identity")
    parser.add_argument("--repo")
    parser.add_argument("matrix", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.matrix[:1] == ["--"]:
        args.matrix = args.matrix[1:]
    try:
        cmd = command(args)
    except ValueError as exc:
        parser.error(str(exc))
    feed = Feed()
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.feed = feed
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/#{feed.key}"
        print("개발자 화면 · 공유 금지", url, flush=True)
        webbrowser.open(url, new=1)
        try:
            code = watch(cmd, feed)
        except KeyboardInterrupt:
            code = 130
        except (OSError, ValueError) as exc:
            print(exc, file=sys.stderr)
            code = 1
        feed.push(dict(type="end", code=code))
        print("실행 종료", code, "· 화면은 5분간 유지됩니다. Ctrl+C로 닫기", flush=True)
        try:
            time.sleep(300)
        except KeyboardInterrupt:
            pass
        server.shutdown()
        return code


if __name__ == "__main__":
    sys.exit(main())
