# 코딩 과제 실행 흐름

OLCA가 함수(메서드) 하나의 본문을 작성하고, 실행 결과를 보고 한 번 고치는 흐름입니다. 지원 언어는 Java와 Python입니다. 문서 검색 로직과 47개 평가셋과는 분리돼 있습니다.

## 역할

- 답안 본문: 실행 시점에 OLCA(Ollama 모델)만 작성합니다. 저장소에 정답 구현은 없습니다.
- 판정: `coding-tasks/<과제>/`의 판정기(`Judge.java` 또는 `judge.py`)가 소유합니다. 기대값과 호출 전후 입력 비교가 여기에 고정돼 있습니다.
- 실행기: 템플릿의 `OLCA_BODY_BEGIN`~`OLCA_BODY_END` 구간에만 답안을 넣습니다. 모델은 파일에 접근하지 않습니다.

## 과제

| 과제 ID | 언어 | 고정된 선언 |
|---|---|---|
| `java-dedupe-first-occurrence` | Java 21 | `public static List<Integer> dedupeKeepFirst(List<Integer> input)` |
| `python-dedupe-first-occurrence` | Python 3 | `def dedupe_keep_first(values: list[int]) -> list[int]:` |

두 과제의 요구사항과 판정 사례(공개 6개, 비공개 4개)는 같습니다. Python은 컴파일 단계 대신 문법 검사를 하고, 들여쓰기를 본문 깊이로 다시 맞추기 때문에 본문이 함수 밖으로 나갈 수 없습니다.

## 실행

서버가 떠 있고 Docker와 Ollama를 쓸 수 있어야 합니다. 저장소 루트에서 서버를 실행해야 `coding-tasks/`와 `scripts/coding/`을 찾습니다.

```bash
curl -sS -X POST http://localhost:8080/api/coding/runs \
  -H 'Content-Type: application/json' \
  -d '{"taskId":"java-dedupe-first-occurrence"}'
```

## 실패 경로만 따로 시험하기

`injectedAnswers`에 시도 번호별 응답을 넣으면 그 시도는 모델 대신 이 텍스트를 씁니다. 아래는 1차에 순서가 틀린 답안을 넣고, 2차는 실제 OLCA가 고치게 하는 예입니다.

```bash
curl -sS -X POST http://localhost:8080/api/coding/runs \
  -H 'Content-Type: application/json' \
  -d '{"taskId":"java-dedupe-first-occurrence","injectedAnswers":{"1":"```java\nreturn new ArrayList<>(new TreeSet<>(input));\n```"}}'
```

주입이 섞인 실행은 `containsInjectedAnswer: true`로, 시도마다 `answerSource: olca | injected`로 기록됩니다.

판정기만 LLM 없이 돌릴 수도 있습니다.

```bash
bash scripts/coding/judge-attempt.sh coding-tasks/java-dedupe-first-occurrence <답안 Solution.java> <결과 폴더>
```

종료 코드는 0 판정 완료, 20 답안 컴파일 오류, 30 시간 초과, 40 결과 없이 종료, 10·90 환경 문제입니다. `JUDGE_RUNTIME=local`은 컨테이너 없이 같은 스크립트를 돌리는 개발용이며 격리되지 않습니다.

## 최종 상태

| 상태 | 뜻 |
|---|---|
| `PASS_FIRST_TRY` | 첫 시도 통과. 수정 능력은 검증되지 않음(`repairVerified: false`) |
| `PASS_AFTER_FIX` | 실패 결과를 전달받고 고친 답안이 전체 테스트 통과 |
| `FAIL_AFTER_RETRY` | 한 번의 재시도 후에도 실패 |
| `ENV_UNVERIFIABLE` | 컨테이너나 모델을 쓸 수 없어 판정 불가. 재시도 기회를 쓰지 않음 |
| `RULE_VIOLATION` | 메서드 선언 변경, 본문 범위 이탈, 판정 파일 변경 등 |

응답에서 본문을 꺼낼 수 없는 경우와 시간 초과는 답안 실패로 보고 재시도 한 번을 씁니다. 공개 사례는 모두 맞고 비공개 사례만 틀리면 `hardcodingSuspected: true`로 표시하며, 비공개 사례의 입력과 기대값은 피드백에 넣지 않습니다.

## 증적

```text
coding-runs/<runId>/
  result.json            최종 상태와 시도별 요약
  feedback-1.txt         2차 시도에 전달한 실패 내용
  answer.diff            두 답안 파일의 차이
  attempt-N/
    prompt.txt           모델에 보낸 프롬프트
    raw-response.txt     모델 응답 원문
    body.txt             꺼낸 본문
    Solution.java        본문을 반영한 답안 파일 (Python은 solution.py)
    judge/               컴파일·실행 로그, judge-result.json, 실행 명령, 이미지 ID
```

## 테스트

```bash
./gradlew test --tests '*CodingRunnerTest'
```

흐름 테스트는 테스트 전용 과제(`src/test/resources/coding-tasks/java-sum`, `python-sum`)를 쓰고, 실제 과제에는 틀린 답안만 넣습니다.
