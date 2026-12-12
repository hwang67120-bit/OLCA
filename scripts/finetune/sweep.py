#!/usr/bin/env python3
"""학습 조합 여러 벌을 GPU 한 장에서 돌린다: 묶음마다 학습 → 그 어댑터들의 1차 답안 생성 → 어댑터 삭제.

판정은 하지 않는다. 남는 것은 조합별 train.json과 답안(responses.jsonl)이고, 판정은 나중에 다른 기계에서
serve-replay.py로 한다(docs/finetune-sweep.md). 어댑터 가중치는 디스크를 아끼려고 답안을 만든 뒤 지운다
(가중치의 SHA-256은 train.json과 generation.json에 남는다).

조합 한 벌의 이름은 r<랭크>-lr<학습률>-pt<과제당 예시 수>이고, 에폭마다 어댑터를 따로 저장하므로
한 벌에서 학습량이 다른 모델 세 개(e1, e2, e3)가 나온다. alpha는 랭크의 두 배로 둔다(alpha/랭크 비를 고정).
모델 이름은 <벌>-e<에폭>-fold<묶음>. 기반 모델은 base-fold<묶음>으로, 어댑터와 같은 과제 묶음·같은 묶음 크기로 만든다.

사용 (GPU 필요):
  python scripts/finetune/sweep.py --data experiments/lora-aa/data --base-model Qwen/Qwen2.5-3B-Instruct \
      --root experiments/sweep --sets r16-lr2e-4-pt3 r4-lr2e-4-pt3 --parallel 4 --deadline-minutes 100

- 이미 끝난 단계(train.json이 있는 묶음, 답안이 있는 모델)는 건너뛴다. 같은 명령으로 이어 돌릴 수 있다.
- --deadline-minutes 가 지나면 새 단계를 시작하지 않는다(돌고 있는 단계는 끝까지 둔다).
- --dry-run 은 명령만 출력한다.
결과(<root>): base/gen, <벌>/fold-<k>/train.json, <벌>/gen, <벌>/log.txt, sweep-status.json
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SET_NAME = re.compile(r"^r(\d+)-lr([0-9.e-]+)-pt(\d+)$")
FOLDS = 5
EPOCHS = 3


def parse_set(name):
    match = SET_NAME.match(name)
    if not match:
        raise argparse.ArgumentTypeError("벌 이름은 r<랭크>-lr<학습률>-pt<과제당 예시 수> 형식입니다: " + name)
    rank, rate, per_task = int(match.group(1)), float(match.group(2)), int(match.group(3))
    if rank < 1 or rate <= 0 or per_task < 1:
        raise argparse.ArgumentTypeError("값이 잘못됐습니다: " + name)
    return dict(name=name, rank=rank, alpha=2 * rank, learningRate=rate, maxPerTask=per_task)


def train_command(args, one, fold):
    return [sys.executable, str(HERE / "train-lora.py"), "--data", args.data, "--fold", str(fold), "--seed", str(args.seed),
            "--base-model", args.base_model, "--rank", str(one["rank"]), "--alpha", str(one["alpha"]),
            "--learning-rate", repr(one["learningRate"]), "--max-per-task", str(one["maxPerTask"]),
            "--epochs", str(EPOCHS), "--save-each-epoch", "--memory-cap-gib", str(args.memory_cap_gib),
            "--out", str(Path(args.root) / one["name"] / ("fold-%d" % fold))]


def generate_command(args, jobs, out):
    command = [sys.executable, str(HERE / "generate-batch.py"), "--data", args.data, "--base-model", args.base_model,
               "--batch-size", str(args.batch_size), "--out", str(out)]
    for job in jobs:
        command += ["--job", job]
    return command


def model_name(one, epoch, fold):
    return "%s-e%d-fold%d" % (one["name"], epoch, fold)


def fold_jobs(args, one, fold):
    directory = Path(args.root) / one["name"] / ("fold-%d" % fold)
    return ["%s=%s@%d" % (model_name(one, epoch, fold), directory / ("adapter-epoch-%d" % epoch), fold)
            for epoch in range(1, EPOCHS + 1)]


def generated(gen_dir):
    path = Path(gen_dir) / "generation.json"
    if not path.is_file():
        return set()
    return set((json.loads(path.read_text(encoding="utf-8")).get("models") or {}))


class Sweep:
    def __init__(self, args):
        self.args = args
        self.started = time.time()
        self.lock = threading.Lock()
        self.status = {}

    def late(self):
        limit = self.args.deadline_minutes
        return limit is not None and time.time() - self.started > limit * 60

    def note(self, key, value):
        with self.lock:
            self.status[key] = value
            if not self.args.dry_run:
                root = Path(self.args.root)
                root.mkdir(parents=True, exist_ok=True)
                (root / "sweep-status.json").write_text(json.dumps(dict(
                    elapsedMinutes=round((time.time() - self.started) / 60, 1), steps=self.status),
                    ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def run(self, key, command, log):
        """명령 하나. 성공하면 True. 기한이 지났으면 시작하지 않는다."""
        if self.late():
            self.note(key, "기한이 지나 시작하지 않음")
            return False
        if self.args.dry_run:
            print(" ".join(command), flush=True)
            self.note(key, "dry-run")
            return True
        started = time.time()
        self.note(key, "실행 중")
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as stream:
            stream.write("\n$ %s\n" % " ".join(command))
            stream.flush()
            code = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT).returncode
        self.note(key, "완료 %.0f초" % (time.time() - started) if code == 0 else "실패(종료 코드 %d) %.0f초" % (code, time.time() - started))
        return code == 0

    def base(self):
        gen = Path(self.args.root) / "base" / "gen"
        names = ["base-fold%d" % fold for fold in range(FOLDS)]
        if set(names) <= generated(gen):
            self.note("base", "이미 있음")
            return
        self.run("base", generate_command(self.args, ["%s=@%d" % (name, fold) for fold, name in enumerate(names)], gen),
                 Path(self.args.root) / "base" / "log.txt")

    def one_set(self, one):
        root = Path(self.args.root) / one["name"]
        gen, log = root / "gen", root / "log.txt"
        for fold in range(FOLDS):
            key = "%s/fold-%d" % (one["name"], fold)
            names = {model_name(one, epoch, fold) for epoch in range(1, EPOCHS + 1)}
            if names <= generated(gen):
                self.note(key, "이미 있음")
                continue
            directory = root / ("fold-%d" % fold)
            if not (directory / "train.json").is_file():
                if directory.exists() and not self.args.dry_run:
                    shutil.rmtree(directory)                      # 중간에 끊긴 학습의 찌꺼기
                if not self.run(key + "/train", train_command(self.args, one, fold), log):
                    return
            if not self.run(key + "/generate", generate_command(self.args, fold_jobs(self.args, one, fold), gen), log):
                return
            if not self.args.dry_run and not self.args.keep_adapters:
                for adapter in directory.glob("adapter*"):
                    shutil.rmtree(adapter)
            self.note(key, "완료")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="학습 조합 여러 벌: 학습 → 1차 답안 생성")
    parser.add_argument("--data", required=True)
    parser.add_argument("--base-model", required=True)
    parser.add_argument("--root", required=True)
    parser.add_argument("--sets", nargs="+", type=parse_set, required=True, help="먼저 적은 벌부터 시작한다")
    parser.add_argument("--parallel", type=int, default=1, help="동시에 돌릴 벌의 수")
    parser.add_argument("--deadline-minutes", type=float, help="이 시간이 지나면 새 단계를 시작하지 않는다")
    parser.add_argument("--batch-size", type=int, default=10, help="답안을 함께 계산할 수 (기본 10: 묶음 하나의 과제 수)")
    parser.add_argument("--memory-cap-gib", type=float, default=10.0, help="학습 프로세스 하나의 GPU 예약 상한")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--keep-adapters", action="store_true", help="답안을 만든 뒤에도 어댑터 가중치를 지우지 않는다")
    parser.add_argument("--skip-base", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    names = [one["name"] for one in args.sets]
    if len(set(names)) != len(names):
        sys.exit("벌 이름이 겹칩니다.")
    sweep = Sweep(args)
    if not args.skip_base:
        sweep.base()
    with ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        list(pool.map(sweep.one_set, args.sets))
    print(json.dumps(sweep.status, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
