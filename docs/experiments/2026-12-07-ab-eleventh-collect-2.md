# OLCA 11차 자료 추가 수집 보고

시험 커밋 `2eef44c91dfd8fcacae37ac2a31c1b2653ddd284`. 1~9차 원본을 읽고 배치 5부터 지정 순서대로 실행했습니다.

## 실행 환경과 모델

Windows Docker Desktop의 olca-fix-verify 컨테이너, Bash. Ollama 주소 http://host.docker.internal:11434. 근거 off, 기존 흐름 및 basic, fresh-model 사용. 온도 0.7.

~~~text
PRETTY_NAME="Ubuntu 22.04.5 LTS"
3.10.12 (main, Aug 31 2026, 10:18:17) [GCC 11.4.0]
GNU bash, version 5.1.16(1)-release (x86_64-pc-linux-gnu)
Docker client 29.10.1, server 29.4.3
openjdk version "21.0.13.1" 2026-11-17 LTS
OpenJDK Runtime Environment Temurin-21.0.13.1+2 (build 21.0.13.1+2-LTS)
OpenJDK 64-Bit Server VM Temurin-21.0.13.1+2 (build 21.0.13.1+2-LTS, mixed mode, sharing)
~~~

Ollama 0.23.2

~~~text
{
  "qwen2.5": "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e",
  "qwen2.5:3b": "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b",
  "llama3.2:3b": "a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72"
}
~~~

세 모델의 digest가 이전 배치 1~4의 각 conditions.json과 모두 일치했습니다.

## 배치 4 재집계

전체 30개와 묶음별 22/27/21/24/26이 일치했습니다. 이전 미수집 과제 31개 중 python-evens-first는 기존 사례 3개로 과제별 상한에 도달했습니다. 선정된 30개 과제(next-tasks.txt 전문)

~~~text
java-is-palindrome,java-majority-value,java-rotate-left,java-smallest-missing-positive,java-swap-pairs,python-is-palindrome,python-rotate-left,python-smallest-missing-positive,java-collapse-runs,java-dedupe-first-occurrence,java-prefix-max,java-two-sum-indices,python-prefix-max,java-insert-position,java-remove-value,java-running-sum,java-sum-evens,python-remove-value,python-running-sum,python-sum-evens,java-local-peaks,java-longest-run,python-count-greater,python-has-pair-sum,python-local-peaks,java-count-distinct,python-chunk-sums,python-count-distinct,python-max-adjacent-diff,python-second-largest
~~~

### report-4b/report.md 전문

# 11차 자료 수집 집계 (배치 4까지)

**판정: 계속 — 다음 배치를 돌립니다.**

아직 못 채운 기준:

- 사례 30개 (기준 40개 이상)
- 묶음 0을 평가할 때 학습에 쓸 사례 22개 (기준 25개 이상)
- 묶음 2을 평가할 때 학습에 쓸 사례 21개 (기준 25개 이상)
- 묶음 3을 평가할 때 학습에 쓸 사례 24개 (기준 25개 이상)

## 배치별 누적

| 시점 | 새 실행 | 새로 채택된 사례 | 전체 사례 | 사례가 있는 문제 | 묶음 0 학습 가능 | 묶음 1 학습 가능 | 묶음 2 학습 가능 | 묶음 3 학습 가능 | 묶음 4 학습 가능 |
|---|---|---|---|---|---|---|---|---|---|
| 기존 기록 | - | - | 13 | 9 | 8 | 13 | 9 | 10 | 12 |
| 배치 1 | 132 | 2 | 15 | 10 | 9 | 15 | 11 | 11 | 14 |
| 배치 2 | 144 | 7 | 22 | 11 | 16 | 21 | 15 | 18 | 18 |
| 배치 3 | 144 | 7 | 29 | 13 | 21 | 26 | 21 | 23 | 25 |
| 배치 4 | 144 | 1 | 30 | 13 | 22 | 27 | 21 | 24 | 26 |

기준: 사례 40개 이상, 문제 10개 이상, 묶음마다 학습 가능 25개 이상. 과제당 최대 3개.

묶음별 사례 수(누적): 묶음 0 — 8, 묶음 1 — 3, 묶음 2 — 9, 묶음 3 — 6, 묶음 4 — 4

## 과제별 단계 (새 수집 실행)

| 과제 | 묶음 | 실행 | 1차 통과 | 공개 오답을 낸 실행 | 바로 다음 시도에 전체 통과 | 끝내 못 고침 | 다른 이유로만 실패 | 서로 다른 쌍 | 기존 사례 | 누적 사례 | 순증 | 남은 자리 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| java-count-greater | 0 | 48 | 36 | 6 | 2 | 4 | 6 | 2 | 0 | 2 | +2 | 1 |
| java-evens-first | 0 | 12 | 4 | 5 | 0 | 5 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-has-pair-sum | 0 | 36 | 22 | 4 | 0 | 4 | 10 | 0 | 1 | 1 | +0 | 2 |
| java-local-peaks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-longest-run | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-count-greater | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-has-pair-sum | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-local-peaks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-longest-run | 0 | 36 | 20 | 3 | 1 | 2 | 13 | 1 | 1 | 2 | +1 | 1 |
| java-is-palindrome | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-majority-value | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-rotate-left | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-smallest-missing-positive | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-swap-pairs | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-is-palindrome | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-majority-value | 1 | 48 | 2 | 16 | 2 | 14 | 30 | 2 | 0 | 2 | +2 | 1 |
| python-rotate-left | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-smallest-missing-positive | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-swap-pairs | 1 | 36 | 14 | 12 | 1 | 11 | 10 | 1 | 0 | 1 | +1 | 2 |
| java-chunk-sums | 2 | 36 | 22 | 4 | 1 | 3 | 10 | 1 | 1 | 2 | +1 | 1 |
| java-count-distinct | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-max-adjacent-diff | 2 | 36 | 22 | 7 | 2 | 5 | 7 | 2 | 1 | 3 | +2 | 0 |
| java-second-largest | 2 | 36 | 10 | 6 | 0 | 6 | 20 | 0 | 1 | 1 | +0 | 2 |
| java-unique-only | 2 | 12 | 8 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-chunk-sums | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-count-distinct | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-max-adjacent-diff | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-second-largest | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-unique-only | 2 | 12 | 4 | 5 | 4 | 1 | 3 | 2 | 1 | 3 | +2 | 0 |
| java-insert-position | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-most-frequent | 3 | 48 | 14 | 10 | 1 | 9 | 24 | 1 | 1 | 2 | +1 | 1 |
| java-remove-value | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-running-sum | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-sum-evens | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-insert-position | 3 | 36 | 16 | 13 | 1 | 12 | 7 | 1 | 0 | 1 | +1 | 2 |
| python-most-frequent | 3 | 36 | 8 | 8 | 1 | 7 | 20 | 1 | 2 | 3 | +1 | 0 |
| python-remove-value | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-running-sum | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-sum-evens | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-collapse-runs | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-dedupe-first-occurrence | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-is-sorted | 4 | 36 | 22 | 8 | 1 | 7 | 6 | 1 | 0 | 1 | +1 | 2 |
| java-prefix-max | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-two-sum-indices | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-collapse-runs | 4 | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | +0 | 3 |
| python-dedupe-first-occurrence | 4 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| python-is-sorted | 4 | 12 | 8 | 4 | 2 | 2 | 0 | 2 | 1 | 3 | +2 | 0 |
| python-prefix-max | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-two-sum-indices | 4 | 24 | 14 | 4 | 0 | 4 | 6 | 0 | 0 | 0 | +0 | 3 |

읽는 법: '1차 통과'가 실행 수와 같으면 처음부터 다 맞혀 자료가 생기지 않는 과제입니다. '공개 오답'은 있는데 '바로 다음 시도에 전체 통과'가 0이면 틀리기는 하지만 고치지 못하는 과제입니다. '서로 다른 쌍'보다 순증이 적으면 기존 사례와 겹쳤거나 과제당 상한에 걸린 것입니다. '바로 다음 시도에 전체 통과'에는 guided·diagnose 흐름처럼 추출 기준에서 빠지는 실행도 들어 있습니다.

## 쓰지 않은 수정 (누적, 이유별)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 61
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 47
- 직전 시도 기록 없음: 6
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 26
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 76
- 직전 시도가 틀린 값이 아님: OPERATION_BLOCKED: 9

## 다음 배치

- 먼저: 공개 오답 뒤 바로 통과한 기록이 있고 자리가 남은 과제 — python-majority-value, python-swap-pairs, java-is-sorted, java-most-frequent, python-insert-position, java-count-greater, java-has-pair-sum, python-longest-run, java-chunk-sums, java-second-largest
- 다음: 이번 수집에서 공개 오답은 냈지만 아직 고친 기록이 없고 자리가 남은 과제 — python-two-sum-indices, java-evens-first, java-unique-only
- 아직 한 번도 돌리지 않은 과제 — java-is-palindrome, java-majority-value, java-rotate-left, java-smallest-missing-positive, java-swap-pairs, python-is-palindrome, python-rotate-left, python-smallest-missing-positive, java-collapse-runs, java-dedupe-first-occurrence, java-prefix-max, java-two-sum-indices, python-prefix-max, java-insert-position, java-remove-value, java-running-sum, java-sum-evens, python-remove-value, python-running-sum, python-sum-evens, java-local-peaks, java-longest-run, python-count-greater, python-has-pair-sum, python-local-peaks, java-count-distinct, python-chunk-sums, python-count-distinct, python-max-adjacent-diff, python-second-largest
- 돌리지 않은 과제가 남아 있으면 그 과제 전부가 다음 배치입니다. 없으면 '먼저'와 '다음'에서 기준에 못 미친 묶음을 많이 돕는 과제를 앞에 두고 최대 12개까지 고릅니다.

`--tasks java-is-palindrome,java-majority-value,java-rotate-left,java-smallest-missing-positive,java-swap-pairs,python-is-palindrome,python-rotate-left,python-smallest-missing-positive,java-collapse-runs,java-dedupe-first-occurrence,java-prefix-max,java-two-sum-indices,python-prefix-max,java-insert-position,java-remove-value,java-running-sum,java-sum-evens,python-remove-value,python-running-sum,python-sum-evens,java-local-peaks,java-longest-run,python-count-greater,python-has-pair-sum,python-local-peaks,java-count-distinct,python-chunk-sums,python-count-distinct,python-max-adjacent-diff,python-second-largest`

## 단계별 실행

| 단계 | 시드 | 과제 수 | 예정 실행 | 실제 실행 | 종료 코드 | 초 |
|---|---|---:|---:|---:|---:|---:|
| tests | — | — | — | — | 0 | 2.05 |
| report-4b | — | — | — | — | 0 | 1.73 |
| batch-5 | 209, 210 | 30 | 360 | 360 | 0 | 4595.00 |
| report-5 | — | — | — | — | 0 | 2.11 |
| batch-6 | 211, 212 | 12 | 144 | 144 | 0 | 2002.68 |
| report-6 | — | — | — | — | 0 | 2.44 |
| data-check-2 | — | — | — | — | 0 | 0.38 |

단위 테스트에서 컨테이너의 Python 3 실행 파일 python3를 사용했습니다.

~~~text
........................
----------------------------------------------------------------------
Ran 24 tests in 1.963s

OK
~~~

### 실행 명령

