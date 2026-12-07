# OLCA 11차 자료 추가 수집 보고

시험 커밋 `695f8f8c5c68055ba1b0c2622c93c9607d9e8b46`. 1~9차 원본을 읽고 배치 1부터 지정 순서대로 실행했습니다.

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

## 단계별 실행

| 단계 | 시드 | 예정 실행 | 실제 실행 | 종료 코드 | 초 |
|---|---|---:|---:|---:|---:|
| tests | — | — | — | 0 | 1.08 |
| batch-1 | 201, 202 | 132 | 132 | 0 | 2046.38 |
| report-1 | — | — | — | 0 | 2.38 |
| batch-2 | 203, 204 | 144 | 144 | 0 | 2163.62 |
| report-2 | — | — | — | 0 | 1.03 |
| batch-3 | 205, 206 | 144 | 144 | 0 | 2364.59 |
| report-3 | — | — | — | 0 | 1.34 |
| batch-4 | 207, 208 | 144 | 144 | 0 | 2113.71 |
| report-4 | — | — | — | 0 | 1.72 |
| data-check | — | — | — | 3 | 0.32 |

단위 테스트에서 컨테이너의 Python 3 실행 파일 python3를 사용했습니다.

~~~text
........................
----------------------------------------------------------------------
Ran 24 tests in 0.929s

OK
~~~

### 실행 명령

~~~text
python3 -m unittest discover -s scripts/finetune -p 'test_*.py'
python3 scripts/experiments/run-matrix.py --models qwen2.5,qwen2.5:3b,llama3.2:3b --tasks python-swap-pairs,python-majority-value,python-collapse-runs,python-two-sum-indices,python-dedupe-first-occurrence,java-count-greater,java-evens-first,java-unique-only,python-insert-position,java-most-frequent,python-most-frequent --evidence off --self-check off,basic --fresh-model --temperature 0.7 --seeds 201,202 --out experiments/eleventh-collect/batch-1
python3 scripts/finetune/collect-report.py --base-sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth --batches experiments/eleventh-collect/batch-1 --out experiments/eleventh-collect/report-1
python3 scripts/experiments/run-matrix.py --models qwen2.5,qwen2.5:3b,llama3.2:3b --tasks java-is-sorted,python-is-sorted,java-chunk-sums,java-max-adjacent-diff,java-most-frequent,java-second-largest,python-most-frequent,python-unique-only,java-count-greater,java-has-pair-sum,python-longest-run,python-majority-value --evidence off --self-check off,basic --fresh-model --temperature 0.7 --seeds 203,204 --out experiments/eleventh-collect/batch-2
python3 scripts/finetune/collect-report.py --base-sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth --batches experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 --out experiments/eleventh-collect/report-2
python3 scripts/experiments/run-matrix.py --models qwen2.5,qwen2.5:3b,llama3.2:3b --tasks python-majority-value,java-is-sorted,java-most-frequent,python-most-frequent,java-count-greater,java-has-pair-sum,python-longest-run,java-chunk-sums,java-max-adjacent-diff,java-second-largest,python-swap-pairs,python-insert-position --evidence off --self-check off,basic --fresh-model --temperature 0.7 --seeds 205,206 --out experiments/eleventh-collect/batch-3
python3 scripts/finetune/collect-report.py --base-sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth --batches experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 experiments/eleventh-collect/batch-3 --out experiments/eleventh-collect/report-3
python3 scripts/experiments/run-matrix.py --models qwen2.5,qwen2.5:3b,llama3.2:3b --tasks python-majority-value,python-swap-pairs,java-is-sorted,java-most-frequent,python-insert-position,java-chunk-sums,java-count-greater,java-has-pair-sum,java-max-adjacent-diff,java-second-largest,python-longest-run,python-two-sum-indices --evidence off --self-check off,basic --fresh-model --temperature 0.7 --seeds 207,208 --out experiments/eleventh-collect/batch-4
python3 scripts/finetune/collect-report.py --base-sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth --batches experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 experiments/eleventh-collect/batch-3 experiments/eleventh-collect/batch-4 --out experiments/eleventh-collect/report-4
python3 scripts/finetune/build-repair-dataset.py --sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 experiments/eleventh-collect/batch-3 experiments/eleventh-collect/batch-4 --out experiments/eleventh-collect/data-check
~~~

## 실제 모델 요청 확인

검사한 요청 1049개에서 temperature=0.7 및 해당 실행의 시드를 확인했습니다. 아래는 배치별 첫 실행의 model-requests.json입니다.

batch-1 · 20261207T162715Z-python-swap-pairs-1f3d22

~~~text
{
  "requests": [
    {
      "freshModel": true,
      "purpose": "answer-1",
      "options": {
        "num_predict": 1024,
        "seed": 201,
        "temperature": 0.7
      },
      "model": "qwen2.5"
    }
  ],
  "ollamaUrl": "http://host.docker.internal:11434"
}
~~~

batch-2 · 20261207T170121Z-java-is-sorted-769725

~~~text
{
  "ollamaUrl": "http://host.docker.internal:11434",
  "requests": [
    {
      "model": "qwen2.5",
      "freshModel": true,
      "purpose": "answer-1",
      "options": {
        "num_predict": 1024,
        "seed": 203,
        "temperature": 0.7
      }
    }
  ]
}
~~~

batch-3 · 20261207T173725Z-python-majority-value-12c204

~~~text
{
  "requests": [
    {
      "purpose": "answer-1",
      "options": {
        "seed": 205,
        "temperature": 0.7,
        "num_predict": 1024
      },
      "model": "qwen2.5",
      "freshModel": true
    },
    {
      "purpose": "answer-2",
      "options": {
        "seed": 205,
        "temperature": 0.7,
        "num_predict": 1024
      },
      "model": "qwen2.5",
      "freshModel": true
    }
  ],
  "ollamaUrl": "http://host.docker.internal:11434"
}
~~~

batch-4 · 20261207T181651Z-python-majority-value-e511e8

~~~text
{
  "requests": [
    {
      "model": "qwen2.5",
      "freshModel": true,
      "purpose": "answer-1",
      "options": {
        "num_predict": 1024,
        "seed": 207,
        "temperature": 0.7
      }
    },
    {
      "model": "qwen2.5",
      "freshModel": true,
      "purpose": "answer-2",
      "options": {
        "num_predict": 1024,
        "seed": 207,
        "temperature": 0.7
      }
    }
  ],
  "ollamaUrl": "http://host.docker.internal:11434"
}
~~~

## report-1/report.md 전문

# 11차 자료 수집 집계 (배치 1까지)

**판정: 계속 — 다음 배치를 돌립니다.**

아직 못 채운 기준:

- 사례 15개 (기준 40개 이상)
- 묶음 0을 평가할 때 학습에 쓸 사례 9개 (기준 25개 이상)
- 묶음 1을 평가할 때 학습에 쓸 사례 15개 (기준 25개 이상)
- 묶음 2을 평가할 때 학습에 쓸 사례 11개 (기준 25개 이상)
- 묶음 3을 평가할 때 학습에 쓸 사례 11개 (기준 25개 이상)
- 묶음 4을 평가할 때 학습에 쓸 사례 14개 (기준 25개 이상)

## 배치별 누적

| 시점 | 새 실행 | 새로 채택된 사례 | 전체 사례 | 사례가 있는 문제 | 묶음 0 학습 가능 | 묶음 1 학습 가능 | 묶음 2 학습 가능 | 묶음 3 학습 가능 | 묶음 4 학습 가능 |
|---|---|---|---|---|---|---|---|---|---|
| 기존 기록 | - | - | 13 | 9 | 8 | 13 | 9 | 10 | 12 |
| 배치 1 | 132 | 2 | 15 | 10 | 9 | 15 | 11 | 11 | 14 |

기준: 사례 40개 이상, 문제 10개 이상, 묶음마다 학습 가능 25개 이상. 과제당 최대 3개.

묶음별 사례 수(누적): 묶음 0 — 6, 묶음 1 — 0, 묶음 2 — 4, 묶음 3 — 4, 묶음 4 — 1

## 과제별 단계 (새 수집 실행)

| 과제 | 묶음 | 실행 | 1차 통과 | 공개 오답을 낸 실행 | 바로 다음 시도에 전체 통과 | 끝내 못 고침 | 다른 이유로만 실패 | 서로 다른 쌍 | 기존 사례 | 누적 사례 | 순증 | 남은 자리 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| java-count-greater | 0 | 12 | 10 | 2 | 1 | 1 | 0 | 1 | 0 | 1 | +1 | 2 |
| java-evens-first | 0 | 12 | 4 | 5 | 0 | 5 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-local-peaks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-longest-run | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-count-greater | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-has-pair-sum | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-local-peaks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-is-palindrome | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-majority-value | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-rotate-left | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-smallest-missing-positive | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-swap-pairs | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-is-palindrome | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-majority-value | 1 | 12 | 0 | 2 | 0 | 2 | 10 | 0 | 0 | 0 | +0 | 3 |
| python-rotate-left | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-smallest-missing-positive | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-swap-pairs | 1 | 12 | 4 | 4 | 0 | 4 | 4 | 0 | 0 | 0 | +0 | 3 |
| java-count-distinct | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-unique-only | 2 | 12 | 8 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-chunk-sums | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-count-distinct | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-max-adjacent-diff | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-second-largest | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-insert-position | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-most-frequent | 3 | 12 | 2 | 4 | 1 | 3 | 6 | 1 | 1 | 2 | +1 | 1 |
| java-remove-value | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-running-sum | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-sum-evens | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-insert-position | 3 | 12 | 4 | 3 | 0 | 3 | 5 | 0 | 0 | 0 | +0 | 3 |
| python-most-frequent | 3 | 12 | 4 | 1 | 0 | 1 | 7 | 0 | 2 | 2 | +0 | 1 |
| python-remove-value | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-running-sum | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-sum-evens | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-collapse-runs | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-dedupe-first-occurrence | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-prefix-max | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-two-sum-indices | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-collapse-runs | 4 | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | +0 | 3 |
| python-dedupe-first-occurrence | 4 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| python-prefix-max | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-two-sum-indices | 4 | 12 | 4 | 4 | 0 | 4 | 4 | 0 | 0 | 0 | +0 | 3 |

읽는 법: '1차 통과'가 실행 수와 같으면 처음부터 다 맞혀 자료가 생기지 않는 과제입니다. '공개 오답'은 있는데 '바로 다음 시도에 전체 통과'가 0이면 틀리기는 하지만 고치지 못하는 과제입니다. '서로 다른 쌍'보다 순증이 적으면 기존 사례와 겹쳤거나 과제당 상한에 걸린 것입니다. '바로 다음 시도에 전체 통과'에는 guided·diagnose 흐름처럼 추출 기준에서 빠지는 실행도 들어 있습니다.

## 쓰지 않은 수정 (누적, 이유별)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 61
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 39
- 직전 시도 기록 없음: 6
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 21
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 51
- 직전 시도가 틀린 값이 아님: OPERATION_BLOCKED: 6

## 다음 배치

- 먼저: 공개 오답 뒤 바로 통과한 기록이 있고 자리가 남은 과제 — java-is-sorted, python-is-sorted, java-chunk-sums, java-max-adjacent-diff, java-most-frequent, java-second-largest, python-most-frequent, python-unique-only, java-count-greater, java-has-pair-sum, python-longest-run
- 다음: 이번 수집에서 공개 오답은 냈지만 아직 고친 기록이 없고 자리가 남은 과제 — python-majority-value, python-swap-pairs, python-two-sum-indices, java-unique-only, python-insert-position, java-evens-first
- 사례가 적은 묶음의 과제를 앞에 두고 최대 12개까지 골랐습니다.

