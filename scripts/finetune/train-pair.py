#!/usr/bin/env python3
"""11차: 같은 사례로 두 학습 조건(A, B)의 LoRA를 각각 새로 학습한다.

조건 A (정답 코드 학습)   요구사항 → 통과한 본문
조건 B (수정 과정 학습)   A와 같은 예시 + 사례마다 '틀린 본문과 그 본문이 틀린 공개 사례 → 바뀐 줄과 고친 본문'

두 조건은 같은 사례(build-repair-dataset.py의 cases.jsonl)만 쓴다. 평가할 묶음의 문제에 속한 사례는
본문, 오답, 반례 모두 학습에서 뺀다. 길이 상한을 넘는 예시가 하나라도 있는 사례는 두 조건 모두에서 뺀다.

학습량 맞추기(한 에포크 기준, 사례 K개):
- B는 예시 2K개(요구사항→본문 K개, 수정 예시 K개)다.
- A는 요구사항→본문 예시를 사례마다 2번 넣고(2K개), B의 손실 대상 토큰 수에 가까워질 때까지
  사례 id 순서로 같은 예시를 하나씩 더 넣는다. B가 수정 설명만큼 더 배우지 않게 하기 위해서다.
- 업데이트 수는 두 조건 모두 ceil(2K / grad_accum)이다. 섞은 예시를 그 수만큼의 덩어리로 고르게 나눠 덩어리마다 한 번 갱신한다.
- 손실 대상 토큰 수의 차이가 --token-tolerance(기본 3%)를 넘으면 학습하지 않고 끝난다(종료 코드 4).
계획은 조건과 무관하게 같은 계산으로 나오며, 두 조건의 수치를 모두 train.json에 적는다.

사용 (GPU 필요):
  python scripts/finetune/train-pair.py --data experiments/eleventh/data --fold 0 --condition A \
      --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh/a-fold-0
  --plan-only 를 주면 토크나이저만 읽어 계획(토큰 수, 업데이트 수)을 출력하고 끝난다.
"""
import argparse
import difflib
import hashlib
import importlib.util
import json
import math
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent

REPAIR_SYSTEM_PROMPT = """당신은 틀린 답안과 그 답안이 실패한 사례를 보고, 틀린 곳을 짚은 뒤 고친 본문을 쓰는 코딩 보조입니다.

답은 두 부분으로 씁니다.
1. [바뀐 줄] 아래에, 틀린 본문에서 없앨 줄은 "- "로, 새로 넣을 줄은 "+ "로 시작해 적습니다.
2. 고친 본문 전체를 ```%s 코드 블록 하나에 담습니다. 선언과 본문 밖의 코드는 쓰지 않습니다."""


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_cases(data_dir):
    with (Path(data_dir) / "cases.jsonl").open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def code_block(case):
    return "```%s\n%s\n```" % (case["language"], case["passBody"])


def changed_lines(wrong, right):
    """두 본문의 줄 단위 차이. 없앤 줄은 '- ', 넣은 줄은 '+ '. 들여쓰기는 그대로 둔다."""
    lines = []
    for line in difflib.unified_diff(wrong.splitlines(), right.splitlines(), lineterm="", n=0):
        if line.startswith(("---", "+++", "@@")):
            continue
        lines.append(line[0] + " " + line[1:])
    return "\n".join(lines)


def code_example(case):
    """평가 때와 같은 형식: 요구사항(1차 프롬프트) → 본문."""
    return dict(kind="code", caseId=case["caseId"], system=case["system"], user=case["user"], target=code_block(case))


def repair_example(case):
    """기록에 있는 것만 쓴다: 틀린 본문, 그 본문이 틀린 값을 낸 공개 사례, 두 본문의 줄 차이, 통과한 본문."""
    failed = "\n".join("- %s\n  입력: %s\n  기대값: %s\n  실제값: %s" % (item["name"], item["input"], item["expected"], item["actual"])
                       for item in case["counterexamples"])
    user = "%s\n\n[틀린 본문]\n%s\n\n[이 본문이 틀린 값을 낸 공개 사례]\n%s\n\n틀린 곳을 [바뀐 줄]로 짚고, 고친 본문 전체를 코드 블록 하나로 쓰세요." % (
        case["user"].rstrip(), case["wrongBody"], failed)
    target = "[바뀐 줄]\n%s\n\n%s" % (changed_lines(case["wrongBody"], case["passBody"]), code_block(case))
    return dict(kind="repair", caseId=case["caseId"], system=REPAIR_SYSTEM_PROMPT % case["language"], user=user, target=target)


