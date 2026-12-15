# 학습 조합을 여럿 돌리기 위한 준비: 답안 생성과 판정 분리

> **2026-12-15 정리 이후**: 이 문서에 나오는 것 중 일부는 저장소에서 걷어냈습니다(근거 검색, 자체 검증과 `--fix-from`, `run_fix_pairs`, `rejudge`, `trace_outputs`, 첫 판 과제 `coding-tasks/`). 그 부분은 커밋 `02c9e16` 기준의 기록입니다. LoRA 학습·생성·비교 코드는 `ml/`에 그대로 있습니다.

LoRA 실험을 조합 여러 개로 넓히려면 평가가 걸림돌입니다. 지금 방식은 실행 하나에 22초쯤 걸리고(A/A 기록의 `seconds` 중앙값), 과제 50개에 20분 남짓입니다. 조합 36개면 11시간입니다.

GPU를 빌려도 이 시간은 거의 줄지 않습니다. 실행 하나의 시간에는 답안 생성(GPU)과 판정(노트북의 Docker)이 함께 들어 있고, 판정을 기다리는 동안에도 빌린 GPU의 요금은 나갑니다.

## 구조

| 단계 | 어디서 | 무엇을 |
|---|---|---|
| 학습 | GPU | `train-lora.py`. `--save-each-epoch`로 에폭마다 어댑터를 남기면 학습 한 번으로 학습량이 다른 어댑터를 얻습니다. `--max-per-task`로 과제당 예시 수를 줄입니다 |
| 답안 생성 | GPU | `generate-batch.py`. 어댑터마다 평가 묶음 과제의 1차 답안을 만들어 `responses.jsonl`에 남깁니다. 판정하지 않습니다 |
| 판정 | 노트북 | `serve-replay.py`가 그 답안을 Ollama API 모양으로 돌려주고, `run-matrix.py`가 평소처럼 실행·판정합니다. GPU가 필요 없습니다 |

실행기와 판정 경로는 바꾸지 않았습니다. 바뀐 것은 답안이 어디서 오는가뿐입니다.

## 달라지는 것 (읽을 때 주의)

- **1차 결과만 읽습니다.** 재생 서버에는 1차 답안만 있어, 1차가 실패한 뒤의 재시도 요청에는 코드가 없는 안내문이 돌아가고 형식 오류로 기록됩니다. 이 방식으로 돌린 실행의 "최종 통과"는 재시도를 한 실험의 값과 견줄 수 없습니다. 서버 버전 문자열에 `;replay-first-answer-only`가 붙어 조건에 남습니다.
  - A/A에서 문제를 뺀 어댑터는 재시도로 거의 고치지 못했습니다(s1: 1차 34, 최종 34 / s2: 33, 34). 기반 모델은 36, 38이었습니다. 조합을 거르는 데는 1차 결과로 충분하다고 보지만, 기반 모델과 견줄 때는 기반도 1차 결과(36)로 견줍니다.
- **함께 계산하면 답이 달라질 수 있습니다.** `generate-batch.py --batch-size 1`은 `serve-hf.py`와 같은 계산입니다. 2 이상은 길이가 다른 프롬프트를 채워 함께 계산하므로 탐욕 선택이 갈리는 토큰이 생길 수 있습니다. 한 번의 비교 안에서는 같은 값을 쓰고, 값은 `generation.json`에 남습니다.
- **GPU가 다르면 수치가 다를 수 있습니다.** 빌린 GPU에서 만든 답안은 RTX 4060의 기록(기반 38)과 섞지 않고, 같은 GPU에서 기반 모델도 다시 만듭니다.
- `responses.jsonl`에는 응답 글이 들어 있습니다. 커밋하지 않습니다.

## 먼저 확인할 것 (빌린 GPU를 쓰기 전에, 가진 장비로)

1. RTX 4060에서 `generate-batch.py --batch-size 1`로 기반 모델과 A/A의 s1 어댑터 다섯 개의 답안을 만들고, 재생 서버로 판정한 **1차 결과가 A/A 기록과 100개 모두 같은지**. 다르면 이 방식을 쓰지 않습니다.
2. `--batch-size 8`로 만든 답안이 1과 얼마나 다른지(글자가 다른 응답 수, 1차 결과가 다른 과제 수).
3. 재생 서버로 판정만 할 때 실행 하나에 몇 초인지, 실행기를 여러 개 동시에 돌려도 결과가 같은지.