~~~text
python3 -m unittest discover -s scripts/finetune -p 'test_*.py'
python3 scripts/finetune/collect-report.py --base-sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth --batches experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 experiments/eleventh-collect/batch-3 experiments/eleventh-collect/batch-4 --out experiments/eleventh-collect/report-4b
python3 scripts/experiments/run-matrix.py --models qwen2.5,qwen2.5:3b,llama3.2:3b --tasks java-is-palindrome,java-majority-value,java-rotate-left,java-smallest-missing-positive,java-swap-pairs,python-is-palindrome,python-rotate-left,python-smallest-missing-positive,java-collapse-runs,java-dedupe-first-occurrence,java-prefix-max,java-two-sum-indices,python-prefix-max,java-insert-position,java-remove-value,java-running-sum,java-sum-evens,python-remove-value,python-running-sum,python-sum-evens,java-local-peaks,java-longest-run,python-count-greater,python-has-pair-sum,python-local-peaks,java-count-distinct,python-chunk-sums,python-count-distinct,python-max-adjacent-diff,python-second-largest --evidence off --self-check off,basic --fresh-model --temperature 0.7 --seeds 209,210 --out experiments/eleventh-collect/batch-5
python3 scripts/finetune/collect-report.py --base-sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth --batches experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 experiments/eleventh-collect/batch-3 experiments/eleventh-collect/batch-4 experiments/eleventh-collect/batch-5 --out experiments/eleventh-collect/report-5
python3 scripts/experiments/run-matrix.py --models qwen2.5,qwen2.5:3b,llama3.2:3b --tasks python-majority-value,python-smallest-missing-positive,python-swap-pairs,java-is-sorted,python-prefix-max,java-count-greater,java-has-pair-sum,python-longest-run,java-insert-position,java-most-frequent,java-remove-value,python-insert-position --evidence off --self-check off,basic --fresh-model --temperature 0.7 --seeds 211,212 --out experiments/eleventh-collect/batch-6
python3 scripts/finetune/collect-report.py --base-sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth --batches experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 experiments/eleventh-collect/batch-3 experiments/eleventh-collect/batch-4 experiments/eleventh-collect/batch-5 experiments/eleventh-collect/batch-6 --out experiments/eleventh-collect/report-6
python3 scripts/finetune/build-repair-dataset.py --sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 experiments/eleventh-collect/batch-3 experiments/eleventh-collect/batch-4 experiments/eleventh-collect/batch-5 experiments/eleventh-collect/batch-6 --out experiments/eleventh-collect/data-check-2
~~~

## 실제 모델 요청 확인

검사한 요청 869개에서 temperature=0.7 및 해당 실행의 시드를 확인했습니다. 아래는 배치별 첫 실행의 model-requests.json입니다.

batch-5 · 20261207T185634Z-java-is-palindrome-2518ec

~~~text
{
  "ollamaUrl": "http://host.docker.internal:11434",
  "requests": [
    {
      "freshModel": true,
      "model": "qwen2.5",
      "options": {
        "seed": 209,
        "num_predict": 1024,
        "temperature": 0.7
      },
      "purpose": "answer-1"
    }
  ]
}
~~~

batch-6 · 20261207T201309Z-python-majority-value-d733b0

~~~text
{
  "requests": [
    {
      "model": "qwen2.5",
      "options": {
        "temperature": 0.7,
        "seed": 211,
        "num_predict": 1024
      },
      "purpose": "answer-1",
      "freshModel": true
    },
    {
      "model": "qwen2.5",
      "options": {
        "temperature": 0.7,
        "seed": 211,
        "num_predict": 1024
      },
      "purpose": "answer-2",
      "freshModel": true
    }
  ],
  "ollamaUrl": "http://host.docker.internal:11434"
}
~~~

## report-5/report.md 전문

# 11차 자료 수집 집계 (배치 5까지)

**판정: 계속 — 다음 배치를 돌립니다.**

아직 못 채운 기준:

- 사례 39개 (기준 40개 이상)

## 배치별 누적

| 시점 | 새 실행 | 새로 채택된 사례 | 전체 사례 | 사례가 있는 문제 | 묶음 0 학습 가능 | 묶음 1 학습 가능 | 묶음 2 학습 가능 | 묶음 3 학습 가능 | 묶음 4 학습 가능 |
|---|---|---|---|---|---|---|---|---|---|
| 기존 기록 | - | - | 13 | 9 | 8 | 13 | 9 | 10 | 12 |
| 배치 1 | 132 | 2 | 15 | 10 | 9 | 15 | 11 | 11 | 14 |
| 배치 2 | 144 | 7 | 22 | 11 | 16 | 21 | 15 | 18 | 18 |
| 배치 3 | 144 | 7 | 29 | 13 | 21 | 26 | 21 | 23 | 25 |
| 배치 4 | 144 | 1 | 30 | 13 | 22 | 27 | 21 | 24 | 26 |
| 배치 5 | 360 | 9 | 39 | 18 | 31 | 35 | 27 | 29 | 34 |

기준: 사례 40개 이상, 문제 10개 이상, 묶음마다 학습 가능 25개 이상. 과제당 최대 3개.

묶음별 사례 수(누적): 묶음 0 — 8, 묶음 1 — 4, 묶음 2 — 12, 묶음 3 — 10, 묶음 4 — 5

## 과제별 단계 (새 수집 실행)

| 과제 | 묶음 | 실행 | 1차 통과 | 공개 오답을 낸 실행 | 바로 다음 시도에 전체 통과 | 끝내 못 고침 | 다른 이유로만 실패 | 서로 다른 쌍 | 기존 사례 | 누적 사례 | 순증 | 남은 자리 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| java-count-greater | 0 | 48 | 36 | 6 | 2 | 4 | 6 | 2 | 0 | 2 | +2 | 1 |
| java-evens-first | 0 | 12 | 4 | 5 | 0 | 5 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-has-pair-sum | 0 | 36 | 22 | 4 | 0 | 4 | 10 | 0 | 1 | 1 | +0 | 2 |
| java-local-peaks | 0 | 12 | 10 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-longest-run | 0 | 12 | 4 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | +0 | 3 |
| python-count-greater | 0 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-has-pair-sum | 0 | 12 | 6 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | +0 | 3 |
| python-local-peaks | 0 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-longest-run | 0 | 36 | 20 | 3 | 1 | 2 | 13 | 1 | 1 | 2 | +1 | 1 |
| java-is-palindrome | 1 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| java-majority-value | 1 | 12 | 6 | 1 | 0 | 1 | 5 | 0 | 0 | 0 | +0 | 3 |
| java-rotate-left | 1 | 12 | 8 | 1 | 0 | 1 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-smallest-missing-positive | 1 | 12 | 4 | 3 | 0 | 3 | 5 | 0 | 0 | 0 | +0 | 3 |
| java-swap-pairs | 1 | 12 | 4 | 2 | 0 | 2 | 6 | 0 | 0 | 0 | +0 | 3 |
| python-is-palindrome | 1 | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | +0 | 3 |
| python-majority-value | 1 | 48 | 2 | 16 | 2 | 14 | 30 | 2 | 0 | 2 | +2 | 1 |
| python-rotate-left | 1 | 12 | 4 | 7 | 0 | 7 | 1 | 0 | 0 | 0 | +0 | 3 |
| python-smallest-missing-positive | 1 | 12 | 4 | 2 | 1 | 1 | 6 | 1 | 0 | 1 | +1 | 2 |
| python-swap-pairs | 1 | 36 | 14 | 12 | 1 | 11 | 10 | 1 | 0 | 1 | +1 | 2 |
| java-chunk-sums | 2 | 36 | 22 | 4 | 1 | 3 | 10 | 1 | 1 | 2 | +1 | 1 |
| java-count-distinct | 2 | 12 | 10 | 2 | 2 | 0 | 0 | 2 | 0 | 2 | +2 | 1 |
| java-max-adjacent-diff | 2 | 36 | 22 | 7 | 2 | 5 | 7 | 2 | 1 | 3 | +2 | 0 |
| java-second-largest | 2 | 36 | 10 | 6 | 0 | 6 | 20 | 0 | 1 | 1 | +0 | 2 |
| java-unique-only | 2 | 12 | 8 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-chunk-sums | 2 | 12 | 6 | 1 | 0 | 1 | 5 | 0 | 0 | 0 | +0 | 3 |
| python-count-distinct | 2 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| python-max-adjacent-diff | 2 | 12 | 8 | 1 | 0 | 1 | 3 | 0 | 0 | 0 | +0 | 3 |
| python-second-largest | 2 | 12 | 2 | 1 | 1 | 0 | 9 | 1 | 0 | 1 | +1 | 2 |
| python-unique-only | 2 | 12 | 4 | 5 | 4 | 1 | 3 | 2 | 1 | 3 | +2 | 0 |
| java-insert-position | 3 | 12 | 4 | 5 | 1 | 4 | 3 | 1 | 0 | 1 | +1 | 2 |
| java-most-frequent | 3 | 48 | 14 | 10 | 1 | 9 | 24 | 1 | 1 | 2 | +1 | 1 |
| java-remove-value | 3 | 12 | 6 | 2 | 2 | 0 | 4 | 1 | 0 | 1 | +1 | 2 |
| java-running-sum | 3 | 12 | 8 | 1 | 0 | 1 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-sum-evens | 3 | 12 | 6 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | +0 | 3 |
| python-insert-position | 3 | 36 | 16 | 13 | 1 | 12 | 7 | 1 | 0 | 1 | +1 | 2 |
| python-most-frequent | 3 | 36 | 8 | 8 | 1 | 7 | 20 | 1 | 2 | 3 | +1 | 0 |
| python-remove-value | 3 | 12 | 4 | 2 | 1 | 1 | 6 | 1 | 0 | 1 | +1 | 2 |
| python-running-sum | 3 | 12 | 8 | 1 | 1 | 0 | 3 | 1 | 0 | 1 | +1 | 2 |
| python-sum-evens | 3 | 12 | 6 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | +0 | 3 |
| java-collapse-runs | 4 | 12 | 2 | 4 | 0 | 4 | 6 | 0 | 0 | 0 | +0 | 3 |
| java-dedupe-first-occurrence | 4 | 12 | 10 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | +0 | 3 |
| java-is-sorted | 4 | 36 | 22 | 8 | 1 | 7 | 6 | 1 | 0 | 1 | +1 | 2 |
| java-prefix-max | 4 | 12 | 6 | 2 | 0 | 2 | 4 | 0 | 0 | 0 | +0 | 3 |
| java-two-sum-indices | 4 | 12 | 6 | 1 | 0 | 1 | 5 | 0 | 0 | 0 | +0 | 3 |
| python-collapse-runs | 4 | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | +0 | 3 |
| python-dedupe-first-occurrence | 4 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| python-is-sorted | 4 | 12 | 8 | 4 | 2 | 2 | 0 | 2 | 1 | 3 | +2 | 0 |
| python-prefix-max | 4 | 12 | 4 | 5 | 1 | 4 | 3 | 1 | 0 | 1 | +1 | 2 |
| python-two-sum-indices | 4 | 24 | 14 | 4 | 0 | 4 | 6 | 0 | 0 | 0 | +0 | 3 |

읽는 법: '1차 통과'가 실행 수와 같으면 처음부터 다 맞혀 자료가 생기지 않는 과제입니다. '공개 오답'은 있는데 '바로 다음 시도에 전체 통과'가 0이면 틀리기는 하지만 고치지 못하는 과제입니다. '서로 다른 쌍'보다 순증이 적으면 기존 사례와 겹쳤거나 과제당 상한에 걸린 것입니다. '바로 다음 시도에 전체 통과'에는 guided·diagnose 흐름처럼 추출 기준에서 빠지는 실행도 들어 있습니다.

## 쓰지 않은 수정 (누적, 이유별)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 61
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 58
- 직전 시도 기록 없음: 6
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 40
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 81
- 직전 시도가 틀린 값이 아님: OPERATION_BLOCKED: 20

## 다음 배치

