# OLCA 11차 A/B 실험 보고

- 앞선 중단 `b874f02` — Windows 경로 구분자 검사에서 단위 테스트 1개 실패.
- 앞선 중단 `622aba1` — 출력 인코딩 관련 하위 프로세스 종료 코드 검사에서 단위 테스트 1개 실패.

커밋 `d37c8aa00d32ac2025ad7bf3706312a7d34ee64a`에서 0단계는 통과했습니다. 1단계에서 자료 부족(종료 코드 3)으로 중단했습니다.

## 실행 환경

Windows 11 빌드 26300, AMD64. 기존 character-redraw-app Python 3.12.10. torch 2.9.1+cu128, transformers 4.57.6, peft 0.21.2, bitsandbytes 0.50.2, accelerate 1.15.0, safetensors 0.9.0rc1. 아래 명령의 python은 `D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe`입니다.

## 0. 단위 테스트

```text
python -m unittest discover -s scripts/finetune -p "test_*.py"
```

첫 호출에서는 PowerShell이 환경 변수 삭제 요청을 빈 문자열로 전달해 PYTHONUTF8이 빈 값이었습니다(utf8_mode=0). 종료 코드 0. 요청된 미설정 상태와 구분하여 두 호출을 기록합니다.

종료 코드 및 명령 경과(초): 0 2.1920318

~~~text
......................
----------------------------------------------------------------------
Ran 22 tests in 1.880s

OK
~~~

환경 변수 자체를 제거한 뒤 Python에서 검사한 값은 PYTHONUTF8 present: False, utf8_mode: 0이었습니다. 같은 명령을 실행했습니다.

종료 코드 및 명령 경과(초): 0 2.1232843

~~~text
......................
----------------------------------------------------------------------
Ran 22 tests in 1.907s

OK
~~~

## 1. 수정 자료 구성

1~9차 원본의 데이터 추출에 필요한 파일을 읽기 전용 출처로 사용했습니다. 차수별 실행 폴더 수는 52, 52, 156, 100, 200, 10, 200, 600, 600개입니다. 10차 자료는 포함하지 않았습니다.

```text
python -X utf8 scripts/finetune/build-repair-dataset.py --sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth --out experiments/eleventh/data
```

종료 코드 및 명령 경과(초): 3 15.5038928

~~~text
{"cases": 13, "enough": false, "lacking": ["사례 13개 (기준 40개 이상)", "사례가 있는 문제 9개 (기준 10개 이상)", "묶음 0을 평가할 때 학습에 쓸 사례 8개 (기준 25개 이상)", "묶음 1을 평가할 때 학습에 쓸 사례 13개 (기준 25개 이상)", "묶음 2을 평가할 때 학습에 쓸 사례 9개 (기준 25개 이상)", "묶음 3을 평가할 때 학습에 쓸 사례 10개 (기준 25개 이상)", "묶음 4을 평가할 때 학습에 쓸 사례 12개 (기준 25개 이상)"], "out": "experiments\\eleventh\\data"}
~~~

### summary.md 전문

# 11차 학습 자료: 틀린 값을 낸 답안을 고쳐 통과한 사례

- 출처: experiments/first, experiments/second, experiments/third, experiments/fourth, experiments/fifth, experiments/sixth, experiments/seventh, experiments/eighth, experiments/ninth
- 조건에 맞는 수정 35건에서 서로 다른 (고치기 전, 고친 뒤) 쌍을 과제당 최대 3개까지 골라 사례 13개.
- 사례가 있는 문제 9개, 과제 10개. 묶음 5개(문제 단위), 나눔 시드 1.
- 흐름별: base 9, basic 4
- 원래 답안을 낸 모델별: None 1, llama3.2:3b 6, qwen2.5 5, qwen2.5:3b 1

## 진행 여부

**자료 부족. 학습하지 않고 이 표를 먼저 보고합니다.**

- 사례 13개 (기준 40개 이상)
- 사례가 있는 문제 9개 (기준 10개 이상)
- 묶음 0을 평가할 때 학습에 쓸 사례 8개 (기준 25개 이상)
- 묶음 1을 평가할 때 학습에 쓸 사례 13개 (기준 25개 이상)
- 묶음 2을 평가할 때 학습에 쓸 사례 9개 (기준 25개 이상)
- 묶음 3을 평가할 때 학습에 쓸 사례 10개 (기준 25개 이상)
- 묶음 4을 평가할 때 학습에 쓸 사례 12개 (기준 25개 이상)

## 쓰지 않은 수정 (별도 집계)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 61
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 36
- 직전 시도 기록 없음: 6
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 21
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 43
- 직전 시도가 틀린 값이 아님: OPERATION_BLOCKED: 4

## 묶음별

