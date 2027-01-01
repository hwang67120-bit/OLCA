"""Browser acknowledgement for jobs without model generation."""
from contextlib import contextmanager
from http.server import ThreadingHTTPServer
from pathlib import Path
import json
import threading
import time

from monitor import Feed, Handler, open_view


class Progress:
    def __init__(self, feed):
        self.feed = feed
        self.done = 0
        self.errors = 0

    def phase(self, text):
        self.feed.push(dict(type="phase", text=text))

    def checked(self, name, detail, ok=True):
        self.done += 1
        self.errors += int(not ok)
        self.feed.push(dict(type="checked", n=self.done, name=name, detail=detail, ok=ok))
        # Backpressure keeps the reader from outrunning the actual UI.
        until = time.monotonic() + (4 if self.done == 1 else 0.6)
        while time.monotonic() < until and "audit-"+str(self.done) not in self.feed.paint:
            time.sleep(.02)
        if self.done == 1 and "audit-1" not in self.feed.paint:
            print("LIVE first update not acknowledged", flush=True)
        if self.done % 10 == 0 or not ok:
            print("checked", self.done, "mismatches", self.errors, flush=True)


@contextmanager
def live_job(title, scope, total, log):
    feed = Feed()
    progress = Progress(feed)
    feed.push(dict(type="ready", title=title, scope=scope, total=total))
    progress.phase("실시간 화면 연결을 확인하고 있습니다.")
    stop = threading.Event()

    def watch():
        stale = False
        while not stop.wait(.25):
            delayed = time.monotonic() - feed.poll > 5
            if delayed != stale:
                stale = delayed
                feed.interruptions += int(stale)
                print("DISCONNECTED" if stale else "RECONNECTED", progress.done, flush=True)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.feed = feed
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            open_view(server, "/audit.html")
            if not feed.ready.wait(60) or not feed.visible:
                raise SystemExit("LIVE not confirmed. Job not started.")
            print("LIVE audit browser ready and visible", flush=True)
            threading.Thread(target=watch, daemon=True).start()
            ok = False
            try:
                yield progress
                ok = progress.done == total and not progress.errors
            finally:
                stop.set()
                missing = [i for i in range(1,progress.done+1) if f"audit-{i}" not in feed.paint]
                stats = dict(completed=progress.done, expected=total, errors=progress.errors,
                             disconnects=feed.interruptions, missingDisplay=missing, ok=ok)
                feed.push(dict(type="end", ok=ok, text=f"{progress.done}건 확인 · 표시 미확인 {len(missing)}건"))
                print(json.dumps(stats), flush=True)
                with Path(log).open("x", encoding="utf8") as f:
                    json.dump(stats,f,indent=2)
                time.sleep(1)
        finally:
            server.shutdown()