```bash
python ml/run.py inference.generate_batch --data experiments/lora-aa/data --base-model Qwen/Qwen2.5-3B-Instruct --job base=@all --job lora-fold0=experiments/lora-aa/s1/fold-0/adapter@0 --out experiments/replay-check/gen-b1
python3 ml/run.py inference.serve_replay --responses experiments/replay-check/gen-b1 --port 11600
python3 ml/run.py evaluation.run_matrix --ollama-url http://127.0.0.1:11600 --models base --evidence off --seeds 101 --tasks-dir coding-tasks-v2 --policy-version 2 --out experiments/replay-check/eval-b1/base
```

## 빌린 GPU에서 조합 돌리기

`sweep.py`가 조합 한 벌(랭크, 학습률, 과제당 예시 수)마다 묶음 다섯 개를 차례로 처리합니다: 학습(에폭마다 어댑터 저장) → 그 어댑터 세 개의 1차 답안 생성 → 어댑터 삭제. 벌 여러 개를 동시에 돌릴 수 있고, 기한이 지나면 새 단계를 시작하지 않습니다.

```bash
python ml/run.py training.sweep --data experiments/lora-aa/data --base-model Qwen/Qwen2.5-3B-Instruct --root experiments/sweep --sets r16-lr2e-4-pt3 r4-lr2e-4-pt3 r16-lr2e-4-pt1 --parallel 4 --deadline-minutes 90
```

| 축 | 수준 |
|---|---|
| 학습량 | 1 / 2 / 3에폭 (학습 한 번에서 셋 다 나옴) |
| 랭크 | 4 / 16 / 64 (alpha는 랭크의 두 배) |
| 과제당 예시 | 1 / 3 |
| 학습률 | 5e-5 / 2e-4 |

- 벌 12개 × 에폭 3 = 조합 36개. 기준 벌(`r16-lr2e-4-pt3`의 3에폭)은 A/A의 s1과 같은 설정입니다.
- 벌의 순서는 기준 벌, 기준에서 한 축만 바꾼 벌 넷, 나머지 순입니다. 기한에 걸려 뒤쪽이 빠져도 앞쪽만으로 축 하나씩의 효과는 읽을 수 있습니다.
- 조합마다 학습 시드는 하나입니다. 조합 둘의 차이가 8/50 안팎이면 시드만 바꾼 것과 구별되지 않습니다(A/A). 축의 효과는 그 축의 한 수준에 속한 조합 전체의 평균으로 읽습니다.
- 어댑터 가중치는 남기지 않습니다. 남는 것은 `train.json`(가중치 해시 포함)과 답안입니다. 답안을 다시 만들려면 다시 학습해야 합니다.

## 노트북에서 판정하기

`judge-sweep.py`가 등록된 모델(조합·에폭·묶음)마다 `run-matrix.py`를 평소 조건으로 돌리고, 조합별 1차 통과 표를 만듭니다. 끝난 모델은 건너뛰므로 멈췄다가 같은 명령으로 이어갈 수 있습니다.

```bash
python3 ml/run.py inference.serve_replay --responses experiments/sweep/*/gen --port 11600
python3 ml/run.py evaluation.judge_sweep --root experiments/sweep --folds experiments/lora-aa/data/folds.json --out experiments/sweep-judge --classpath "$CP" --parallel 3
```

- 표에는 1차 결과만 넣습니다. 조합의 합계는 묶음 다섯 개가 모두 있을 때만 50개 기준이고, 일부만 있는 조합은 같은 과제의 기반 값과만 견줍니다.
- 축의 효과는 한 축만 다르고 나머지가 같은 조합끼리만 나란히 놓습니다. 빈 조합이 있어 축별 평균은 내지 않습니다.
- `runs/` 아래 `runs.jsonl`은 커밋하지 않습니다(컴파일 오류 문구에 답안 줄이 인용될 수 있습니다).
