# 12월 11~13일에 작성한 코드와 그 코드가 낸 값

> **2026-12-15 정리 이후**: 이 문서에 나오는 것 중 일부는 저장소에서 걷어냈습니다(근거 검색, 자체 검증과 `--fix-from`, `run_fix_pairs`, `rejudge`, `trace_outputs`, 첫 판 과제 `coding-tasks/`). 그 부분은 커밋 `02c9e16` 기준의 기록입니다. LoRA 학습·생성·비교 코드는 `ml/`에 그대로 있습니다.

표로만 보고한 내용을, 실제 코드와 원본 기록 한 줄씩으로 다시 적은 문서입니다. 여기 인용한 코드는 저장소의 해당 파일에서 그대로 가져왔습니다.

> 이 문서의 경로는 폴더를 정리하기 전의 것입니다. `scripts/finetune`과 `scripts/experiments`의 파일은 지금 `ml/src/olca_ml/` 아래에 있습니다. 대응표는 `ml/README.md`에 있습니다.

- 범위: 커밋 `c391287`(12월 11일)부터 `5b51e21`(12월 13일)까지
- 변경량: 코드와 절차 문서 30개 파일, 2,590줄 추가 / 61줄 삭제
- 전체 변경을 한 번에 보려면: <https://github.com/hwang67120-bit/OLCA/compare/c391287%5E...5b51e21>

## 1. 누가 무엇을 했는가

| 한 일 | 한 쪽 | 남은 곳 |
|---|---|---|
| 실행 흐름·학습·집계 코드 작성, 테스트 | Claude | `src/`, `scripts/` (아래 2절) |
| 과제의 답안 코드 생성 | OLCA가 부른 모델 | 노트북의 `coding-runs/<실행 id>/attempt-<n>/body.txt` (커밋 안 함) |
| 학습·측정 실행, 사실 보고서 | Codex | `docs/experiments/*.md`, `experiments/*/` 의 집계 파일 |
| 보고서 끝의 "Claude의 해석" | Claude | 같은 보고서 |
| RunPod 운반 도구 `tools/runpod-sweep/` | Codex | 제가 쓰지 않았고 검토만 했습니다 |

제가 실제 과제의 답안을 쓴 적은 없습니다. 테스트는 시험용 과제(`src/test/resources/coding-tasks`의 `java-sum` 등)만 씁니다.

## 2. 작성한 파일

줄 수는 현재 파일 기준입니다. "새로"는 이 기간에 처음 만든 파일, "수정"은 기존 파일에 더한 줄 수입니다.

### 자바 (실행기)

| 파일 | 변경 | 한 일 |
|---|---|---|
| `src/main/java/.../core/CodingRunner.java` | 수정 +55 | 후보 선택 흐름 `withCandidates(k)` |
| `src/main/java/.../core/CodingRunResult.java` | 수정 +2 | 상태 `PASS_SELECTED` |
| `src/main/java/.../core/AnswerProvider.java` | 수정 +10 | 예외 `AnswerAborted` |
| `src/main/java/.../cli/OllamaHttpModel.java` | 수정 +17 | 후보마다 시드 +1, 생성 중단(500) 구분 |
| `src/main/java/.../cli/CodingRunCli.java` | 수정 +19 | 옵션 `--candidates <k>` |
| `src/test/java/.../CodingRunnerTest.java`, `CodingRunCliTest.java` | 수정 +141 | 위 동작의 테스트 |

### 파이썬 (학습·생성·판정)

| 파일 | 변경 | 한 일 |
|---|---|---|
| `scripts/finetune/train-lora.py` | 수정 +73 | `--leak-control`, `--max-per-task`, `--save-each-epoch`, 학습 기록 항목 |
| `scripts/finetune/serve-hf.py` | 수정 +46 | 생성 설정을 명시하고 버전 문자열에 남김 |
| `scripts/finetune/leak-check.py` | 새로 113 | 1차 답안이 학습 예시와 같은 본문인지 해시로 셈 |
| `scripts/finetune/generate-batch.py` | 새로 234 | GPU에서 어댑터별 1차 답안을 한꺼번에 생성 |
| `scripts/finetune/serve-replay.py` | 새로 142 | 저장된 답안을 Ollama API 모양으로 돌려주는 서버 |
| `scripts/finetune/sweep.py` | 새로 184 | 조합별 학습 → 생성 → 어댑터 삭제를 순서대로 실행 |
| `scripts/finetune/judge-sweep.py` | 새로 207 | 조합별 답안을 판정하고 표로 만듦 |
| `scripts/finetune/test_finetune.py` | 수정 +263 | 위 파일들의 테스트 (39개) |

