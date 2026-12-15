# LoRA 반복 측정 (A/A)

> **2026-12-15 정리 이후**: 이 문서에 나오는 것 중 일부는 저장소에서 걷어냈습니다(근거 검색, 자체 검증과 `--fix-from`, `run_fix_pairs`, `rejudge`, `trace_outputs`, 첫 판 과제 `coding-tasks/`). 그 부분은 커밋 `02c9e16` 기준의 기록입니다. LoRA 학습·생성·비교 코드는 `ml/`에 그대로 있습니다.

10·11차에서 "LoRA를 학습해도 차이가 없었다"(34 → 29, 7 대 6)를 읽을 기준이 없었습니다. 이 문서는 그 기준을 만드는 절차입니다. 학습 방식은 바꾸지 않고, **같은 것을 다시 했을 때 얼마나 달라지는지**만 잽니다.

조건은 새 기준선과 같습니다: 과제 두 번째 판(`coding-tasks-v2`), 허용 연산 정책 2판, 온도 0. 10·11차의 학습 폴더와 평가 기록은 남아 있지 않아 새로 학습합니다.

## 재는 것

| 비교 | 같은 것 | 다른 것 | 알려 주는 것 |
|---|---|---|---|
| 기반 모델 평가 두 번 | 모델, 서버 설정 | 서버를 다시 띄움 | 서빙과 판정이 재현되는가 |
| 같은 어댑터 평가 두 번 | 어댑터 파일 | 서버를 다시 띄움 | 어댑터를 올린 서빙이 재현되는가 |
| 같은 시드로 다시 학습 | 자료, 설정, 시드 | 학습 실행 | 학습이 재현되는가(어댑터 파일 해시, 손실, 평가) |
| 시드만 바꿔 학습 | 자료, 설정 | 학습 시드(예시 순서, LoRA 초기값) | 학습의 흔들림이 과제 몇 개를 가르는가 |

마지막 줄의 수가 기준입니다. 학습 방식 A와 B의 차이가 "시드만 바꿨을 때의 차이"보다 작으면, 그 차이는 방식의 효과라고 말할 수 없습니다.

## 이번에 바뀐 기록

| 대상 | 기록 |
|---|---|
| `train-lora.py` → `train.json` | 어댑터 가중치 파일의 SHA-256(`adapterSha256`), 예시 파일의 SHA-256, 예시당 학습 횟수(`passesPerExample`), 에폭별 예시 순서의 지문(`orderSha256PerEpoch`), GPU 이름, 결정적 알고리즘 사용 여부 |
| `serve-hf.py` | 생성 설정을 서버가 모두 정합니다(탐욕 선택, 빔 1, 반복 벌점 `--repetition-penalty` 기본 1.0). 모델에 딸린 기본 설정은 쓰지 않습니다. 설정은 `/api/version`의 버전 문자열에 들어가 실험 조건에 남습니다. 응답마다 `done_reason`(stop/length)과 토큰 수를 돌려줍니다 |
| `compare-repeats.py` | 한쪽에 폴더를 여러 개 줄 수 있습니다(묶음마다 나눠 돌린 평가를 합쳐 대조) |
| `compare.py` | 어댑터 파일이 없으면 `train.json`의 `adapterSha256`으로 대조합니다 |

**10·11차와 달라진 점.** 그때 서버는 반복 벌점을 정하지 않았습니다. `generate`는 표본 추출을 꺼도 모델에 딸린 기본 반복 벌점을 적용하므로, 10·11차의 답안은 기반 모델과 LoRA 모두 그 값(모델 기본값, 확인 불가)으로 만들어졌을 수 있습니다. 전후 비교의 양쪽에 똑같이 걸렸으므로 그때의 비교 자체가 틀린 것은 아니지만, 이번 수치와 한 표에서 견주지 않습니다. 서버는 시작할 때 모델의 기본값을 `modelDefaultRepetitionPenalty`로 출력합니다.

## 절차

학습과 서버는 GPU가 있는 PC, 평가는 Docker가 있는 리눅스에서 합니다.

