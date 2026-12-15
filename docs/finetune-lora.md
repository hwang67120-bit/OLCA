# LoRA 학습 전후 측정

> **2026-12-15 정리 이후**: 이 문서에 나오는 것 중 일부는 저장소에서 걷어냈습니다(근거 검색, 자체 검증과 `--fix-from`, `run_fix_pairs`, `rejudge`, `trace_outputs`, 첫 판 과제 `coding-tasks/`). 그 부분은 커밋 `02c9e16` 기준의 기록입니다. LoRA 학습·생성·비교 코드는 `ml/`에 그대로 있습니다.

1~9차 실험에서 프롬프트와 흐름을 바꿔도 통과 수는 거의 움직이지 않았습니다([정리](experiments/README.md)). 이 문서는 모델 쪽을 바꾸는 첫 실험의 절차입니다. 작은 모델에 LoRA를 학습시키고, 학습 전후를 OLCA의 같은 과제와 같은 판정으로 잽니다.

OLCA 본체와 과제, 판정은 그대로입니다. 코드는 `ml/src/olca_ml/`에 있고 `python3 ml/run.py <계층>.<모듈>`로 실행합니다.

## 설계

**정답은 사람이 쓰지 않습니다.** 학습 예시의 본문은 이전 실험에서 모델이 내고 Docker 판정을 통과한 것만 씁니다. 주입 답안이 섞인 실행과 하드코딩이 의심된 시도는 뺍니다. 입력은 그 과제의 근거 없는 1차 프롬프트이고, 고친 뒤 통과한 본문도 1차 프롬프트와 짝짓습니다.

**답을 본 과제로 재지 않습니다.** 과제 50개는 25문제를 Java와 Python으로 낸 것이라, 묶음은 문제 단위로 나눕니다. 5묶음으로 나눠 4묶음으로 학습하고 남은 1묶음으로 평가하기를 5번 합니다. 비교 스크립트는 그 문제를 학습에 쓴 LoRA로 돌린 실행을 발견하면 집계에서 빼고 따로 적습니다.

**전후의 차이는 LoRA뿐입니다.** 학습 전(기반 모델)과 학습 후를 같은 서버, 같은 4비트 양자화, 같은 생성 방식(가장 확률 높은 토큰만 고름)으로 냅니다. Ollama의 `qwen2.5:3b`는 양자화가 달라서 이전 실험 수치와 직접 견주면 안 됩니다.

## 메모리

같은 PC에서 만든 `character-redraw-app`의 방식을 가져왔습니다.

| 방식 | 여기서의 쓰임 |
|---|---|
| 4비트 NF4, 이중 양자화, bfloat16 계산 | 기반 모델을 이렇게 올리고 LoRA만 학습 |
| GPU 예약 상한 6.5GiB | 넘으면 느려지지 않고 바로 실패 |
| 예약 최고치 기록 | `train.json`의 `peakReservedGib` |

학습에서 더한 것은 기울기 체크포인팅, 배치 1과 기울기 누적(기본 4), 입력 길이 상한(기본 1024 토큰)입니다. 부품을 번갈아 GPU에 올리는 방식(`enable_model_cpu_offload`)은 학습에 맞지 않아 쓰지 않습니다.

## 절차

```bash
pip install -r ml/requirements.txt
```

1. 예시 만들기. 출처는 `coding-runs/`가 있는 이전 실험 폴더들입니다. 판정을 통과한 본문만 쓰므로 어느 차수든 넣을 수 있습니다.

```bash
python ml/run.py data.build_dataset --sources experiments/seventh experiments/eighth experiments/ninth --out experiments/finetune/data
```

2. 묶음마다 학습(0~4).

```bash
python ml/run.py training.train_lora --data experiments/finetune/data --fold 0 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/finetune/fold-0
```

3. 서버 띄우기. 기반 모델은 `base`, LoRA는 `lora-fold<k>`라는 이름으로 답합니다.

