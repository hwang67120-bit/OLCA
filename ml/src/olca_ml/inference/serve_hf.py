#!/usr/bin/env python3
"""학습 때와 같은 4비트 기반 모델과 LoRA를 올려, OLCA가 Ollama에 보내는 요청에 답하는 작은 서버.

OLCA 본체는 고치지 않는다. 실행기와 run-matrix.py에 --ollama-url로 이 서버 주소를 주면 된다.
기반 모델(LoRA 없음)과 묶음별 LoRA를 같은 서버, 같은 양자화, 같은 생성 방식으로 내므로
학습 전후의 차이가 LoRA에서만 나온다. Ollama의 qwen2.5:3b와는 양자화가 달라 그쪽 수치와 직접 견주면 안 된다.

답은 항상 가장 확률 높은 토큰을 고르는 방식(greedy)으로 만든다. 온도 0이 아닌 요청은 거절한다.
반복 벌점 등 생성 설정은 모델에 딸린 기본값을 쓰지 않고 여기서 정하며(--repetition-penalty, 기본 1.0),
/api/version과 응답의 done_reason(stop 또는 length)·토큰 수로 기록에 남는다.

사용 (GPU 필요):
  python ml/run.py inference.serve_hf --base-model Qwen/Qwen2.5-3B-Instruct \
      --adapter lora-fold0=experiments/finetune/fold-0/adapter --adapter lora-fold1=experiments/finetune/fold-1/adapter

모델 이름: 기반 모델은 base(--base-name), LoRA는 --adapter에 준 이름.
지원: GET /api/version, /api/tags, /api/ps, POST /api/chat (stream 아님).
"""
import argparse
import hashlib
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

VERSION = "olca-hf-server-2"


def version_text(generation):
    """서버 판과 생성 설정을 한 줄로. 실험 기록의 서버 버전 칸에 들어가므로, 설정이 다른 실행은 섞이지 않는다."""
    return VERSION + "".join(";%s=%s" % item for item in sorted(generation.items()))


def file_digest(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        while block := stream.read(1 << 22):
            digest.update(block)
    return digest.hexdigest()


def adapter_digest(directory):
    """LoRA 가중치 파일의 SHA-256. 어떤 학습 결과로 답했는지 실험 기록에 남는다."""
    for name in ("adapter_model.safetensors", "adapter_model.bin"):
        if (Path(directory) / name).is_file():
            return file_digest(Path(directory) / name)
    sys.exit("LoRA 가중치 파일이 없습니다: %s" % directory)


def build_server(port, digests, generate, host="127.0.0.1", generation=None):
    """digests: 모델 이름 → digest. generate(model, messages, max_new_tokens) → 응답 글, 또는 (응답 글, 정보).

    정보는 done_reason("stop" 또는 "length"), eval_count, prompt_eval_count이고 있으면 응답에 그대로 싣는다.
    generation은 실제로 쓰는 생성 설정이고 /api/version에 실린다.
    """
    generation = dict(generation or {})
    lock = threading.Lock()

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
                self.reply(200, {"version": version_text(generation), "generation": generation,
                                 "olcaLimits": {"stream": False, "temperature": 0}})
            elif self.path == "/api/tags":
                self.reply(200, {"models": [{"name": name, "model": name, "digest": digest}
                                            for name, digest in sorted(digests.items())]})
            elif self.path == "/api/ps":
                # 요청 사이에 남는 상태가 없으므로 '올라와 있는 모델'은 항상 없다고 답한다(--fresh-model의 내리기 확인이 바로 끝난다).
                self.reply(200, {"models": []})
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
            if not messages:                                # 모델 내리기 요청. 할 일이 없다.
                return self.reply(200, {"model": model, "done": True, "done_reason": "unload"})
            if request.get("stream"):
                return self.reply(400, {"error": "stream은 지원하지 않습니다."})
            options = request.get("options") or {}
            if options.get("temperature", 0) != 0:
                return self.reply(400, {"error": "온도 0만 지원합니다."})
            try:
                with lock:
                    produced = generate(model, messages, int(options.get("num_predict", 1024)))
            except Exception as error:                      # 생성 실패는 500으로 알린다(실행기가 실행 오류로 기록한다)
                return self.reply(500, {"error": "%s: %s" % (type(error).__name__, error)})
            content, info = produced if isinstance(produced, tuple) else (produced, {})
            self.reply(200, {"model": model, "message": {"role": "assistant", "content": content}, "done": True, **info})

        def log_message(self, *_):
            pass

    return HTTPServer((host, port), Handler)


def load_generator(args, streamer_factory=None):
    """모델을 올리고 (digests, generate)를 돌려준다."""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    quantization = "none"
    kwargs = {}
    if not args.no_quantize:
        if not torch.cuda.is_available():
            sys.exit("GPU가 없습니다. 4비트 양자화는 CUDA에서만 됩니다.")
        from transformers import BitsAndBytesConfig
        torch.cuda.set_per_process_memory_fraction(
            min(1.0, args.memory_cap_gib * 2**30 / torch.cuda.get_device_properties(0).total_memory))
        kwargs = dict(quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                                             bnb_4bit_use_double_quant=True,
                                                             bnb_4bit_compute_dtype=torch.bfloat16),
                      device_map={"": 0})
        quantization = "bnb-4bit-nf4-double-bfloat16"
    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    model = AutoModelForCausalLM.from_pretrained(args.base_model, **kwargs)
    revision = getattr(model.config, "_commit_hash", None) or "unknown"
    digests = {args.base_name: hashlib.sha256(("%s@%s|%s" % (args.base_model, revision, quantization)).encode("utf-8")).hexdigest()}

    adapters = dict(args.adapter)
    if adapters:
        from peft import PeftModel
        names = list(adapters)
        model = PeftModel.from_pretrained(model, adapters[names[0]], adapter_name=names[0])
        for name in names[1:]:
            model.load_adapter(adapters[name], adapter_name=name)
        digests.update({name: adapter_digest(path) for name, path in adapters.items()})
    model.eval()
    device = next(model.parameters()).device

    # 모델에 딸려 오는 기본 생성 설정(예: repetition_penalty 1.05, top_k, top_p)을 쓰지 않고 여기서 모두 정한다.
    generation = {"do_sample": False, "repetition_penalty": args.repetition_penalty, "num_beams": 1}
    defaults = getattr(model, "generation_config", None)
    model_default_penalty = getattr(defaults, "repetition_penalty", None)
    eos_ids = getattr(defaults, "eos_token_id", None) or tokenizer.eos_token_id
    eos_ids = set(eos_ids if isinstance(eos_ids, (list, tuple)) else [eos_ids])

    def run(messages, max_new_tokens):
        prompt = tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)
        inputs = tokenizer(prompt, add_special_tokens=False, return_tensors="pt").to(device)
        prompt_tokens = inputs["input_ids"].shape[1]
        # Optional local observer. HTTP clients still receive exactly one final reply.
        observe = {} if streamer_factory is None else {"streamer": streamer_factory(tokenizer)}
        with torch.inference_mode():
            output = model.generate(**inputs, **observe, max_new_tokens=max_new_tokens, do_sample=False, num_beams=1,
                                    repetition_penalty=args.repetition_penalty, temperature=None, top_p=None, top_k=None,
                                    pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id)
        new_tokens = output[0][prompt_tokens:].tolist()
        return tokenizer.decode(new_tokens, skip_special_tokens=True), finish_info(new_tokens, max_new_tokens, eos_ids, prompt_tokens)

    def generate(name, messages, max_new_tokens):
        if not adapters:
            return run(messages, max_new_tokens)
        if name == args.base_name:
            with model.disable_adapter():
                return run(messages, max_new_tokens)
        model.set_adapter(name)
        return run(messages, max_new_tokens)

    return digests, generate, dict(generation, modelDefaultRepetitionPenalty=model_default_penalty)


