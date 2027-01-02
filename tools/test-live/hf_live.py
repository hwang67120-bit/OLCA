"""Windows LIVE for local HF generation and actual LoRA optimizer updates."""
import argparse
import hashlib
import json
import math
import os
import shlex
import subprocess
import threading
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "ml/src")]
from hf_view import isolated_view
from olca_ml.inference import serve_hf
from olca_ml.training import train_lora

BASE = "Qwen/Qwen2.5-3B-Instruct"


class Stream:
    """Read tokens produced by generate, never the prompt or a saved response."""
    def __init__(self, ui, tokenizer, name):
        self.ui, self.tokenizer = ui, tokenizer
        self.name, self.mark = name, f"hf-gen-{ui.done + 1}"
        self.prompt = True
        self.tokens = []
        self.text = ""
        self.displayed = False

    def put(self, value):
        if self.prompt:
            self.prompt = False
            return
        self.tokens.extend(value.reshape(-1).tolist())
        decoded = self.tokenizer.decode(self.tokens, skip_special_tokens=True)
        if decoded == self.text or not decoded.strip() or decoded.endswith("\ufffd"):
            return
        first = not self.text
        self.text = decoded
        shown = self.ui.panel(self.name + " · 생성 중", f"{len(self.tokens)} tokens",
                              decoded, self.mark, first)
        if first:
            self.displayed = shown
            print("LIVE generation", self.ui.done+1, "first paint", self.displayed, flush=True)

    def end(self):
        pass


def observed_generator(ui, args):
    stream = None
    active = None

    def factory(tokenizer):
        nonlocal stream
        stream = Stream(ui, tokenizer, active)
        return stream

    digests, generate, generation = serve_hf.load_generator(args, streamer_factory=factory)

    def observed(name, messages, limit):
        nonlocal active
        active = name
        ui.phase(f"{name} · 요청 {ui.done + 1} · 실제 생성")
        text, info = generate(name, messages, limit)
        match = stream.tokenizer.decode(stream.tokens, skip_special_tokens=True) == text
        ui.checked(name, f"출력 {info['eval_count']}토큰 · {info['done_reason']} · "
                   f"화면 {'확인' if stream.displayed else '미확인'} · 최종 문자열 {'일치' if match else '불일치'}",
                   stream.displayed and match)
        return text, info
    return digests, observed, generation


def training(ui, args):
    def update(epoch, n, step, size, loss, peak):
        mark = f"hf-step-{n}"
        detail = f"에폭 {epoch} · 예시 {step}/{size} · 평균 손실 {loss:.5f} · 최대 예약 {peak/2**30:.2f} GiB"
        shown = ui.panel("QLoRA · 학습 중", f"갱신 {n}", detail, mark, True)
        ui.checked(f"갱신 {n}", detail, shown and math.isfinite(loss))
        if not math.isfinite(loss):
            raise ValueError("non-finite loss")

    original = sys.argv
    sys.argv = ["train_lora", "--base-model", args.base_model, "--data", str(args.data),
                "--out", str(args.out), "--fold", "0", "--epochs", str(args.epochs),
                "--seed", str(args.seed), "--grad-accum", "4"]
    try:
        train_lora.main(on_update=update)
    finally:
        sys.argv = original


def smoke_data(out):
    # Temporary isolated connectivity probe. Never used for scoring or further training.
    data = out / "probe-input"
    data.mkdir()
    (data/"folds.json").write_text(json.dumps({"folds": 2, "problems": {"probe": 1}}))
    with (data/"examples.jsonl").open("x", encoding="utf8") as f:
        for n in range(4):
            body = f"live probe {n}"
            item = dict(taskId=f"probe{n}", problem="probe", fold=1, language="text",
                        system="Repeat the given text inside a text block.", user=body, body=body,
                        bodySha256=hashlib.sha256(body.encode()).hexdigest())
            print(json.dumps(item), file=f)
    return data


