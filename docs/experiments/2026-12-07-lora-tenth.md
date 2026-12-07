# OLCA 10차 LoRA 학습 전후 측정

다섯 묶음의 학습을 완료했고 기반 모델 첫 과제에서 판정 환경 오류로 측정을 중단했습니다.

## 환경과 시간

- 시험 커밋 `b46d716062fae175569f15ee30edc39025c846a2` · `claude/pensive-mendel-wqjv1v`.
- Windows, NVIDIA GeForce RTX 4060 8GB. 기존 character-redraw-app 배포 런타임을 사용했습니다. 아래 명령의 python은 `D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe`입니다. Python 3.12.10, torch 2.9.1+cu128, transformers 4.57.6, peft 0.21.2, bitsandbytes 0.50.2, accelerate 1.15.0, safetensors 0.9.0rc1. 판정 실행기에는 Temurin JDK 21.0.11을 지정했습니다.
- 기반 모델 Qwen/Qwen2.5-3B-Instruct. NF4 이중 양자화, bfloat16, GPU 예약 상한 6.5 GiB, maxLength 1024, epochs 3, seed 1.
- 학습 명령 경과 합 2742.8초. 기준 모델 측정 명령은 중단까지 34.3초. 체크아웃 폴더 생성부터 측정 중단 기록까지 약 51.8분(준비·대기 포함).

## 0. 사전 검사

````text
python -B -m unittest discover -s scripts/finetune -p "test_*.py"
````

````text
...........
----------------------------------------------------------------------
Ran 11 tests in 1.521s

OK
````

## 1. 데이터셋

1~9차 보관본에서 실행 폴더 구조와 데이터셋 스크립트의 입력 파일(result.json, model-requests.json, fixed-start.json, 1차 prompt.txt, 시도별 body.txt)을 시험 경로로 복사했습니다.

````text
python -B -X utf8 scripts/finetune/build-dataset.py --sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth --out experiments/finetune/data
````

````text
{"examples": 147, "out": "experiments\\finetune\\data"}
````

### summary.md 전문

# LoRA 학습 예시

- 출처: experiments/first, experiments/second, experiments/third, experiments/fourth, experiments/fifth, experiments/sixth, experiments/seventh, experiments/eighth, experiments/ninth
- 통과한 실행 1364개에서 서로 다른 본문을 과제당 최대 3개까지 골라 예시 147개를 만들었습니다.
- 묶음 5개, 나눔 시드 1. 묶음은 문제 단위입니다(언어만 다른 과제는 같은 묶음).

- 실험 사이에 1차 프롬프트가 달랐던 과제(가장 최근 것을 씀): java-chunk-sums, java-dedupe-first-occurrence, java-evens-first, java-insert-position, java-is-sorted, java-longest-run, java-most-frequent, java-rotate-left, java-running-sum, java-second-largest, java-sum-evens, java-two-sum-indices, java-unique-only, python-chunk-sums, python-dedupe-first-occurrence, python-evens-first, python-insert-position, python-is-sorted, python-longest-run, python-most-frequent, python-rotate-left, python-running-sum, python-second-largest, python-sum-evens, python-two-sum-indices, python-unique-only

| 묶음 | 문제 | 과제별 예시 수 |
|---|---|---|
| 0 | count-greater | java 3, python 3 |
| 0 | evens-first | java 3, python 3 |
| 0 | has-pair-sum | java 3, python 3 |
| 0 | local-peaks | java 3, python 3 |
| 0 | longest-run | java 3, python 3 |
| 1 | is-palindrome | java 3, python 3 |
| 1 | majority-value | java 3, python 3 |
| 1 | rotate-left | java 3, python 3 |
| 1 | smallest-missing-positive | java 2, python 3 |
| 1 | swap-pairs | java 3, python 3 |
| 2 | chunk-sums | java 3, python 3 |
| 2 | count-distinct | java 3, python 3 |
| 2 | max-adjacent-diff | java 3, python 3 |
| 2 | second-largest | java 3, python 3 |
| 2 | unique-only | java 3, python 3 |
| 3 | insert-position | java 3, python 3 |
| 3 | most-frequent | java 3, python 3 |
| 3 | remove-value | java 2, python 3 |
| 3 | running-sum | java 3, python 3 |
| 3 | sum-evens | java 3, python 3 |
| 4 | collapse-runs | java 3, python 3 |
| 4 | dedupe-first-occurrence | java 3, python 3 |
| 4 | is-sorted | java 3, python 3 |
| 4 | prefix-max | java 2, python 3 |
| 4 | two-sum-indices | java 3, python 3 |

예시가 없는 과제 0개: -

| 묶음 | 이 묶음을 평가할 때 학습에 쓰는 예시 수 | 평가 과제 수 |
|---|---|---|
| 0 | 117 | 10 |
| 1 | 118 | 10 |
| 2 | 117 | 10 |
| 3 | 118 | 10 |
| 4 | 118 | 10 |

## 2. 묶음별 학습