1. 예시 만들기 (새 기준선의 통과 본문만).

```bash
python ml/run.py data.build_dataset --sources experiments/baseline-2026-12-11 --tasks-dir coding-tasks-v2 --out experiments/lora-aa/data
```

2. 학습 15번: 묶음 0~4 × (시드 1, 시드 1 다시, 시드 2).

```bash
python ml/run.py training.train_lora --data experiments/lora-aa/data --fold 0 --seed 1 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/lora-aa/s1/fold-0
python ml/run.py training.train_lora --data experiments/lora-aa/data --fold 0 --seed 1 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/lora-aa/s1b/fold-0
python ml/run.py training.train_lora --data experiments/lora-aa/data --fold 0 --seed 2 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/lora-aa/s2/fold-0
```

3. 서버를 네 번 띄워 평가합니다. 어댑터 이름은 매번 `lora-fold0`~`lora-fold4`로 같게 둡니다(대조할 때 같은 이름끼리 짝짓습니다).

| 서버 | 어댑터 | 평가 폴더 |
|---|---|---|
| 1 | `s1` | `eval/base-1`, `eval/s1-1/fold-<k>` |
| 2 (다시 띄움) | `s1` | `eval/base-2`, `eval/s1-2/fold-<k>` |
| 3 | `s1b` | `eval/s1b/fold-<k>` |
| 4 | `s2` | `eval/s2/fold-<k>` |

```bash
python ml/run.py evaluation.run_matrix --ollama-url <서버> --models base --evidence off --seeds 101 --tasks-dir coding-tasks-v2 --policy-version 2 --out experiments/lora-aa/eval/base-1
python ml/run.py evaluation.run_matrix --ollama-url <서버> --models lora-fold0 --tasks <fold-0-tasks.txt의 내용> --evidence off --seeds 101 --tasks-dir coding-tasks-v2 --policy-version 2 --out experiments/lora-aa/eval/s1-1/fold-0
```

4. 대조.

```bash
python ml/run.py analysis.compare_repeats --a experiments/lora-aa/eval/base-1 --b experiments/lora-aa/eval/base-2 --out experiments/lora-aa/compare/base-repeat
python ml/run.py analysis.compare_repeats --a experiments/lora-aa/eval/s1-1/fold-0 … fold-4 --b experiments/lora-aa/eval/s1-2/fold-0 … fold-4 --out experiments/lora-aa/compare/same-adapter
python ml/run.py analysis.compare_repeats --a …/s1-1/fold-* --b …/s1b/fold-* --out experiments/lora-aa/compare/same-seed-retrain
python ml/run.py analysis.compare_repeats --a …/s1-1/fold-* --b …/s2/fold-* --out experiments/lora-aa/compare/other-seed
python ml/run.py analysis.compare_lora --folds experiments/lora-aa/data/folds.json --base experiments/lora-aa/eval/base-1 --tuned experiments/lora-aa/eval/s1-1/fold-0 … fold-4 --train-root experiments/lora-aa/s1 --out experiments/lora-aa/compare/before-after-s1.md
```

## 읽는 법

- 앞의 두 비교(서빙 반복)에서 차이가 나오면 그 뒤의 비교는 읽을 수 없습니다. 먼저 서빙의 비결정성을 찾아야 합니다.
- 같은 시드 재학습에서 어댑터 해시가 다르면 학습이 비트 단위로 재현되지 않는 것입니다. GPU 연산에서는 흔한 일이고, 그때 평가가 몇 개 갈리는지가 "재현 불가능한 흔들림"의 크기입니다.
- 시드를 바꾼 학습에서 갈리는 과제 수가 이후 A/B 비교의 기준선입니다. 과제 50개, 시드 두 개로 잰 값이라 대략의 크기만 알려 줍니다.
- 학습 전후 표(`before-after-s1.md`)는 참고입니다. 평가 과제는 그 묶음의 학습에 쓰이지 않았습니다.

## 한계