`--tasks java-is-sorted,python-is-sorted,java-chunk-sums,java-max-adjacent-diff,java-most-frequent,java-second-largest,python-most-frequent,python-unique-only,java-count-greater,java-has-pair-sum,python-longest-run,python-majority-value`

## report-2/report.md 전문

# 11차 자료 수집 집계 (배치 2까지)

**판정: 계속 — 다음 배치를 돌립니다.**

아직 못 채운 기준:

- 사례 22개 (기준 40개 이상)
- 묶음 0을 평가할 때 학습에 쓸 사례 16개 (기준 25개 이상)
- 묶음 1을 평가할 때 학습에 쓸 사례 21개 (기준 25개 이상)
- 묶음 2을 평가할 때 학습에 쓸 사례 15개 (기준 25개 이상)
- 묶음 3을 평가할 때 학습에 쓸 사례 18개 (기준 25개 이상)
- 묶음 4을 평가할 때 학습에 쓸 사례 18개 (기준 25개 이상)

## 배치별 누적

| 시점 | 새 실행 | 새로 채택된 사례 | 전체 사례 | 사례가 있는 문제 | 묶음 0 학습 가능 | 묶음 1 학습 가능 | 묶음 2 학습 가능 | 묶음 3 학습 가능 | 묶음 4 학습 가능 |
|---|---|---|---|---|---|---|---|---|---|
| 기존 기록 | - | - | 13 | 9 | 8 | 13 | 9 | 10 | 12 |
| 배치 1 | 132 | 2 | 15 | 10 | 9 | 15 | 11 | 11 | 14 |
| 배치 2 | 144 | 7 | 22 | 11 | 16 | 21 | 15 | 18 | 18 |

기준: 사례 40개 이상, 문제 10개 이상, 묶음마다 학습 가능 25개 이상. 과제당 최대 3개.

묶음별 사례 수(누적): 묶음 0 — 6, 묶음 1 — 1, 묶음 2 — 7, 묶음 3 — 4, 묶음 4 — 4

## 과제별 단계 (새 수집 실행)

| 과제 | 묶음 | 실행 | 1차 통과 | 공개 오답을 낸 실행 | 바로 다음 시도에 전체 통과 | 끝내 못 고침 | 다른 이유로만 실패 | 서로 다른 쌍 | 기존 사례 | 누적 사례 | 순증 | 남은 자리 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| java-count-greater | 0 | 24 | 22 | 2 | 1 | 1 | 0 | 1 | 0 | 1 | +1 | 2 |
| java-evens-first | 0 | 12 | 4 | 5 | 0 | 5 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-has-pair-sum | 0 | 12 | 6 | 2 | 0 | 2 | 4 | 0 | 1 | 1 | +0 | 2 |
| java-local-peaks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-longest-run | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-count-greater | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-has-pair-sum | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-local-peaks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-longest-run | 0 | 12 | 6 | 0 | 0 | 0 | 6 | 0 | 1 | 1 | +0 | 2 |
| java-is-palindrome | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-majority-value | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-rotate-left | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-smallest-missing-positive | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-swap-pairs | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-is-palindrome | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-majority-value | 1 | 24 | 0 | 9 | 1 | 8 | 15 | 1 | 0 | 1 | +1 | 2 |
| python-rotate-left | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-smallest-missing-positive | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-swap-pairs | 1 | 12 | 4 | 4 | 0 | 4 | 4 | 0 | 0 | 0 | +0 | 3 |
| java-chunk-sums | 2 | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 1 | 1 | +0 | 2 |
| java-count-distinct | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-max-adjacent-diff | 2 | 12 | 10 | 2 | 1 | 1 | 0 | 1 | 1 | 2 | +1 | 1 |
| java-second-largest | 2 | 12 | 2 | 0 | 0 | 0 | 10 | 0 | 1 | 1 | +0 | 2 |
| java-unique-only | 2 | 12 | 8 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-chunk-sums | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-count-distinct | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-max-adjacent-diff | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-second-largest | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-unique-only | 2 | 12 | 4 | 5 | 4 | 1 | 3 | 2 | 1 | 3 | +2 | 0 |
| java-insert-position | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-most-frequent | 3 | 24 | 6 | 6 | 1 | 5 | 12 | 1 | 1 | 2 | +1 | 1 |
| java-remove-value | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-running-sum | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-sum-evens | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-insert-position | 3 | 12 | 4 | 3 | 0 | 3 | 5 | 0 | 0 | 0 | +0 | 3 |
| python-most-frequent | 3 | 24 | 8 | 3 | 0 | 3 | 13 | 0 | 2 | 2 | +0 | 1 |
| python-remove-value | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-running-sum | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-sum-evens | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-collapse-runs | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-dedupe-first-occurrence | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-is-sorted | 4 | 12 | 8 | 2 | 1 | 1 | 2 | 1 | 0 | 1 | +1 | 2 |
| java-prefix-max | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-two-sum-indices | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-collapse-runs | 4 | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | +0 | 3 |
| python-dedupe-first-occurrence | 4 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| python-is-sorted | 4 | 12 | 8 | 4 | 2 | 2 | 0 | 2 | 1 | 3 | +2 | 0 |
| python-prefix-max | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-two-sum-indices | 4 | 12 | 4 | 4 | 0 | 4 | 4 | 0 | 0 | 0 | +0 | 3 |

읽는 법: '1차 통과'가 실행 수와 같으면 처음부터 다 맞혀 자료가 생기지 않는 과제입니다. '공개 오답'은 있는데 '바로 다음 시도에 전체 통과'가 0이면 틀리기는 하지만 고치지 못하는 과제입니다. '서로 다른 쌍'보다 순증이 적으면 기존 사례와 겹쳤거나 과제당 상한에 걸린 것입니다. '바로 다음 시도에 전체 통과'에는 guided·diagnose 흐름처럼 추출 기준에서 빠지는 실행도 들어 있습니다.

## 쓰지 않은 수정 (누적, 이유별)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 61
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 43
- 직전 시도 기록 없음: 6
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 21
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 59
- 직전 시도가 틀린 값이 아님: OPERATION_BLOCKED: 7

## 다음 배치

- 먼저: 공개 오답 뒤 바로 통과한 기록이 있고 자리가 남은 과제 — python-majority-value, java-is-sorted, java-most-frequent, python-most-frequent, java-count-greater, java-has-pair-sum, python-longest-run, java-chunk-sums, java-max-adjacent-diff, java-second-largest
- 다음: 이번 수집에서 공개 오답은 냈지만 아직 고친 기록이 없고 자리가 남은 과제 — python-swap-pairs, python-insert-position, python-two-sum-indices, java-evens-first, java-unique-only
- 사례가 적은 묶음의 과제를 앞에 두고 최대 12개까지 골랐습니다.

`--tasks python-majority-value,java-is-sorted,java-most-frequent,python-most-frequent,java-count-greater,java-has-pair-sum,python-longest-run,java-chunk-sums,java-max-adjacent-diff,java-second-largest,python-swap-pairs,python-insert-position`

## report-3/report.md 전문

# 11차 자료 수집 집계 (배치 3까지)

**판정: 계속 — 다음 배치를 돌립니다.**

아직 못 채운 기준:

- 사례 29개 (기준 40개 이상)
- 묶음 0을 평가할 때 학습에 쓸 사례 21개 (기준 25개 이상)
- 묶음 2을 평가할 때 학습에 쓸 사례 21개 (기준 25개 이상)
- 묶음 3을 평가할 때 학습에 쓸 사례 23개 (기준 25개 이상)

## 배치별 누적

| 시점 | 새 실행 | 새로 채택된 사례 | 전체 사례 | 사례가 있는 문제 | 묶음 0 학습 가능 | 묶음 1 학습 가능 | 묶음 2 학습 가능 | 묶음 3 학습 가능 | 묶음 4 학습 가능 |
|---|---|---|---|---|---|---|---|---|---|
| 기존 기록 | - | - | 13 | 9 | 8 | 13 | 9 | 10 | 12 |
| 배치 1 | 132 | 2 | 15 | 10 | 9 | 15 | 11 | 11 | 14 |
| 배치 2 | 144 | 7 | 22 | 11 | 16 | 21 | 15 | 18 | 18 |
| 배치 3 | 144 | 7 | 29 | 13 | 21 | 26 | 21 | 23 | 25 |

기준: 사례 40개 이상, 문제 10개 이상, 묶음마다 학습 가능 25개 이상. 과제당 최대 3개.

묶음별 사례 수(누적): 묶음 0 — 8, 묶음 1 — 3, 묶음 2 — 8, 묶음 3 — 6, 묶음 4 — 4

## 과제별 단계 (새 수집 실행)

| 과제 | 묶음 | 실행 | 1차 통과 | 공개 오답을 낸 실행 | 바로 다음 시도에 전체 통과 | 끝내 못 고침 | 다른 이유로만 실패 | 서로 다른 쌍 | 기존 사례 | 누적 사례 | 순증 | 남은 자리 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| java-count-greater | 0 | 36 | 30 | 4 | 2 | 2 | 2 | 2 | 0 | 2 | +2 | 1 |
| java-evens-first | 0 | 12 | 4 | 5 | 0 | 5 | 3 | 0 | 0 | 0 | +0 | 3 |
| java-has-pair-sum | 0 | 24 | 12 | 4 | 0 | 4 | 8 | 0 | 1 | 1 | +0 | 2 |
| java-local-peaks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-longest-run | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-count-greater | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-has-pair-sum | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-local-peaks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-longest-run | 0 | 24 | 12 | 3 | 1 | 2 | 9 | 1 | 1 | 2 | +1 | 1 |
| java-is-palindrome | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-majority-value | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-rotate-left | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-smallest-missing-positive | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-swap-pairs | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-is-palindrome | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-majority-value | 1 | 36 | 2 | 11 | 2 | 9 | 23 | 2 | 0 | 2 | +2 | 1 |
| python-rotate-left | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-smallest-missing-positive | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-swap-pairs | 1 | 24 | 8 | 10 | 1 | 9 | 6 | 1 | 0 | 1 | +1 | 2 |
| java-chunk-sums | 2 | 24 | 12 | 4 | 1 | 3 | 8 | 1 | 1 | 2 | +1 | 1 |
| java-count-distinct | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-max-adjacent-diff | 2 | 24 | 16 | 3 | 1 | 2 | 5 | 1 | 1 | 2 | +1 | 1 |
| java-second-largest | 2 | 24 | 6 | 3 | 0 | 3 | 15 | 0 | 1 | 1 | +0 | 2 |
| java-unique-only | 2 | 12 | 8 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-chunk-sums | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-count-distinct | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-max-adjacent-diff | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-second-largest | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-unique-only | 2 | 12 | 4 | 5 | 4 | 1 | 3 | 2 | 1 | 3 | +2 | 0 |
| java-insert-position | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-most-frequent | 3 | 36 | 10 | 8 | 1 | 7 | 18 | 1 | 1 | 2 | +1 | 1 |
| java-remove-value | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-running-sum | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-sum-evens | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-insert-position | 3 | 24 | 8 | 9 | 1 | 8 | 7 | 1 | 0 | 1 | +1 | 2 |
| python-most-frequent | 3 | 36 | 8 | 8 | 1 | 7 | 20 | 1 | 2 | 3 | +1 | 0 |
| python-remove-value | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-running-sum | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-sum-evens | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-collapse-runs | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-dedupe-first-occurrence | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-is-sorted | 4 | 24 | 16 | 5 | 1 | 4 | 3 | 1 | 0 | 1 | +1 | 2 |
| java-prefix-max | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| java-two-sum-indices | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-collapse-runs | 4 | 12 | 10 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | +0 | 3 |
| python-dedupe-first-occurrence | 4 | 12 | 8 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | +0 | 3 |
| python-is-sorted | 4 | 12 | 8 | 4 | 2 | 2 | 0 | 2 | 1 | 3 | +2 | 0 |
| python-prefix-max | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | +0 | 3 |
| python-two-sum-indices | 4 | 12 | 4 | 4 | 0 | 4 | 4 | 0 | 0 | 0 | +0 | 3 |