| 묶음 | 이 묶음을 평가할 때 학습에 쓰는 사례 | 그 사례의 문제 수 | 평가 과제 수 |
|---|---|---|---|
| 0 | 8 | 6 | 10 |
| 1 | 13 | 9 | 10 |
| 2 | 9 | 5 | 10 |
| 3 | 10 | 8 | 10 |
| 4 | 12 | 8 | 10 |

## 문제별

| 묶음 | 문제 | 과제별 사례 수 |
|---|---|---|
| 0 | count-greater | java 0, python 0 |
| 0 | evens-first | java 0, python 3 |
| 0 | has-pair-sum | java 1, python 0 |
| 0 | local-peaks | java 0, python 0 |
| 0 | longest-run | java 0, python 1 |
| 1 | is-palindrome | java 0, python 0 |
| 1 | majority-value | java 0, python 0 |
| 1 | rotate-left | java 0, python 0 |
| 1 | smallest-missing-positive | java 0, python 0 |
| 1 | swap-pairs | java 0, python 0 |
| 2 | chunk-sums | java 1, python 0 |
| 2 | count-distinct | java 0, python 0 |
| 2 | max-adjacent-diff | java 1, python 0 |
| 2 | second-largest | java 1, python 0 |
| 2 | unique-only | java 0, python 1 |
| 3 | insert-position | java 0, python 0 |
| 3 | most-frequent | java 1, python 2 |
| 3 | remove-value | java 0, python 0 |
| 3 | running-sum | java 0, python 0 |
| 3 | sum-evens | java 0, python 0 |
| 4 | collapse-runs | java 0, python 0 |
| 4 | dedupe-first-occurrence | java 0, python 0 |
| 4 | is-sorted | java 0, python 1 |
| 4 | prefix-max | java 0, python 0 |
| 4 | two-sum-indices | java 0, python 0 |

## 사례 출처

| 사례 | 과제 | 실행 | 고치기 전 → 고친 뒤 시도 | 흐름 | 같은 수정이 나온 실행 수 | 공개 반례 수 |
|---|---|---|---|---|---|---|
| ab2660be8a98 | java-chunk-sums | experiments/ninth / 20261207T115044Z-java-chunk-sums-31e727 | 3 → 4 | base | 1 | 1 |
| d4e75c84eaa1 | java-has-pair-sum | experiments/eighth / 20261207T082406Z-java-has-pair-sum-d1c134 | 1 → 2 | basic | 2 | 2 |
| 30b32f911c59 | java-max-adjacent-diff | experiments/eighth / 20261207T083036Z-java-max-adjacent-diff-ef1ed0 | 1 → 2 | base | 5 | 1 |
| 54f2a752d63c | java-most-frequent | experiments/third / 20261206T161638Z-java-most-frequent-f4e5a4 | 1 → 2 | base | 3 | 3 |
| 7ab8232da06b | java-second-largest | experiments/eighth / 20261207T083957Z-java-second-largest-d04ebf | 3 → 4 | basic | 2 | 5 |
| dbbabcd0ced9 | python-evens-first | experiments/third / 20261206T162657Z-python-evens-first-cac318 | 1 → 2 | base | 3 | 3 |
| 06879c6f876a | python-evens-first | experiments/eighth / 20261207T075528Z-python-evens-first-54a7e6 | 1 → 2 | base | 3 | 1 |
| b1c6de210f16 | python-evens-first | experiments/fourth / 20261206T172640Z-python-evens-first-889f5b | 1 → 2 | base | 1 | 3 |
| 23a4d06abf15 | python-is-sorted | experiments/ninth / 20261207T122128Z-python-is-sorted-4e21fc | 2 → 3 | base | 1 | 1 |
| 27800e6b3313 | python-longest-run | experiments/eighth / 20261207T085949Z-python-longest-run-133cad | 1 → 2 | basic | 2 | 1 |
| e75dbb6d32f2 | python-most-frequent | experiments/first / 20261206T140150Z-python-most-frequent-561dbc | 1 → 2 | base | 2 | 1 |
| 677d5a189458 | python-most-frequent | experiments/seventh / 20261207T070009Z-python-most-frequent-97b819 | 3 → 4 | basic | 2 | 2 |
| 0e477bc0d1c7 | python-unique-only | experiments/third / 20261206T163408Z-python-unique-only-469216 | 1 → 2 | base | 8 | 3 |


## 2~7. 미실행 단계

중단 기준에 따라 계획 확인, A/B 학습, 서버 기동, Docker 측정, 비교 및 사례 3건의 원본 대조는 미실행입니다. 해당 단계의 종료 코드·경과 시간, train.json 수치, 판정 이미지 ID, compare.md는 없습니다. 자료 생성은 기본 기준으로 한 번 실행했습니다. 0~1단계 명령 출력에서 별도 경고 또는 예외 추적은 없었습니다.
