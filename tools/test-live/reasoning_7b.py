"""Run only the no-memory development reference after HF exits."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from monitor import Feed, gate


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--remote", required=True)
    p.add_argument("--judge-image-id", required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    args.title = "13단계 · Qwen 7B · 개발 참고선 · 첫 답만"
    args.total, args.full = 60, True
    args.repo, args.output = args.remote + "/code", "experiments/reason13/q7"
    args.ssh = "mycom@192.168.0.109"
    args.identity = str(Path.home()/".ssh/id_ed25519_olca")
    args.matrix = [
        "--models", "qwen2.5:latest", "--memory", "off", "--flow", "first",
        "--temperature", "0", "--seeds", "201", "--tasks-dir", "../input/dev/tasks",
        "--policy-version", "2", "--ollama-url", "http://192.168.0.6:11434",
        "--runtime", "docker", "--out", args.output,
    ]
    args.out.mkdir(parents=True, exist_ok=False)
    return gate(args, Feed(), args.out)


if __name__ == "__main__":
    sys.exit(main())