읽는 법: '1차 통과'가 실행 수와 같으면 처음부터 다 맞혀 자료가 생기지 않는 과제입니다. '공개 오답'은 있는데 '바로 다음 시도에 전체 통과'가 0이면 틀리기는 하지만 고치지 못하는 과제입니다. '서로 다른 쌍'보다 순증이 적으면 기존 사례와 겹쳤거나 과제당 상한에 걸린 것입니다. '바로 다음 시도에 전체 통과'에는 guided·diagnose 흐름처럼 추출 기준에서 빠지는 실행도 들어 있습니다.

## 쓰지 않은 수정 (누적, 이유별)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 61
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 43
- 직전 시도 기록 없음: 6
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 24
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 65
- 직전 시도가 틀린 값이 아님: OPERATION_BLOCKED: 8

## 다음 배치

- 먼저: 공개 오답 뒤 바로 통과한 기록이 있고 자리가 남은 과제 — python-majority-value, python-swap-pairs, java-is-sorted, java-most-frequent, python-insert-position, java-chunk-sums, java-count-greater, java-has-pair-sum, java-max-adjacent-diff, java-second-largest, python-longest-run
- 다음: 이번 수집에서 공개 오답은 냈지만 아직 고친 기록이 없고 자리가 남은 과제 — python-two-sum-indices, java-evens-first, java-unique-only
- 사례가 적은 묶음의 과제를 앞에 두고 최대 12개까지 골랐습니다.

`--tasks python-majority-value,python-swap-pairs,java-is-sorted,java-most-frequent,python-insert-position,java-chunk-sums,java-count-greater,java-has-pair-sum,java-max-adjacent-diff,java-second-largest,python-longest-run,python-two-sum-indices`

## report-4/report.md 전문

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
- 사례가 적은 묶음의 과제를 앞에 두고 최대 12개까지 골랐습니다.

`--tasks python-majority-value,python-swap-pairs,java-is-sorted,java-most-frequent,python-insert-position,java-count-greater,java-has-pair-sum,python-longest-run,java-chunk-sums,java-second-largest,python-two-sum-indices,java-evens-first`

## 최종 판정

집계 스크립트 판정은 계속입니다. 사전 지정한 마지막 배치 4에서 수집을 종료했습니다. 누적 사례 30개, 문제 13개, 묶음별 학습 가능 사례 [22, 27, 21, 24, 26].

### data-check 출력

~~~text
{"cases": 30, "enough": false, "lacking": ["사례 30개 (기준 40개 이상)", "묶음 0을 평가할 때 학습에 쓸 사례 22개 (기준 25개 이상)", "묶음 2을 평가할 때 학습에 쓸 사례 21개 (기준 25개 이상)", "묶음 3을 평가할 때 학습에 쓸 사례 24개 (기준 25개 이상)"], "out": "experiments/eleventh-collect/data-check"}
~~~

## 원본 대조

최종 cases.jsonl에서 출처가 이번 수집 배치인 사례를 파일 순서대로 놓고 처음·가운데·마지막을 골랐습니다. 본문은 추출기가 제거하는 끝 줄바꿈을 동일하게 처리해 텍스트와 SHA-256을 모두 대조했습니다.

### 5f8221b67be1 · java-chunk-sums

experiments/eleventh-collect/batch-3/coding-runs/20261207T180937Z-java-chunk-sums-c6a422 · 시도 1 TESTS_FAILED → 2 PASSED. 동일 실행·연속 시도, 오답·통과 본문, 공개 반례 3개 모두 일치.

~~~text
오답 SHA-256 f39c4cd6dac1c2d480ea5d998a3dd2dd846143a1a84fe00aa544167fd2583a01
통과 SHA-256 47010494e8957b3d4c6e0be410a83b890d8ad9cd7dcc171da6807f832c0deb98
[
  {
    "name": "공개 2",
    "input": "[1, 2, 3, 4] | 2",
    "expected": "[3, 7]",
    "actual": "[1, 5, 4]"
  },
  {
    "name": "공개 3",
    "input": "[1, 2, 3, 4, 5] | 2",
    "expected": "[3, 7, 5]",
    "actual": "[1, 5, 9]"
  },
  {
    "name": "공개 5",
    "input": "[1, 2, 3] | 5",
    "expected": "[6]",
    "actual": "[]"
  }
]
~~~

### 21aaa6afe388 · python-is-sorted

experiments/eleventh-collect/batch-2/coding-runs/20261207T172543Z-python-is-sorted-532164 · 시도 1 TESTS_FAILED → 2 PASSED. 동일 실행·연속 시도, 오답·통과 본문, 공개 반례 1개 모두 일치.

~~~text
오답 SHA-256 beba0967d7076cc3d8e132ef0f04acb9b8385addc0914d0aa50dc22ccb32c9ad
통과 SHA-256 115083205d84cff3df71f92c847b6b5497543d76036aab72b1d146880ab5eb8d
[
  {
    "name": "공개 4",
    "input": "[1, 1, 2]",
    "expected": "true",
    "actual": "false"
  }
]
~~~

### 8fade08680f5 · python-unique-only

experiments/eleventh-collect/batch-2/coding-runs/20261207T170901Z-python-unique-only-54710c · 시도 1 TESTS_FAILED → 2 PASSED. 동일 실행·연속 시도, 오답·통과 본문, 공개 반례 3개 모두 일치.

~~~text
오답 SHA-256 ad59e0e8cea94d24f9122d999478e86dea9ff7a59957066b88c7704776cd9dee
통과 SHA-256 b97ca440263c953f9ef84363e43b2d744524f9f9e6897edf60968fcc7a0a429a
[
  {
    "name": "공개 3",
    "input": "[1, 1]",
    "expected": "[]",
    "actual": "[1]"
  },
  {
    "name": "공개 4",
    "input": "[1, 2, 1, 3]",
    "expected": "[2, 3]",
    "actual": "[1, 2, 3]"
  },
  {
    "name": "공개 6",
    "input": "[3, 3, 2, 2, 1]",
    "expected": "[1]",
    "actual": "[3, 2, 1]"
  }
]
~~~

## 실행 오류·경고 및 판정 이미지 ID

실행 오류·환경 오류 0건. 수집 명령 로그에 별도 경고 없음.

### batch-1 · 중복 제거한 Docker 이미지 ID 125개