````text
python -B -X utf8 scripts/finetune/train-lora.py --data experiments/finetune/data --fold 0 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/finetune/fold-0
python -B -X utf8 scripts/finetune/train-lora.py --data experiments/finetune/data --fold 1 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/finetune/fold-1
python -B -X utf8 scripts/finetune/train-lora.py --data experiments/finetune/data --fold 2 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/finetune/fold-2
python -B -X utf8 scripts/finetune/train-lora.py --data experiments/finetune/data --fold 3 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/finetune/fold-3
python -B -X utf8 scripts/finetune/train-lora.py --data experiments/finetune/data --fold 4 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/finetune/fold-4
````

| 묶음 | examples | meanLossPerEpoch | peakReservedGib | seconds | 명령 경과(초) |
|---:|---:|---|---:|---:|---:|
| 0 | 117 | [0.2567, 0.1316, 0.0939] | 4.67 | 616.3 | 752.6 |
| 1 | 118 | [0.2182, 0.1177, 0.0964] | 4.67 | 441.5 | 458.3 |
| 2 | 117 | [0.2292, 0.1213, 0.093] | 6.46 | 538.9 | 555.8 |
| 3 | 118 | [0.2153, 0.1234, 0.1013] | 4.67 | 472.7 | 490.2 |
| 4 | 118 | [0.2208, 0.1279, 0.0988] | 4.67 | 467.6 | 486.0 |

묶음 0은 기본 설정에서 완료됐습니다. 재시도 횟수 0회.

## 3. 추론 서버

````text
python -B -X utf8 -u scripts/finetune/serve-hf.py --base-model Qwen/Qwen2.5-3B-Instruct --port 11500 --adapter lora-fold0=experiments/finetune/fold-0/adapter --adapter lora-fold1=experiments/finetune/fold-1/adapter --adapter lora-fold2=experiments/finetune/fold-2/adapter --adapter lora-fold3=experiments/finetune/fold-3/adapter --adapter lora-fold4=experiments/finetune/fold-4/adapter
````

````text
{"url": "http://127.0.0.1:11500", "models": ["base", "lora-fold0", "lora-fold1", "lora-fold2", "lora-fold3", "lora-fold4"]}
````

## 4. 기반 모델 판정과 중단 기록

````text
python -B -X utf8 scripts/experiments/run-matrix.py --ollama-url http://127.0.0.1:11500 --models base --evidence off --out experiments/finetune/eval-base
````

50개 중 첫 과제 java-chunk-sums에서 답안 응답과 추출 본문을 기록한 뒤 ENVIRONMENT_ERROR가 발생했습니다. 판정 완료 0개. Docker 이미지 ID, 도구 버전, 판정 명령은 result.json에 모두 null로 기록됐습니다. 해당 상태를 확인하고 실행을 중단했습니다.

실행 기록

````text
실행할 조건 50개 (이미 끝난 0개는 건너뜀)
[1/50] base · java-chunk-sums · 시드 42 · 근거 없음 → 환경 문제 (14초)
{"model": "base", "evidence": false, "taskId": "java-chunk-sums", "seed": 42, "runtime": "docker", "temperature": 0, "commit": "b46d716062fae175569f15ee30edc39025c846a2", "modelDigest": "465086700efe638a6e76ad6c66fb431b8a8d06369f3a92c52f320ed8b2696e9a", "selfCheck": false, "freshModel": false, "status": "ENV_UNVERIFIABLE", "runId": "20261207T143917Z-java-chunk-sums-47f498", "detail": "격리 환경을 준비하지 못했습니다.\n(로그 없음)", "evidenceCount": 0, "attempts": 1, "firstOutcome": "ENVIRONMENT_ERROR", "firstPublicFailed": 0, "firstHoldoutFailed": 0, "hardcodingSuspected": false, "repeatedAnswer": false, "outcomes": ["ENVIRONMENT_ERROR"], "lastPublicFailed": 0, "lastHoldoutFailed": 0, "judgeImages": [], "sentSeeds": [42], "seconds": 14.0}
````

result.json의 오류 전문

````text
격리 환경을 준비하지 못했습니다.
(로그 없음)
````

judge-script.log 전문

````text
<3>WSL (60829 - Relay) ERROR: CreateProcessCommon:800: execvpe(/bin/bash) failed: No such file or directory
````

## 5~7. 학습 후 측정, 비교, 재현 확인

미실행. compare.md가 생성되지 않았습니다. 학습 전후 통과 수와 기반 모델 재현 여부는 확인 불가입니다.

## 학습 및 서버 경고 원문

### 묶음 0

````text
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\huggingface_hub\file_download.py:143: UserWarning: `huggingface_hub` cache-system uses symlinks by default to efficiently store duplicated files but your machine does not support them in C:\Users\user\.cache\huggingface\hub\models--Qwen--Qwen2.5-3B-Instruct. Caching files will still work but in a degraded version that might require more space on your disk. This warning can be disabled by setting the `HF_HUB_DISABLE_SYMLINKS_WARNING` environment variable. For more details, see https://huggingface.co/docs/huggingface_hub/how-to-cache#limitations.
To support symlinks on Windows, you either need to activate Developer Mode or to run Python as an administrator. In order to activate developer mode, see this article: https://docs.microsoft.com/en-us/windows/apps/get-started/enable-your-device-for-development
  warnings.warn(message)