### 파이썬 (집계)

| 파일 | 변경 | 한 일 |
|---|---|---|
| `scripts/experiments/run-matrix.py` | 수정 +23 | 조건 `select<k>` |
| `scripts/experiments/compare-repeats.py` | 수정 +59 | 여러 폴더 묶기, `--ignore-model` |
| `scripts/experiments/temperature-compare.py` | 새로 185 | 온도별 통과 수의 평균·범위 |
| `scripts/experiments/select-by-public.py` | 새로 173 | 기존 기록으로 "공개 사례로 고르기"를 셈 |
| `scripts/experiments/select-flow-report.py` | 새로 155 | 후보 선택 흐름과 재시도 흐름 대조 |
| `scripts/experiments/test_*.py` 4개 | 새로·수정 | 위 파일들의 테스트 (37개) |

## 3. 핵심 코드

### 3.1 학습에서 평가 문제를 빼는 곳 (`train-lora.py`)

LoRA 실험 전체가 이 함수에 달려 있습니다. 평가할 묶음의 문제는 학습에서 빠지고, 누출 대조(`fold=None`)에서만 일부러 넣습니다.

```python
def training_examples(examples, fold, max_per_task=None):
    kept, seen = [], {}
    for example in examples:
        if fold is not None and example["fold"] == fold:
            continue
        seen[example["taskId"]] = seen.get(example["taskId"], 0) + 1
        if max_per_task is None or seen[example["taskId"]] <= max_per_task:
            kept.append(example)
    return kept
```

### 3.2 저장된 답안을 돌려주는 서버 (`serve-replay.py`)

빌린 GPU에서 만든 답안을 노트북에서 판정하기 위한 것입니다. 실행기가 보낸 요청의 (모델, 프롬프트 해시)가 저장된 것과 같을 때만 그 답을 돌려줍니다. 없는 요청(재시도 요청 등)에는 코드가 없는 안내문이 갑니다. 그래서 이 방식의 실행은 1차 결과만 읽습니다.

```python
row = None
if len(messages) == 2 and isinstance(by_role.get("system"), str) and isinstance(by_role.get("user"), str):
    row = responses.get((model, prompt_digest(by_role["system"], by_role["user"])))
...
if row is None:
    return self.reply(200, {"model": model, "message": {"role": "assistant", "content": MISSING}, ...})
self.reply(200, {"model": model, "message": {"role": "assistant", "content": row["response"]}, ...})
```

### 3.3 공개 사례로 고르는 셈 (`select-by-public.py`)

새로 실행하지 않고 기록의 1차 판정만 읽습니다. 컴파일 오류나 형식 오류는 실패한 사례 수가 0으로 적히므로, 사례 수보다 결과를 먼저 봅니다.

```python

def correct(run):
    return run.get("firstOutcome") == "PASSED"


def public_ok(run):
    """첫 답이 공개 사례를 모두 통과했는가. 컴파일·형식·규칙 위반은 사례 수가 0으로 적히므로 결과로 먼저 거른다."""
    return correct(run) or (run.get("firstOutcome") == "TESTS_FAILED" and run.get("firstPublicFailed") == 0)


def pick(candidates):
    """공개 사례를 통과한 첫 후보. 없으면 None."""
    return next((run for run in candidates if public_ok(run)), None)


def summarize(runs):
    """모델 하나의 후보들. runs 는 후보 순서대로다."""
    per_task = defaultdict(list)
    for run in runs:
        per_task[run["taskId"]].append(run)
    tasks = sorted(per_task)
```

### 3.4 후보 선택 흐름 (`CodingRunner.java`)

기존 반복문에 네 군데를 더했습니다. 프롬프트를 만드는 코드는 건드리지 않았습니다. `feedback`이 비어 있으면 기존 코드가 첫 요청 글을 쓰므로, 후보 흐름에서는 `feedback`을 채우지 않는 것으로 "같은 첫 요청"이 됩니다.

```java
boolean selecting = candidateLimit > 0;
int maxAttempts = selecting ? candidateLimit : selfCheck ? 1 + selfCheckFixLimit : 1 + retryLimit;
```

```java
// 통과했을 때: 2번째 이후 후보면 고친 답이 아니므로 다른 상태로 남긴다
status = number == 1 ? Status.PASS_FIRST_TRY
        : selecting ? Status.PASS_SELECTED : Status.PASS_AFTER_FIX;
```