~~~text
sha256:045bf21040e8438b1f0ab76b8b7ca508a3b31bb181cfc62bf841beb307609b72
sha256:04dd9cf5a3564ef2d2753ddcd0fa587816b9238a99567cf8dad3da4cf0ff9a0f
sha256:06eccefee81949b0fcf81f877276012fb38c0c1f4461426e934e1eb4b45c8e95
sha256:07449682ccbfeea46b76b2c3186b4e5871dba1b2b277669352bd1421b9329c2a
sha256:07f63d21634e3efe6f78a882d9d293dd410c57ed6f8bb43d75fbdfc404499f35
sha256:08093cd3503ed7f2d70362895a2159215a0d7a294e86ad65698fe45490fa024a
sha256:087eda99282f0d7078de983e933c30e0a777087f66c4cefcade7cdc34a4308d3
sha256:0a2fa4b5010fa743c7671a8c3de315ac38cb8239349457754f9db7096f668129
sha256:0d5e1273ccd10e4c69b35513f6c2f986b9f7640fb758a602729754bfbd616542
sha256:0db7bda6af966785f97017e802e70e537b0f4ea75af0175395b0231dbc61b765
sha256:0f108b9ccb07726dd6a30352eab6ac1a53b182030b1993301b42555d82cbae47
sha256:0fec86aa9666aca9ea87c394d5b3cae7be9e8982ee8c739affae1c3cd96aea7d
sha256:122e9d39297a3eef6042a86134c8e60920e8503659210730c902d01bf6bcf6d7
sha256:12fd383a031157314c68b2ed4909bf54ed0a10b7f0f8302718093edb5528f48c
sha256:1317153b3ea8edb7fc8ada0a94315cc0b17d7a337d3d4cab5b571c594a05157f
sha256:181dc873a92b6b682efb921789f86a81070d8c8ca4a41f28a4e2e040165a47f3
sha256:1a8edce1636f4a8ac4f5684366eaa079d00b42db9ce29f219e2fb8d609603fdb
sha256:1ab6b29bcb6a48661d37330610eb7afdef75d4a6bf60055044461057fd3ac5e7
sha256:1abea17a8565c6b0313e8e115c6503f9ca598c4d4ba0601235cbcd955ae4212d
sha256:1aef24fc9e193ba0ad54a8dcff7abe827df41fefb7b981df21dcdb961a5aee13
sha256:1b15a73f272952ea2d9911f0058c70bf47c977faef6586eda7c099fe8c9db1ff
sha256:1c5141646f515c2cfb44eb4c5425c7c073b08ba77513645399a5a0f0ce82cfb1
sha256:1d7663487db0a59938d9b59323b7ff69ea5dc4b68d9e5c369e47b76618a1769f
sha256:203c5bec48217c065d3afef64d1fe423fce60ee28cfd0b654cc9a7f9e4323a38
sha256:20d4bc9608d26c9e22875d3ff012553261003db788b083cc639d02b096ff67c8
sha256:20dd37dbd5343e93addfa1853bd1d3038a94366e5f7a20d92ff9d936b33c0641
sha256:214adfa47b198004f21cbca64320a7995b6156853f0ef214611e87b037bfde7c
sha256:220d37430b2ea39c98a458a892a7d4855e402413140b70985e9c93df7806467f
sha256:234e9960d6c6a8b95b6dd75017fcc7dff8429e50512a7485dfe317d73611acf9
sha256:249f25ceb7931236e2b0d41490f7f36a4f606018ba5fc17e18ba9a3a6854cf7e
sha256:24c0b716f7de4e8b62f6c2649c5c7522bed81f9d2635dfb220897fb2c2b4f609
sha256:2837aace0fa01f11286548434774aeacb514fdc9a385335219b797587f1c9bc7
sha256:2c1706012e3c78aa9c8bb2214ddadcee1806d70143a5506fc381cb480ac4edae
sha256:2cefd3815e5e1a841ba926ba939fed6107543a098ac637319d71ea86f6238981
sha256:2d196a9a5adabcad3a7e930f5748dafb17c534e701a8fad47943029db94ea949
sha256:2e975d11f089e658857ea22b1e6976696ddb0ff145751938d87763fef6cda665
sha256:3136ba09dfb6d7d35a270f3bf2241baf36932d6c458eb699e8324d70fbb309d1
sha256:3466e4912a1b7e687be4b00b169c113a44c3389e3bee9574782a55e969291728
sha256:37a14c5a3202aec1f8316d613038d1870cfcc5324ca76649a1c28ef75e1ac6e9
sha256:38f8ea35b1cdc883d25fed47dca75413859c452361b0ed12d5e8f728dbd0611b
sha256:392d840e9c8d291ea7843406fb706c9910557aaa8c3035e32b6b2c01e56e9d0d
sha256:3b432935ccf1c7392127ab1c4a950f2ce5bfc77a9e7751d8b8d1ffd2e59fe2a4
sha256:3d34e16d3d03f986070995420802d7056113328f9a501005791098b71132d210
sha256:42ea47166c01d8b82613c35788845c444ab105f4df7c900d0fdc2e9394845624
sha256:4638f80222d54fa07a47713db290ed4aa237014bcb61015f2548e51c90964208
sha256:4862b049023e7f882f3bb648b906f5e573e5e0c0a2b2733af8cd94870bb038ca
sha256:4c6c287a0f9ca3dc59c6820198028e94c5b4df308e2372b1d8a70d11e5922b6c
sha256:4d237d17c842bb89a04a0b2b9ae94aa40eecc689ecc898bf43e3ec948dbf1dfa
sha256:51ce1dbed9106c06d53c9b8f314154462d80fbd6cc971e08c62dc92335987027
sha256:53f3126719f57cc60f031b24d8cb2bb0cd281679a7c6b813335427de27762888
sha256:561910749681d189c234585b280cae9b894397c25fcccdeb4630b3e7d2a26577
sha256:5661a671044d3a44e53587e19c033b7064729d7de5380d0656293bf015caf36e
sha256:56ed227f4854f5fb89048a94908b16170649b93b9be4a466439535665669d752
sha256:5808891219e053b1c049b72cb8df687122135601ce2d3a3d2feb094bffc282a6
sha256:5ae97f643dbf8c3ec98aa0c148ead1bc4c9818224319209a8e66c732f7557add
sha256:5b3a430ab90f361290554fca51250e1fa0870b9bd0ee3e91d1f2c9b2d6634053
sha256:5f039febb89bb61c1a0d340daa326660f8ddd95e37a8aea15c1a1e33652b198a
sha256:5f1176c137afc26d6854e9b1f775d67851c58251ccef36f0c62eca7b3bfec246
sha256:5faaac02d2efd7a5509abe1805f2c2d8b4584e64a5e9f715c1bf27d3525ba747
sha256:6321b3643cb9cbc3c591286a07446b87863388040dfad8694b51566f5803d9f0
sha256:63f0062f38d7ae6b9579a9d024dac45d1a5845e0ef2459ff15a643969b0363ac
sha256:63f31b6ea8dfa95eed2f39e3ea8f02327eb7cc4d2a67883cefb616220bf7c23c
sha256:66713dae49a1f6feb533c9ea1b1f3466e1dc51ced8e51b7d3818274bf55a99f9
sha256:679291ab88d08f3e83c7568f95dfb4cf3f31dc5f54d9308e4f1b7b315c381558
sha256:67be9d456401e09361acba45f94385083e168e6fd886ec32af06bd65f5aeac32
sha256:68e98a0daa1521a315fc3fd134168b5076945233d6f2f48aa542d6abf569e59a
sha256:69a863b1f7677b252d0cb0383f4345749b685274c4ba288e90b3d8cad2bbc563
sha256:6bde2796390efd129cc014f1ebc4f8bc901cd931d230270f8ff594d59b2d55ea
sha256:6e1dbe4425b7fb0e5583479831ff9e41e7446deb0d006f11e421cf2820838dbf
sha256:701d3c60bacd110ff9ae02da3659dc8fe2663677c0de69044ed0c43ffe8e41cf
sha256:71dcefbbd641668adce5d3041a7575ba1b249742bedda40c713cca360eb05364
sha256:72ccb94d0d7bc305ba5b8e8e7ce5e859f95865eb4d566fa12c02fd7dc12b4313
sha256:7313a24d5a193379f7d61d48171b8526b49a141f7289729d8f5c1e312e334b9b
sha256:7558a3dcbd491c9ebf43745dee80bf8dcaaa55eca858dc102e3b48831efd76c0
sha256:7605b89bf07c3819f41c3e3b04bc13e5206d55826d6e5941d9b9686ce666bd07
sha256:77c15dfd8a19d28d758a2081d7bb91839905632d82dc0766fb9be1eac6bb2b55
sha256:7b139d96ff9cfa81f71afb8b9624bb9ef66e900fe20730127a85378ffe830820
sha256:7c69a046f8ecdd1907173edfa2868cb4f04cd704c98ed3e1fc769f899c20ea61
sha256:7e5687d86baa03433836e2b15d4cba772b6569a0a67f1b2be7956bfdf2294a94
sha256:7eaad041de926ee446512bfa8d68683e1915babb3af03ea6f91d7466c013bd15
sha256:7ec51b3eba6c258bc340b9aff9fdf43f4a82a03e8a703ac406aca9b73d7d0d48
sha256:8045c8feab215c2d7e1dcba74d2e6936a9dc73698857d13e7d572d95e4fc5f4d
sha256:87e948fd491fbc54dafbb4d7575a11ca77cb71d9fda9f0f8b4b975984a510967
sha256:8c9035eb07e50d1fab2c6b47e90b0348095dd72b66b8ad5d3b25b667eef2ae99
sha256:94b7d530cc1add35e40455249b30c1ad001489b22e0ba865732ad3cf86f0761a
sha256:9c3b62578432723f2695bb7baa21ab486e4ead011c00d85b96d23e524459b702
sha256:9cfb477b4a448911952d3b227aa3b7caa3f8d15229367342be5376a731673aeb
sha256:a95279a8228e265448367017c72efd1e01e623c186a74644ba1085a36555e84d
sha256:aa36808e612bac4e3ceb0c6a24a1c2820256d365ba1b79370d4ec904aa92f7f5
sha256:aac52fc39dde4d213a13d1114388dfdccb64ca0a946d3f3f8bbdc9e00f697ba9
sha256:ae6a314808f18bcf8386509f68948005dde761dec2f661f5a260abef29f9f8d9
sha256:af43ac1de5fd9d4dbca1c623b2033957319ec25d3ad8700b674ca54f9c368f0b
sha256:b50be4b198da07ad28f6829b9ecc6dd10b3c43e2d3c503de042b863564319385
sha256:b7d4bec180e2888b2a7ad0a22789a7faef853b10a60b1d05c3be4863ba742934
sha256:b867a0ab07f348005fd130adb349d7988305d68ba57ce89aaf03e861591df56d
sha256:bad9ec6bad092944e880e5a4778a5300e8bafa3161906dc794c3a591ba76dc6f
sha256:bbc03a7ade35cd42d34d935a270acc18c4223199786fbe77c41f8086b0c516c9
sha256:bd283d16a5f5381d5dccb9df331edade4a77b0084ef654324b96a0385c085d50
sha256:bf5d08c3b957d2c4e0f3c65e2c47a2012b36003bf212115073b485f946ccba25
sha256:c02a0edeca1270d95601a8ecfdc640250377cd72b6773a59b48655fbf950b2de
sha256:c0851bd39de60fdc14ba2896e2f5ed169999455576cd538788335e3e9ed176ed
sha256:caa3bb73fd1cf460a0781a945f02632b336368c8e2659132db3d90a736f8bdc3
sha256:caccf3d7662e08371adbb9979448fbde089c074475d6b5329d804c0eea12f7ad
sha256:cc16ea93c5849f4ca220e824fc0eff662ad1b225c69e3d542751baaa1e9da65b
sha256:ce2bfa80e48f82f2c06b2fe4670e54f7a22065a68d17ef36750747ec48d4e458
sha256:cf4028273e90172ea12fdc1e234cf685933a0666bc4898d3f50c4df75bbb2d1d
sha256:d19efac104c8f314ddc0665a31f816f4304d746a285ba40f9dc50f97601c41fa
sha256:d37a87df9b1d7f6e51933134b8e2fdb2bf45f8781aac21e74845af7adefa0e95
sha256:d70b3373ef57fa25f08a14a365697c500d04fddf830d7d2a1c8179c282dc3972
sha256:dd2123bbd5b868f25eb562de8157b4544aeeaa11d24ee23d1c6233be47ef1df6
sha256:de644e12e50e496bb075c7dc7cc6520ce876c9c23dc82f976177b64bf167006c
sha256:e138a01dc16de65d4b1371fc5f67767a3d0775c8f4f39812d7224063e3283237
sha256:e2c58b5ce08ea039fb9fa66cd7222a46de07c76dddc40e0517f6e582a98a3224
sha256:e4e5c329af0f25165d18430bc5c60c172dc47c7b575df297da58b8fc8ca98d87
sha256:e59cd8896d3e0fdf216c2d367a7f0cf7f56b770e74b5614580c76cdcd9ac77a2
sha256:e6d1596974e715a0b5259066e7269426cbcb5e916cfb9a45ba3e5f680a0e0fc3
sha256:e809d6b461e8d8be4131a428e0b511b7e2b56cee1fb58d63bcb5360e83b6d5bc
sha256:e8e0740b4cb5071dabbed954a79675d42e2608edd7674d1d41a5fb11f3d4c60e
sha256:e9db4a6a8b7f2933d3bcfa431e5e92d8d7c9d41592cdf12a1c4fb3a2f135b6d0
sha256:ec754a9b1e21c2b5cd6895e4eff86b0fa601a1bfdad2b142a2843517d27730c5
sha256:ee15a90a04b0e21049cd3555051cd985a7a0a631b839a1611da63423cc5b97a8
sha256:eff8f787e43730869bda46be21ec9f64d3a5edf79b133a915d892adf76d94b4f
sha256:f663c52baf50818efae9341014b2b553e686dfa2f1174c85e1c7c7dbf157a48f
sha256:fd019ccca48f00eec6c44e05348bca6d994a6910f7e062efe36735d15d167450
sha256:fff405699ebeb5dfe220fda0c3f50dfb8e2d3a42c7d4746e91c186ceec1faa64
~~~

### batch-2 · 중복 제거한 Docker 이미지 ID 139개

