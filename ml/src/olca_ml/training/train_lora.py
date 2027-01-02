#!/usr/bin/env python3
"""4비트(NF4)로 올린 기반 모델 위에 LoRA를 학습한다(QLoRA). 8GB GPU 한 장을 기준으로 한다.

메모리 다루는 방식은 character-redraw-app에서 쓰던 것과 같다.
- 4비트 NF4 + 이중 양자화 + bfloat16 계산으로 기반 모델을 올린다.
- GPU 예약 상한을 건다(기본 6.5GiB). 넘으면 느려지는 대신 바로 실패한다.
- 예약 최고치를 기록한다.
학습에서 더한 것: 기울기 체크포인팅, 배치 1 + 기울기 누적, 입력 길이 제한.

평가할 묶음(--fold)에 속한 문제의 예시는 학습에서 뺀다.
--leak-control을 주면 아무 문제도 빼지 않는다. 평가 문제를 일부러 학습에 넣은 누출 대조용이며,
이렇게 만든 어댑터의 점수는 일반화 점수가 아니다(train.json에 leakControl로 남는다).

사용 (GPU 필요):
  python ml/run.py training.train_lora --data experiments/finetune/data --fold 0 \
      --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/finetune/fold-0

결과(<out>): adapter/ (LoRA 가중치), train.json (설정, 버전, 쓴 예시, 에폭별 예시 순서의 지문, 손실,
  가중치 파일의 SHA-256, 예약 최고치, 걸린 시간)
"""
import argparse
import hashlib
import json
import random
import sys
import time
from pathlib import Path

TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def read_examples(data_dir):
    with (Path(data_dir) / "examples.jsonl").open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def training_examples(examples, fold, max_per_task=None):
    """평가할 묶음의 문제를 뺀 예시. fold가 None이면(누출 대조) 아무것도 빼지 않는다.

    max_per_task를 주면 과제마다 파일에 먼저 나온 것부터 그 수만큼만 쓴다(build-dataset.py는 여러 실행에서
    자주 나온 본문부터 적는다).
    """
    kept, seen = [], {}
    for example in examples:
        if fold is not None and example["fold"] == fold:
            continue
        seen[example["taskId"]] = seen.get(example["taskId"], 0) + 1
        if max_per_task is None or seen[example["taskId"]] <= max_per_task:
            kept.append(example)
    return kept


def target_text(example):
    """모델이 내야 할 응답. 시스템 프롬프트의 규칙(코드 블록 하나, 설명 없음)과 같은 형식이다."""
    return "```%s\n%s\n```" % (example["language"], example["body"])


def messages_of(example):
    return [{"role": "system", "content": example["system"]}, {"role": "user", "content": example["user"]}]


def encode(tokenizer, example, max_length):
    """(input_ids, labels). 프롬프트 부분의 label은 -100이라 응답 부분만 학습한다. 길이를 넘으면 None."""
    prompt = tokenizer.apply_chat_template(messages_of(example), add_generation_prompt=True, tokenize=False)
    prompt_ids = tokenizer(prompt, add_special_tokens=False)["input_ids"]
    answer_ids = tokenizer(target_text(example), add_special_tokens=False)["input_ids"] + [tokenizer.eos_token_id]
    if len(prompt_ids) + len(answer_ids) > max_length:
        return None
    return prompt_ids + answer_ids, [-100] * len(prompt_ids) + answer_ids


def apply_memory_cap(torch, cap_gib):
    """CUDA에 무엇을 올리기 전에 부른다."""
    torch.cuda.set_per_process_memory_fraction(min(1.0, cap_gib * 2**30 / torch.cuda.get_device_properties(0).total_memory))
    torch.cuda.reset_peak_memory_stats()


def load_base(base_model, quantize, torch):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(base_model)
    if quantize:
        from transformers import BitsAndBytesConfig
        config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                                    bnb_4bit_compute_dtype=torch.bfloat16)
        model = AutoModelForCausalLM.from_pretrained(base_model, quantization_config=config, device_map={"": 0})
    else:
        model = AutoModelForCausalLM.from_pretrained(base_model)
    return tokenizer, model