- 먼저: 공개 오답 뒤 바로 통과한 기록이 있고 자리가 남은 과제 — python-majority-value, python-smallest-missing-positive, python-swap-pairs, java-is-sorted, python-prefix-max, java-count-greater, java-has-pair-sum, python-longest-run, java-insert-position, java-most-frequent, java-remove-value, python-insert-position, python-remove-value, python-running-sum, java-chunk-sums, java-count-distinct, java-second-largest, python-second-largest
- 다음: 이번 수집에서 공개 오답은 냈지만 아직 고친 기록이 없고 자리가 남은 과제 — java-majority-value, java-rotate-left, java-smallest-missing-positive, java-swap-pairs, python-rotate-left, java-collapse-runs, java-dedupe-first-occurrence, java-prefix-max, java-two-sum-indices, python-two-sum-indices, java-evens-first, java-local-peaks, java-running-sum, java-unique-only, python-chunk-sums, python-max-adjacent-diff
- 아직 한 번도 돌리지 않은 과제 — 없음
- 돌리지 않은 과제가 남아 있으면 그 과제 전부가 다음 배치입니다. 없으면 '먼저'와 '다음'에서 기준에 못 미친 묶음을 많이 돕는 과제를 앞에 두고 최대 12개까지 고릅니다.

`--tasks python-majority-value,python-smallest-missing-positive,python-swap-pairs,java-is-sorted,python-prefix-max,java-count-greater,java-has-pair-sum,python-longest-run,java-insert-position,java-most-frequent,java-remove-value,python-insert-position`

## report-6/report.md 전문

# 11차 자료 수집 집계 (배치 6까지)

**판정: 기준 충족 — 수집을 멈춥니다.**

## 배치별 누적

| 시점 | 새 실행 | 새로 채택된 사례 | 전체 사례 | 사례가 있는 문제 | 묶음 0 학습 가능 | 묶음 1 학습 가능 | 묶음 2 학습 가능 | 묶음 3 학습 가능 | 묶음 4 학습 가능 |
|---|---|---|---|---|---|---|---|---|---|
| 기존 기록 | - | - | 13 | 9 | 8 | 13 | 9 | 10 | 12 |
| 배치 1 | 132 | 2 | 15 | 10 | 9 | 15 | 11 | 11 | 14 |
| 배치 2 | 144 | 7 | 22 | 11 | 16 | 21 | 15 | 18 | 18 |
| 배치 3 | 144 | 7 | 29 | 13 | 21 | 26 | 21 | 23 | 25 |
| 배치 4 | 144 | 1 | 30 | 13 | 22 | 27 | 21 | 24 | 26 |
| 배치 5 | 360 | 9 | 39 | 18 | 31 | 35 | 27 | 29 | 34 |
| 배치 6 | 144 | 5 | 44 | 18 | 34 | 39 | 32 | 32 | 39 |

기준: 사례 40개 이상, 문제 10개 이상, 묶음마다 학습 가능 25개 이상. 과제당 최대 3개.

묶음별 사례 수(누적): 묶음 0 — 10, 묶음 1 — 5, 묶음 2 — 12, 묶음 3 — 12, 묶음 4 — 5

## 과제별 단계 (새 수집 실행)

| 과제 | 묶음 | 실행 | 1차 통과 | 공개 오답을 낸 실행 | 바로 다음 시도에 전체 통과 | 끝내 못 고침 | 다른 이유로만 실패 | 서로 다른 쌍 | 기존 사례 | 누적 사례 | 순증 | 남은 자리 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| java-count-greater | 0 | 60 | 42 | 9 | 3 | 6 | 9 | 3 | 0 | 3 | +3 | 0 |
| java-evens-first | 0 | 12 | 4 | 5 | 0 | 5 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-has-pair-sum | 0 | 48 | 30 | 8 | 2 | 6 | 10 | 1 | 1 | 2 | +1 | 1 |
| java-local-peaks | 0 | 12 | 10 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-longest-run | 0 | 12 | 4 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | +0 | 3 |
| python-count-greater | 0 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-has-pair-sum | 0 | 12 | 6 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | +0 | 3 |
| python-local-peaks | 0 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-longest-run | 0 | 48 | 24 | 7 | 1 | 6 | 17 | 1 | 1 | 2 | +1 | 1 |
| java-is-palindrome | 1 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| java-majority-value | 1 | 12 | 6 | 1 | 0 | 1 | 5 | 0 | 0 | 0 | +0 | 3 |
| java-rotate-left | 1 | 12 | 8 | 1 | 0 | 1 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-smallest-missing-positive | 1 | 12 | 4 | 3 | 0 | 3 | 5 | 0 | 0 | 0 | +0 | 3 |
| java-swap-pairs | 1 | 12 | 4 | 2 | 0 | 2 | 6 | 0 | 0 | 0 | +0 | 3 |
| python-is-palindrome | 1 | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | +0 | 3 |
| python-majority-value | 1 | 60 | 2 | 18 | 2 | 16 | 40 | 2 | 0 | 2 | +2 | 1 |
| python-rotate-left | 1 | 12 | 4 | 7 | 0 | 7 | 1 | 0 | 0 | 0 | +0 | 3 |
| python-smallest-missing-positive | 1 | 24 | 10 | 4 | 1 | 3 | 10 | 1 | 0 | 1 | +1 | 2 |
| python-swap-pairs | 1 | 48 | 18 | 20 | 2 | 18 | 10 | 2 | 0 | 2 | +2 | 1 |
| java-chunk-sums | 2 | 36 | 22 | 4 | 1 | 3 | 10 | 1 | 1 | 2 | +1 | 1 |
| java-count-distinct | 2 | 12 | 10 | 2 | 2 | 0 | 0 | 2 | 0 | 2 | +2 | 1 |
| java-max-adjacent-diff | 2 | 36 | 22 | 7 | 2 | 5 | 7 | 2 | 1 | 3 | +2 | 0 |
| java-second-largest | 2 | 36 | 10 | 6 | 0 | 6 | 20 | 0 | 1 | 1 | +0 | 2 |
| java-unique-only | 2 | 12 | 8 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-chunk-sums | 2 | 12 | 6 | 1 | 0 | 1 | 5 | 0 | 0 | 0 | +0 | 3 |
| python-count-distinct | 2 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| python-max-adjacent-diff | 2 | 12 | 8 | 1 | 0 | 1 | 3 | 0 | 0 | 0 | +0 | 3 |
| python-second-largest | 2 | 12 | 2 | 1 | 1 | 0 | 9 | 1 | 0 | 1 | +1 | 2 |
| python-unique-only | 2 | 12 | 4 | 5 | 4 | 1 | 3 | 2 | 1 | 3 | +2 | 0 |
| java-insert-position | 3 | 24 | 12 | 7 | 1 | 6 | 5 | 1 | 0 | 1 | +1 | 2 |
| java-most-frequent | 3 | 60 | 16 | 12 | 1 | 11 | 32 | 1 | 1 | 2 | +1 | 1 |
| java-remove-value | 3 | 24 | 12 | 6 | 2 | 4 | 6 | 1 | 0 | 1 | +1 | 2 |
| java-running-sum | 3 | 12 | 8 | 1 | 0 | 1 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-sum-evens | 3 | 12 | 6 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | +0 | 3 |
| python-insert-position | 3 | 48 | 20 | 17 | 3 | 14 | 11 | 3 | 0 | 3 | +3 | 0 |
| python-most-frequent | 3 | 36 | 8 | 8 | 1 | 7 | 20 | 1 | 2 | 3 | +1 | 0 |
| python-remove-value | 3 | 12 | 4 | 2 | 1 | 1 | 6 | 1 | 0 | 1 | +1 | 2 |
| python-running-sum | 3 | 12 | 8 | 1 | 1 | 0 | 3 | 1 | 0 | 1 | +1 | 2 |
| python-sum-evens | 3 | 12 | 6 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | +0 | 3 |
| java-collapse-runs | 4 | 12 | 2 | 4 | 0 | 4 | 6 | 0 | 0 | 0 | +0 | 3 |
| java-dedupe-first-occurrence | 4 | 12 | 10 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | +0 | 3 |
| java-is-sorted | 4 | 48 | 34 | 8 | 1 | 7 | 6 | 1 | 0 | 1 | +1 | 2 |
| java-prefix-max | 4 | 12 | 6 | 2 | 0 | 2 | 4 | 0 | 0 | 0 | +0 | 3 |
| java-two-sum-indices | 4 | 12 | 6 | 1 | 0 | 1 | 5 | 0 | 0 | 0 | +0 | 3 |
| python-collapse-runs | 4 | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | +0 | 3 |
| python-dedupe-first-occurrence | 4 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| python-is-sorted | 4 | 12 | 8 | 4 | 2 | 2 | 0 | 2 | 1 | 3 | +2 | 0 |
| python-prefix-max | 4 | 24 | 8 | 8 | 1 | 7 | 8 | 1 | 0 | 1 | +1 | 2 |
| python-two-sum-indices | 4 | 24 | 14 | 4 | 0 | 4 | 6 | 0 | 0 | 0 | +0 | 3 |

읽는 법: '1차 통과'가 실행 수와 같으면 처음부터 다 맞혀 자료가 생기지 않는 과제입니다. '공개 오답'은 있는데 '바로 다음 시도에 전체 통과'가 0이면 틀리기는 하지만 고치지 못하는 과제입니다. '서로 다른 쌍'보다 순증이 적으면 기존 사례와 겹쳤거나 과제당 상한에 걸린 것입니다. '바로 다음 시도에 전체 통과'에는 guided·diagnose 흐름처럼 추출 기준에서 빠지는 실행도 들어 있습니다.

## 쓰지 않은 수정 (누적, 이유별)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 61
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 60
- 직전 시도 기록 없음: 6
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 41
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 96
- 직전 시도가 틀린 값이 아님: OPERATION_BLOCKED: 21

## 다음 배치

없음(수집 종료).

## 최종 판정

집계 스크립트 판정은 기준 충족입니다. 집계 결과에 따라 수집을 종료했습니다. 누적 사례 44개, 문제 18개, 묶음별 학습 가능 사례 [34, 39, 32, 32, 39].

### data-check-2 출력

~~~text
{"cases": 44, "enough": true, "lacking": [], "out": "experiments/eleventh-collect/data-check-2"}
~~~

## 원본 대조

최종 cases.jsonl에서 출처가 이번 수집 배치인 사례를 파일 순서대로 놓고 처음·가운데·마지막을 골랐습니다. 본문은 추출기가 제거하는 끝 줄바꿈을 동일하게 처리해 텍스트와 SHA-256을 모두 대조했습니다.

### 919b185fcebd · java-count-distinct

experiments/eleventh-collect/batch-5/coding-runs/20261207T200856Z-java-count-distinct-14b6c1 · 시도 1 TESTS_FAILED → 2 PASSED. 동일 실행·연속 시도, 오답·통과 본문, 공개 반례 3개 모두 일치.

~~~text
오답 SHA-256 c4d9b707e62e74ad477b412b0b54faf2e2c4125d7bba6cd6f5176412380ae8d9
통과 SHA-256 653938fa32de2b51ca07f12de80d76a0642f07505c79061466fe51047502c744
[
  {
    "name": "공개 2",
    "input": "[5]",
    "expected": "1",
    "actual": "0"
  },
  {
    "name": "공개 3",
    "input": "[1, 1, 1]",
    "expected": "1",
    "actual": "0"
  },
  {
    "name": "공개 4",
    "input": "[1, 2, 3]",
    "expected": "3",
    "actual": "0"
  }
]
~~~

### 1611b946c529 · python-insert-position