~~~text
sha256:055e895eaa9dcb6bcba9ac4dc013b7ecb037e35ee0e156d88be4dca41af0235d
sha256:094169ad612613d87e11a8d76cf3cb1037872328a7871cfe50bc852df1367189
sha256:0aa995f42b874b25307edb6403641f917a08f30787872ef2cf686b723a1512fa
sha256:0d5ab4d8431537f84565bc48c6239ba9a2f53c7166933850577eddfea4ef106c
sha256:13402acd8400417adae3e70e80e4895108a13ad4a622ad96ba0f4602424a2132
sha256:13e2eb9bc97bc00acc864c284d4dae450686469728426fc5780ab67cd11d8c50
sha256:184308a3c941749d76b784e8048e5bc210635b2526e8a5ebeece02dc03329d2a
sha256:198bc769c3c9f0ee0ffca102cc2db60d4501ffcd18b2b41b530cc99a38332051
sha256:19e4cf9b32c7c5568e375d7b4cc0e764732c875dc3220dc0ccc6e48660e6d488
sha256:1f824ac6e958500a1a7f8bb0e1fa16ff30253950d2a6894b2592a6c5db44b33e
sha256:1ff720b1e36179b2a8d97c8bc3a8cb8eac3da8ea918c43e47c72ce0e8fb5b18e
sha256:20e1069a671ebc2ffa6b6b4a4ac54a4bccc95e5e1aa3f97538ca5102eb106578
sha256:23ab1816f213aaecb572cb8452c64ce0171759f8375f65c1c33622c94f58c7bc
sha256:2681bfc3e0f079350eae0563bb95dbe5fd5b12f263174df445cf650b6152094a
sha256:26d5b3a0cefa4cb9123e077649a04012cca65354968c34aeb13ddc00ea80a553
sha256:274addab8f7d9672a8a43d650671c2fea4bd84cab8db1937c0b9915b2b7fa513
sha256:2ae51b5535bb32c18a97048c3a48e0fb5609a82ccc555471ca4557920f6dce79
sha256:2d3986123e44b5a5a56247bc2b98254c0fca0d825b99aadc701baab269626856
sha256:2dff6192519da8c0b121e6fda66533c0457504992cd935f0a9261e23ec2f7557
sha256:32f1a006cd21f129719c6f767d17e22e19daac0ee3a91cf7b543b3d527397c25
sha256:35f523215fe367b23a37487b54cfedfe457d0780f256e1aaab37d04c174862cc
sha256:3af6b8266554a0aaa259485cfd7b5d6cc2e4f474d7e6b288562ddb7d7c8fc5aa
sha256:3d3938335a5ae7e6c9cddc4af2608c69dfc9969cd61c8d8d257e7f82ab6861db
sha256:3ec80efadb490f08d04472e0693d4f0cfab5265724f7d3fabc1650b1addf43a8
sha256:3fb73c98a33c2b72dcb8cc3cc5b74d81e1f359efd6edd584b209334ad6453737
sha256:41c7dbb4ec1df2f3ee1e696e7eaad64768cef2cee8e41d9b9a9da5dadb45208e
sha256:44813d01e4f980c3fe53a7cd560bc7c6ea4323374bd053526e1cad9c3a325aaf
sha256:44d1bc5c748bf92ce9c8743638fbe9774a6d261399ec7bd80446f37e80330d9c
sha256:44d6b602562bb63c0c135ad6c0d89afdf6fecf74e35b3f09d50fe23ca5106e5d
sha256:46ae64baa4ce95a7aba76c28f24d764b9f61edbc7c150496148943efcfbe5afb
sha256:4708154ab1d1876e2aaa90cf6c53288249ddc533b9eba371b7f4fd4e5a4635c4
sha256:4712bed5cf08909b24025250b0e4acdc2502361229aa1fc172a9f148df3abc8d
sha256:48c96f8b261c2f05a85dcd3adaca90fdcd0c9e2c463f016b4a11b6ae42967e52
sha256:496472c192db674e2cacf18314d9043fe8627859fc0ece343b42992f843cf4ae
sha256:4aaeed195bac2e434e838a66925c126cf49015d2d166c4b29bfc5fca513ce4bf
sha256:4b0fce964408f1a1e7ef5a0f1d3971561079873031200f2bd6c916b52f423952
sha256:4b6b61871016c267aa7b9803bca26add56ba40e753cfe4fb3adbe0027c0ee1fb
sha256:4b99961c297e4df3c344ac15ab375da48fe07dad969fad05c92ec6018c5de61b
sha256:4c76e755cf5189b86867abd71fc4804149b75717a0b3428d90803b22a63edb16
sha256:4def24d3958d58e34d109c3bd6709b53579c23c4224e27829c2d049c2438de9c
sha256:4e3c4455cfda3ef4b33b3c4f1b330721231fe84d74d5d25cee0d6e8314d2c1dc
sha256:55d2a34dcb731cf8b824910c4d24480adbe1b0681cc67fd1d60bfef2ea87a4f1
sha256:570216e83f1d9faf59949d7fee5f50b29e40a942fb13907f1ea8e2ef22d66d16
sha256:589c794b8a6ca419fef5f2d3546b77b59c94e0d2f1b7552790f3906db7b4e43e
sha256:591394852b70bf374d2f72cb9a74ab899ef0465a6c5273ad2a86892c44e90466
sha256:5c799f7a7030558c86b5ab3f85c8fa5c2de06f041ace3f5e7b15e149b7c97837
sha256:5cd839548fbfd6ce2e0930f877263fa041c2ba37b555c65feb9838d9ea95ed65
sha256:60f4a6047df13ff7a9dd52b6d67c2a7f5ed32dad9fd38d9a15728d5ec8a81429
sha256:64ed01c2cc5b8b82c7bbb3ad0b056cb8a303799f87386439018e2808cbf871b7
sha256:67d0156105b2e335915cc3c71d3489abea9e3d24d04a59de50c6af568a6ec4e3
sha256:6916d12c2ab9498c9772d022603c189b8dfbd8f84e4a7bac6b35620a276a9c15
sha256:6a975625037bb7ad793647700d21245da367f007c5ba2baf01e9318a71b204e9
sha256:6af42753759f3911dae824cee86eda82beed9d33f7809a1db85c41af7ddbfd61
sha256:711289d3acca39ca9f12c3f43fa0fb807877da2fa2919ea667bdcafea2e6ec4f
sha256:71da6673e6048a4eca6d0357c2e26c78a2cd25b3c57da95d22673f41e7a38c83
sha256:72dd1b6ba3a17e6f12c407b79bd6c996f9202f2320700b8e3710705d708a44e2
sha256:741ed786ebf587bb22a47fda04bc13622d9323051cca0dd0c1667e6a8a4a3634
sha256:7878a0b9fab44c559d0ad4fd2666c6dd0d021a40c2b258c6597906748400916c
sha256:7cb6615a8204b06705b3875e82b77af3f58643b413a701894764db4ce4d169bc
sha256:80484ae252569650e38c4d888843f6a7240d1974239d0df59fb78d7829d1a8e4
sha256:810eb668d5f20c603ada1cf63734eb454ec44b6c1aadce9a3b2e165ff677bbdd
sha256:811bb84ee6a2dc26b35506b669a9fa2f6fd17a46f7d4e7c82754e159d644030c
sha256:81da9ea023b71d058d0dfd6410cd27ce2150997c739203a52b561684a8008455
sha256:87ee668cfe8308e8452e3b20eb677e83af156983d5390a82b1b0b08b98e55cde
sha256:887ba42fa1a541469b43c773969bcb6a013bbd4c139aa4e6257dfc3053506525
sha256:8a0ca685672170267326778d513e65e4df3d1181472dc561cfa7bb56ba7c02c8
sha256:8a8de9326af46ffccb27e7272414765a0ea9a65082843e6be07f7743163b5060
sha256:8f78e8d19a8af28584790a22a04edd096b63819c06669468c15ee9831e94e2bc
sha256:915608ea1828e4be693163ab1bd091cee557f43ad0dfb8b591fd374f7415097b
sha256:92e08c503e08a2d7d5fb7eb4288b5548e93ca4ecafda6fb5a6540ccd347b5184
sha256:9693fe0c5042873551ad19776155d663888a0f2c47bab3f341cf0bf4975d8a72
sha256:9943c78473411ca86c2bb63c116cefa5dd3b62e21b924b7f1cb68f21c2b2f55f
sha256:997efe0d81a5b8924e230f4d57c773d615eb9699d634603fa66cbec06acffa06
sha256:9a8628f945c51b17e5fec6c4f71c105c33898e7036b77d66feaae110424353c6
sha256:9d6067af9fd22b9ee5396de4c5379138b9af650d230e48303c468cdb35bdcb2f
sha256:a1dbfb2e83f9e08e08ed38231409a38a922933fd7f95977ae1d1bb13aaa49676
sha256:a2175f9d0d1dadab9cf24427e56654a5bd9229c97f49cb79c66e289127a0f8d1
sha256:a72667d3995f47cea24a64e6fb97dc4db3baea8ddc3d37af45f583aae9d11794
sha256:a79285b5bd8cdef8cce4066740c7435c0142b0d4cc91c01c6a829ddd5a4ae395
sha256:a91fbdf1100c923579503c7bd9ab70c0506be9bed6965e97049b26d2664afb39
sha256:a98f4aba53d301f5a9f2ca56e358c8ef1f44ff8a6a9edd84f3c6dbdf869e7f6c
sha256:adc7e00430b00c159b335688b6a3747451f19781bfee6d625fc842ee7ff7d8fc
sha256:afa91d175db898c9fa4a7efcf8445bcf18d5c7f4c6c8821711675db8c1d737f0
sha256:b044c8a07a3136a013b8a4617352e78f0ec9aa0e8047474d5518558b4948f2fd
sha256:b0665187a50b2ab70a6547fa84571edcf8cde0b917c043c2f4afaf75993fbf61
sha256:b1b8edf131b2bf88d0124c30127fcd76b35ba21d90a8e52406813da7524ecfc9
sha256:b1f372e0d3de65cb42717d72f07b0a6b234afffb9c1e06e751655a939b7d59b4
sha256:b5f2a365c3fd63ad4e4feaffc3756a23b276bebedb6c09eb65fdc7e1842d1fe7
sha256:b69a96a808fa9461a77bb605da3ca0c34fd5b49c8a4383487ac5690fbf2a8a69
sha256:b6dd8d223091568fcc37427fd773cb227c4f81d6e52ef541b8d4001410e8e19b
sha256:b95511bb3521d2cacd4b42ef6b3a3eee12ebda2d082f2acf676c6d66f6577f66
sha256:bb16bf78ef92ebf0a27b90fe266f962e1875a871d6d7f69c2ec4af8e0dbb7f1f
sha256:bbb2b969a87d51275c980865fdf040053be1e53dc763ccfd36d8cc9b51b7fe54
sha256:be0c9c18d6d3df1931f99c9fd7267d49bd9ec5ef0cd16914c00b306aaae9dafe
sha256:be50ee12d8703e515c1fd9e7fa3913d757a93e9a13109b795e5dc72f87e7f7db
sha256:c180ce1b97620b7940505929d8e321b20e2e80a83c0e627db73440f848530569
sha256:c32bd100f5eaa82d0a400199a3936f04915fc6492fa8c9730573ed8f90e241d0
sha256:c463ff7431a5964fc95be85a428f1852fe6b74215a930cb59ab2cef4fb2c339e
sha256:c49d97f33192d10a8b99a8291dd4a6efe17cc06211489980a3bf8abb0e072d22
sha256:c50da37ab02e0a5c52be0b2609634de8eaf81cd0d049e77c14ba84ad76bf4108
sha256:c6c1980d3c4a7ac6a826cf6e253f29beb484309a64e5df8cff445170e20e7acb
sha256:c759c3802922e2de7428da843c55224e23b45b166064c3dae1aee6b6cdec803c
sha256:c797bd3af109d89e5f5b1e4685a635b59867a72cdb57756f62df1d9432790898
sha256:c9a371813452a4398ae5432be994f37a11a02a096b4a84e0a6a422d8d805c3ca
sha256:c9f3d513565cbc07163df0405ff4e8bec3e666aaa36f06374e6c82877eb29c9a
sha256:cbc490c46db85cfa8d29977a4b2a44f5eb6788874c0f91365b4cca0403f18d30
sha256:cc1bee99f571be4f8461374d31c4f8ecdabea878dc404a5f800b2546706792ec
sha256:ce4986f4a05e699def8e148778a3c814ce7f0fd6c746fa3fe0aacb0ee4e559c3
sha256:ce77f758f26a28eb3b357ca8a847a334e9898a6373fdc1631971d725620ce2ee
sha256:ce812f22517597293333dbbe77bdaeaea5695b91105ce1dbe82494d438c2027e
sha256:cea16c85d669c2c7317abd7504ef8bcacb5098d13074c805a0eb4eca4b843047
sha256:cf01fee4f15d37bedbbd33fbd312c7def7ab0728236dd6e7b08fdeac6eda6777
sha256:d01397b8c5e1451da5172998197aaf777e92929951b0f587f4b3da24c5e25de7
sha256:d0ad4975519bd43881a0cb4317dfdb0319516d90a325d8e2c397c56e72b9eace
sha256:d1109ba519f573835945882b351759b7446623037a3d33d3871b4464b7b957fb
sha256:d248a1c89087aed203f93b4b005ade6ab25f27beb847117f1ad69bd9ab319930
sha256:d555864b0f7f0021ad79cfc17a2320c83f3e0a8754a4efe35187d45a41124764
sha256:d62ccb2629ad355d3cf42ab8524fb7df2a7df634b48593a4a1dc927d58ae0daa
sha256:d6a6de1754035597f6bbdc671181ab7807da7e080e03ac5fd3907f10ce5885db
sha256:d718f2fc5e3d7db415fc5be4cbd01f39a9f55657c47969de91de6b98a734d35e
sha256:d7697af4fb56e980e30d61ede8a42ec56328a1e9624848ef66ea82427059351a
sha256:dac9dca94980e46e670d3a49c2d671e5c335b1ad38ba360276f67c911d1112fe
sha256:dea0a9da77e9de909ac0a86d97e18e996c8fe9770a1f718c724b2aaf353667f9
sha256:e06b02864e1dfa0a517b48e3e6e683fc731523c3f6e5d397117a8652111579d5
sha256:e1eb0b2d84e81a5807e0fae959c62dc6e4687cbf40bc29e0d9e6c8cd7171ceae
sha256:e3fe78c09eb64936a580248aea7bad93738243d3c8a210a36d4097acf5b53a95
sha256:e9d25f6dd240c1bde148be8f5fa43bf0aa3bea910ce88514f6070fd36deafffd
sha256:e9e55e32f5240d099b01919d169358bd249d091ee8ea48e9511193c92846144f
sha256:eb06760a6defe7951127d9239107e57069ed86b73929d015e5ad0a9739430419
sha256:ed7682a4a37b043a84cd6c6a9387f5efc10e14ab921ad853245d63e79c32c5a9
sha256:f13c365c248e67b579c147a6c913fd0a3a15569eaca1b45e406ea176b27010ee
sha256:f1c4052d31cd558a5857d3c4e31263ba2edd229d2ebc48ac02fd92250252e1f3
sha256:f2186e56dd08d309d5c31afb751e11da52418d02995f0d8c46793ee96c032b3d
sha256:f68ddbdc28d04b5ebc2c95d4ca870958d94d8961c502fa95d54625c672cd7f2b
sha256:f73499e9437895883a42631d4d3210a950354ff46ab2f6a147cc1f9521480eb7
sha256:f92eb13f8ecdeec64403ee7ad20e42a6265c7e5cba5865ef08f8a736c34cae0b
sha256:fa1c30eba08cecb8364204dbb566169aa504fa6a38c5c4d3c6268b407bf7523f
sha256:fa1f704b0b8943a6e495ddebfd7a2bf4d4c91b81ae6bcf8caa16eee3fac70e11
sha256:fee95b80995f03a58501705ce3f32e5b35e54de5438258290c1c512e6bb96cc4
~~~