def encode(tokenizer, example, max_length):
    """(input_ids, labels). 응답 부분만 손실 대상이다. 길이를 넘으면 None."""
    messages = [{"role": "system", "content": example["system"]}, {"role": "user", "content": example["user"]}]
    prompt = tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)
    prompt_ids = tokenizer(prompt, add_special_tokens=False)["input_ids"]
    answer_ids = tokenizer(example["target"], add_special_tokens=False)["input_ids"] + [tokenizer.eos_token_id]
    if len(prompt_ids) + len(answer_ids) > max_length:
        return None
    return prompt_ids + answer_ids, [-100] * len(prompt_ids) + answer_ids


def loss_tokens(encoded):
    return sum(1 for label in encoded[1] if label != -100)


def make_plan(cases, fold, tokenizer, max_length, grad_accum):
    """한 에포크에 넣을 예시 목록을 두 조건 모두 만든다. 조건이 무엇이든 같은 결과다."""
    usable, dropped = [], []
    for case in sorted((case for case in cases if case["fold"] != fold), key=lambda case: case["caseId"]):
        code, repair = code_example(case), repair_example(case)
        code_encoded, repair_encoded = encode(tokenizer, code, max_length), encode(tokenizer, repair, max_length)
        if code_encoded is None or repair_encoded is None:
            dropped.append(case["caseId"])
        else:
            usable.append((case, (code, code_encoded), (repair, repair_encoded)))
    if not usable:
        return None
    b_items = [item for _, code, repair in usable for item in (code, repair)]
    a_items = [code for _, code, _ in usable for _ in range(2)]
    target = sum(loss_tokens(encoded) for _, encoded in b_items)
    current = sum(loss_tokens(encoded) for _, encoded in a_items)
    extra, added = [], True
    while added:                                   # 하나 더 넣어서 차이가 줄어드는 동안만 넣는다
        added = False
        for _, code, _ in usable:
            size = loss_tokens(code[1])
            if abs(target - (current + size)) < abs(target - current):
                extra.append(code)
                current += size
                added = True
    a_items += extra

    def stats(items):
        return dict(examples=len(items), inputTokens=sum(len(encoded[0]) for _, encoded in items),
                    lossTokens=sum(loss_tokens(encoded) for _, encoded in items),
                    passBodyExposures=len(items),   # 두 조건의 모든 예시는 응답에 통과한 본문 전체를 담는다
                    longestExample=max(len(encoded[0]) for _, encoded in items))

    a_stats, b_stats = stats(a_items), stats(b_items)
    return dict(items={"A": a_items, "B": b_items}, stats={"A": a_stats, "B": b_stats},
                cases=len(usable), caseIds=[case["caseId"] for case, _, _ in usable], dropped=dropped,
                extraCodeExamplesInA=len(extra), updatesPerEpoch=math.ceil(2 * len(usable) / grad_accum),
                lossTokenDifference=abs(a_stats["lossTokens"] - b_stats["lossTokens"]) / b_stats["lossTokens"])


def groups(items, count, rng):
    """예시를 섞어 count개의 덩어리로 고르게 나눈다. 덩어리 하나가 업데이트 한 번이다."""
    order = list(items)
    rng.shuffle(order)
    size, rest = divmod(len(order), count)
    result, start = [], 0
    for index in range(count):
        end = start + size + (1 if index < rest else 0)
        result.append(order[start:end])
        start = end
    return result


