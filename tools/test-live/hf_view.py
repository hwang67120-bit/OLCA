"""Keep browser polling independent of CUDA initialization and trainer imports."""
import contextlib
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_job import live_job


class View:
    def __init__(self, proc):
        self.proc = proc
        self.done = self.errors = 0

    def send(self, kind, *args):
        print(json.dumps([kind, *args]), file=self.proc.stdin, flush=True)

    def phase(self, text):
        self.send("phase", text)

    def panel(self, label, stats, text, mark, wait):
        self.send("panel", label, stats, text, mark, wait)
        return self.proc.stdout.readline().strip() == "paint" if wait else False

    def checked(self, name, detail, ok):
        self.send("checked", name, detail, ok)
        self.done += 1
        self.errors += int(not ok)
        if self.proc.stdout.readline().strip() != "checked":
            raise RuntimeError("LIVE update not confirmed")


@contextlib.contextmanager
def isolated_view(title, scope, total, log):
    with subprocess.Popen([sys.executable, "-X", "utf8", "-B", "-u", __file__],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True, encoding="utf8") as process:
        view = View(process)
        view.send("open", title, scope, total, str(log))
        try:
            if process.stdout.readline().strip() != "ready":
                raise RuntimeError("LIVE not ready")
            yield view
            view.send("finish")
        finally:
            process.stdin.close()
            if process.wait():
                raise RuntimeError("LIVE session incomplete")


def serve(out):
    _, title, scope, total, log = json.loads(sys.stdin.readline())
    with live_job(title, scope, total, log) as ui:
        print("ready", file=out, flush=True)
        for line in sys.stdin:
            kind, *args = json.loads(line)
            if kind == "finish":
                return
            if kind == "phase":
                ui.phase(*args)
            elif kind == "panel":
                label, stats, text, mark, wait = args
                ui.feed.push(dict(type="hf", mark=mark, label=label, stats=stats, text=text))
                if wait:
                    deadline = time.monotonic() + 4
                    while mark not in ui.feed.paint and time.monotonic() < deadline:
                        time.sleep(.02)
                    print("paint" if mark in ui.feed.paint else "missing", file=out, flush=True)
            elif kind == "checked":
                ui.checked(*args)
                print("checked", file=out, flush=True)
        raise RuntimeError("HF worker did not finish")


if __name__ == "__main__":
    with contextlib.redirect_stdout(sys.stderr):
        serve(sys.__stdout__)