Fetching 2 files:   0%|          | 0/2 [00:00<?, ?it/s]Xet Storage is enabled for this repo, but the 'hf_xet' package is not installed. Falling back to regular HTTP download. For better performance, install the package with: `pip install huggingface_hub[hf_xet]` or `pip install hf_xet`
Xet Storage is enabled for this repo, but the 'hf_xet' package is not installed. Falling back to regular HTTP download. For better performance, install the package with: `pip install huggingface_hub[hf_xet]` or `pip install hf_xet`

Fetching 2 files:  50%|█████     | 1/2 [01:27<01:27, 87.98s/it]
Fetching 2 files: 100%|██████████| 2/2 [02:44<00:00, 82.41s/it]
Fetching 2 files: 100%|██████████| 2/2 [02:44<00:00, 82.41s/it]

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:05<00:05,  5.42s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:07<00:00,  3.36s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:07<00:00,  3.67s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2567}
{"epoch": 2, "meanLoss": 0.1316}
{"epoch": 3, "meanLoss": 0.0939}
{"out": "experiments\\finetune\\fold-0", "peakReservedGib": 4.67, "seconds": 616.3}
````

### 묶음 1

````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.49s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.58s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.72s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2182}
{"epoch": 2, "meanLoss": 0.1177}
{"epoch": 3, "meanLoss": 0.0964}
{"out": "experiments\\finetune\\fold-1", "peakReservedGib": 4.67, "seconds": 441.5}
````

### 묶음 2

````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.45s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.56s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.70s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2292}
{"epoch": 2, "meanLoss": 0.1213}
{"epoch": 3, "meanLoss": 0.093}
{"out": "experiments\\finetune\\fold-2", "peakReservedGib": 6.46, "seconds": 538.9}
````

### 묶음 3

````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.74s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.87s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  3.00s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2153}
{"epoch": 2, "meanLoss": 0.1234}
{"epoch": 3, "meanLoss": 0.1013}
{"out": "experiments\\finetune\\fold-3", "peakReservedGib": 4.67, "seconds": 472.7}
````

### 묶음 4

````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.75s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.80s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.94s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2208}
{"epoch": 2, "meanLoss": 0.1279}
{"epoch": 3, "meanLoss": 0.0988}
{"out": "experiments\\finetune\\fold-4", "peakReservedGib": 4.67, "seconds": 467.6}
````

### 서버 표준 오류

````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.42s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.57s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.70s/it]
The following generation flags are not valid and may be ignored: ['temperature', 'top_p', 'top_k']. Set `TRANSFORMERS_VERBOSITY=info` for more details.
````

## Claude의 해석

학습은 끝났고 측정은 한 건도 되지 않았습니다. 이 보고서에는 LoRA의 효과에 대한 근거가 아직 없습니다.

**중단 원인.** 실행기는 판정 스크립트를 `bash`로 띄웁니다. Windows에서 직접 돌리면 `bash`는 WSL 실행 파일로 연결되고, 기본 WSL 배포판에 `/bin/bash`가 없어 실패했습니다. 오류 문장이 WSL에서 나온 것이 근거입니다. 1~9차가 어떤 셸에서 돌았는지는 보고서에 적혀 있지 않아, 이번에 달라진 점이 "GPU용 파이썬을 쓰려고 Windows에서 직접 돌린 것"이라는 설명은 추정입니다. 모델 서버나 학습 결과의 문제는 아닙니다.

**고친 것.** `run-matrix.py`가 시작할 때 `bash`를 한 번 띄워 보고, 안 되면 모델을 부르기 전에 멈춥니다. `serve-hf.py`에 `--host`를 넣어 서버는 Windows에, 측정은 이전 실험을 돌린 환경에 둘 수 있게 했습니다.

**학습 기록에서 읽을 수 있는 것.**

- 3B 모델의 QLoRA 학습은 RTX 4060 8GB의 6.5GiB 상한 안에서 기본 설정으로 됩니다. 묶음 네 개는 최고 4.67GiB였습니다.
- 묶음 2만 6.46GiB로 상한에 거의 닿았습니다. 원인은 기록에 없습니다. 다른 묶음과 예시 구성이 거의 같으므로 예시 길이보다는 실행 당시 GPU 상태의 차이일 수 있으나 확인하지 않았습니다. 여유가 0.04GiB뿐이라 같은 설정이 다음에도 통과한다고 보장할 수 없습니다.
- 손실은 세 에포크 만에 0.22 안팎에서 0.09~0.10으로 내려갔습니다. 예시가 117~118개뿐이라 이 값은 학습 예시를 외운 정도를 보여 줄 뿐이고, 빼 둔 문제를 더 잘 푼다는 뜻은 아닙니다. 그것은 측정이 답합니다.
- 통과 기록 1,364개에서 서로 다른 본문을 과제당 3개까지 골라 147개가 됐습니다. 통과 기록의 대부분은 같은 본문의 반복입니다.