def finish_info(new_tokens, max_new_tokens, eos_ids, prompt_tokens):
    """끝난 이유. 종료 토큰 없이 한도까지 만들었으면 길이 제한으로 끝난 것이다."""
    ended = bool(new_tokens) and new_tokens[-1] in eos_ids
    cut = len(new_tokens) >= max_new_tokens and not ended
    return {"done_reason": "length" if cut else "stop", "eval_count": len(new_tokens), "prompt_eval_count": prompt_tokens}


def named_path(text):
    if "=" not in text:
        raise argparse.ArgumentTypeError("이름=폴더 형식으로 적습니다: " + text)
    name, path = text.split("=", 1)
    return name.strip(), path.strip()


def main():
    parser = argparse.ArgumentParser(description="OLCA용 Hugging Face 모델 서버(Ollama 요청 형식)")
    parser.add_argument("--base-model", required=True)
    parser.add_argument("--adapter", type=named_path, action="append", default=[], help="이름=LoRA 폴더. 여러 번 줄 수 있다")
    parser.add_argument("--base-name", default="base", help="LoRA 없는 기반 모델의 이름 (기본 base)")
    parser.add_argument("--port", type=int, default=11500)
    parser.add_argument("--host", default="127.0.0.1",
                        help="받을 주소 (기본 127.0.0.1). WSL 등 다른 환경에서 접속해야 하면 0.0.0.0")
    parser.add_argument("--memory-cap-gib", type=float, default=6.5)
    parser.add_argument("--no-quantize", action="store_true", help="4비트로 줄이지 않는다(GPU 없는 곳의 동작 확인용)")
    parser.add_argument("--repetition-penalty", type=float, default=1.0,
                        help="반복 벌점 (기본 1.0 = 없음). 모델에 딸린 기본값은 쓰지 않는다. 10·11차는 이 값을 정하지 않아 "
                             "모델 기본값이 적용됐을 수 있다")
    args = parser.parse_args()
    names = [name for name, _ in args.adapter]
    if len(set(names)) != len(names) or args.base_name in names:
        sys.exit("모델 이름이 겹칩니다.")

    digests, generate, generation = load_generator(args)
    server = build_server(args.port, digests, generate, host=args.host, generation=generation)
    print(json.dumps(dict(url="http://%s:%d" % (args.host, args.port), models=sorted(digests), digests=digests,
                          version=version_text(generation), generation=generation), ensure_ascii=False), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글과 일부 기호를 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
