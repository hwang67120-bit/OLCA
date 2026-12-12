#!/usr/bin/env python3
"""1차 답안을 한꺼번에 만들어 파일로 남긴다. 판정은 하지 않는다.

평가 시간의 대부분은 판정(Docker)이고 GPU는 답안을 만들 때만 쓴다. GPU를 빌려 쓸 때 판정을 기다리는 동안
요금이 나가지 않도록, GPU에서는 답안만 만들고(이 스크립트) 판정은 나중에 serve-replay.py로 그 답안을
실행기에 돌려주면서 한다. 실행기와 판정 경로는 그대로다.

- 요청은 serve-hf.py와 같다: 4비트 NF4, 채팅 템플릿, 탐욕 선택, 빔 1, 반복 벌점(기본 1.0), 최대 1,024토큰.
- 프롬프트는 자료 폴더의 examples.jsonl에 있는 과제별 1차 프롬프트(실행기가 보낸 것을 그대로 적은 것)다.
- --batch-size 1(기본)이면 serve-hf.py와 같은 계산이다. 2 이상이면 길이가 다른 프롬프트를 왼쪽에 채워
  함께 계산하므로 답이 조금 달라질 수 있다. 한 번의 비교 안에서는 같은 값을 쓴다.

작업(--job)은 "이름=어댑터 폴더@과제":
  base=@all                              기반 모델로 과제 전부
  r16-e3-fold0=runs/r16/fold-0/adapter@0 그 어댑터로 묶음 0의 과제만
  leak=runs/leak/adapter@all             그 어댑터로 과제 전부

사용 (GPU 필요):
  python scripts/finetune/generate-batch.py --data experiments/lora-aa/data --base-model Qwen/Qwen2.5-3B-Instruct \
      --job base=@all --job lora-fold0=experiments/lora-aa/s1/fold-0/adapter@0 --out experiments/replay-check/gen

결과(<out>): responses.jsonl(응답 글이 들어 있다. 커밋하지 않는다), generation.json(조건과 모델별 digest, 개수)
이미 있는 (이름, 과제)는 다시 만들지 않는다.
"""
import argparse
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_ANSWER_TOKENS = 1024          # 실행기의 답안 요청 상한과 같다


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


serve = load("serve-hf")


def prompt_digest(system, user):
    return hashlib.sha256((system + "\0" + user).encode("utf-8")).hexdigest()


def problem_of(task_id):
    return task_id.split("-", 1)[1] if "-" in task_id else task_id


def read_prompts(data_dir):
    """과제 id → (system, user). 과제의 예시들은 같은 프롬프트를 쓴다. 다르면 멈춘다."""
    prompts = {}
    with (Path(data_dir) / "examples.jsonl").open(encoding="utf-8") as lines:
        for line in lines:
            if not line.strip():
                continue
            example = json.loads(line)
            pair = (example["system"], example["user"])
            if prompts.setdefault(example["taskId"], pair) != pair:
                sys.exit("과제의 예시마다 프롬프트가 다릅니다: %s" % example["taskId"])
    return prompts


def parse_job(text):
    name, separator, rest = text.partition("=")
    adapter, at, tasks = rest.rpartition("@")
    if not separator or not at or not name.strip() or not tasks.strip():
        raise argparse.ArgumentTypeError("이름=어댑터 폴더@과제(all 또는 묶음 번호) 형식으로 적습니다: " + text)
    tasks = tasks.strip()
    if tasks != "all" and not tasks.isdigit():
        raise argparse.ArgumentTypeError("과제는 all 또는 묶음 번호입니다: " + text)
    return dict(name=name.strip(), adapter=adapter.strip() or None, fold=None if tasks == "all" else int(tasks))


def tasks_of(job, prompts, fold_of):
    return sorted(task for task in prompts if job["fold"] is None or fold_of.get(problem_of(task)) == job["fold"])