experiments/eleventh-collect/batch-6/coding-runs/20261207T204619Z-python-insert-position-3b2fb4 · 시도 1 TESTS_FAILED → 2 PASSED. 동일 실행·연속 시도, 오답·통과 본문, 공개 반례 3개 모두 일치.

~~~text
오답 SHA-256 28130f27db1a1e889b8de831af78a826b5ca3f46cf600e6ef403a2b0e3d86907
통과 SHA-256 47420e947df23f44256490aff2c8a34a1aca13439bbf818ffbe7416702ea84c9
[
  {
    "name": "공개 3",
    "input": "[1, 3, 5] | 3",
    "expected": "1",
    "actual": "0"
  },
  {
    "name": "공개 4",
    "input": "[1, 3, 5] | 4",
    "expected": "2",
    "actual": "0"
  },
  {
    "name": "공개 5",
    "input": "[1, 3, 5] | 9",
    "expected": "3",
    "actual": "0"
  }
]
~~~

### a04cf5435635 · python-swap-pairs

experiments/eleventh-collect/batch-6/coding-runs/20261207T203701Z-python-swap-pairs-666d9e · 시도 1 TESTS_FAILED → 2 PASSED. 동일 실행·연속 시도, 오답·통과 본문, 공개 반례 1개 모두 일치.

~~~text
오답 SHA-256 6533e2dd18c52dda2229765731b3c507084289d88078500620a870fc64486c66
통과 SHA-256 e5fb8e12b97d08e0a18fa0559e650f50c6fb59f713b1355b34be06ce3efc1b66
[
  {
    "name": "공개 4",
    "input": "[1, 2, 3]",
    "expected": "[2, 1, 3]",
    "actual": "[1, 2, 3]"
  }
]
~~~

## 실행 오류·경고 및 판정 이미지 ID

실행 오류·환경 오류 0건. 수집 명령 로그에 별도 경고 없음.

### batch-5 · 중복 제거한 Docker 이미지 ID 336개