def development(ui, args):
    """Use the local streamer for HF; keep the Java HTTP payload non-streaming."""
    from monitor import nvml_reader
    read = nvml_reader()
    peak = read()
    digests, generate, generation = observed_generator(ui, args)
    if set(digests) != {"base"}:
        raise ValueError("base model only")
    ssh = ["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
           "-i", str(Path.home()/".ssh/id_ed25519_olca"), "mycom@192.168.0.109"]
    with serve_hf.build_server(11500, digests, generate, "192.168.0.6", generation) as server:
        server.verify_request = lambda request, address: address[0] == "192.168.0.109"
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            for label in ("first1", "first2"):
                ui.phase("기반 모델 " + label + " · 노트북 판정 연결")
                cmd = f"""set -eu; cd {shlex.quote(args.remote)}/code
export JAVA_HOME=$HOME/.sdkman/candidates/java/current
export PATH="$JAVA_HOME/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 VERIFY_IMAGE_NAME=olca-rerun-verifier:local
export OLCA_JUDGE_IMAGE_ID=sha256:62dd85dacb0e33ae9572c4638b967bc51afd8cc2031a269f48a7b2554d236f62
docker image inspect "$OLCA_JUDGE_IMAGE_ID" >/dev/null
cp=$(sed -n 's/^CODING_CLASSPATH=//p' ../classpath.txt)
test -n "$cp"
test ! -e experiments/reason13/{label}
curl --connect-timeout 6 -fsS http://192.168.0.6:11500/api/tags | grep -q '{digests["base"]}'
exec /usr/bin/python3.12 -B -u ml/run.py evaluation.run_matrix --models base --memory off --flow first --temperature 0 --seeds 201 --tasks-dir ../input/dev/tasks --policy-version 2 --ollama-url http://192.168.0.6:11500 --runtime docker --classpath "$cp" --out experiments/reason13/{label}"""
                before = ui.done
                with subprocess.Popen(ssh+[cmd], stdout=subprocess.DEVNULL) as proc:
                    while proc.poll() is None:
                        peak = max(peak,read())
                        try:
                            proc.wait(timeout=.2)
                        except subprocess.TimeoutExpired:
                            pass
                print(label, "exit", proc.returncode, "generations", ui.done-before, flush=True)
                if proc.returncode or ui.done-before != 60:
                    raise SystemExit("development batch incomplete")
        finally:
            server.shutdown()
            worker.join()
            (args.out/"settings.json").write_text(json.dumps(dict(digests=digests, generation=generation,
                                                             devicePeakMiB=peak),indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("job", choices=["probe-generation", "probe-training", "training", "serve", "development"])
    p.add_argument("--remote")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--data", type=Path)
    p.add_argument("--seed", type=int, default=11)
    p.add_argument("--requests", type=int)
    p.add_argument("--base-model", default=BASE)
    p.add_argument("--adapter", action="append", type=serve_hf.named_path, default=[])
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=11500)
    args = p.parse_args()
    args.base_name, args.no_quantize = "base", False
    args.memory_cap_gib, args.repetition_penalty = 6.5, 1.0
    os.environ["HF_HUB_OFFLINE"] = "1"
    train = args.job.endswith("training")
    if args.job == "training" and not args.data:
        p.error("training needs --data")
    if args.job == "serve" and not (args.requests and args.requests > 0):
        p.error("serve needs --requests")
    args.out.mkdir(parents=True, exist_ok=False)
    total = 1
    if train:
        args.epochs = 1 if args.job == "probe-training" else 3
        if args.job == "probe-training":
            args.data = smoke_data(args.out)
        examples = train_lora.training_examples(train_lora.read_examples(args.data), 0)
        total = args.epochs * math.ceil(len(examples)/4)
    elif args.job == "serve":
        total = args.requests
    elif args.job == "development":
        if not args.remote:
            p.error("development needs --remote")
        total = 120
    title = "HF · QLoRA 학습" if train else "HF · 실시간 생성"
    with isolated_view(title, args.job + " / " + args.base_model, total, args.out/"live.json") as ui:
        ui.phase("로컬 가중치 준비 중")
        if train:
            training(ui, args)
        elif args.job == "development":
            development(ui, args)
        else:
            digests, generate, generation = observed_generator(ui, args)
            if args.job == "probe-generation":
                generate("base", [{"role":"user","content":"Write one short greeting for the local monitor."}], 32)
            else:
                with serve_hf.build_server(args.port, digests, generate, args.host, generation) as server:
                    print(json.dumps(dict(models=digests, generation=generation)), flush=True)
                    while ui.done < total:
                        server.handle_request()
        if ui.errors or ui.done != total:
            raise SystemExit("LIVE incomplete")


if __name__ == "__main__":
    main()