### batch-3 · 중복 제거한 Docker 이미지 ID 124개

~~~text
sha256:0118cb965f60fd6a0bcb3c34485ca02d3e1d2a0cb271f87524c460670387da6f
sha256:02b61b0b39645d64215be015b82ca31ad7d9e483bf2b94b8a4373bc7e34fbe18
sha256:04599056b1c5cbff0715d951095fac5139c21823db13f46e5095f0102e9ead82
sha256:0680567e63cfc1657f5eb96959fb79302aac70786139c29dd8a61f7da5feffa6
sha256:06c75bc9cccb6f96f9d6581b115c51f7a35e5ed9a7c84203c4e586320c29a985
sha256:07128428c79eeee6039fe72775be6b9140b736c8a3e038c1c92cca433b961353
sha256:0984b95fdcb0af7bf2169dc204106919bbd2279495eba8b6e9c638358d00c31b
sha256:0db9b36053d41f3d2875f23bc60e84bc01f5803c756969820e256c244b8abb4d
sha256:0e1714c25bd96b5eef533134009514dff70cd8216299d6966a5b470b2314bb26
sha256:0fe9213a4ff299fb97112f5ab4fd3f0ab34d266b79363952c903fb05bb511427
sha256:1279ab00c0d5d432e2d0e0e06b61b4f3ec27720023961626e8b73a99a3ee6205
sha256:154bcd87bde05778fe323b1aa8fff78fe877819232f6b2cfdabe7f9ec62b39a7
sha256:1637c4f2891a6b1d5d01696769fff2df593de8c6712e120572b863f1b4523d7d
sha256:16e210f921a87683e9c1f48f87804ae17d80f976cd789c602eb6adb01dc90d55
sha256:1b3d6e62f46d4b476eaad25516cb31f1c12d2d39326e37fd238da556aa4b1413
sha256:1b4283ea643534e504dc6d0c0629cf3006b04b8e7970457f4496b2d72435ce0b
sha256:1d97853d5ac993604de522512f98ab75e673e135c973f81fa854be2a025b7e27
sha256:1db503b227a538db4a7de39531f6648952e0bb2a913e09f8c7bf5975ca4f15ca
sha256:202d12f30b7a1b6bc633d21050a5ca38095d1ee049b7118aa2d9758b6ecdf8ca
sha256:22a84cc08cfc063639d0914e02f7f9534dde7a9976a00ee5f27ccc0f97ecb222
sha256:27a6f552db5b24df716b993b2f01026676415579b380d4601ed8cb2f5abed968
sha256:27e0064fb7d70df122cc784c72766c483f21702febb8d6995c71875e5a2a88a2
sha256:30296379606d31b7a1b92a0945f795e600756b71bb175a83aca77030e32b8733
sha256:3149f593b887102e8350809f90fb6265e3e1cf9bb2f13fc9955940eba3cedb70
sha256:31d9b661daf0d2f66a436a6cb989171878ec7b703314e6b50c603170d72a2c16
sha256:32e7d6f6f80bef87d315e9efaa21e678167d48d1098d6f8cef5a898c490aa3e2
sha256:36065aa7bb4f68104c1e509f4729951a76403b1d2f7939aa951c2b2e99871eac
sha256:3641a69832f33fd18f58842cf266c4860242b5db0793f295642624bb4ded4c90
sha256:3a58325f997a8a202a0e3b919eef2fd2bcb8ba5127aa16f34063f185f5470459
sha256:3a7fdba602fd6dbb3890cbf8599d6757cd6c56e46539da450998827012f4870e
sha256:3ccb12e7257e3664a7cb78c938c3b9b2796ac8a9b9ce214e78ef9c45931f69b2
sha256:3db5389312d54e5afad9ed88a4f7af46b9727f2201cd46aabbf48753e81ba0b4
sha256:3e601bc01b742e408abb0c0fb7706b00193e3b1e315a1a94fa08003239e435d7
sha256:3e67899d9bc616e8a6256192b3312b794da840698b50dfa0a149a1dc9ec6eab7
sha256:3f6fe4be5e593dde57458a6e4b6e04a573b9d67181cf8b5635698e6d9e138f81
sha256:3fbc4588cd29d5d691ff4980852be017175406ec0b10182642476ceed78a04a6
sha256:41cb7324dd620b03d9ffce1e8b23a414939dbd5353bc49de3e0cabdd78525bc4
sha256:45edc281de7b2d59a107cb77787c56f06ef0c1c54bc7dccd9fc8122b0c064b2a
sha256:46312e307409231ad43044f0f3d64e1d189e2eb0262a6f3406c657e037e92b76
sha256:46ddedf6ea8c329626296db46f81d3254fa0226bace2a6c0ae8b33cc5bbb8e12
sha256:493dc5cf3c34c24bc0590bb07cd2412d1d5a6fabd1d178905dd1d4efb36b8717
sha256:505499d3c061176c05b81b48f7809900c89f1e49aac567dc740266662cceaf2f
sha256:55c0af83bef579a49c3e31e660bc625f7702139cef70517f7331134b5f2c76b8
sha256:564bda8a99cc719f3dd3e43c84ff71de089270049cac46188c384e5a0a957712
sha256:5a039fd051a53fd2f094131d0c268c19afd42f0b959b9d0b86c71fd16a143aa0
sha256:5afedd2723480c2eac671ad5987deefc0b7671c827718c75f1c03c013bea4f40
sha256:5df88c2ff3590bf464a79a9deaaac48efaca9ecf729191bea69613c45917c406
sha256:5e21697e0738ae0e0519beea265ca3103db5aefd75ec0a5d24e8e8348c49250f
sha256:605d969f829c96a77cb1efa60900aa217cbb88dcecfc7672aa421e334e2ad08c
sha256:62cba1bfcca380d85b7d35db5de87be0bc3333952ddf4f9a1c6b4995271ff496
sha256:6675a871cb0606a3d67286fa06706ac0894b5a0001dae7a59bee695bc15d7f72
sha256:66d385ac328f69daa201fc5255c6b415048a32bfff76cb4c3d344d7446c4902e
sha256:699752c66afe0477e0d6e64838501df33202ca332a70609a2cc251ac0e23d7eb
sha256:6aedf01789756aa6db6594a14d587e41b5fa7cb577818eb507761c617caf43fb
sha256:6b4aae978d7f97e568b6248fba77e44adc284d437152ab5f61a1383bc1b52803
sha256:6f1b42961cd3cf9adec12fdaa2368fc598b62c8ec4ea6e03b11dfdd9958b095b
sha256:704885ea57e61256d9173203fadd96677f0a192c9c0b06ae3d6e195664dfc662
sha256:72be72f786d2fa6c093d5074ca2a97e6c3aee5a8ec1b05398f9e3f201bfce898
sha256:73947278c86bd1e5e4290f831f7db3b6bdfdd4f9080a25817efe3ce2420bbe59
sha256:7471e9f9be2a68e67cd831c882453a3ffefe093fb03ce25dc2bc71603340cfe6
sha256:76f22393b7894ae084ff4455457fa6c968aeb7346db6210aec8201e4199d70ff
sha256:774e77bd9dcb97742c3be602c8a0b9e893c418238c22e098137394a3e5b44853
sha256:7770491760ea49c1ae142340905a99ffc1437a0d424cb54c9cee234f021f2291
sha256:7863c619b638b1697d7b39c7fd5e5abaaea871382d52ba5944a8262789f63858
sha256:792d319c449cee0da9edefe4aedb1198a7e9d7ff66f570a80f2d37935180f96e
sha256:796fe5f6981ee358f7cf117370d1e2a7cab520876bd2c3b6732aa11b360174e1
sha256:79e080c3568e337a3bcd9bcd6c9656b31feab118edc93a36dee824d058122b0b
sha256:7c6a7e4d150a4c457a9e645374332ea4ed42b5829f70e9adc5442fe33ccb0fb7
sha256:7c8a3207f6db30ee28c6a9ca316a3ddba036a9660cda26599d6621f8b7379d49
sha256:8006b31e58b51fc39210d31f098d13681abd323f5373083c940b3a098c4d9499
sha256:805dcdabfc44a4cbb61151e1009fc627dd20931bbe12d0110e52989461fb8d25
sha256:80936432079485251936ebdfac419ae91286fa26ad55fa4b10efb592fda13493
sha256:8384cb314f2753096bac81e957c8bfa6d5537027464a45ff029a85f91987ca78
sha256:84702c4f33c46be76c81ec72819c931383418811a76eb25cddbb832070a607c9
sha256:86ee843d07b8376924226af96ba056bdd36d1ae268480c93f315a91aee5b0345
sha256:8824d71f00470c7e606017e38ab873bf5bd50f86fab09a5c73b143f90c927102
sha256:8c245f4d18a6d4c2b9faa7d9013a6f10df531ec1ed9cb61dd39d13d2e45a0837
sha256:8d2a2ec26db23ac0e174436b961d3cc02030c9d6a4431557e5ea541f69605c05
sha256:93785208ee430ab6638ab3d529c8bb8b719b0291ee941d13bea20ba3e64ff15f
sha256:94bd1a54f55baa691bc692ee16cea1a35e019ea9278d5264e91be20d9df7de34
sha256:9acda606a94eb9c0390dd1f8cc1ff08295c1c5256fcb1b9e116c7938da07374b
sha256:9faae49264e49c381ac163639ddf6d1c580cb04e852aac10ec53e1ea373008f4
sha256:9ffaca4cf9b5870a393c56cb8f9d395c2027cd997469712dad3e74b830f99de7
sha256:a1eecc9c867945890fe707514e7c3dfa8cd3e3598f7d9667f26af5d289c2f21a
sha256:ada3ef5f36022fe729fb3dba66d560999ca9177604e15da15acd914637e1a9eb
sha256:b12fba631d3ed8aba18dd712bd5f829ffc79cc61885eda84aa20f2c59c9e96b1
sha256:b228576995e0d73335bfbddf82b4ca621ab39b346367f74bcf0b24191e5e8a73
sha256:b244905b1b918dbdbd874b922e83617444353e20309ec31bd2c5eaaaf48a5673
sha256:b543ba121551f0082c7517bfa93573458cb94d8e0f44b205acc0a40bfc8f0d1a
sha256:b5f41afeb7f7c9900cc3cde455bf977ff9ef9a1435a5fd0ca54873f828b7d5ab
sha256:bc82c4d2f5358de7b4fe48565f1e1d13f21bb8d60f48b31caae35b2ebe0a8266
sha256:c02f7acbc23f289727c947d3a0f7423084810f0688a22313ba61f7e5775cf375
sha256:c3af66a81ae1837c6489bb59881c96a6aa2e0c3e890676222c4f1116cd99993b
sha256:c4e2c5a64c83eb1f198e0585cdc3dea9ca18bca3820b92d8d0b27eeb71c223e1
sha256:c75563bc84b1c8b93b11f43a2cb4710845971ae959b6ead819d1cd36372424f3
sha256:c7728750d3d7c9699907fc29091c0f6d407d0770395046aec609fdab218d6f1a
sha256:c80f1c6102a2a65548789cac5a6dad21563bbe167d72d60bfc5177eb8c9d8acb
sha256:c856612af377d2817cfc6645c441874b60261164af75e640fc8646948112a3db
sha256:cc8fac857ddfcaacd1738c7d8a4450d5c9add27257d0d9e14510dbfb03d3f9a7
sha256:cce9c003c6e20da536d53b49e9ec2651cf7dd99f8aefa2a0f8d5461c41591e1d
sha256:d0c2ddd190bf33fb4d8ca8e164524a85e6ec342dcd9c90f829fd736852930226
sha256:d159727afd8fa193ff39c59c5d1ae7cf0f1363ca78dd68725a20e8dbbad3a28f
sha256:d1e4bf92c1c63063faa049a6df5226de4acffa41194da1e46bb774004a5c2f8d
sha256:d3e88ad394d9b805e6e2f8b1ecc94988ec5a1505a9259b45c4ee81539111fc48
sha256:d3f9694d746c9978fcdf61cb05732107d62befa9b22e0dacd9250aa6d3cee2ab
sha256:d41d8decf5e6b5098494f02a9939ec8943f5ecb629c2a627e989bcd76b3764c9
sha256:d63eea8ace5aa8e77f6f9baf2e72dd62cac58f25b58662846da8a45dbe99673d
sha256:d7e086efc0596dcd8b8ab9441e77bc7fcabfc5fbb243dd8745aa7570b0ebc536
sha256:d83c16df9201b83e4eda25e1b1f723f00f4731b01f066e0e56dbecbc296bf599
sha256:daca93a78bfa3ec69f132ecec88c2c813bc8cf9f281e1999004cb23131b2bc29
sha256:daf5842bd49b16728ab6c3518f6465a06ecb119208549a74c64b69b1f3b70f18
sha256:dd945581640982b57a69e5ad65606f4ba9783a0d411f1d39f7267338fb3bfee4
sha256:de6b80f520d6dd7e766a56d1da6104cb3108b9f15b13fc30c0cf83144f7bd55b
sha256:e0d54a0d1255f166c69ca623c58c599a99452bdf3e531fce6054e89f9a88bdc3
sha256:ec130a29535bc28d14602eb9af1b37919742eb58c0ec55694cab193528605d4a
sha256:efad02392ebaa8cafb6fd3c55d6d4d1d6b73facb1e0c67f52bb92f2562fc5c1d
sha256:f15e8f03260d1308e0086785d66dbd99048b75bd140b41e3737d2588d1726638
sha256:f481af0ea214abdcea9d78e0a1546d2fe010dd8885979e1fd84a9de91d2fa3d9
sha256:f4b277b412bcd9b99bda58f6a6527fbf588d847fc48fe54d7a5332198cb8e615
sha256:f88c2bc7103fce1c05327e0088bccb21f638394ff6b3ce9be83fa4c8316f1a21
sha256:f905526f0f1de872103c4ef9e078b4932ac9a81027e4252e34eccf903677f253
sha256:fc9a8968e128351a58af9abad7b4b466c73726b5eaef190f19f30a0b714e046f
sha256:fd3a71a57d16a269c30f86fe77fc96c834378953e60997c0faa371ff4db72018
sha256:fe43eb1336fe73159fd56fdf27bdf47a9146759003a4cdba190551244ffc7174
~~~