~~~text
sha256:02228cb511e7b9d4c84e86059e0d9cab9677c51e55548723932cf5637e7ff2e5
sha256:027471f808db0243ec9d730e4e25f7638118b5584facd4ac367a72710ea11cbf
sha256:02850de2d3c015fb3bae61c462f2f26b4d401245d71989a1a1ff325f04fe425b
sha256:02c0d62ae11786c6c0b846a9ace27826c7d2af2d4630a5e4e3f6398ff2f2925d
sha256:03e8d317f806c9bb340e39e71e11e22cd8ae5d9ace428e5109736d33e9f5d1ad
sha256:043db6acfd61bd504ba2f991c0c9230431e429beb2b91184e9133802b7273b62
sha256:04dfab67459da0db5acf5118f2f1db79760821055f1f2e2b3c0570f6cb1a37c1
sha256:073c89b12894e514c19414feedcc578be4213482e24edb2fd3a685ceb1211e2f
sha256:0a4972db680cdd05c9725c01554eb289007dd1ca42399a579026cc52d87df78c
sha256:0a9e9e46122d8a4a26633847ac296d32d09874553d378d5f47e62113b9e713d9
sha256:0bb2ce93fbb47664bcf945e31f5847f4b2cec122ba19c0cc333d3a5ab9446d3c
sha256:0bb49c99155999551a57ed9a48b0448f36989503f77b088ee6a067aad549fbda
sha256:0bba048dfbb905c9f7e1746116a715d596e34f4bb4d659ec2e1f248c459c263d
sha256:0bbe3c8631694779ce9f4f09b148695f522a24ab9ffafbddd4901b8c37d5a2dd
sha256:0bc494806195ade6a00eeb33e020099ec5d9fc6c6441f8f03e40ca9859562e8f
sha256:0beb521297cd1cd514c1284498ac2d4e6ada121f0f1320123448e9be806f264d
sha256:0d92b34020b51cd2d717bfe1cff5fe790c987062f1560b7cab148441dc7afbf5
sha256:0fa904aa8e458c981690400df0e41f097794428062a314e8fd8c93e4541616c5
sha256:100595bfa198dc563442e727df3e41f8b12143ad97472b37127454b9fd1ca75e
sha256:1074a76cadf46a3d070621a563346e51d8703d2a2b92022b65260ea9d63a6b84
sha256:1276c6faaa3478e1595d36c3997585ca42b0f5cfe5fb8ffe2a30d9f4bc68379f
sha256:1488e7a356fc774b23bf8f2d92325fd3e9ad8dd96ff90d8503b819b3f4806bb3
sha256:15452d98454df736cd92a157a79fe3adab8f4cd0ae120261b20294454fe01e8c
sha256:161017c0aaf3c299a8f14afeae255f535e4fb0c2fb3fe74c297da1ef82dffdcd
sha256:17bdaf5ddb9d12e43d22b373f14ef4ecf4018e783297b16108781121b2f377f5
sha256:1892fa9a98abec52a42e5649172e1a71262e28365fef5e929c39af2590d04601
sha256:1929bab6aa3004b9fe623fd1052e7a15bf5bfea0ef62697f32744d037a51f79c
sha256:193cc442d8b638cc47f1cfa33a1b0b3def0225a9171c7f2b96f7af47ac1f9a21
sha256:1967216f2de06287cc0828eada671c3d7f0e2d110705704b33a7c4c2a4c731ac
sha256:19e6e40c0e510574382e5871f79850e76abe80ecaa732aab3a0b47c02c38e01c
sha256:1adc2530faeef9113300638dbe79c9f362378c4001e1171d80e7159e053fea9c
sha256:1b37d0f5c96b7503c9044aa279471a74b7037373e3a525985d46d7c2b9b85eae
sha256:1b4f18a2638bbc6d3cbde530b0ba0e3b594571eb5e642822ae6892b2d7b5f967
sha256:1bc36a5c925e60c878fd60072891d96c84d9fe509e6e4e34b1f7dadfae424d64
sha256:1cc037030c4a7c3d32455efd5f93ecdfce4de63f167f03f191f64291fbee47c3
sha256:1d68b64d475ebb5435450b6df4add924c90177ca1b422a3dca4c571b0d313558
sha256:1d84167a22165d03edc623c42a5568b724b3013e5785ff3985f6d51cb3412eb6
sha256:1dbb10dcdf8ce7d57f782e942e19148a4d9c2fd6c40686000895364373f574a5
sha256:1e2ca86ac516ee2fab7bec841289918bb9763e828d2fc5bc371f7a42555b4ce5
sha256:1e36ed3d32a702ccb90c8b4342b7faf5180671745e070eaefa7221ae8def7414
sha256:1e513150ff13da0e655ed107099ea16b905098be8813719181d8fa9360a259ce
sha256:1e92c7bf6de62ee49e8e5657586542d2f7385d9e4ac3134d450f0ee5b7f426c5
sha256:1f05c5d1afe2a2a67a62fb8298c2cfa9886e71a46520dc4e80612dd3dfaa6701
sha256:1fbdec4aa1e01ba1f214290d9d4f2d9db877c64dc581abcb84fc70d6b64958ab
sha256:2015a15be3a14b0198f896a5db72dd03e4edfad3422b051879de07def13bf4f2
sha256:202d715a6dd1fb59c28446a9992c43aa2d6a9a06d1bad729654ee6ade42daa5a
sha256:20901d4139ec07861bf304af83fe91f453ec008887d146f0a7556a036f29e45b
sha256:21b00f0bfbf17e0049f5e8ef5516d2dd59e61296f9d6d3707e3f0647936d23eb
sha256:21b49287b19faf124296eb257fdad183b5223b24e520e6e40015712a10a99d02
sha256:224676f7b9d7190b9b7274b140e973d51dfeb44592954866631686bc77f6a5a3
sha256:22473fd644584b8cb25aef4cbad3f26c4abfaee2115a3712370159ac073b0f35
sha256:226c3a509ec9ffce50c674669dd0a8c3c382f2c6f93150e655f68fab54f4f121
sha256:2326af7dbd515fb307c3237c0c6ec09943ebf3caa1a277d5f3309c8e9742fb29
sha256:23be25f0d9802d222b3cd2562bc382d3454377f84a732c94f35a594623f2af56
sha256:23e2e57587a2c8f9566b16183375fab7963f61a068bba4396ae54d38c8b4d585
sha256:2466295bbceda9e77d433d3a396bdda1de0bdb7ec7b689078a25ea326dd63f79
sha256:252e0760901833d0f6e1086a04e3b96926f6280e8f2b8fa33df0b38698548e08
sha256:25a9ac04a58f386811beb9d0c98f62abcea7b5cee40d1ba3c900bfc49142be11
sha256:25ea398735bb6ab04899638983d2824895ff2d04de385eed27dae7bad564b434
sha256:26724d8d56233e17e1b3f52f655117926636def820b0bde6f385d201178d2d83
sha256:26a7f3981354c7402614967c167568a3f8b68f6bba096df7abb2537d797479db
sha256:28a44790b1904c86aa316b4902304022f141fa45fde1284bb3fb96db660dc7b3
sha256:2a0399d84ccef19ec5c5a2c0ed756de01df36ef974bb789ad18769d9b1def7c1
sha256:2a183419b63c338e71cdba733db50565f8d7798daf419391a5ed7175cafea086
sha256:2a669911bc1f5f4a2e9a54979fd69e1d2e1f5d03675aae73f68d1c6404a9b9e0
sha256:2b5b9f635ab6869ca379797e7e9e4864d36369db62d8fb519ae1130bf0c563bc
sha256:2c3141b483b45df697196e178a08dbca91e3e66e2b9265bf6ade2c99273d9c33
sha256:2e1d27ab1cc8b81426ea42e73062eb3a5b884ad749d31ddf4121bb02bc982a84
sha256:2e1ed13cfc60211f5add8359d2b4d6731025c66b980ddb6c249b317a8684780d
sha256:2ece5a4589ad9d3f13433db2773a769baaa8e20b81dedcb6ed13a6a9f9eacee7
sha256:2ed19170033ab2a3a085285f611f9e3097beadba03837ad343550e7c21c0386a
sha256:303add5a271e20218edcff0ca79a8af1a352c1c8542a1ca5c62ce5f5ba1f5b73
sha256:315e4b2f1327a2c5aed3eb92f8ecea19853f032756be0f3fa024d2fdf67a1dbc
sha256:322b187dfeb49f915eb1cae01f22e0661410b609bd7c71f1e84eb2b7e5101175
sha256:32d9fdfc515c0bd7306908a75f17680f67269facb01117a5b0134fd8c1852477
sha256:34b9c7f7285c3eef2d68209d961951b551d31a361f78b55258ec3f134ff7442f
sha256:358016b3abca4eccd63f01110aa11b55ca538b6fb766d547d7ffce2d00d2b1fc
sha256:37159d8cd07dbe61f5364a0a6d1c54aea57ff388787b7e17fe35288e48f3de05
sha256:375c5b84dc4f70a74ce78134d83975146161d3d0fa231363763ed87d8bcdb1ea
sha256:39bfceeb44a88c331e41010632833f8f4865d988dc66b72ea01f7dd832c2e621
sha256:3a6f81ecd3ecad44462d50298f0052ff2ae0659b05c5c12b815ec71b274fbd9f
sha256:3a7b355dc6ebe4cfe088f5711d7cf013b74091cc7a89afa838502cf134f3c581
sha256:3d6a8721eaed13998e0f6ce28bfbddfdf77aa2ad54a88f07a1b4cb004475b3c6
sha256:3e6077c9ea0c3162bfcedfe9febdaca0673dce03543231498f0000f5daf4c777
sha256:3ef7efb5bb53259dd320151c511e128e2fbd18b59183ae971465a2c8a66f3286
sha256:3f37963988e67f0c3339bca3a1b8b1ffe28624587720e2137d99424129faa0ab
sha256:408c190f24f2639eaac8a19bf00451da9327724bb38a28edd61e0ea56baf58b3
sha256:40ac2114d431a8874a4e35ec263b994723846a5ff5ffbb0c8e412dd53370ce91
sha256:41617a95321ff1784ec400db53eb60f71290b050a61aaae5f18f0d1a70700057
sha256:421f59eb3eb839525b94a56513e1c663d9db0aaf29695dd1de98951a3f47732a
sha256:43deae3c11844ed3cb7ab38c30f55edede8c080fabd50c4081873461f442be50
sha256:43dfa0fe220fcd3850b76bad1b8f39dfbe9a5c4b2fa7b02fe0920c833d1117c4
sha256:49440a78d0eb9fa3b069f33c17015f46f82633972326ab977b159a8007fd1fd1
sha256:4988c112bae36f1f46cc66e2e2ce94c2f0006083c52d787d18a558f87903e136
sha256:4b031e85251dc6b70ce257832963e69773eb52265a8c32ebaf6657326b57f052
sha256:4bdb0ab06b618a70d6cc3af3506e2b72d22ff134d52f7ae763c5aa7d82e8d14e
sha256:4c8450b842ac56222d664f7203b533d7b4c40e52ddf0e0a4f15f0ddb247814b8
sha256:4cb12a28ba93c0ebfcbde7e8d0f8a908aee6aad7b2aaeb6a0be05f42b684c110
sha256:4df6f2debf62916485eebea902f7768fcc1b02760b438adb1b20a49aa7c3a801
sha256:4e4bb5ff21e6251c51cbf2e703d8401642b5f5d5f18c392c03e23ae5d9319f85
sha256:5106ea8e2e7f42fa12bae63e919575e320ee7678261488e64df677ea208af555
sha256:511e4f56b5bb408fcc84ab4025b341fb8f0012f7e154bff9c38f1dcbadf50dea
sha256:526c83952c838294950e74a1bfaaa37ce8ba4d80cda351a0787fb6e18fff7979
sha256:530bf3562d1f6a2b0ca3b9d8739671c9cccf8a0d9505fca4b651e1b8c95be82b
sha256:542605206f9d156589c02f4d48780172c6e73cc9275c5141373e9d96642d7e41
sha256:5539f7037258e545c00a7be10bd9064057eb2ce9bde9bdb00d1276c9d0564dd4
sha256:55a354f1214b45b088dddda8dc6562e930ec9c7c75d05afbae296daecb5842fa
sha256:563df4a6e8a8f297e87e0680eeb25519f1c34cd4ebeee75aa8dc50bd279dbe83
sha256:56cbef1ce46cbf6c122b8e742d27f8133d929d31fd1705f4acc9e291a70b5f6c
sha256:5735e26a81cae89b666bbb7b127bd47d04db4f38ea9f24cab8b996803c607100
sha256:58be89991263ebcceab0347f61b6a609e8e60f281bfe287aa4fbc4de611aebf3
sha256:5a1d991b171f11df44304560c1931c470325907270be8d308e5fb7ee05bf6691
sha256:5b02e93e80609cd21c959a45cb013cc4dc617fbbeee8256080f3aabc0f282498
sha256:5b06eeec14e21c6bb09b3ebb8556957691eee198cb6c6572fd6bcbfb5e247448
sha256:5b5f0f491d939d371069b2153ea5db5020bd7c1a7a58be30e08e068d40de72a8
sha256:5b7076ffcb13d8f6d8685f599d37bad0bd5a12bc82be3c4ae1116efda8482101
sha256:5c0baef4056229a273d5e7573fa6802a602192ed8f93d18d69d77290a751bdf7
sha256:5c90737a0aba29cef6ad5ba77d9831a4fde52da4aefedba2c12b3adecd1b2995
sha256:5d89f68dbba3b05f32d7d53e2cc314738412dfaff9b9b843ab8efac0a1f87798
sha256:5e617e12996117685ba7f7c2e4b64c25c916f34bb7a94b451da05dc2667414a2
sha256:5f49ab74b91d2b09ce0b785f314e2b7d95233b9dcd46efe22d375a10ad08e290
sha256:60e94e51eb8184472a7e4e3df09e5043c72fe0ed43494f3e5a07876804946f40
sha256:6116240d7ad1632645e767c39b145eb7e66642cea4012c35401d361966ad939b
sha256:61e7d07a1b41fe7556a4cf1b10fbeb2624d5bf28009504b12c046bc39bce2cb8
sha256:6236d039cb0377a57a999db5dbf5d5ba057ded7eff95ba34e4926a68cc51d354
sha256:6268c5fc76c7b3f6d0679659c3a6a9a645a01f158e4d0f615badd43297f2dc25
sha256:6279aaf7d0699bdb8734f3bd42b4cd8aa83cf15d4aea019c29a04f5a190c0ff5
sha256:634311a42ce749fa7af7cbf7f984c03ac81d67bf51e7bb97a141cbd5c6da2036
sha256:63623ab638d18efbfcc764e326320d65867991a58e16e354a78fe599116d0c20
sha256:63b15c12b826733a4b919e496083f0444840761b6e0db82b63d2da5ab22008f1
sha256:63c4517a91275784a11388d1068c8f3c41011e5548209181b90f407884ceb2fd
sha256:63f8c534e477315b87874c49f248ecbbaa4ab4f7176b844dcebd17b64c12a26b
sha256:65a3b243740c76d958c3408d20d73cc2675fe391fc81b472956d3b890217b79c
sha256:665d5e5141bd1be7d85f5510fb13b00abd9d782c853ecf82d6eec5c2efcd1faa
sha256:6693a4976d700d47a21ef347e5ffb2c3f8867772cc5e184808c4825c3bc2bd69
sha256:66c62a7a311c2b2659579e2b39f898ecfcd7f13370a186fb89ce2cdb412c5b09
sha256:6788a1261b2c1543fdea7453b98f98ec3ec22e414d151d23c6d16079afe92a1d
sha256:6908af1c842303a18e52b16a49d1a9da089611e2f9b7e9700bfd00d80d867765
sha256:6accf7fe4f95e35177a4160f2551b2a569b496a103a49992223f297b7e4be612
sha256:6b2dc6ec01c5f253dfd30d677c877629e52d9ebf6fe4813215c2c956c5ba54f0
sha256:6b4694f155cd1c203beb9743f5c1a6832a7b87258abdc142d1889783923d953f
sha256:6b62047e14468885dd6ee98c2aa3434de8152600a82457f7bfcf8c9897a31982
sha256:6b6f01768d21f2e217dbf120cb8a16c49873d0fbb0418b2ac2a2a0193cd71467
sha256:6c4f07fdddc614bc9fee9194dc18a9d7c7d8b5348bf970a02c18012c6cb49e4c
sha256:6cc93370e6495783d0dcf38292e2e70ff629dce3cf3802dec094a4b0f435d128
sha256:6d0459fec64bc515b4ed3f4810f3efbe068dc71b97f1d1cdc527d20dc47e689b
sha256:6e3b536ab1b035485e68f48057a9071b38ec164d331db0f48af6680f9400cdea
sha256:6fcbe67f35c84b6ce27d8157105d7b04ce2cdea8a72861031c11e39a647fa4c7
sha256:71ceeabe38ce7e5a57deaa79f266bbcc9b1112a39ce4cd573b2a76238c4fc958
sha256:73fd0ab7e7d2c6439c99ba059b1872a5c0273404b3010b1faf7397a4998be9f4
sha256:742590a91413932ee5b1b819f9bffb47d0beb411b72a077916b7409d95dc0ef5
sha256:75cb6712d8eadb8bf75f5490962c0a673fc6d319c1d5d84d1f9c5dce31505fb1
sha256:75e090e904302a38458865716f58da182b04d1cd19f35ea1cd2569d97894eeb6
sha256:76212af88abdf1e1f2c80e1279a40f44f70d098060aa65e450a60a56fb698df5
sha256:768418a15759d4cef5460a45b90928b030e146f1563cc7151cf3b7e76324031d
sha256:76da5b47008855916ceebfac59276839e9a9efe27f50fab8a12da0ef6f8634c1
sha256:76e9592d85622bb54f74d259d0e8659776a66d448b79fd8fa870d62ed69f5343
sha256:7937495a1d2605de28efe4eb994de8daecb432cfea1e1399b2dde1829046a0b0
sha256:7bd4cc7cac4e8026d6db23a6f46dfc58e9834034e8b01a5e42ac4e5f7abb7b78
sha256:7fb3a4e26a146b2d7dba210ed297b9de418d5415e8cf2058d5ec16b1c7bb8758
sha256:802801aee7ae5c7a407a5738040c9215b77f47695fecfd8cd1180554202ea33b
sha256:803aef3a4abc1ebfbb5182ab5d6bed0727c2e030f7089d34ebaa56f61abd782c
sha256:80ff4371bf611e92a8f5120b31818d455d1c889e11a3843b9c6b0fba758c4c79
sha256:8230486faf46107eaa2c868294e9a3c94b7f623d9d8346fbe642f1416dc36f01
sha256:828c5ffd82ed5b2e89279e015e8161cbaaec5eb91a97c59715dbb5192c8c522e
sha256:82e83572726cd546a579538f55e3a9c98bf84a11afea36d249041e379df4dc59
sha256:845a00df26741a309471609117264a100296adc38a3019f7a1ce3e8efeaeeb4f
sha256:8470b526e0552e90ae67804b44371fd8c1c0b2b02643224b85ecc450a3fdbd14
sha256:8850e600f1efff3846455757db56b073210070d4fabdab4b20bed2620caa8fda
sha256:88b89ce6caa0dbbb4721baa98a39eeb0d7cd2ac2adc6d8b7c97cd83ff3846feb
sha256:8903783ee34a27f559b9b94daba429134fb454a99ed8aadfcec4dfc11dcc5224
sha256:8907e1564dfacad980bd0a13b501339109d98a8b5b8305e63c5a3151fb3abe99
sha256:89532847323cacdf66c11b1240747db03307921775165f33c6f953b14bf6020c
sha256:8b89aeb85f30427c525e772c9cac3408a72e644fe64256b9b39e68f81a0918c5
sha256:8d8a1f90234cc9c47dadae093725bba49e8cfdc8cf9062e0c98c7196190d24c4
sha256:8ec95992d8a39e4a465d2de0c1998b45ce51e770efbda5148624355d9d39f28d
sha256:8f260ee4d34d327e37f349402d31ea4c8519158211f9451c69eb7a548d1e61be
sha256:8feed75173abaa248602375f9f88f1288f73a78e4c9741a78dbcbcd1c3fcc9f1
sha256:8ffd8a83db3db0553268adcf6466a48054a9146b71a29620e23bc5bb0a195685
sha256:9031a4843171def9ebcd9b0b362588452c5743ec44ca79531fea6e3f703a25b1
sha256:9065349b257ad17ce643b5eb59429fe9ae1dd9e7024d063fcf29510bde12f59b
sha256:915c79920a9ca9e63613c5df3bccf911aeeec2b14ef0ab29f549b6c9565c0e3f
sha256:91d76cda2eddac0d06cbf1bfdd27b3c2f34075e62dc90f3fb42c406f94369899
sha256:93671faf63fc88b0d2e4f20894a6c7cf99524298b01385ea9347d6a0255128a3
sha256:950dfa6813e5a43f330558f965cdfd5d0f8cf013ab95d019bf99f8fc12b21d74
sha256:95f0c4b289a8fea5394630fdcf24312e6688aee1939d4417c8b6f737451fbf3a
sha256:9631a53c650242a4af7b24a6c192393e85654bfa97c2fd1a1e6d9fca8d503a2f
sha256:96b24596348dc009b5f92709006e1ff284c8f78fede3fd1c5144be842a3269d6
sha256:9762d49be9bfdf8070b6db607d2ed205c920bd3604e3ee08c6834730fe2bd75e
sha256:978e49629c2fae88658dfe9e69fb7e4fe0860e9cd033e51878076a7a184e75ec
sha256:97910e13f2efdf9d1e49156c464e1a35a238a800ab35c07c87d0f5c39e548f3d
sha256:993fab0eef0df6bb798da6d5f8b0b7de0451335af3bbc000c35835a71ccac38a
sha256:9c1589258226b1eaf76c45add6111ca1fc5e91c2dcd31a974a66efe8c07d921c
sha256:9c25825d6288cbf55fd705886f4804c0ef090e3821804a84776c8af99049e303
sha256:9c69065f02347a27cc8ef8b2959a19ce39fe03bfba100954780fb428c9bddee1
sha256:9c6f4db0f4f92c5f82e76d4531bbbd0ed403b97e360879042ec67f6de6977227
sha256:9d5e6756e798cb4508ad579e799687e2ab87a37c31af2838f9868bf03352b710
sha256:9e34956544870e24a4c0072be1608e3bdacccfb0eaab66e68aebd8d4aa9b6f81
sha256:9e4ef96caf58f26d91e46756618fdc4cdf921505a651258f6d5ac9fa48efc8ea
sha256:9e9d27b6e84571662a1a484089207c050560574608bbe6cdc9d77afa92ff9a31
sha256:9f1c220f00a91bdbb9c77dbb0780ae57f1304067e1742ecb8b39fc588d5661ce
sha256:9f455c9f2e994bcc9666669c34dbd0b6210cef217e7d5e771b29fe51fe38434d
sha256:9fb5c6ebaecb5d1b21ff7d04742c1b62a6b2ccf314e7df18b46ea198f846d0cd
sha256:9fd9d60533561900129d0f2fdb4cef2d4340389abb82b626bce9e81888283b9b
sha256:a0869bec4e9a30e0df44f5b8661c96030bde1960a682e246bcb5db90f843502a
sha256:a1f5d0fc5ed9e8fdd4e3008c7ca16be9a0ac9bc8b6c5a082ad84a2b9c41e1b9e
sha256:a258fe095f9295b82522ee6dcaef4f02a8018cf0a6c872b2b59c9c03e7930969
sha256:a25c1abfdb306c6de2dd00ca72b0bc2a2d7ef4422563f594762a6a2c8bc7aa06
sha256:a264089836229736f709f53befc9dfafd99ffa7f56dce5255499fe35a24a00de
sha256:a2c8e4f3a845c5050355a37c9cf0a11d125184cb295ad5af90bdbc4c56bda7aa
sha256:a2eaf9bc9ada508de65a760e56891365857094b58952f6462ca6a1e278be842b
sha256:a2f50b5985f0657ce1efa944e40a1f02082bad2754c9b38b0d5241acb77f1473
sha256:a376cdbe99afec4581c428241d100a7569a388913c8e6d4b59d3494cbd20b991
sha256:a3d32433294a21cbf08c59fbe765597a36b00f40e8a06fcb8fa2d059445f0dd7
sha256:a4b480cd6edd9fff135ae5d20a09c9768ff5d5f5970128d866a01745d13a8de3
sha256:a564df91798ba683856c4f0813df1b29ab2f66275b0321ac54c3d955a3486137
sha256:a59c52e9a9021f4b6a4278d809b59653198a0a1389ebf329328d9603dcf8fa19
sha256:a7113c50781378d1b2c54c7e7b48e0f4a0771fec3f8a62f41d32722a77196310
sha256:a752239bfd6f9223f184d563406656d2ae436d87ee6f268b335fbfc647668eb7
sha256:a7d899caa5de0dbeaae33289789310c7ffe47255b484d14c9e415492665a3c29
sha256:a914c0418ce224afec49b8434e5124267eeb0712831bacadf96244be4f289ea3
sha256:ab3de1e041dce222a3ba8a571219a23f5cd7fdfd23f443d6a3f406d7395a2eb4
sha256:ab6f46489137fc3aec6c979783f2c8a89557c7a0836d4beb842e7ca84673b499
sha256:ab9bf07527c33e5626f6f3c24e1d6f276e70b3cf0916a4b3ba48d31c863c84a3
sha256:abee590d724d24f03ef335af0e462ba6b6bc344df8b45877a456b3922ff197ac
sha256:ac99b6b453eac4768c21f37ffa234977f460b044a6f926ce1e19a0c8e29461f9
sha256:acee51b1b410b152bfea57147255a3498235fa604cb5685c8976b524ee3b38d4
sha256:ad7898bde08b7b173249f696f7d5f9d16b7897ff20f576cb7f94f1160c425191
sha256:ad97ad30f5acd868a7a442b7c2c562dbfe1d7dc5e9f538089caea32a92a0f40b
sha256:ae8f0f065d0e88661571a2699e83ed30344b250a64ada8da6c904c307964949e
sha256:af7b17626e62121f53ec221b988fef02f808f8b20b08c778eb1aaf8c73fde72e
sha256:aff41358f1e178940eaa40f1135c1ce655ef3a10d552c8ec59d84f225ed5956f
sha256:b01b6253a5bc4fc72de4ad229422462e1d7c1c940043b8e8d6d24a27e20b031c
sha256:b13796270b043133275fd602204040f0d67918f39f37769acdb3b50f5e9abab7
sha256:b1ae3c014a1e2b258b572df971ef4b807a98ec511c5f4fb28d914bc076170436
sha256:b3149711827fdd6effab94daced5173f77b9fe383cdb06146f54c645f804c561
sha256:b33b43e93f4c83c6ef047f8450b3b86b3853b8b5976542894c7c5813196d5e19
sha256:b35b43356f02557c51c5916e1dab116f4199eff36bd6e5e1ddf7bac983a1243e
sha256:b369767ff44a03e27f3c9e9728599d9d308390f6c8bc1c2a2d6a286b1854d778
sha256:b3fa87bd315adf724ff0f47916e808ff4aa1bde3d1021e1df2c696a4480c16e2
sha256:b5ab680b794d8bfc235919ba1d1e03f235acd211bb00d65691624e4869a750b2
sha256:b7cdcb2b04ea8d9ec329438c23658849b175fa58d30acf0e06587611d6aa22b1
sha256:b855e24e7980e6ba5cd810ac0c11361ad7f7bfad6f36d1b2566391343a981a21
sha256:ba2669bc8a725a08cb909586959f7fbbb917f121b3e96ac6bdde9f888dc54899
sha256:ba40ae2a1c4f678ebf2e43bbb0e3e8821b0cb23caea0bea5c53f7474a3ba4c79
sha256:ba74049be72ece43c9362ed03c0e18a93f8e8f12cc1d01dd6f8908d8138aa3a2
sha256:bb2dce1628d58af052f3cf5f8592e7cad3e51f434d742e9e89b8ba45f17a458c
sha256:bbebe6b0846253417b88652d16aef4990f41f186852618a7e0205240b40018ac
sha256:bdca7336900fa7fd32f4cb0c986cf0a98345835e176d100fac380fa1677bc275
sha256:bdd22eaf2c99d9fe901de2c7d3025571b6ccdd7b7ac9b7bee555afdb6e3b5e34
sha256:beb91cdf6b94f0eda3cdb2f316d6321dfb484ea6208e67f58b2221a213e7d016
sha256:bf868691356e655ad9a9155f951726f3b704621d36bc400f992dd47d18adebe9
sha256:c0c07c9e54e6edda4105e24d8b5225ca8effe1b11b5f65f96952bda6454aaef7
sha256:c0cd4f617dc84870e974fd6736f1a4ab2b60b090bf23497d436fa58e7a936848
sha256:c19fd56e13a8c4cabb51d997c51b7cf14b440defd186457229e675e542362203
sha256:c1bad634029cfce47f23b86b7a08076f7cb5939572a8c9718888ffa5ecb1ad37
sha256:c1bf193c3c112e2272681109d391281a46b53c4f787b659620daa87a4eaacbfa
sha256:c23af738c6f287a7a6cfaffbf55661ffdfdfefeb4050f3d29a0392bbfc0b0c6a
sha256:c27994dc90e604464aef472ee478fc4c34a29a7757fc7aa0e7ef18c94b3d6120
sha256:c28c978362fd52cc67d97b7e2c66aad6374da2472eb291da39fd3a2c54e10bc7
sha256:c4bf8aee851129d42f4e8e12a437acc213dc0ac712688b7c8e0cc44a58270746
sha256:c5cb49d8b8a64e4bfcbe16b690d7dc1a7601ac798fb1a47c5eb3ce2d65e3c4ac
sha256:c7f9ff939ebd68abf0f15920c6ae5f6b1a9d3ac4c404156a353e8a51c6191b34
sha256:c8a7bd34adeddf97dc0f88f467c54522ad3f9f61b8004b39c511b67cc9de451f
sha256:c9179fc51582697b585178c669a905fff365a84c75e7b369b7a3c7697db15556
sha256:c936ca23c57fecc19f585b9ff3c3b5b0ed7206033e4da06b35aa5a04524f1215
sha256:ca179ff016a9552c05d3aab662aa15afa0cece88e9e3d9fdcdd40c9f7d62e2a8
sha256:cc0df56bd51952e4e68e51a5e2c239c31fd352eefa30fe529c25efe4aa47206b
sha256:cc9e09981d05b4e18a456f755f505da70f9a1c5386ba633f438fadfd329ddc6d
sha256:ccde1bafcc1b89f89f0af18bb252bc4b76a6f6d5e8dcf2a1f2cad69cb2689c2a
sha256:cd0834c43692a65432e71a9490c0b67139ef7e1bad835a31b7353f9893dacf21
sha256:ce0f10668826f8512e83923ac46ecce5de6e9a55c246caa48fd063221a2aca04
sha256:ce616116a9aaa4f3f7c7577a7f1b99d043eb914d404bb21ebd41adfdae6ce553
sha256:cfd7c2670aa78ee3314da461269c4cd347f51fc78ece8e8927505d847a3fea41
sha256:d0cbcc3a792cc246cdd9c94e6b9632c2b7be376bf9baa822a59bbb0b92369511
sha256:d13b1a82e18c4b2d169e0ca46a3e21cdec91f2c53c05758ed63b9435c7dba67d
sha256:d14df2c2b8376169bb309c06c7984e1e4d9a16aea86dfeaad4a4dcec9633c2ee
sha256:d17cfc9881627bfceb7c6d9bb4de0b771de51318283bd7722e4b013f6cef91f0
sha256:d289d97e77f282a3808a9cf50051b5a89dae6c4e57ae2ccb305ef8ad5376275a
sha256:d2eb20d5b44ef055b450adfaf8c9eaea1533917393ebfd9ddd4812b1108fd213
sha256:d3ee42b25bde278f462676cddad5ca1476ea71515e663fb7454d6e46932bbe6e
sha256:d458a6a2025bb6ccee0a5cf3f9f6d1660f713c890df8eb076f4005e3959d90bd
sha256:d47ddf6836ee13ff9e43cd313b73293acc3455086945a4a837440f2062c5e1ff
sha256:d5cabdcd7f7001efe395b4ca3e8d1431149e4eff49ad96787466be751b06216c
sha256:d5f33ba09a7ec911bc81985b20f191d1be643f4430c2d0da3bc6590ba01ad419
sha256:d636d56a74b8c7e41d1d6adef71eb8b2b2a9ed65cb6d8ba00c6071afa514db72
sha256:d6a44fafc4025995e9b565804e78afe957fba9f1c4919255e922199c14e6f1c6
sha256:d7992606cbd901ef1363e18327d6818cbe4b6fc159da0a4268683f08cf07d59c
sha256:d7fa49f0eecfa814b85ceb9f9d6336fd44c6cee5ec706048afd141fd86a6b5b4
sha256:d8a26f61ad40d597deba5973c19e67e39769d9a7c251a113b33e80290c9ebb2f
sha256:d95e0f428db3335216ebe8b65722d188ec99e8e9429c104303014e1aba7471fa
sha256:dd3e0e7f48c81d4712e55b5dc2728cf067fdd37de5131e3e806cd36ce36fc7c8
sha256:dd75fee41d4e965b7eb4d540f73ab456aa88d4e977a2e278e817e4522e067a84
sha256:de073f3fba970620345f74a1982fbdc47c90af333b4796ae5b78736e1f1eb4a6
sha256:de39d19e77ca4e348e8af951e47c815bfae881c07897be37bb9660af76278ec3
sha256:de72b0c51471c81d4a61abdb9d738085997430e5400c8b6a7f3b7c9552169683
sha256:de9d8b3ed1248c007510ead6ccb93f0e6e090bba28e1dfc2b5e1e9b47737bbd1
sha256:e199b2d71614be981436483f266375e633f5460d663ad439a3457ef98b76e32d
sha256:e319fdecaa43a6f3db2aa864db19524ac2617ead39fdd6b51622d2b8b7c30a90
sha256:e42140dc813b0364638872b41e728e0447142d185ea8739ef3aaa0cd944ea370
sha256:e49be72be42bb6205df83ccc811483b8c06cacfbc0be6b591129f476d6545be6
sha256:e6ab1284ccd2209e50f4ba3854b973a78dc3ca5f5f41fb72d830e9ae9168019c
sha256:e7aee26ac9cc63ae17f6f78f13760e9092197d9f146b6d1791b37791cb5eac01
sha256:e7e81b81e7d52cc5c94a3cd9db3376160d7265ac3d23bb5eaa543cfcd061c1e0
sha256:e8493eb6de2b7e7fd46c3405d88e1adb18047df0214315364528c416674512ae
sha256:e8a026b99357b213df939eefa9477bd53679fd5687b73a5c769b7b012fc83de0
sha256:e8d5ff2a563367f66dab9885f395a5336af740ea9a61d89a771f8a375a752ac8
sha256:ebd9be41e51812cea128d38455697a896dfda4357fb69cc09733e393edb27268
sha256:eccdc6941b625d0d073a64ea8b13b81002a05b525edf539af0bbfd6e977317d5
sha256:ed4f8a9cf5af56f4c09ea670fdf6bfe8a63c953c62aceff88c3799d0102568f3
sha256:ed8fe5379d84d8c91785c04e8a140bb68c5bee3f5bc6028a8a2ccbf972a8a97f
sha256:eda35969eeb8618dc66327be54085f570ff790f0815f964f188b1fc7bf1c6268
sha256:ee726cf775784a6ab0ecdd74c054464365e50d1a3c8a2e15dd2320b9136e9a58
sha256:ef5aa183c1a69b74625d1b77a83a2bca50dddfccb608b98988cc6b9d73e2841a
sha256:f0f8a6b38708579aebdbc49da292200bb771090ca711cde4d8be3d842dcc7343
sha256:f2041fc1e2050fdfd964c1c6c378ef20c22b20e32e183a6c791e3cee25a7a609
sha256:f2141f7bd20ea417cc5fc2861d61190d47f83c4fefb724afeea456b92205a129
sha256:f2a5226b752741cffe01acf6aaa522ebb8c92063667df38ba56a1b4b79b9cb0a
sha256:f3f8d0e0163f7b85fbe188ccc9e4bd0f73721154fbcc35dea0445e74505dad77
sha256:f436ffe4899ddc71d074e7af8bf0845812b8ade0a72bc4f1bf24fe8c6294be54
sha256:f55f38a070fa6e1239138e8104a2368e40d9ba3e387cbbb5470063e1d1e084d9
sha256:f5a7f4322dcf6634070668bcd410f6dd030eefee41532b066717ca3f5d050f60
sha256:f5ec5c1b1f42220b2f6b0a1170c1f2609e6ae5cd96153c2fc3a641f067397d82
sha256:f6a14f016e33ced0da58c443fbbc7ba491a4772dd74f52eca76efde36b7bfb9f
sha256:f7674030c07f8d46d7a4e5a88eac758fec8765f9aabc98e70fa68dcf61795490
sha256:f786160c8b0aa388e105bc548fcaa9bc7f94bd2c6f8dde19f79adbb05339c336
sha256:f78f6b80ab1fbabe0b0e2bf127d971a503fe1fb6bfa05a0d99b8f3b783f6945f
sha256:f7d5c0ccfc63a06f6818c92cd20d8509bb133831fbbfa635c698e6fb3db10131
sha256:f91b82283ef1154e2348672ff2072d94f79ed44c4176ef59048ec849a5ba300d
sha256:fa6ce8a33ad5d5913c6384b1599fbc12aa3471bca04837e7cf0a46d84001f3a1
sha256:fa816c0f53a3490e51df04347645f40b68cd79f1d9cad493517ccc01830b361a
sha256:fbb52b6192eb870b15c34c62fa78b4bd11fbc365fe6f314ddfc85abaafbb5df2
sha256:fbb6c89096a8313d6ba0ae3bacbee3c4019f494156da8bcd1dd60befcee41300
sha256:fc5fb4bfff5fedd4c9577b2e25b2a4e01d79186d24b9157daae85e9004c6bc27
sha256:fc9e6ea51838a94b0c154a453bcbad92a85b4b04ee067e99e419f17f8e5a6e5b
sha256:fea3e48f6906bc52901051fc07804b747358561d53d22b0b01b96e6c11531458
~~~