def file_digest(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        while block := stream.read(1 << 22):
            digest.update(block)
    return digest.hexdigest()


def adapter_file(directory):
    for name in ("adapter_model.safetensors", "adapter_model.bin"):
        if (Path(directory) / name).is_file():
            return Path(directory) / name
    return None


def order_digest(order, encoded):
    """한 에폭에서 예시를 본 순서의 지문. 같은 시드로 다시 학습했을 때 순서가 같았는지 대조하는 데 쓴다."""
    digest = hashlib.sha256()
    for index in order:
        digest.update(json.dumps(encoded[index][0]).encode("utf-8") + b"\n")
    return digest.hexdigest()


def versions():
    found = {}
    for name in ("torch", "transformers", "peft", "bitsandbytes", "accelerate"):
        try:
            found[name] = __import__(name).__version__
        except Exception:                                  # 없는 것은 없다고 적는다
            found[name] = None
    return found


def main(on_update=None):
    parser = argparse.ArgumentParser(description="QLoRA 학습")
    parser.add_argument("--data", required=True, help="build-dataset.py의 결과 폴더")
    parser.add_argument("--fold", type=int, help="평가할 묶음 번호. 이 묶음의 문제는 학습에서 뺀다")
    parser.add_argument("--leak-control", action="store_true",
                        help="누출 대조: 어떤 문제도 빼지 않고 전부 학습한다. --fold와 함께 줄 수 없다")
    parser.add_argument("--base-model", required=True, help="Hugging Face 모델 이름이나 폴더")
    parser.add_argument("--out", required=True)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--rank", type=int, default=16)
    parser.add_argument("--alpha", type=int, default=32)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--grad-accum", type=int, default=4, help="몇 개 예시의 기울기를 모아 한 번 갱신할지")
    parser.add_argument("--max-length", type=int, default=1024, help="프롬프트+응답 토큰 수 상한. 넘는 예시는 빼고 기록한다")
    parser.add_argument("--memory-cap-gib", type=float, default=6.5)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--no-quantize", action="store_true", help="4비트로 줄이지 않는다(GPU 없는 곳의 동작 확인용)")
    parser.add_argument("--max-per-task", type=int, help="과제당 쓸 예시 수 상한. 주지 않으면 자료에 있는 것을 모두 쓴다")
    parser.add_argument("--save-each-epoch", action="store_true",
                        help="에폭이 끝날 때마다 adapter-epoch-<n>/ 에도 저장한다(학습 한 번으로 학습량이 다른 어댑터를 얻는다)")
    args = parser.parse_args()
    if args.max_per_task is not None and args.max_per_task < 1:
        sys.exit("--max-per-task는 1 이상이어야 합니다.")

    folds = json.loads((Path(args.data) / "folds.json").read_text(encoding="utf-8"))
    if args.leak_control == (args.fold is not None):
        sys.exit("--fold와 --leak-control 가운데 하나만 주어야 합니다.")
    if args.fold is not None and not 0 <= args.fold < folds["folds"]:
        sys.exit("없는 묶음입니다: %d" % args.fold)
    examples = training_examples(read_examples(args.data), args.fold, args.max_per_task)
    if not examples:
        sys.exit("학습할 예시가 없습니다.")
    out = Path(args.out)
    if (out / "train.json").exists():
        sys.exit("이미 학습 결과가 있습니다: %s" % out)

    import torch
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    cuda = torch.cuda.is_available()
    if cuda:
        torch.cuda.manual_seed_all(args.seed)
    if not cuda and not args.no_quantize:
        sys.exit("GPU가 없습니다. 4비트 양자화는 CUDA에서만 됩니다.")
    if cuda:
        apply_memory_cap(torch, args.memory_cap_gib)

    started = time.time()
    tokenizer, model = load_base(args.base_model, not args.no_quantize, torch)
    if not args.no_quantize:
        model = prepare_model_for_kbit_training(model)     # 기울기 체크포인팅 포함
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout,
                                             target_modules=TARGET_MODULES, task_type="CAUSAL_LM"))
    device = next(model.parameters()).device

    encoded, too_long = [], []
    for example in examples:
        pair = encode(tokenizer, example, args.max_length)
        if pair is None:
            too_long.append(example["taskId"])
        else:
            encoded.append(pair)
    if not encoded:
        sys.exit("길이 상한 안에 드는 예시가 없습니다.")
    if on_update is not None and too_long:
        sys.exit("LIVE 비교 자료에서 길이 초과 예시가 발견됐습니다.")

    trainable = [parameter for parameter in model.parameters() if parameter.requires_grad]
    optimizer = torch.optim.AdamW(trainable, lr=args.learning_rate)
    model.train()
    losses, updates, orders, epoch_digests, epoch_updates = [], 0, [], [], []
    for epoch in range(args.epochs):
        order = list(range(len(encoded)))
        random.shuffle(order)
        orders.append(order_digest(order, encoded))
        total = 0.0
        optimizer.zero_grad(set_to_none=True)
        for step, index in enumerate(order, start=1):
            input_ids, labels = encoded[index]
            loss = model(input_ids=torch.tensor([input_ids], device=device),
                         labels=torch.tensor([labels], device=device)).loss
            total += loss.item()
            (loss / args.grad_accum).backward()
            if step % args.grad_accum == 0 or step == len(order):
                torch.nn.utils.clip_grad_norm_(trainable, 1.0)
                optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                updates += 1
                if on_update is not None:
                    on_update(epoch + 1, updates, step, len(order), total / step,
                              torch.cuda.max_memory_reserved() if cuda else 0)
        losses.append(round(total / len(order), 4))
        print(json.dumps(dict(epoch=epoch + 1, meanLoss=losses[-1]), ensure_ascii=False), flush=True)
        if args.save_each_epoch:
            epoch_dir = out / ("adapter-epoch-%d" % (epoch + 1))
            epoch_dir.mkdir(parents=True, exist_ok=True)
            model.save_pretrained(str(epoch_dir))
            epoch_digests.append(file_digest(adapter_file(epoch_dir)) if adapter_file(epoch_dir) else None)
            epoch_updates.append(updates)

    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(out / "adapter"))
    held_out = sorted(problem for problem, fold in folds["problems"].items()
                      if args.fold is not None and fold == args.fold)
    record = dict(
        baseModel=args.base_model, fold=args.fold, heldOutProblems=held_out, leakControl=args.leak_control,
        trainedProblems=sorted({example["problem"] for example in examples}), quantized=not args.no_quantize,
        quantization=None if args.no_quantize else "bitsandbytes 4bit nf4, double quant, bfloat16 compute",
        examples=len(encoded), tooLong=too_long,
        examplesSha256=hashlib.sha256("\n".join(sorted(example["bodySha256"] + example["taskId"] for example in examples))
                                      .encode("utf-8")).hexdigest(),
        epochs=args.epochs, learningRate=args.learning_rate, rank=args.rank, alpha=args.alpha, dropout=args.dropout,
        gradAccum=args.grad_accum, maxLength=args.max_length, seed=args.seed, targetModules=TARGET_MODULES,
        examplesFileSha256=file_digest(Path(args.data) / "examples.jsonl"),
        passesPerExample=args.epochs, orderSha256PerEpoch=orders, maxPerTask=args.max_per_task,
        adapterSha256PerEpoch=epoch_digests or None, updatesAfterEpoch=epoch_updates or None,
        adapterSha256=file_digest(adapter_file(out / "adapter")) if adapter_file(out / "adapter") else None,
        deterministicAlgorithms=bool(torch.are_deterministic_algorithms_enabled()),
        gpu=torch.cuda.get_device_name(0) if cuda else None,
        updates=updates, meanLossPerEpoch=losses, seconds=round(time.time() - started, 1),
        memoryCapGib=args.memory_cap_gib if cuda else None,
        peakReservedGib=round(torch.cuda.max_memory_reserved() / 2**30, 2) if cuda else None,
        versions=versions())
    (out / "train.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(out=str(out), peakReservedGib=record["peakReservedGib"], seconds=record["seconds"]), ensure_ascii=False))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글과 일부 기호를 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
