#!/usr/bin/env python3
"""generate-batch.py가 만들어 둔 응답을 Ollama API 모양으로 돌려주는 서버. 모델을 올리지 않는다.

실행기(run-matrix.py)는 평소처럼 이 서버에 답안을 요청하고, 서버는 같은 모델 이름·같은 프롬프트에 대해
미리 만든 응답을 그대로 준다. 답안을 읽고 판정하는 경로는 실제 서버를 쓸 때와 같다.

**1차 답안만 있다.** 1차가 실패하면 실행기는 피드백을 넣은 재시도 요청을 보내는데, 그 프롬프트의 응답은
만들어 둔 것이 없다. 그때는 코드가 없는 안내문을 돌려주므로 재시도는 형식 오류로 기록된다.
이 서버로 돌린 실행에서 읽을 수 있는 것은 **1차 결과뿐**이고, 최종 통과 수는 재시도를 한 실험과 견줄 수 없다.
서버 버전 문자열 끝에 ";replay-first-answer-only"가 붙어 실험 조건에 남는다.

사용:
  python3 ml/run.py inference.serve_replay --responses experiments/replay-check/gen --port 11600
  python3 ml/run.py evaluation.run_matrix --ollama-url http://127.0.0.1:11600 --models base …

--responses는 generate-batch.py의 결과 폴더이고 여러 개를 줄 수 있다(모델 이름이 겹치면 거부).
GET /replay/stats 는 돌려준 응답 수와 기록에 없던 요청 수를 모델별로 알려 준다.
"""
import argparse
import hashlib
import json
import sys
import threading
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MISSING = "[재생 서버] 이 요청의 응답은 만들어 둔 것이 없습니다. 1차 답안만 재생합니다."
SUFFIX = ";replay-first-answer-only"


def prompt_digest(system, user):
    return hashlib.sha256((system + "\0" + user).encode("utf-8")).hexdigest()


def load(folders):
    """(digests, responses, version). responses: (모델, 프롬프트 해시) → 응답 기록."""
    digests, responses, versions = {}, {}, []
    for folder in folders:
        folder = Path(folder)
        record = json.loads((folder / "generation.json").read_text(encoding="utf-8"))
        versions.append(record["version"])
        with (folder / "responses.jsonl").open(encoding="utf-8") as lines:
            for line in lines:
                if not line.strip():
                    continue
                row = json.loads(line)
                if digests.setdefault(row["model"], row["digest"]) != row["digest"]:
                    sys.exit("모델 하나에 digest가 둘입니다(폴더끼리 이름이 겹치는지 확인): %s" % row["model"])
                key = (row["model"], row["promptSha256"])
                if key in responses:
                    sys.exit("같은 모델·같은 프롬프트의 응답이 둘입니다: %s %s" % (row["model"], row["taskId"]))
                responses[key] = row
    if len(set(versions)) != 1:
        sys.exit("폴더마다 생성 조건이 다릅니다: %s" % sorted(set(versions)))
    return digests, responses, versions[0] + SUFFIX


def build_server(port, digests, responses, version, host="127.0.0.1"):
    served, missed, lock = Counter(), Counter(), threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/api/version":
                self.reply(200, {"version": version, "olcaLimits": {"stream": False, "temperature": 0}})
            elif self.path == "/api/tags":
                self.reply(200, {"models": [{"name": name, "model": name, "digest": digest}
                                            for name, digest in sorted(digests.items())]})
            elif self.path == "/api/ps":
                self.reply(200, {"models": []})
            elif self.path == "/replay/stats":
                with lock:
                    self.reply(200, {"served": dict(served), "missing": dict(missed)})
            else:
                self.reply(404, {"error": "없는 경로입니다: " + self.path})

        def do_POST(self):
            if self.path != "/api/chat":
                return self.reply(404, {"error": "없는 경로입니다: " + self.path})
            try:
                request = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))).decode("utf-8"))
            except ValueError:
                return self.reply(400, {"error": "JSON이 아닙니다."})
            model, messages = request.get("model"), request.get("messages") or []
            if model not in digests:
                return self.reply(404, {"error": "없는 모델입니다: %s" % model})
            if not messages:
                return self.reply(200, {"model": model, "done": True, "done_reason": "unload"})
            if request.get("stream"):
                return self.reply(400, {"error": "stream은 지원하지 않습니다."})
            if (request.get("options") or {}).get("temperature", 0) != 0:
                return self.reply(400, {"error": "온도 0으로 만든 응답만 재생합니다."})
            by_role = {message.get("role"): message.get("content") for message in messages}
            row = None
            if len(messages) == 2 and isinstance(by_role.get("system"), str) and isinstance(by_role.get("user"), str):
                row = responses.get((model, prompt_digest(by_role["system"], by_role["user"])))
            with lock:
                (served if row else missed)[model] += 1
            if row is None:
                return self.reply(200, {"model": model, "message": {"role": "assistant", "content": MISSING},
                                        "done": True, "done_reason": "stop"})
            extra = {key: row[key] for key in ("done_reason", "eval_count", "prompt_eval_count") if key in row}
            self.reply(200, {"model": model, "message": {"role": "assistant", "content": row["response"]},
                             "done": True, **extra})

        def log_message(self, *_):
            pass

    return ThreadingHTTPServer((host, port), Handler)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="만들어 둔 1차 답안을 돌려주는 서버")
    parser.add_argument("--responses", nargs="+", required=True, help="generate-batch.py의 결과 폴더들")
    parser.add_argument("--port", type=int, default=11600)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    digests, responses, version = load(args.responses)
    server = build_server(args.port, digests, responses, version, args.host)
    print(json.dumps(dict(url="http://%s:%d" % (args.host, args.port), models=sorted(digests), digests=digests,
                          responses=len(responses), version=version), ensure_ascii=False), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