### batch-6 · 중복 제거한 Docker 이미지 ID 136개

~~~text
sha256:05101c5aa83e7339d397c697e1a1760388695af7010091c48311749c1d617618
sha256:05c3fe90579b4b45dd7cc62a8fd3dee9b0a6ad1d668768894a2f48fc49387393
sha256:05dc39e251c2ac96d6506f69692aef81d9b1f5c3c55afe7838b788c9f18692f5
sha256:0a01fff7279a183e65782ea3232aca3790dafe56c4850e44420867bff0954581
sha256:0af7be4ec249f33793fbb8bf240813e7b1349e0a09f7a91e99107f23e02c1c10
sha256:0bad5bdf98a977c5f8bbe12202993c36878fc76f762445dd0e4c9a87f27d0126
sha256:0bb7f4e8a00a251650f11c2acfb9d8d4c4761f8373b3d311c3f40887fd56714d
sha256:0c13e7b763b8a170c3d43bbab0816f2f3f4bee9f9b47d296e0a1b754c2637961
sha256:0f2b0ada6eaa67d2900338555bb6b1b83ec2582a04ca4f4c6b7a3c9dd9611220
sha256:0f2d9d4a865bdba7669740a122714b8877d21b349f3f70815701a5e5363c0948
sha256:0f86a89184ed3ab8902c6ad5197e104de2a4ed56945db5dc01e15a25d32f53b2
sha256:13822bbcb56639c812ba430c31e639734b55a36b451ece7b968c55447c0e4c5e
sha256:13ebc793c18c2dd0ac6853351c8df38fc28f097133312332eb32b29a832da381
sha256:14d637add489b5b863840d6039dddf8c2a9b3de0c30c06c9ab5cd30292d3d7de
sha256:175892c823e467a1e1b0b6a0549e7235ea2573a3405a9c526bebca97e77a1872
sha256:17bd83db7b218025ec0147d5a94cc824b02589a0698f01aeb3e88271a1d8ff36
sha256:1a6e1015eb4c6cf971108cb5460edb76e623977f321ea13a1a8c0e17a4ed6623
sha256:1bc9ec795a2d87e8ec98caf1ce7bec28b9661e858c72cf5468b6aac749348fc5
sha256:1da434f610be3df2d7ff695ff43ca13cdd31400a938ee4cea0628385b98ef8cf
sha256:1dba0d87ab4e552c0aa660876816fbd7d06ced67029a3ac5c13db55c65af0c85
sha256:1eddd600ef76b9c6be13a94af4eec966bd95a8e2af2a215bccf5eb45c1a6ad8d
sha256:22c5bccd7785e940a34c0430a461a5a3ad19df34e0f1aadd965a708f09bef7c8
sha256:23e984af3f5aaf84adf10cf04aa5689fd5423f397cad1c126bf4b9da347dc210
sha256:26d26b2b3ad36b84108e58b11eaf757056dfa73f9bf6c5584f4a3cb3ef2a3766
sha256:275f6f53b9cd54076d8d71da2e1671a7b3200cd857dc5c6b8e41da63cbf218dc
sha256:2859cbfc2bd9b4fe91e903e8db1cccee6fd4ada92a81b61700e29c0c40d03edb
sha256:28e441970b297d4cc784d52374fb19a17605ccec1807931d848a413d489a99ac
sha256:294f2bb726f69462a47d71cbd227cfc0c84b75a6bd04c60bddfea5a060c971e5
sha256:2bb22f481e96d39a53bbc2404fcb144ad74d3dccccabd7f5545c93ba5c012bc7
sha256:2beadbbcf33845ea1fc48298808698ec9c524e12a4030e9a7b546e82b754fbbe
sha256:2c3b656b4d1912660f3c55507bfb72de839956bd0b53c6009e2c11c2d1d7d8ac
sha256:2ec44b0490aad1000d5c117c8bc826fb1ae182b12ac6ec4fb6d223bd4853d2bb
sha256:30f4a2a7a6a0701338833400e07a5ee4fd1770aae55fd7c6fe64dceda685f04d
sha256:31c6547e5afab0aff84127a7ea85b5107cf080273e285a623a35c5cc6ab09492
sha256:32903b0735290bd60802689d7da6328dabd14acc9281893b46d9f86a473bd7a8
sha256:3498f70f8f0c9b8f21fefd6e55d7fe1dce8561c8560f3400373d0c7198c7656d
sha256:36d760a3e7844c3c29a013e4acd327cc4bd9cfe450924e5727da3b1337b78784
sha256:36f73d92092fa35421ab911da56234064cb6b25112f901b6cd01aa5c2d2ba110
sha256:3a352d35c33ccfd2ae937e44318c7e4eb8867e5d753c5759bef3211987c65a1f
sha256:3c62108ef30731d4f8a9f8cf8ac84b6c43311fb3c9da4a3b87810e9dfa4a8d97
sha256:3db4058c878525b88d96d12a156a0c5500a9242b5b6bc772b0a4e172a3f34081
sha256:403991006c15336d268faa0d0cc6d9d221b74f5c507e3869f62e58ffac595b85
sha256:40669969483c6eec40ef26e09364afb666e270f307ad3ac33afa85d7c7964ff9
sha256:42453f96f925f0b243be11d5f47eb629f9a9c02b41ec7d24787252dd2e3da058
sha256:45833954e8ea32e11d864ba744bd44a2bef4dfe7fc0c43894fe1f4e8c73a7270
sha256:45ac961c440b143aec612b9a0c1fb8c592e483c68c942ab7412112a050a04075
sha256:49166c9d560d06c83c1e9c21110efffe10c248981d3ce88fe3cab511e5cd3323
sha256:4e4c97dc0d5990391315bbee61f811176fb77bbb8a5db3cd0030be80eab3acbf
sha256:505b2be07a34869ea38aee69ea3951366ea301044ff039e5d06ab741714d18aa
sha256:505b46756c69bcd47b40f30d12dd9e764960c55921e769d772da8889ee7ecfe9
sha256:5298e734d56631efef016db749cce80536185b0f17c81f481ac40fc3fc58013d
sha256:52ebf46e725f1a0b2faa6c7c31b9c3aeb098f7028ee4e13042b089cbcce724cd
sha256:53808d89ab0d1aa4e9e5eb121468826c75fd522e44986410129e019e24536c37
sha256:5a10bf2a0fe5bdb4fabcf690cfd5a6baed6a80a67286947787f8d9f9421f3eb4
sha256:5f4b6ab3f5d3da100c739564ea80485ff5b4ca9a06312930763ad925b547c7a5
sha256:61342b5f941579d72a4e3ed779e35a2d9c210f1862e2cb1fdf6ce8dd87e4bef8
sha256:61cfe8711ef0d4d3cb96e35c112644c0696b9223d40346ea3955915fa09407aa
sha256:6443684121eedd52caf563e4fd497b40a59ce478686067c9aca5dc956391d99a
sha256:64a0cfe84783ef03f8fa03823a41dac5c51a15dac78466e93a700d113c9a775f
sha256:652c233c39a5d449a98e9a467b9a4095249d4154cfd3a8b54d1b0c2edf0cdbee
sha256:653780a12370803ce1fe444b06bc765a7b772a3d3206976c8fd96dd86e2697e6
sha256:674834d4ba0d46245ecf1b35d63224c4ec7ef5fa1ba12e93ba38eb44ded4441e
sha256:6753a6c71913961089d6def14822a4f934f428be24ac2ffd490dfc83da687d37
sha256:6852b7189371d7027bd4bdd3f1e9cb97e92c13ec7fa4cdaf1388027ca1dfb97c
sha256:68bae2c28fe0c549c274dc976f1cebd3bf0b76cb3bac43f6d3e2273a131d0c71
sha256:6ba2ea49695a09c615c0ef2847d85281cd5d3bda6237e12f750ae27b0e892bf8
sha256:753007a0ca2e4fc3cc4f75dc2f87b48795cf64d741708af26aa24e03884b8a3c
sha256:75685f6f6c4886eada7671e8ecd027e7b123dfccb7fe0015c2dce98048ee5101
sha256:7609b5d66dbad13380400f49a47bc2256616a4248bd48f9e20cd6168aab4981e
sha256:7913bba43ac1a7e94d317099abdfba9655015796222764222262e790f1079260
sha256:7b9e15a7db4f28555a294b62c783ef87e3216fadbbcb5ea4c7736ac3676c33eb
sha256:802f2b83801c7f112bbe9c0ee64d771d520325ecc06e076636152fadde84336b
sha256:809acc86eed142c6482ef680adce20ae21c04c076361fe3881b1f0982832db6e
sha256:819f11f3b831b91eb05355f041f95c47df536ae0c4280204996268208236b8df
sha256:8307b0c3f32b484c5817d55b9d7e7ec5cb71a909ced512c5c8bb2b052f896c47
sha256:84c5ebf9edea392b88d6c2c3532d7e8c1f843469711efcd2449d46a0dd0e8f00
sha256:864d8cf2f83a66b126c4a134f3f62a48883cf19e706c4817762a34fe3b2bb57c
sha256:8672ca2bde4ab010fc4b91c4c8563ab9538d5b0ebec0d959804e7a52d281cbdb
sha256:86c13639a2bf61e71b3bb56051e78c9b0c50a4a0576e6c54d80a3479a71776b0
sha256:8b31a31c1f61d9f3f8ef9ef20a4d4fecc70ee1522dad341a1ab7812c4de84471
sha256:8c94f7c9def33f12f871e0ad213f2875386a41273d2b97603caec64e8138d6d3
sha256:9777b83c9ca8f187db5a8e18563b6cd647dd89f0c1e6b7ca50f99283cd879ff4
sha256:99bce46fcba9a954da6556e264c5376fc223871888701fbd2b15ec06d2f901d8
sha256:9baacf707648aa82f880fa576371c46c5d7b7e0b33ca63cca6c89cd09d2c9973
sha256:9c1bcf2fe72ef928cbdc0c3b1358f175282e946e7bf9f8a511912cac02b79eec
sha256:9e7b97de0542deb2cdb7adfd28dcb4f7cc7d3493d11f2760b02d8dcef12c85c4
sha256:a03c3dc54cc6a37261eab8c0f9e52d390c24d36fe63fea9de4bc11fec82bb702
sha256:a0fae4d4177518b24b772ba70976ff4864a24896f30dbdb49fddd7ffbb406988
sha256:a27d5249cb612be92e254e61b41be1bf49207837de10b9809ce1678f88c673ba
sha256:a3e0ed0e71a1ad3a64ed46bf8e797fefedd261e92502f419114e0c51d675df4f
sha256:a60949b1d7377ebf7ae43b8c9abd865774188570131195eb1b3d7e250a83e503
sha256:a60b835d5be7e7e4848005cf5f943c922e697858e94f67cff43890fa3a397af3
sha256:b0e2c25547fa0dc907bff61210da5cc8948a1b44380c3bc888058200a4343cac
sha256:b208d4cd2c0401d3846d74bdcfd3bf918dbb762ab711221b15cef2217b509ca1
sha256:b219e1f80aa0c1aa685d859c419682f5b8b309ae1c05d34d82d4b95ddf4a47bd
sha256:b4cb88402c5bd58faccb596471ff9d95073d2655505b1632607897b4ed37313c
sha256:b68157a47de8bb43829004bf328ec32cadb874d73d8437c8e6822543590a7ffe
sha256:b7e65f15f19a76e5ddd21679722e9534a1a1e5d11718106029134cad0e13d1d5
sha256:bba6bb3d73d9226b4ef3ed0783e8f9c61a7ea73bd134f7b3a6ea6002556c14aa
sha256:bc2d5546d6ff6d922ad80cb63decb12a9ee6b1159dd16b088c6c2900fafa266b
sha256:bcb047dd9df693645a19b919031c7d6c7e5566448f4e6be80a1936c1f9541ee7
sha256:bcdec873d469c7856207691ed4a3788ea0e185b62eb8537acc11ed95fe3ff2b3
sha256:bce22235f74be0671b7061d9b750bfe324107ed2bffa599f89e4e8e72f494da9
sha256:c08d65f1dc16cbd774a25e782244011600c3a928b04fc2458499efb57ff870cf
sha256:c0dc73a3c5996d38997385044ac7ee1ee9700839fc671e766835bd981f453467
sha256:c0eabb324d0360f542d6ebf55ae957e53a49d571bafe9c9298f9c7090678c49a
sha256:c403ddd5637214c00340cc2176d295d15cfebae5846128917ea90d64b58e9aab
sha256:c52c1a54e355beeb5f4cd15cf7f416667d1fcbaad6203df9641922941cb771cf
sha256:c7c4e595a149f840149c40ea9173283009c25d52a1795305e016b4e0ec2b8e03
sha256:c94fb03e4fd1a0d437b9448ef7814392d2bc81121d74f49fc734f18ad3a68494
sha256:c95661893208cd644757e3883f03c8a88939c247b374b2d2b25768e1a651b07b
sha256:ccc9577009aa599e1e7fa25adcabdac67ac43807854f1a0b5d1472d40d752aee
sha256:ce3376514a05595b8d08b23ec0b620e2ea14a41911bb67b689eb779fcf3b4e18
sha256:ce4b64525ffa3447dfaa2e396e54fc75bab8e90f2bb23a7db2810081ea96dfa2
sha256:cea43c016638f5ab5e6a8a2bf55738ae15fd85f21bfce596c109263f9f4c1455
sha256:d2c502d03ae5c8c9d9dd65ad154f413a98d56c94822b026b019c0e72bca3a654
sha256:d5ed8ebd5fca0249ba2a063b3ce60512e423112df169bd6c7b9713dadabf110e
sha256:d63a3602bf6443e762af045c6e3a936bb9ca648931fa663e3595f078b8e3e4a3
sha256:d86ba31ceb858b21cb5f5b24dfd7a3df9360b7682d6760ae06b31463018b13bc
sha256:d9ff0d9dc10fd9dfb326d66d3c7382e0f674fd7755d80d78d64f4a1324b12267
sha256:e11ff4bf2543b363932bfe21ccc470e2ebd60a62f8ec1f19bc2b524d14b785b4
sha256:e273952bbe50b35d457c38c826d4822392f9fa3b2894f928e2f48474e88e94b4
sha256:e2aa1a582227489168f45446bf9cf44544e70d23c3b5080309dcc3940cb93b44
sha256:e6a8d1f2f3ded0cd2e5d2a79ad228bd6c180046789944385e6ddb0b646192252
sha256:e7adaf169a6d9d24b07f839302fd5a189e832e41140178d6de86c92d1cbc6ebc
sha256:ec70d8210e6b80b4fbdeb41a237770afa0c475464b55e65874c620420ab2e877
sha256:eced79ab74f5e99c1dc41f27553f4ad665e9b4926a61ce49dc1460be42bb5397
sha256:ed88aba93547d24a732ba41d9cb1673c2a160fbee6e9e4b1ee3c1791008ba7c6
sha256:eddac1814b9f4a46b8baf97958fecc128e74729da743bc12cde9237d3033be6e
sha256:ef815d7f9c22e19d21514b9cc66de0dea7c4ad123d37d9a78a1773dcdaed67f6
sha256:f14b1fb6ac2d317ea6232cda1cf45ed1d0c7f4f5a4de2fc696e015ea72a3a21e
sha256:f315351b33aefdc778851943d3de567476d098f72f3ab93d1e779d27637f81fe
sha256:f4f7ed6b6a9a20c21e948dc5cf623a25575b849c5c44c2572d29ef6c23c3b894
sha256:fba5526e9c223ff58b81e0338ed6c02a0f0caf4082ac6a33d829cfd3d236b12d
sha256:ffbce76494dd39865e5f012e055af5831285a3da727d33277711bc0530d76362
sha256:ffefa2b3936a520f01e68ffac7e31682c4029001661a4a72729f2f39d978ee9e
~~~

