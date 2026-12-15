# 11차: 정답 코드 학습과 수정 과정 학습 비교

> **2026-12-15 정리 이후**: 이 문서에 나오는 것 중 일부는 저장소에서 걷어냈습니다(근거 검색, 자체 검증과 `--fix-from`, `run_fix_pairs`, `rejudge`, `trace_outputs`, 첫 판 과제 `coding-tasks/`). 그 부분은 커밋 `02c9e16` 기준의 기록입니다. LoRA 학습·생성·비교 코드는 `ml/`에 그대로 있습니다.

10차에서 통과한 본문만 학습한 LoRA는 처음 보는 문제의 통과 수를 늘리지 못했습니다([기록](experiments/2026-12-07-lora-tenth-eval.md)). 11차는 오답·반례·수정 과정을 함께 학습하면 처음 보는 과제의 **첫 답안**이 더 정확해지는지를 봅니다. 첫 답안을 맞히는 능력과 실패 피드백을 받고 고치는 능력은 따로 셉니다.

10차까지의 기록, 스크립트, 판정 기준은 그대로 둡니다. 11차의 자료와 결과는 `experiments/eleventh/`에 둡니다.

## 두 학습 조건

| 조건 | 학습 예시 |
|---|---|
| A. 정답 코드 | 요구사항(평가 때와 같은 1차 프롬프트) → 통과한 본문 |
| B. 수정 과정 | A와 같은 예시에 더해, 사례마다 수정 예시 하나 |

수정 예시의 입력은 요구사항, 틀린 본문, 그 본문이 틀린 값을 낸 공개 사례(입력·기대값·실제값, 최대 3개)입니다. 응답은 `[바뀐 줄]`(두 본문의 줄 단위 차이)과 통과한 본문입니다. 설명 문장은 쓰지 않습니다. 코드와 판정 기록으로 확인되지 않는 내용이 들어가지 않게 하기 위해서입니다. 수정 예시는 평가 때의 제출 규칙(코드 블록 하나만)과 섞이지 않도록 별도의 시스템 프롬프트를 씁니다.

## 자료

두 조건은 같은 사례만 씁니다. 사례는 수정 과정을 기록으로 확인할 수 있는 것부터 고릅니다(`build-repair-dataset.py`).

- 사례 하나는 실제 실행 한 번 안의 연속한 두 시도입니다. 앞 시도는 실행됐고 공개 사례에서 틀린 값을 냈으며, 바로 다음 시도가 전체 판정을 통과했습니다.
- 본문 둘과 반례는 기록에서 그대로 가져옵니다. `cases.jsonl`의 사례마다 출처 실험 폴더, 실행 id, 시도 번호, 판정 기록 파일 경로, 두 본문의 SHA-256이 있습니다.
- 형식 오류·컴파일 오류·허용되지 않은 연산·예외·시간 초과만 고친 수정, 비공개 사례에서만 틀린 수정은 쓰지 않고 `summary.md`에 이유별로 셉니다.
- guided·diagnose 흐름의 수정도 쓰지 않습니다. 이 흐름은 나빠진 수정을 버리므로 직전 시도가 고친 기준이었다고 확정할 수 없습니다.
- 과제당 서로 다른 수정은 3개까지입니다.
- 10차의 평가 기록은 출처에 넣지 않습니다.

**진행 기준(결과를 보기 전에 정함).** 사례 40개 이상, 사례가 있는 문제 10개 이상, 묶음마다 학습에 쓸 사례 25개 이상. 못 미치면 스크립트가 종료 코드 3으로 끝나고, 학습하지 않은 채 건수를 먼저 보고합니다. 이 숫자는 제가 정한 것이라 바꿀 수 있습니다.

## 자료 추가 수집

1~9차 기록에서는 조건에 맞는 수정 35건, 서로 다른 사례 13개(문제 9개)가 나와 기준에 못 미쳤습니다([기록](experiments/2026-12-07-ab-eleventh.md)). 기준은 그대로 두고 사례를 더 모읍니다.

**온도를 올려야 합니다.** 온도 0에서는 시드를 바꿔도 응답이 같습니다(3차: 52개 묶음 모두 세 시드의 1차 응답이 같았음). 7~9차와 같은 모델·흐름을 온도 0으로 다시 돌리면 이미 가진 답이 그대로 나옵니다. 그래서 실행기와 `run-matrix.py`에 `--temperature`(기본 0)를 넣었고, 수집은 온도 0.7에 미리 정한 시드로 합니다. 조건을 비교하는 평가는 계속 온도 0입니다.

