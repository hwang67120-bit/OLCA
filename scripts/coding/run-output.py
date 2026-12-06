"""Copy only named evidence files across the Docker stdout boundary."""
import base64
import json
import sys
from pathlib import Path

FILES = ("raw.tsv", "preflight.log", "compile.log", "policy.log", "run-stdout.log", "run-stderr.log")
LIMIT = 1024 * 1024


def publish(directory):
    evidence = {}
    for name in FILES:
        path = directory / name
        if path.is_file():
            with path.open("rb") as stream:
                content = stream.read(LIMIT + 1)
            if len(content) > LIMIT and name == "raw.tsv":
                raise ValueError("execution record exceeds size limit")
            evidence[name] = base64.b64encode(content[:LIMIT]).decode("ascii")
    json.dump(evidence, sys.stdout)


def collect(directory):
    max_encoded = len(FILES) * (4 * ((LIMIT + 2) // 3) + 128)
    message = sys.stdin.buffer.read(max_encoded + 1)
    if len(message) > max_encoded:
        raise ValueError("evidence exceeds size limit")
    evidence = json.loads(message)
    for name in FILES:
        if name in evidence:
            (directory / name).write_bytes(base64.b64decode(evidence[name], validate=True))


if __name__ == "__main__":
    {"publish": publish, "collect": collect}[sys.argv[1]](Path(sys.argv[2]))