## Claude의 해석

- 기준을 채웠습니다. 사례 44개, 문제 18개, 묶음별 학습 가능 34 / 39 / 32 / 32 / 39개입니다. 배치 5(돌리지 않던 과제 30개, 360회)에서 9개, 배치 6(144회)에서 5개가 나왔습니다.
- 돌리지 않던 과제를 넣은 것이 효과가 있었습니다. 사례가 있는 문제가 13개에서 18개로 늘었고, 부족하던 묶음 0·2·3이 모두 기준을 넘었습니다.
- 사례는 묶음마다 고르지 않습니다. 묶음별 사례 수는 10 / 5 / 12 / 12 / 5개입니다. 묶음 1·4를 평가하는 어댑터는 39개로, 묶음 2·3을 평가하는 어댑터는 32개로 학습합니다. 두 조건이 같은 사례를 쓰므로 A·B 비교에는 영향이 없지만, 묶음 사이의 성적을 견줄 때는 학습량이 다르다는 점을 감안해야 합니다.
- 수집 전체로 1,068회를 돌려 31개가 늘었습니다. 사례 하나에 약 34회입니다.
- 쓰지 않은 수정 가운데 가장 많은 것은 형식 오류만 고친 것(96건)입니다. 이번 주 비교에는 넣지 않고 별도 집계로 남깁니다.
- 실행·환경 오류는 0건이고, 대조한 사례 3개는 원본 기록과 일치했습니다.