수집에서도 사람이 쓰는 것은 없습니다. 모델이 기존 1차 프롬프트로 답하고, Docker 판정의 공개 실패 피드백을 받아 같은 실행 안에서 고칩니다. 인정 기준은 위 "자료"와 같고 추출기도 같습니다.

| 항목 | 값 |
|---|---|
| 모델 | `qwen2.5`, `qwen2.5:3b`, `llama3.2:3b` (Ollama) |
| 흐름 | 기존(off), `basic`. 근거 끔. `--fresh-model` |
| 온도 | 0.7 |
| 시드 | 배치 n은 199+2n, 200+2n. 배치 1: 201, 202 … 배치 4: 207, 208 / 배치 5: 209, 210 … 배치 8: 215, 216 |
| 배치 1 과제 | python-swap-pairs, python-majority-value, python-collapse-runs, python-two-sum-indices, python-dedupe-first-occurrence, java-count-greater, java-evens-first, java-unique-only, python-insert-position, java-most-frequent, python-most-frequent |
| 배치 1 실행 수 | 과제 11 × 모델 3 × 흐름 2 × 시드 2 = 132회 |
| 결과 폴더 | `experiments/eleventh-collect/batch-<n>`, 집계는 `experiments/eleventh-collect/report-<n>` |

배치가 끝나면 `collect-report.py`가 기존 기록과 새 폴더를 합쳐 다시 셉니다. 과제마다 실행 수, 1차 통과, 공개 오답을 낸 실행, 바로 다음 시도에 전체 통과, 서로 다른 쌍, 순증 사례를 보여 주고, 전체 사례 수와 다섯 묶음 각각의 학습 가능 사례 수, 판정(기준 충족 / 두 배치 연속 0개 / 계속), 다음 배치 과제(`next-tasks.txt`)를 냅니다. 다음 배치 과제는 공개 오답 뒤 바로 통과한 기록이 있고 자리가 남은 과제가 먼저이고, 사례가 적은 묶음의 과제를 앞에 둡니다. 네 배치까지 시드를 정해 두었고, 그 뒤에는 멈추고 보고합니다.

**배치 5~8 (수집 범위 확대).** 배치 4까지 사례는 30개였고 기준에 못 미쳤습니다([기록](experiments/2026-12-07-ab-eleventh-collect.md)). 과제 50개 중 31개는 수집에서 한 번도 돌리지 않았으므로, 돌리지 않은 과제가 남아 있으면 그 과제 전부를 다음 배치로 삼습니다(배치 5: 31개 × 모델 3 × 흐름 2 × 시드 2 = 372회 예정). 그 뒤 배치는 고친 기록이 있는 과제가 먼저이고, 기준에 못 미친 묶음을 많이 돕는 과제를 앞에 둡니다. 묶음 f의 사례는 f를 뺀 나머지 묶음의 학습 자료만 늘리기 때문입니다. 기준, 모델, 흐름, 온도는 그대로이고 배치 8 뒤에는 멈추고 보고합니다.

```bash
python3 ml/run.py evaluation.run_matrix --models qwen2.5,qwen2.5:3b,llama3.2:3b --tasks <과제 목록> --evidence off --self-check off,basic --fresh-model --temperature 0.7 --seeds 201,202 --out experiments/eleventh-collect/batch-1
```

```bash
python3 ml/run.py analysis.collect_report --base-sources <1~9차 실험 폴더들> --batches experiments/eleventh-collect/batch-1 --out experiments/eleventh-collect/report-1
```

배치 6에서 기준을 채웠습니다(사례 44개, 문제 18개, 묶음별 학습 가능 34 / 39 / 32 / 32 / 39, [기록](experiments/2026-12-07-ab-eleventh-collect-2.md)).

수집이 끝나면 `build-repair-dataset.py --sources`에 1~9차 폴더와 수집 폴더를 함께 주고 원래 절차로 돌아갑니다. 자료 부족으로 멈췄던 첫 시도의 `experiments/eleventh/`는 그대로 두고, 학습과 평가는 `experiments/eleventh-2/`에서 합니다. 아래 "실행 순서"와 "산출물"의 `experiments/eleventh/`를 `experiments/eleventh-2/`로 읽습니다. 10차와 11차 중단 기록은 출처에 넣지 않습니다.

수집으로 생기는 한계: 새 사례의 통과 본문은 온도 0.7에서 나온 답입니다. 두 조건이 같은 사례를 쓰므로 A·B 비교에는 영향이 없지만, 사례가 "틀리기 쉽고 고칠 수 있는" 과제로 더 몰립니다.

## 누출 방지