### batch-4 · 중복 제거한 Docker 이미지 ID 135개

~~~text
sha256:02e821b725c37b55d0155d17aad4f48fd91dd0e268315e60c813977055e0e8fc
sha256:03e67e1a27af488258184e26ab131081a8a7f872f6f6e757735ae359f7a79fe8
sha256:04a87cb9a9c18c35cf44615237bfdfe5939e451027f670e0bb53d866e81c2d8a
sha256:075dd6d6091986a5e3e7e42424fdbe53ff51ebe7a544dc04fbba6f2257175779
sha256:08ced2b39dff2800424de6749f583966b686137744bd1b50166857ee612290ca
sha256:0b50dfb06e987d8b4b0714d23f209c0a242f7e50cd98d266c10fbfe6b7c3b2c6
sha256:0b6127849dd8c81915a45a71e2796e4fb32e2758001e5b054082e02f3dff0492
sha256:0ba911cea56a983db9e6dbb02ea30550cb370af88590fbe41318f511d292d3ce
sha256:0f1b2e8202bd0775685d1a743f277352f32c94ff61e87ca19f64aebaf62d73fc
sha256:10302294cf1bd9b00d37e040cdf32b06fc43a75d6b514ccd2dd7aae41bcccfcc
sha256:186e1e9cedb92c2b0569cd98a3e0cdca9324b2489ba217f2e2eef0e736965b52
sha256:1b99416a96cc064092863a9f7e3ba1283176d048c02fb5eec97e3b87c7d63d83
sha256:1e49e7eadafc7ce9e3468ff870471bac5083f3d915a5914ea05e7a80ad0d6e52
sha256:1e713b5c019cd0ba08b5fde2fb3b30aa274f0a2223520a020793156a30569b24
sha256:217ea1df8b2703cb2a0305a6497bfcae8c388b46b6a7e3194ea461686430446a
sha256:23a2be0e3562d5a8048bbabc48eaaed61f9133b08cdbcc761a2fc668c1dfffdf
sha256:23eb2b227e869572c40028f47aeffb946a2ced3d0f6c2f23f8e11edc964aa10a
sha256:257cb260b2310b2a09cecf01bbb20b27ea784f93cb6762996d719cecc204eb8b
sha256:28cd5899f5b5ff4fed28ab4b92bb3bff1334ee0bb6cad5aa6b0c34eb811bac78
sha256:293373d9a9e094d7d76e97867019c198cfdf634d2c12e45950868815c74291dd
sha256:295af4e460c8ee359b087696e1a9e7c1de1f4e562b6a818c6b3d4ed787986aa1
sha256:29da03231377f49b16d6c1bbb1c696ecaaabdc1a50a2b8fb1cb4b9863a8bc4fb
sha256:2cdbc34e01ecc66ec7d1a9ffa5434fb1267cdbc72678f8860fcf70fa9e5509f4
sha256:2ea79e9c08662446c72a38fde744df1338b6edd742721bb56253afe2b979b759
sha256:322015b00915ff2819e579711bf32d6ec9943785affeea70ac12b1bd637dc16b
sha256:32732ae39ded3adfb17e7440c913a7d957a418c8d4de6c2e04756ab674ce5369
sha256:33627110fe803e8d90a5ee9bcfce3c5e70c965f7cf3256a406a3e047e1aa64b2
sha256:34195b1ba440db732c0a61f757af8293764cbaf759cc28033f93f81c935c7b6f
sha256:351915ead77e73dab8eb772eb066ccda8365cd1044bb76d69fc0e4dadbc63cbd
sha256:390e78afab9e576bad8cab8dbc2a18f1ba771e68fd40f377d3e35ff1877fb767
sha256:3a3c8d0f68e081594c2a7f4c12120cd05c8090d4dabf49a695ad27c7a21bccbe
sha256:3c1cd3014e370671f6d4a3f3510de5c29843c223017cc8e53b948ad53f52cba5
sha256:42f577d19ecac085820d45c2aae65d2800bb22e6353f5191a4f3f5fb95f634b1
sha256:448e63676aa328f70d56b88545d4bb03fd64035759505f45316f5165f819b7df
sha256:454354b21985540cb67ad89a210acc56fb958e4c7ef3dd54cd0d965fb8373165
sha256:45cdde25319aafe7d9fee9a085b46d15b1a6bf6caf2ed8bb7af44d5b27448860
sha256:47821e96ef3d51d9f67f81d56b2502dc10ccb90e7c19a7549dec4b0256cb8616
sha256:4a7880d766a3983f4822e6e8db40c5843798e907c976e0bccbaebfecc62ad242
sha256:4e0e0a30a227920b6832c07c6edc0d8a9f420b99b952c2ba3005162a72e44b15
sha256:4ea9236db82a16f05027e5a96cc0a8a18b00cbf36a2214cb93266985839564dc
sha256:50a728cedf50be003027a5dacf755e3c56b8983597b47c2d82d23df81c9ad180
sha256:5184c37d4413ad8068e2f8a4c02f4de104a9209d147315b38164e39399954977
sha256:53ecd177d8dceccea0ad52d9537b0b496389d65f329db1ac02a9a850e592a906
sha256:55a7a3fe9cc83a948ba5b2d0669d5b4c75fb8fdd0460aaea44de6f4e01a016b8
sha256:599417f86ed9f29b20a9c05de28bdbe7e616e3bbac7b897780f584946c3c7137
sha256:5aaf1ce78a8813507e90bd028b22e2f66dc653eae322cd16db3d8596324c19b0
sha256:5c1533c57790cf66cc0078ca7a154fa2db65dbd63dc5682e4d440332965977b3
sha256:5fbde529cfee469e9067d258aed1f015b150aa3953c53a879192e362fa1923ad
sha256:6007c34b3a76ee60977a55c1c4a368f9431ccf34636b5a385226e380067821f0
sha256:644bf61136ad932f7a9202c47b75245b80eb24c3ca53d7e08f805f2d4d6bb468
sha256:64a2673ee154ca0f007f25e895bda1d2f9680c4df09d476cd35310ef833e20d7
sha256:64c24c7aa0a9388cb22440a7d9c7253b12dc6f524ac116bc5a31d12d9b651111
sha256:65282cb699a5e19999d06d78f291a054e49cb43d04bb86ef351ec726446063c2
sha256:6815a16956a0c5437fab3924c2d671ffbd6682b296bbf9b8d7361ff93a39907a
sha256:6c659e7b2e329e1cf7ffbc2cbbd58c61b23aa9c3fa706cb0c94daf9dd31c8ec6
sha256:6cf551a4cb6108486ebf4a1c41a869398074dd9cbb66d1294ac6cd05dca2159c
sha256:6d4ab156c9acd035b20a29241b1376f77cbd1439a8f3b9ba637104c572d85eb4
sha256:7001f38b05603ae5af4f355ff6b5011072fcfd02d522d59ac1b4e76761a4a652
sha256:708db8052876ec2470b6a256cae94f718dbe72d70848056714120007e65e104b
sha256:70fedd929cdd930d0521844da5d8d66ce6aa592a594108b9f858d77bfe7339ca
sha256:712aeef4038c4309776d44c37cdf366ad3bda8a7e675f35823f784e301a4e825
sha256:71b56f6361d417d66f92ce34f50ef1e14a955d2c9a6f8f239e798374f57063d3
sha256:767dcc98f709e614df58d36447722f7eea6c8fc97cce4f6d50ac4aeef7b175e7
sha256:76aa5a9e33bd7b09e6e269ae1a5b48b646da32c11d7e092349d01f5a623f92db
sha256:7a0dbf4edca7fee5e35cbeafb05f7b75921a8944ab4e231435e801071f30542a
sha256:7adad15e8a6135bab9825fec4fd9bfe7e17a03806718109d2b47af4ccf5bb522
sha256:7b29f9905b22cc040050951d0b63e99fefe3997d661fa5be28920d2317039bec
sha256:7cad68d72043fda843a9200d7cc7c7fed2beaa0f9cc1ed5ddcf5a3d52d35b810
sha256:7defc2dec0c87011f06aff8e880e1ddda7bf1a65a62b1bbb14bc34a8a351ac97
sha256:7ebdd2d50663c7e15d1a0ccd296e7f80f5164cd8f7b1a23650dd25885a955907
sha256:7fdf3787081bd93acee5109c6fe048b4f598bb6a12c7953b0ba9b48de88241d9
sha256:86ea1618a9e8a0caa7719e6a77da6401e67e463129aa4989b73c35b67fef30dd
sha256:89e4a87abc4be6f084032d72b05b8a62d0dbede90c8fde9346fc26a43315facb
sha256:8d14f7778e0487f2e7a24a4a7d37a90fc3b3627517140acadda1e71cbd8265a0
sha256:8e231f5ef327747660560bc60a9b9dc95f7535dae24ce438abcf3f1891b0b0de
sha256:97b0d683384761e55aa6c51cd0028af4b29deaa2b25515b6b55888b5cb1236d9
sha256:97d268ae2bda0a218aadfe70280750ee4857a4d2eca48714e6193d22fb30ab91
sha256:97d2cb0c92c88c2ba50f9e5a5abb3cae2f1fbad87b7f35d0755423dc93777667
sha256:99a8ed11f2fce9ea9c52eb19eaf3e84af9f1b99903f3181492cda8bb560d6173
sha256:9ab75033b4aed2ed94d344e52f316ec77ab7e4a017ff51a520577d32577392f9
sha256:9bb1a88786f2a6417621ee059a0de62fe8f2249a344b943118aeab5485538bd2
sha256:a31482c3bc55fe2e81dec18da85af625799765a4f146e16b20f5bd188684ac2e
sha256:a56e66e77a5d2042b9a9ae7e573b999cf113c3a9dcca5aa616f3913557c6d898
sha256:a69fdc65d4cb491b040458ed1198cb72bf0dca347c81d950c48c43949e371c02
sha256:a8e6104c6cb39e17eae2dd112a82954f166a532d384a55ec65d72eb40169b56c
sha256:a94e229d41b86ee7fa42a9ef296b801b315b4f72cabbec9ab2f04e43850ac48a
sha256:ab39ed781f26418d146b895208ea088e8e1e8705f516f1bd977b1f8322fcf1ef
sha256:adf92528230940ed4ee8552705ab809f90adae96781586308060d3d2703506f3
sha256:aeb69ef34c1d8caa2eabc3159910ef82f3ab59a839bb90a6fbaba1b1c3573069
sha256:b4db1565dcb46ba9c87b86dc661fb8ae2ba52e522d7c41e6a3a8f3dafdcceaeb
sha256:bd68a4c1257692dcb6bcfa37407215d8d4879e571ce66794b435396ac6c9d239
sha256:befb2e88bd6157246925885ede4b035b827a23898a8c73e21141328a79085a78
sha256:c356790cc95ab8854435283684e808e2d3d86388af60c05398d4dfe61ec8574d
sha256:c521ca44f33dbec9e3699b6ab72749f0d27bd5a0906f41df02abdedec143c7b3
sha256:c5dfed7a2f088ddfaffb4edf88de12d4ce1f74f21efe73cb7f1f829ece8e2ec4
sha256:c5e90b6e563e731468668d93f1b5750df737adf63192441cce16b22a325f8ed4
sha256:c797aa0ca5ef613a5b2604e97f5f0bffbb42091391afe6cd019d8375b35e1cf9
sha256:ca2783c7ceaeadbf6ff919bd907f1145b9a35c2c508aba2483dbba15c8e1f6f7
sha256:cfa04bf3e08f0cd049cfa73336278692f352c935887795a94e11ab1ced3f7f02
sha256:d0a72e65c6c173f3955aeea9833559da74437b14ddc2136f963762121e2616b0
sha256:d25464da79140ebfc19476b33caf404ca0b2655716ed7708f34db6c9133bf3e3
sha256:d2ae9dd450c32fbea9e37ba36b87fb9ae69c8c7ac48a99909df27021af44669a
sha256:d37bc040464415933e3644ee19ba36e0c7ed0a2526d670367c1aa7f67240f1c7
sha256:d4e69f2280934ec06143ac4ee94b41bb9b774ee5117307a799d7cefb8e754808
sha256:d59d577077c435916d084bb7ad9b99490e585a5d158ac7bd470ea6a738796232
sha256:da20c4ee8435a6a8a667dbb1718551fff444daefe8abf1475af41325f6a85b98
sha256:dad7e5fefed336ca30092d1cbdd63c969661b91fadc5301d99a08a5d2bf1686c
sha256:db54c34735181ae50da16de70c09a235ac58e64cdc01db2a0a35c1160c49db2a
sha256:dbfac585e30c4f2fe9b1d2f48f9300be6790b2cc37c87485848820abbce8fd72
sha256:dd9be079a4967ba55a3e9ba2578a03c2aba1b1232269e98be12ad4e94cf5aeb4
sha256:de1c34ce4487ea2f106044086f9316fc34a011621a40fcacb3d736a2671b1984
sha256:de29320f84c1b107806d6d7ddf582314f27d19dcb11c60afcb397239ee2890b9
sha256:e2244f5fa9ac390d887d987e097028d42da664a926ff8361e8b1370eadeb0dff
sha256:e33e2b2b08ca7ca0329bc58392b90a641c28cc459b40d665e5f84e68746e531c
sha256:e4e87d61479675d0a4d3d4f035d1161e3d04d7ccabef1ea4dda69937c2a5b4e0
sha256:e9f661b7b2a31d20022932e0d8cd7742084db40451143269824f2aa49faf4d05
sha256:eabe7057fedc8932c6edcd24c2bc23bcd92cd1283368dce0cbd46888ca0cdcd3
sha256:ebf23743ed2ea2328f490cc6e697688a349213765ec9e9e2936c41a27a2aed4c
sha256:eccecbfb358828a920157e7b5cdee43bb2a5c1a9719033ff936f7bbe98643de2
sha256:ecf2e6632dac2cf3ac01497f23c1d515466159b8b1c1d36dab51d937033f6c75
sha256:ecf9437ffa949725481575f0fc2a460fc88c07bf518d05cf4fc4e247cea1cbcb
sha256:ecffb213276e23f08b2ce8d48c6954ff4e72caf71efe0ae38f228dbb1e066d46
sha256:f0dc91faa20147dc2d5df5363f6882bc5b8b33b59427219b8fb088cfb1ba360b
sha256:f22bedb4c6d785df89bfc7159e6116e341682bafedf0dbd3a4aee3118218b377
sha256:f243fce545a41906757bb3db75f5170334481e4bb93dff795d93805595d8f2d3
sha256:f29759986b47ae750ee0e869ef31eb60b30e83ca6bcccc2889c98b6dcbeea7aa
sha256:f428f8f0474176c0f7264cd2c8c09186d39052c71438767087c5f7c69c8d6bce
sha256:f4b1af30d944afc40fcfbacd7b54f38bc1d950b31b89975d495123625d1ad67c
sha256:f4cfc887f62a908416bcf587b372bd0cc60ea2867e64a5294d47d5a1a07450ee
sha256:f7a40ba63866c59ea7100c219171d2552091cc2e5d0b87d84cc6027db6b42394
sha256:facca3b9b8a6ca78f83e4d8adf590017f004def77fca5165b5d695b3c12dbbf3
sha256:fcf97a93b47203142579fd459b596475852644da826200b17a4c0f6a7ecd3e08
sha256:fd73226eae1f5bd84880d54420bd9af35e4e58d74e65038e765d8590ea396c62
sha256:fd858e3949c788e2326328c3593ec419ffbf6a1ae99ad838e4fb1e861e2ed266
sha256:fe0dea0c71d6003dee5e2dd4fe84a0946b540bcca30618d6195ea631b3c889fb
~~~