- 학습 예시의 본문은 새 기준선에서 네 모델이 내고 판정을 통과한 것입니다. 대부분 더 큰 모델의 답입니다.
- 시드는 두 개뿐입니다. 흔들림의 분포가 아니라 한 번의 차이를 봅니다.
- 평가는 기존 흐름(재시도 1회) 하나입니다.
- 이 저장소의 시험은 GPU 없이 도는 부분(기록 형식, 서버의 요청 처리, 대조)만 확인합니다. 실제 생성 설정이 적용되는지는 서버가 시작할 때 출력하는 값과 평가 기록의 서버 버전으로 확인합니다.

## 누출 대조 (민감도 어댑터)

A/A 결과(`experiments/2026-12-11-lora-aa.md`)에서 LoRA는 점수를 올리지 못했습니다. 그 전에 물어야 할 것이 있습니다: **이 학습과 평가는 모델이 실제로 배운 것을 점수로 드러내는가.** 그렇지 않다면 학습 방식을 바꿔 가며 견줘도 읽을 것이 없습니다.

확인 방법은 평가 문제를 일부러 학습에 넣는 것입니다. `train-lora.py --leak-control`은 어떤 문제도 빼지 않고 예시 전부로 학습합니다. 이 어댑터는 평가 과제 50개의 통과 본문을 과제당 1~3개씩 이미 봤습니다.

| 결과 | 뜻 |
|---|---|
| 점수가 크게 오르고, 1차 답안이 학습 예시와 같은 본문으로 나옴 | 학습이 모델의 출력을 바꾸고 평가가 그것을 잡아냅니다. 문제를 뺀 학습에서 점수가 오르지 않은 것은 "배운 것이 새 문제로 옮겨 가지 않았다"로 읽을 수 있습니다 |
| 점수가 거의 그대로 | 학습 설정(에폭, 학습률, 랭크)이나 서빙 경로가 본 답조차 재현하지 못합니다. 일반화 실험보다 이것부터 고쳐야 합니다 |

**이 점수는 일반화 점수가 아닙니다.** 본 문제를 다시 푼 것이므로 다른 표의 수치와 합치거나 "LoRA의 성능"으로 적지 않습니다. `train.json`에는 `leakControl: true`로 남습니다.

절차는 위와 같고 달라지는 것만 적습니다.

```bash
python ml/run.py training.train_lora --data experiments/lora-aa/data --leak-control --seed 1 --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/lora-leak/leak-s1
python ml/run.py inference.serve_hf --base-model Qwen/Qwen2.5-3B-Instruct --adapter lora-leak-s1=experiments/lora-leak/leak-s1/adapter --adapter lora-leak-s2=experiments/lora-leak/leak-s2/adapter
python ml/run.py analysis.compare_repeats --ignore-model --a experiments/lora-aa/eval/s1-1/fold-0 … fold-4 --b experiments/lora-leak/eval/leak-s1 --out experiments/lora-leak/compare/held-out-vs-leak-s1
python ml/run.py data.leak_check --data experiments/lora-aa/data --records experiments/lora-leak/eval/leak-s1 --out experiments/lora-leak/compare/leak-check/leak-s1
```

- `compare-repeats.py --ignore-model`은 모델 이름이 다른 두 쪽을 과제끼리 짝짓습니다. 반복 측정이 아니라 서로 다른 어댑터의 대조입니다.
- `leak-check.py`는 1차 답안이 학습 예시의 본문과 글자 그대로 같은 실행을 셉니다(해시 대조, 본문은 결과에 쓰지 않음). 기반 모델과 문제를 뺀 어댑터에도 돌려, 외우지 않고도 같은 본문이 나오는 경우가 얼마나 되는지를 함께 봅니다. 학습 예시의 대부분이 같은 계열 모델의 답이라 그 수가 0이 아닐 수 있습니다.

한계: 누출 어댑터는 예시 126개 전부로, 문제를 뺀 어댑터는 98~106개로 학습합니다. 두 어댑터의 차이에는 "그 문제를 봤다"와 "예시가 20~28개 많다"가 함께 들어 있습니다.