10차와 같은 문제 단위 5묶음입니다(같은 나눔 시드, 같은 과제 목록이면 같은 묶음). 같은 문제의 Java와 Python은 같은 묶음입니다. 묶음 k를 평가할 어댑터는 그 묶음 문제의 사례 전체(통과 본문, 오답, 반례)를 학습에서 뺍니다. 사례 단위로 빼므로 한쪽만 남는 일이 없습니다.

## 학습량 맞추기

한 에포크, 사례 K개 기준입니다(`train-pair.py`).

- B의 예시는 2K개입니다.
- A는 같은 예시를 사례마다 2번 넣고, B의 손실 대상 토큰 수에 가까워질 때까지 사례 id 순서로 하나씩 더 넣습니다.
- 업데이트 수는 두 조건 모두 `ceil(2K / 4)`입니다. 섞은 예시를 그 수만큼의 덩어리로 고르게 나눠 덩어리마다 한 번 갱신합니다.

| 항목 | 허용 차이(결과를 보기 전에 정함) |
|---|---|
| 업데이트 수 | 같아야 함 |
| 손실 대상 토큰 수 | B 대비 3% 이내. 넘으면 학습하지 않고 종료 코드 4 |
| 학습에 쓴 사례 | 같아야 함. 길이 상한을 넘는 예시가 있는 사례는 두 조건 모두에서 뺌 |
| 통과 본문 노출 횟수 | 맞추지 않음. A가 더 많아짐(더 넣은 예시만큼). 실측을 적음 |
| 총 입력 토큰 | 맞추지 않음. 실측을 적음. 실측에서는 A가 약 26% 많았음(더 넣은 예시마다 긴 1차 프롬프트가 붙기 때문). 처음에 "B가 더 많다"고 적은 것은 틀렸음 |

모델, 양자화, LoRA 설정, 시드, 길이 상한, 옵티마이저는 10차와 같은 기본값으로 고정합니다(4비트 NF4, rank 16, alpha 32, dropout 0.05, 학습률 2e-4, 3 에포크, 길이 1024, 시드 1, AdamW, 기울기 자르기 1.0). 같은 시드라 LoRA 초기값도 두 조건이 같습니다. 10차 어댑터는 쓰지 않습니다.

## 평가

두 모델에 같은 1차 프롬프트를 줍니다(`run-matrix.py --evidence off`, 기존 흐름). 재시도는 기존 피드백 정책으로 최대 1회이고, 각 모델은 자기 첫 답안에 대한 피드백을 받습니다. Docker 판정, 허용 연산, 생성 설정은 10차와 같습니다.

`compare-pair.py`가 판단표를 만듭니다. 주지표는 1차 통과입니다.

- 1차 통과, 최종 통과: 분모는 유효 평가 과제(두 조건 모두 판정까지 끝난 과제). A만·B만 통과한 수를 함께 적습니다.
- 재시도로 추가 통과: 실제 재시도한 과제 수와 함께 적습니다.
- 둘 다 1차에 실패하고 둘 다 재시도한 과제에서 A만 복구·B만 복구·둘 다 복구·둘 다 실패.
- 한쪽이라도 환경 오류인 과제는 성적 비교에서 빼고 양쪽 상태와 사유를 적습니다.

## 실행 순서

학습과 서버는 Windows(GPU), 측정은 10차와 같은 리눅스 컨테이너에서 합니다.

```bash
python ml/run.py data.build_repair_dataset --sources <1~9차 실험 폴더들> --out experiments/eleventh/data
```

```bash
python ml/run.py training.train_pair --data experiments/eleventh/data --fold 0 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --plan-only
```

```bash
python ml/run.py training.train_pair --data experiments/eleventh/data --fold 0 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh/a-fold-0
```

```bash
python ml/run.py training.train_pair --data experiments/eleventh/data --fold 0 --condition B --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh/b-fold-0
```

```bash
python ml/run.py inference.serve_hf --base-model Qwen/Qwen2.5-3B-Instruct --host 0.0.0.0 --adapter a-fold0=experiments/eleventh/a-fold-0/adapter --adapter b-fold0=experiments/eleventh/b-fold-0/adapter
```

(서버에는 열 개 어댑터를 모두 줍니다: `a-fold0`~`a-fold4`, `b-fold0`~`b-fold4`.)

```bash
python3 ml/run.py evaluation.run_matrix --ollama-url http://host.docker.internal:11500 --models a-fold0,b-fold0 --tasks <data/fold-0-tasks.txt의 내용> --evidence off --out experiments/eleventh/eval-fold-0
```