```java
// 공개 사례만 통과한 후보는 뽑힌 것이다. 비공개에서 틀렸으면 실패로 끝내고 더 받지 않는다
if (selecting && outcome.kind() == Kind.TESTS_FAILED && failedCount(outcome.result(), true) == 0) {
    detail = number + "번째 후보가 공개 사례를 통과해 뽑혔지만 공식 판정의 비공개 사례 "
            + failedCount(outcome.result(), false) + "개가 실패했습니다.";
    status = Status.FAIL_AFTER_RETRY;
    break;
}
```

```java
// 반복문 끝: 기존 흐름은 실패 내용을 feedback에 담아 다음 요청에 넣는다. 후보 흐름은 담지 않는다
} else if (selecting) {
    progress.onProgress(runId, taskId, Phase.FEEDBACK_SENT, number,
            "이 후보는 버리고 같은 요청으로 다음 후보를 받습니다. 실패 내용은 전달하지 않습니다.");
} else {
    feedback = failureFeedback;
    ...
```

규칙 위반으로 즉시 멈추는 기존 코드는 그대로 두었으므로 후보 흐름에도 똑같이 적용됩니다.

후보마다 시드를 올리는 곳 (`OllamaHttpModel.java`):

```java
return ask("answer-" + request.attempt(), request.systemPrompt(), request.userPrompt(), MAX_ANSWER_TOKENS,
        seedPerAttempt ? seed + request.attempt() - 1 : seed);
```

## 4. 원본 기록은 이렇게 생겼습니다

### 4.1 실행 하나 (`runs.jsonl`의 한 줄)

`experiments/baseline-2026-12-11/runs.jsonl`의 첫 줄입니다(`responseSignals` 항목만 줄였습니다). 표의 모든 통과 수는 이런 줄의 `status`와 `firstOutcome`을 센 것입니다.

```json
{"model": "qwen2.5", "evidence": false, "taskId": "java-chunk-sums", "seed": 101, "runtime": "docker",
 "temperature": 0, "commit": "bf7191391b96c2ff26962e90e7226755d4e5b5f7",
 "modelDigest": "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e",
 "selfCheck": false, "freshModel": true, "status": "PASS_FIRST_TRY",
 "runId": "20261210T200033Z-java-chunk-sums-139589", "detail": "전체 테스트 통과",
 "attempts": 1, "firstOutcome": "PASSED", "firstPublicFailed": 0, "firstHoldoutFailed": 0,
 "outcomes": ["PASSED"], "lastPublicFailed": 0, "lastHoldoutFailed": 0,
 "judgeImages": ["sha256:80a3ef17f443…"], "sentSeeds": [101], "seconds": 24.7}
```

### 4.2 학습 하나 (`train.json`)

`experiments/sweep/r16-lr2e-4-pt1/fold-0/train.json`에서 고른 항목입니다.

```json
{"baseModel": "Qwen/Qwen2.5-3B-Instruct", "fold": 0,
 "heldOutProblems": ["count-greater", "evens-first", "has-pair-sum", "local-peaks", "longest-run"],
 "leakControl": false, "examples": 40, "maxPerTask": 1,
 "epochs": 3, "learningRate": 0.0002, "rank": 16, "alpha": 32, "seed": 1,
 "updatesAfterEpoch": [10, 20, 30], "meanLossPerEpoch": [0.2836, 0.0913, 0.0412],
 "gpu": "NVIDIA RTX A6000", "seconds": 274.4, "peakReservedGib": 4.67,
 "adapterSha256": "2ed0838cd29fa664…"}
```

`heldOutProblems`의 다섯 문제가 이 학습에서 빠졌고, 이 어댑터는 그 다섯 문제(Java·Python 10개 과제)로만 평가됩니다.

## 5. 표의 숫자 하나를 원본까지 따라가기

보고서의 "`r16-lr2e-4-pt1` 1에폭: 1차 통과 39, 기반 37, +2"를 따라갑니다.

1. **학습** — 묶음 0~4 각각에서 4.2와 같은 학습을 한 번씩 했습니다. 1에폭 시점의 어댑터를 따로 저장했습니다.
2. **생성** — 어댑터마다 자기 묶음의 과제 10개에 답을 만들었습니다. 모델 이름은 `r16-lr2e-4-pt1-e1-fold0` … `fold4`입니다. `responses.jsonl`에 50줄이 쌓였습니다(답안이 들어 있어 커밋하지 않음).
3. **판정** — 노트북에서 재생 서버가 그 답을 돌려주고 실행기와 Docker가 평소대로 판정했습니다. 묶음 2의 결과(`experiments/sweep-judge/sweep-judge.json`의 `perModel`):

```json
{"set": "r16-lr2e-4-pt1", "epoch": 1, "fold": 2, "tasks": 10, "firstPass": 9,
 "firstOutcomes": {"PASSED": 9, "TESTS_FAILED": 1}}
```