def read_done(path):
    done = set()
    if path.is_file():
        with path.open(encoding="utf-8") as lines:
            for line in lines:
                if line.strip():
                    row = json.loads(line)
                    done.add((row["model"], row["taskId"]))
    return done


def run_jobs(jobs, prompts, fold_of, out, activate, generate, batch_size):
    """activate(job) → digest. generate([(system, user), …]) → [(응답 글, 정보), …]. 만든 수를 모델별로 돌려준다."""
    out.mkdir(parents=True, exist_ok=True)
    path = out / "responses.jsonl"
    done = read_done(path)
    models = {}
    with path.open("a", encoding="utf-8") as stream:
        for job in jobs:
            tasks = tasks_of(job, prompts, fold_of)
            todo = [task for task in tasks if (job["name"], task) not in done]
            digest = activate(job)
            started = time.time()
            # 길이가 비슷한 것끼리 묶는다(채우는 양을 줄인다). 순서는 결과 파일의 순서일 뿐이다.
            todo.sort(key=lambda task: (len(prompts[task][0]) + len(prompts[task][1]), task))
            for index in range(0, len(todo), batch_size):
                chunk = todo[index:index + batch_size]
                for task, (content, info) in zip(chunk, generate([prompts[task] for task in chunk])):
                    system, user = prompts[task]
                    stream.write(json.dumps(dict(model=job["name"], digest=digest, taskId=task,
                                                 promptSha256=prompt_digest(system, user), response=content, **info),
                                            ensure_ascii=False) + "\n")
                stream.flush()
            models[job["name"]] = dict(digest=digest, adapter=job["adapter"], fold=job["fold"], tasks=len(tasks),
                                       generatedNow=len(todo), seconds=round(time.time() - started, 1))
            print(json.dumps(dict(model=job["name"], **models[job["name"]]), ensure_ascii=False), flush=True)
    return models