## Claude의 해석

- 564회를 돌려 사례가 13개에서 30개로 늘었습니다. 기준(40개, 묶음마다 학습 가능 25개)에는 못 미칩니다. 묶음 0·2·3이 22·21·24개입니다.
- 사례가 사라지는 곳은 "고치는 단계"입니다. 공개 사례에서 틀린 값을 낸 실행은 119회였고, 그 바로 다음 시도에 전체를 통과한 것은 19회(16%)입니다. 서로 다른 쌍 17개는 모두 채택됐으므로 중복과 상한 때문에 잃은 것은 없습니다.
- 틀리기는 하는데 한 번도 고치지 못한 과제가 있습니다: java-evens-first(공개 오답 5회), java-unique-only(4), java-has-pair-sum(4), java-second-largest(6), python-two-sum-indices(4). python-majority-value는 16회 틀리고 2회, python-insert-position은 13회 틀리고 1회, python-swap-pairs는 12회 틀리고 1회 고쳤습니다.
- 실패의 더 큰 몫은 틀린 값이 아닙니다. 형식·컴파일·연산 차단·예외·비공개 사례로만 실패한 실행이 181회로, 공개 오답 119회보다 많습니다. 이 실행들은 기준상 사례가 될 수 없습니다.
- 수확이 줄고 있습니다. 배치별 새 사례는 2, 7, 7, 1개입니다. 배치 4는 배치 3과 과제가 거의 같았고 144회에서 1개가 나왔습니다. 같은 과제에서는 더 나올 것이 적다는 뜻으로 읽습니다.
- 과제 50개 가운데 31개는 수집에서 한 번도 돌리지 않았습니다. 이 과제들에서 사례가 나올지는 이 기록으로 알 수 없습니다.
- 온도 0.7에 `--fresh-model`로 돌렸고 요청 1,049개에서 온도와 시드가 설정대로 나간 것이 확인됐습니다. 대조한 사례 3개는 원본 기록과 일치했습니다.