```bash
python3 ml/run.py analysis.compare_pair --data experiments/eleventh/data --train-root experiments/eleventh --evals experiments/eleventh/eval-fold-0 experiments/eleventh/eval-fold-1 experiments/eleventh/eval-fold-2 experiments/eleventh/eval-fold-3 experiments/eleventh/eval-fold-4 --out experiments/eleventh/compare.md
```

## 산출물

| 경로 | 내용 |
|---|---|
| `experiments/eleventh/data/cases.jsonl` | 사례(본문 둘, 반례, 출처) |
| `experiments/eleventh/data/summary.md` | 건수, 쓰지 않은 수정의 이유별 집계, 진행 여부, 사례별 출처 |
| `experiments/eleventh/data/folds.json`, `fold-<k>-tasks.txt` | 묶음 |
| `experiments/eleventh/{a,b}-fold-<k>/train.json` | 설정, 쓴 사례 id, 계획과 실제 학습량, 손실, GPU 예약 최고치 |
| `experiments/eleventh/{a,b}-fold-<k>/adapter/` | LoRA |
| `experiments/eleventh/eval-fold-<k>/` | 평가 실행 기록 |
| `experiments/eleventh/compare.md` | 누출·학습량 확인과 판단표 |

## 누출과 학습량 일치 확인 방법

`compare-pair.py`가 아래를 검사하고, 하나라도 어긋나면 `compare.md` 맨 위에 적고 종료 코드 5로 끝납니다.

- 어댑터마다 `train.json`의 사례 id가 모두 평가 묶음 밖의 문제인가
- 묶음마다 두 조건의 사례 id 목록이 같은가
- 묶음마다 업데이트 수가 같은가, 손실 대상 토큰 수 차이가 3% 이내인가(실제 손실 계산에 들어간 값 기준)
- 학습 열 번의 기반 모델·리비전·양자화·설정·라이브러리 버전이 같은가
- 평가 실행이 모두 근거 없음·기존 흐름·같은 커밋·같은 시드인가, 과제의 묶음과 모델의 묶음이 같은가
- 평가에 쓴 모델의 digest가 어댑터 파일의 SHA-256과 같은가(어댑터 파일이 비교하는 환경에 있을 때)

손으로 확인하려면 `summary.md`의 "사례 출처" 표에서 사례 하나를 골라, 적힌 실행 폴더의 `attempt-<n>/body.txt`와 `judge/judge-result.json`을 `cases.jsonl`의 값과 대조합니다.

## 한계

- 수정 사례는 틀리기 쉬운 문제에 몰립니다. 두 조건이 같은 사례를 쓰므로 비교는 공정하지만, 10차(통과 본문 147개)보다 자료가 적고 문제 분포가 다릅니다. 10차와 수치를 직접 견주지 않습니다.
- A는 손실 토큰을 맞추려고 같은 예시를 더 봅니다. B가 이겨도 "통과 본문을 덜 보고도"라는 조건이 붙고, A가 이기면 반복 노출의 영향일 수 있습니다.
- 과제당 한 번, 시드 하나입니다. 50개 과제의 짝 비교라 작은 차이는 가려내지 못합니다.
- 학습과 생성 코드는 GPU가 없는 곳에서 만들어, 실제 학습은 Codex의 첫 실행이 처음입니다. 수정 예시는 10차 예시보다 길어 6.5GiB 상한을 넘을 수 있습니다. 넘으면 멈추고 보고합니다.

## 시험

```bash
python3 -m unittest discover -s ml/tests -p "test_*.py"
```

## 근거 범위와 집계 보완 (2026-12-09 추가)

- 수집 집계(`collect-report.py`)는 배치마다 새로 채택된 사례뿐 아니라 유지된 사례와 탈락한 사례도 셉니다. 과제당 상한 안에서 여러 번 나온 수정이 앞서므로, 새 기록이 들어오면 이미 채택된 사례가 밀려날 수 있습니다. 탈락한 사례 ID는 `report.md`와 `report.json`의 `changesPerBatch`에 남습니다.
- "학습량을 맞췄다"는 업데이트 수가 같고 손실 대상 토큰 수가 허용 범위 안이라는 뜻입니다. 기울기 기여가 같다는 뜻은 아닙니다.
- B의 수정 예시 형식과 평가의 재시도 요청 형식이 다릅니다. 평가의 재시도 결과는 B가 학습한 형식의 수정 능력을 잰 것이 아닙니다.
- A/A 대조와 평가 민감도 확인이 없습니다. 후속 순서는 `docs/audit-next-stages.md`에 있습니다.