def main():
    parser = argparse.ArgumentParser(description="11차 A/B LoRA 학습")
    parser.add_argument("--data", required=True, help="build-repair-dataset.py의 결과 폴더")
    parser.add_argument("--fold", type=int, required=True)
    parser.add_argument("--condition", choices=("A", "B"), required=True)
    parser.add_argument("--base-model", required=True)
    parser.add_argument("--out", default="")
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--rank", type=int, default=16)
    parser.add_argument("--alpha", type=int, default=32)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--grad-accum", type=int, default=4, help="B 기준으로 업데이트 한 번에 모으는 예시 수")
    parser.add_argument("--max-length", type=int, default=1024)
    parser.add_argument("--token-tolerance", type=float, default=0.03, help="두 조건의 손실 대상 토큰 수 차이 허용 비율")
    parser.add_argument("--memory-cap-gib", type=float, default=6.5)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--no-quantize", action="store_true", help="4비트로 줄이지 않는다(GPU 없는 곳의 동작 확인용)")
    args = parser.parse_args()

    folds = json.loads((Path(args.data) / "folds.json").read_text(encoding="utf-8"))
    if not 0 <= args.fold < folds["folds"]:
        sys.exit("없는 묶음입니다: %d" % args.fold)
    cases = read_cases(args.data)
    held_out = sorted(problem for problem, fold in folds["problems"].items() if fold == args.fold)

    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    plan = make_plan(cases, args.fold, tokenizer, args.max_length, args.grad_accum)
    if plan is None:
        sys.exit("길이 상한 안에 드는 사례가 없습니다.")
    matched = plan["lossTokenDifference"] <= args.token_tolerance
    summary = dict(fold=args.fold, cases=plan["cases"], droppedForLength=plan["dropped"], extraCodeExamplesInA=plan["extraCodeExamplesInA"],
                   updatesPerEpoch=plan["updatesPerEpoch"], perEpoch=plan["stats"],
                   lossTokenDifference=round(plan["lossTokenDifference"], 4), tokenTolerance=args.token_tolerance, matched=matched)
    if args.plan_only:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        sys.exit(0 if matched else 4)
    if not matched:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        sys.exit(4)
    if not args.out:
        sys.exit("--out이 필요합니다.")
    out = Path(args.out)
    if (out / "train.json").exists():
        sys.exit("이미 학습 결과가 있습니다: %s" % out)

    import torch
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    tenth = load("train-lora")

    random.seed(args.seed)
    torch.manual_seed(args.seed)                      # LoRA 초기값도 두 조건에서 같아진다
    cuda = torch.cuda.is_available()
    if not cuda and not args.no_quantize:
        sys.exit("GPU가 없습니다. 4비트 양자화는 CUDA에서만 됩니다.")
    if cuda:
        tenth.apply_memory_cap(torch, args.memory_cap_gib)

    started = time.time()
    _, model = tenth.load_base(args.base_model, not args.no_quantize, torch)
    revision = getattr(model.config, "_commit_hash", None)
    if not args.no_quantize:
        model = prepare_model_for_kbit_training(model)
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout,
                                             target_modules=tenth.TARGET_MODULES, task_type="CAUSAL_LM"))
    device = next(model.parameters()).device
    trainable = [parameter for parameter in model.parameters() if parameter.requires_grad]
    optimizer = torch.optim.AdamW(trainable, lr=args.learning_rate)
    model.train()

    items = plan["items"][args.condition]
    losses, updates, seen_examples, seen_loss_tokens, seen_input_tokens = [], 0, 0, 0, 0
    for epoch in range(args.epochs):
        total = 0.0
        for group in groups(items, plan["updatesPerEpoch"], random.Random(args.seed * 1000 + epoch)):
            optimizer.zero_grad(set_to_none=True)
            for _, (input_ids, labels) in group:
                loss = model(input_ids=torch.tensor([input_ids], device=device),
                             labels=torch.tensor([labels], device=device)).loss
                total += loss.item()
                (loss / len(group)).backward()
                seen_examples += 1
                seen_input_tokens += len(input_ids)
                seen_loss_tokens += sum(1 for label in labels if label != -100)
            torch.nn.utils.clip_grad_norm_(trainable, 1.0)
            optimizer.step()
            updates += 1
        losses.append(round(total / len(items), 4))
        print(json.dumps(dict(epoch=epoch + 1, meanLoss=losses[-1]), ensure_ascii=False), flush=True)

    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(out / "adapter"))
    record = dict(
        condition=args.condition, fold=args.fold, heldOutProblems=held_out, baseModel=args.base_model, baseRevision=revision,
        quantized=not args.no_quantize,
        quantization=None if args.no_quantize else "bitsandbytes 4bit nf4, double quant, bfloat16 compute",
        settings=dict(epochs=args.epochs, learningRate=args.learning_rate, rank=args.rank, alpha=args.alpha, dropout=args.dropout,
                      gradAccum=args.grad_accum, maxLength=args.max_length, seed=args.seed, targetModules=tenth.TARGET_MODULES,
                      optimizer="AdamW", gradClip=1.0, tokenTolerance=args.token_tolerance),
        plan=summary, caseIds=plan["caseIds"],
        casesSha256=hashlib.sha256("\n".join(plan["caseIds"]).encode("utf-8")).hexdigest(),
        trained=dict(updates=updates, examples=seen_examples, inputTokens=seen_input_tokens, lossTokens=seen_loss_tokens,
                     passBodyExposures=seen_examples),
        meanLossPerEpoch=losses, seconds=round(time.time() - started, 1),
        memoryCapGib=args.memory_cap_gib if cuda else None,
        peakReservedGib=round(torch.cuda.max_memory_reserved() / 2**30, 2) if cuda else None,
        versions=tenth.versions())
    (out / "train.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(out=str(out), trained=record["trained"], peakReservedGib=record["peakReservedGib"],
                          seconds=record["seconds"]), ensure_ascii=False))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):          # Windows의 기본 출력 인코딩에서는 한글과 일부 기호를 찍다가 죽는다
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
