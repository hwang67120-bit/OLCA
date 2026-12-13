# ML 경로 변경 확인

Windows와 노트북에서 확인한 커밋은 `6a325228dbf201b32c0ed34deb1ebe538d3b2293`입니다.

시작 2026-12-13T14:56:28+09:00 · 확인 종료 2026-12-13T15:12:26+09:00

## 0. Windows 기존 경로

scripts/finetune 및 scripts/experiments 폴더 없음. tools/runpod-sweep 폴더에 남은 미추적 파일 3개(무시 파일 포함).

- tools/runpod-sweep/payload.tar.gz
- tools/runpod-sweep/results.tar.gz
- tools/runpod-sweep/session-38.147.83.12-47489.json

## 1. 노트북 시험

~~~
/usr/bin/python3.12 -m unittest discover -s ml/tests -p 'test_*.py'
~~~

종료 코드 0

76개 시험 통과 (6.703초)

~~~
./gradlew --offline -q test --tests '*CodingRun*'
~~~

종료 코드 0

CodingRun 시험 실패 0건

~~~
/usr/bin/python3.12 ml/run.py --list
~~~

종료 코드 0

모듈 25개

## 2. 기존 기록 재집계

~~~
/usr/bin/python3.12 ml/run.py analysis.select_flow_report --runs experiments/select-flow/qwen2.5-3b experiments/select-flow/gemma2-2b experiments/select-flow/llama3.2-3b --out /tmp/select-flow-check
~~~

종료 코드 0

select-flow.json 및 select-flow.md 생성

~~~
diff /tmp/select-flow-check/select-flow.json experiments/select-flow/report/select-flow.json
~~~

종료 코드 0

차이 없음

~~~
diff /tmp/select-flow-check/select-flow.md experiments/select-flow/report/select-flow.md
~~~

종료 코드 0

차이 없음

## 3. 실제 판정