def gpu_backend(args):
    """모델을 올리고 (activate, generate, 조건)을 돌려준다. serve-hf.py의 올리기·생성과 같은 설정이다."""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    if not torch.cuda.is_available():
        sys.exit("GPU가 없습니다. 4비트 양자화는 CUDA에서만 됩니다.")
    quantization = "bnb-4bit-nf4-double-bfloat16"
    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    base = AutoModelForCausalLM.from_pretrained(
        args.base_model, device_map={"": 0},
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                               bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16))
    base.eval()
    revision = getattr(base.config, "_commit_hash", None) or "unknown"
    base_digest = hashlib.sha256(("%s@%s|%s" % (args.base_model, revision, quantization)).encode("utf-8")).hexdigest()
    defaults = getattr(base, "generation_config", None)
    eos_ids = getattr(defaults, "eos_token_id", None) or tokenizer.eos_token_id
    eos_ids = set(eos_ids if isinstance(eos_ids, (list, tuple)) else [eos_ids])
    device = next(base.parameters()).device
    state = dict(model=base, peft=None, active=None)

    def activate(job):
        if job["adapter"] is None:
            if state["peft"] is not None:
                sys.exit("기반 모델 작업은 어댑터 작업보다 앞에 두어야 합니다: %s" % job["name"])
            return base_digest
        from peft import PeftModel
        if state["peft"] is None:
            state["peft"] = PeftModel.from_pretrained(base, job["adapter"], adapter_name=job["name"])
        else:
            state["peft"].load_adapter(job["adapter"], adapter_name=job["name"])
        state["peft"].set_adapter(job["name"])
        if state["active"] is not None:
            state["peft"].delete_adapter(state["active"])     # 새 어댑터를 켠 뒤에 앞의 것을 지운다
        state["active"] = job["name"]
        state["peft"].eval()
        state["model"] = state["peft"]
        return serve.adapter_digest(job["adapter"])

    def generate(pairs):
        texts = [tokenizer.apply_chat_template([{"role": "system", "content": system}, {"role": "user", "content": user}],
                                               add_generation_prompt=True, tokenize=False) for system, user in pairs]
        inputs = tokenizer(texts, add_special_tokens=False, return_tensors="pt", padding=len(texts) > 1).to(device)
        width = inputs["input_ids"].shape[1]
        with torch.inference_mode():
            output = state["model"].generate(**inputs, max_new_tokens=MAX_ANSWER_TOKENS, do_sample=False, num_beams=1,
                                             repetition_penalty=args.repetition_penalty, temperature=None, top_p=None,
                                             top_k=None, pad_token_id=tokenizer.pad_token_id)
        results = []
        for row, mask in zip(output, inputs["attention_mask"]):
            new_tokens = row[width:].tolist()
            for position, token in enumerate(new_tokens):     # 함께 계산한 다른 답이 더 길면 종료 토큰 뒤에 채움이 붙는다
                if token in eos_ids:
                    new_tokens = new_tokens[:position + 1]
                    break
            results.append((tokenizer.decode(new_tokens, skip_special_tokens=True),
                            serve.finish_info(new_tokens, MAX_ANSWER_TOKENS, eos_ids, int(mask.sum()))))
        return results

    generation = {"do_sample": False, "repetition_penalty": args.repetition_penalty, "num_beams": 1,
                  "modelDefaultRepetitionPenalty": getattr(defaults, "repetition_penalty", None)}
    setup = dict(baseModel=args.base_model, baseRevision=revision, quantization=quantization, generation=generation,
                 version=serve.version_text(generation), batchSize=args.batch_size, maxNewTokens=MAX_ANSWER_TOKENS,
                 gpu=torch.cuda.get_device_name(0), torch=torch.__version__,
                 versions={name: getattr(__import__(name), "__version__", None)
                           for name in ("transformers", "peft", "bitsandbytes", "accelerate")})
    return activate, generate, setup


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="1차 답안 일괄 생성")
    parser.add_argument("--data", required=True, help="build-dataset.py의 결과 폴더(examples.jsonl, folds.json)")
    parser.add_argument("--base-model", required=True)
    parser.add_argument("--job", type=parse_job, action="append", required=True, help="이름=어댑터 폴더@과제. 여러 번 줄 수 있다")
    parser.add_argument("--out", required=True)
    parser.add_argument("--batch-size", type=int, default=1, help="함께 계산할 프롬프트 수 (기본 1: serve-hf.py와 같은 계산)")
    parser.add_argument("--repetition-penalty", type=float, default=1.0)
    args = parser.parse_args(argv)
    if args.batch_size < 1:
        sys.exit("--batch-size는 1 이상이어야 합니다.")
    names = [job["name"] for job in args.job]
    if len(set(names)) != len(names):
        sys.exit("작업 이름이 겹칩니다.")
    jobs = sorted(args.job, key=lambda job: job["adapter"] is not None)       # 기반 모델 작업을 앞으로(순서는 유지)
    prompts = read_prompts(args.data)
    fold_of = json.loads((Path(args.data) / "folds.json").read_text(encoding="utf-8"))["problems"]
    out = Path(args.out)
    record_path = out / "generation.json"
    previous = json.loads(record_path.read_text(encoding="utf-8")) if record_path.is_file() else None

    activate, generate, setup = gpu_backend(args)
    comparable = lambda record: {key: record.get(key) for key in ("baseModel", "baseRevision", "quantization", "generation",
                                                                  "batchSize", "maxNewTokens", "gpu", "torch", "versions")}
    if previous and comparable(previous) != comparable(setup):
        sys.exit("이 폴더는 다른 조건으로 만든 응답을 담고 있습니다. 새 폴더를 쓰세요: %s" % out)
    models = dict((previous or {}).get("models") or {})
    models.update(run_jobs(jobs, prompts, fold_of, out, activate, generate, args.batch_size))
    record_path.write_text(json.dumps(dict(setup, data=str(args.data), models=models,
                                           examplesFileSha256=serve.file_digest(Path(args.data) / "examples.jsonl")),
                                      ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