```bash
python ml/run.py inference.serve_hf --base-model Qwen/Qwen2.5-3B-Instruct --adapter lora-fold0=experiments/finetune/fold-0/adapter --adapter lora-fold1=experiments/finetune/fold-1/adapter --adapter lora-fold2=experiments/finetune/fold-2/adapter --adapter lora-fold3=experiments/finetune/fold-3/adapter --adapter lora-fold4=experiments/finetune/fold-4/adapter
```

측정(4~5번)은 판정 스크립트를 `bash`로 띄우므로 리눅스 셸에서 돌려야 합니다. Windows에서 직접 돌리면 `bash`가 WSL로 연결되고, 기본 배포판에 bash가 없으면 판정이 시작되지 않습니다([10차 기록](experiments/2026-12-07-lora-tenth.md)). 서버는 Windows에 두고 측정만 다른 환경에서 하려면 서버에 `--host 0.0.0.0`을 주고, 측정 쪽 `--ollama-url`에 그 환경에서 보이는 Windows 주소를 적습니다.

4. 학습 전 측정(과제 50개).

```bash
python ml/run.py evaluation.run_matrix --ollama-url http://127.0.0.1:11500 --models base --evidence off --out experiments/finetune/eval-base
```

5. 학습 후 측정. 묶음 k의 LoRA는 묶음 k의 과제로만 돌립니다. 과제 목록은 `experiments/finetune/data/fold-<k>-tasks.txt`에 있습니다.

```bash
python ml/run.py evaluation.run_matrix --ollama-url http://127.0.0.1:11500 --models lora-fold0 --tasks <fold-0-tasks.txt의 내용> --evidence off --out experiments/finetune/eval-fold-0
```

6. 비교.

```bash
python ml/run.py analysis.compare_lora --folds experiments/finetune/data/folds.json --base experiments/finetune/eval-base --tuned experiments/finetune/eval-fold-0 experiments/finetune/eval-fold-1 experiments/finetune/eval-fold-2 experiments/finetune/eval-fold-3 experiments/finetune/eval-fold-4 --train-root experiments/finetune --out experiments/finetune/compare.md
```

## 한계

- 학습 예시는 문제 20개 분량(묶음당)뿐입니다. 효과가 없으면 먼저 의심할 것은 데이터 양입니다.
- 예시의 본문은 주로 더 큰 모델이나 다른 모델이 쓴 것이라, 효과가 나와도 "큰 모델의 답을 배웠다"는 뜻입니다.
- 과제당 한 번, 시드 하나로 잽니다. 생성이 결정적이라 반복해도 같은 값이 나올 것으로 보지만 확인한 것은 아닙니다.
- `Qwen2.5-3B-Instruct`의 라이선스는 연구용(비상업)입니다.

## 시험

```bash
python -m unittest discover -s ml/tests -p "test_*.py"
```

예시 추출, 묶음 나누기, 응답 형식, 서버의 요청 처리, 비교 집계를 GPU 없이 확인합니다. 학습과 생성(torch, 양자화)은 이 시험에 들어 있지 않습니다.

## 평가 실행과 어댑터 대조 (2026-12-09 추가)

`compare.py`에 `--train-root`를 주면 평가 기록의 모델 digest(서버가 알린 어댑터 가중치 파일의 SHA-256)를 `fold-<k>/adapter`의 파일과 대조합니다. 모델 이름만 묶음 k이고 실제로는 다른 어댑터로 돌린 실행을 가려내기 위한 것입니다. 결과는 일치·불일치·확인 불가로 나뉘고, 불일치가 있으면 표는 쓰되 종료 코드 5로 끝납니다. 짝의 양쪽(학습 전·후) 실행의 커밋, 판정 환경, 온도, 모델 새로 올림 여부가 다르면 함께 적습니다.

이 비교에는 A/A 대조(같은 어댑터를 두 번 학습)와 평가 민감도 확인(평가 과제를 일부러 학습시킨 어댑터)이 없습니다. 계획은 `docs/audit-next-stages.md`에 있습니다.