~~~
CP=$(./gradlew --offline -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p')
export VERIFY_IMAGE_NAME=olca-rerun-verifier:local
~~~

종료 코드 0

~~~
/usr/bin/python3.12 ml/run.py evaluation.run_matrix --models qwen2.5:3b --evidence off --self-check select3,retry2 --fresh-model --temperature 0.8 --seeds 201 --tasks java-is-sorted,python-rotate-left --tasks-dir coding-tasks-v2 --policy-version 2 --ollama-url http://192.168.0.6:11434 --classpath "$CP" --out experiments/select-flow/layout-check
~~~

종료 코드 0

smoke2 비교 기준은 [기존 보고서](2026-12-13-select-flow-run.md)의 관문 표에 기록된 상태와 첫 시도 결과입니다.

| 과제 | 흐름 | 시드 | 상태 | firstOutcome | smoke2 대조 |
|---|---|---:|---|---|---|
| java-is-sorted | select3 | 201 | PASS_FIRST_TRY | PASSED | 일치 |
| java-is-sorted | retry2 | 201 | PASS_FIRST_TRY | PASSED | 일치 |
| python-rotate-left | select3 | 201 | FAIL_AFTER_RETRY | TESTS_FAILED | 일치 |
| python-rotate-left | retry2 | 201 | FAIL_AFTER_RETRY | TESTS_FAILED | 일치 |

## 4. Windows 도움말과 모의 실행

~~~
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe ml\run.py training.train_lora --help
~~~

종료 코드 0

출력 첫 5줄

~~~
usage: train_lora.py [-h] --data DATA [--fold FOLD] [--leak-control]
                     --base-model BASE_MODEL --out OUT [--epochs EPOCHS]
                     [--learning-rate LEARNING_RATE] [--rank RANK]
                     [--alpha ALPHA] [--dropout DROPOUT]
                     [--grad-accum GRAD_ACCUM] [--max-length MAX_LENGTH]
~~~

~~~
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe ml\run.py inference.generate_batch --help
~~~

종료 코드 0

출력 첫 5줄

~~~
usage: generate_batch.py [-h] --data DATA --base-model BASE_MODEL --job JOB
                         --out OUT [--batch-size BATCH_SIZE]
                         [--repetition-penalty REPETITION_PENALTY]

1차 답안 일괄 생성
~~~

~~~
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe ml\run.py training.sweep --data experiments\lora-aa\data --base-model x --root C:\Users\grim6\AppData\Local\Temp\sweep-dry --sets r16-lr2e-4-pt3 --dry-run
~~~

종료 코드 0

출력 첫 5줄

~~~
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -m olca_ml.inference.generate_batch --data experiments\lora-aa\data --base-model x --batch-size 10 --out C:\Users\grim6\AppData\Local\Temp\sweep-dry\base\gen --job base-fold0=@0 --job base-fold1=@1 --job base-fold2=@2 --job base-fold3=@3 --job base-fold4=@4
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -m olca_ml.training.train_lora --data experiments\lora-aa\data --fold 0 --seed 1 --base-model x --rank 16 --alpha 32 --learning-rate 0.0002 --max-per-task 3 --epochs 3 --save-each-epoch --memory-cap-gib 10.0 --out C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\fold-0
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -m olca_ml.inference.generate_batch --data experiments\lora-aa\data --base-model x --batch-size 10 --out C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\gen --job r16-lr2e-4-pt3-e1-fold0=C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\fold-0\adapter-epoch-1@0 --job r16-lr2e-4-pt3-e2-fold0=C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\fold-0\adapter-epoch-2@0 --job r16-lr2e-4-pt3-e3-fold0=C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\fold-0\adapter-epoch-3@0
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -m olca_ml.training.train_lora --data experiments\lora-aa\data --fold 1 --seed 1 --base-model x --rank 16 --alpha 32 --learning-rate 0.0002 --max-per-task 3 --epochs 3 --save-each-epoch --memory-cap-gib 10.0 --out C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\fold-1
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -m olca_ml.inference.generate_batch --data experiments\lora-aa\data --base-model x --batch-size 10 --out C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\gen --job r16-lr2e-4-pt3-e1-fold1=C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\fold-1\adapter-epoch-1@1 --job r16-lr2e-4-pt3-e2-fold1=C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\fold-1\adapter-epoch-2@1 --job r16-lr2e-4-pt3-e3-fold1=C:\Users\grim6\AppData\Local\Temp\sweep-dry\r16-lr2e-4-pt3\fold-1\adapter-epoch-3@1
~~~

## Claude의 해석

폴더를 옮긴 뒤에도 실행 환경 세 곳(이 세션, 노트북, Windows)에서 같은 결과가 나왔습니다.

| 확인 | 결과 | 한 쪽 |
|---|---|---|
| 파이썬 시험 76개, 자바 `*CodingRun*` | 통과 | 노트북 (Codex), 이 세션 (Claude) |
| 후보 선택 흐름 집계를 새 경로로 다시 만들어 커밋된 파일과 대조 | 차이 없음 | 노트북 (Codex) |
| 실제 판정 4회 (Ollama → 실행기 → Docker) | 관문(smoke2)의 같은 과제·흐름·시드와 상태·1차 판정 일치 | 노트북 (Codex) |
| 학습·생성 모듈 불러오기, 조합 실행기 모의 실행 | 종료 코드 0, 명령이 `-m olca_ml.…` 형태로 나옴 | Windows (Codex) |

확인되지 않은 것: 실제 GPU 학습과 답안 생성은 돌리지 않았습니다(도움말과 모의 실행까지). RunPod 도구(`ml/runpod`)도 새 위치에서 실행해 보지 않았습니다.

### Windows에 남은 파일

`tools/runpod-sweep/`에 `payload.tar.gz`, `results.tar.gz`, `session-….json`이 추적되지 않은 채 남아 있습니다. 이 폴더의 무시 규칙(`.gitignore`)이 `ml/runpod/`로 함께 옮겨져서, 옛 위치의 파일은 더 이상 무시되지 않습니다. `results.tar.gz`에는 답안이 들어 있어 `git add -A` 한 번이면 올라갈 수 있는 상태였습니다. 다음 커밋에서 최상위 `.gitignore`에 `tools/runpod-sweep/`를 넣어 막았습니다. 파일을 지우거나 옮기는 것은 하지 않았습니다(Windows의 파일이라 제가 할 수 없고, 결정도 필요합니다).