4. **합산** — 같은 파일의 `combos`:

```json
{"set": "r16-lr2e-4-pt1", "epoch": 1, "tasks": 50, "firstPass": 39,
 "firstPassPerFold": {"0": 8, "1": 7, "2": 9, "3": 7, "4": 8},
 "firstOutcomes": {"PASSED": 39, "RULE_VIOLATION": 2, "TESTS_FAILED": 8, "TIMEOUT": 1},
 "baseFirstPassOnSameTasks": 37,
 "gainedOverBase": ["java-rotate-left", "java-second-largest", "python-has-pair-sum", "python-local-peaks",
                    "python-max-adjacent-diff", "python-rotate-left", "python-running-sum", "python-two-sum-indices"],
 "lostFromBase": ["java-evens-first", "java-prefix-max", "java-smallest-missing-positive", "java-swap-pairs",
                  "python-evens-first", "python-smallest-missing-positive"]}
```

8 + 7 + 9 + 7 + 8 = 39. 기반이 못 풀던 과제 8개를 얻고 풀던 과제 6개를 잃어 37 + 8 − 6 = 39입니다. "+2"는 과제 14개가 바뀐 결과의 차입니다.

같은 방식으로 "qwen2.5:3b, 온도 0.8, 후보 3개에서 41"의 원본(`experiments/temperature/select-t08/select-by-public.json`):

```json
{"tasks": 50, "runs": 150, "singleFirstPassMean": 24.67, "singleFinalPassMean": 27.0,
 "curve": [{"candidates": 1, "selected": 31, "selectedPass": 31, "selectedHiddenFail": 0, "anyCorrect": 31},
           {"candidates": 2, "selected": 38, "selectedPass": 38, "selectedHiddenFail": 0, "anyCorrect": 38},
           {"candidates": 3, "selected": 41, "selectedPass": 41, "selectedHiddenFail": 0, "anyCorrect": 41}],
 "neverCorrect": ["java-collapse-runs", "java-remove-value", "java-rotate-left", "python-has-pair-sum",
                  "python-majority-value", "python-most-frequent", "python-rotate-left",
                  "python-smallest-missing-positive", "python-two-sum-indices"]}
```

150회(과제 50 × 시드 3)의 1차 판정을 읽어, 시드 101만 보면 31개, 102까지 보면 38개, 103까지 보면 41개 과제에서 공개 사례를 통과한 답이 있었고 그 답들이 모두 비공개 사례도 통과했다는 뜻입니다.

## 6. 여기서 볼 수 없는 것과 보는 방법

저장소에 없는 것은 답안 본문이 들어 있는 파일입니다. 규칙상 커밋하지 않았고, 저도 이 세션에서 본 적이 없습니다.

| 보고 싶은 것 | 있는 곳 (노트북 `/home/mycom/work/olca-rerun-h3WWDymx/code`) |
|---|---|
| 모델에 보낸 요청 글 | `experiments/<실험>/coding-runs/<실행 id>/attempt-<n>/prompt.txt` |
| 모델의 응답 원문 | 같은 폴더의 `raw-response.txt` |
| 꺼낸 답안 본문 | 같은 폴더의 `body.txt` |
| 사례별 판정 | 같은 폴더의 `judge/judge-result.json` |
| 실패 뒤 모델에 보낸 피드백 | `coding-runs/<실행 id>/feedback-<n>.txt` |
| 실제로 보낸 시드·온도 | `coding-runs/<실행 id>/model-requests.json` |
| 실행별 한 줄 기록 전부 | `experiments/<실험>/runs.jsonl` |
| RunPod에서 만든 답안 | Windows `D:\Code\OLCA\experiments\sweep\<조합>\gen\responses.jsonl` |

실행 id는 `runs.jsonl`의 `runId`입니다. 예를 들어 관문에서 멈춘 실행은 `20261212T132137Z-python-sum-evens-1597a1`입니다.

## 7. 제가 직접 확인한 것과 못 한 것

| 항목 | 확인 |
|---|---|
| 파이썬 테스트 (experiments 37개, finetune 39개) | 이 세션에서 실행, 통과 |
| 자바 테스트 `*CodingRun*` (74개, 건너뜀 1) | 이 세션에서 실행, 통과 |
| 커밋된 집계 파일의 숫자와 보고서의 숫자 일치 | 이 세션에서 대조 |
| GPU 학습·생성, Ollama 호출, Docker 판정 | 이 세션에서 못 함. Codex의 실행 기록에 의존 |
| `runs.jsonl` 단위의 재집계 (온도, 조합 판정) | 파일이 커밋되지 않아 못 함 |
| 답안 본문의 내용 | 본 적 없음 |
