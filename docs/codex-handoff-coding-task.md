# Codex 전달: 코딩 과제 실행 흐름 검증

Claude가 구현한 실행 흐름을 Codex가 독립적으로 검증하기 위한 전달 문서입니다. 구조와 사용법은 `docs/coding-task-run.md`에 있습니다.

## 지금 상태 한눈에

- 시험 기준: 작업 브랜치 `claude/pensive-mendel-wqjv1v`의 최신 커밋(`74bc535` 이후). 보고에 실제 시험한 커밋을 적어 주세요.
- OLCA가 쓴 답안이 판정까지 간 실행은 아직 한 번도 없습니다. 유일한 실제 실행(`2e61f34`)은 판정 전에 규칙 위반으로 끝났습니다.
- 먼저 볼 순서: ① 3번(주입 없는 실제 실행이 판정까지 가는지) → ② 5~7번(실패 전달과 재검증) → ③ 17번(기대값·결과 보호) → ④ 나머지 → ⑤ 21~25번(앱과 읽기 API).
- 진행 화면이 브라우저에서 앱으로 바뀌었습니다. `pet.html`은 삭제됐고, 바탕화면 펫과 앱 창만 남았습니다.

## 역할 구분

- Claude: 실행 흐름(답안 반영, 판정 실행, 실패 전달, 재검증, 증적)을 구현했습니다.
- OLCA: 실행 시점에 답안 본문을 작성합니다. 저장소에 정답 구현은 없어야 합니다.
- Codex: 아래 항목을 Claude의 테스트에 기대지 않고 직접 확인합니다. 주입할 답안은 Codex가 준비합니다.

## Claude가 확인한 것과 확인하지 못한 것

확인한 것 (Docker와 Ollama 없이, `JUDGE_RUNTIME=local`과 주입 답안으로):

- `./gradlew test --tests '*CodingRunnerTest'` 30개 통과 (Java 20, Python 10)
- 앱 창: 가짜 서버를 붙여 리눅스 가상 화면에서 실행 → 진행 기록 → 결과 표시까지 확인
- 판정기 단독 실행에서 종료 코드 0, 20, 30, 40, 50, 90이 각각 의도한 상황에서 나옴

확인하지 못한 것 (Codex가 실제 환경에서 봐야 하는 것):

1. Docker 격리 실행. `scripts/coding/judge-attempt.sh`의 `docker run` 세 단계(prepare, run, compare)와 마운트 구성은 한 번도 실행되지 않았습니다.
2. Ollama 호출. `OllamaAnswerProvider`의 호출별 옵션은 컴파일만 확인했습니다.
3. 실제 모델이 응답 형식(본문만, 코드 블록 하나)을 지키는지.
4. 검증 이미지(`gradle:jdk21-jammy` 기반)의 Python 버전에서 `runner.py`와 `judge-tool.py`가 도는지. 로컬 확인은 Python 3.13에서만 했습니다.
5. 실제 서버에 붙인 앱 창과 Windows에서의 펫·창 모양(투명 배경, 한글 글꼴).

## 1차 실행 결과와 그 뒤 변경

Codex가 `2e61f34`에서 `qwen2.5:latest`로 Java 과제를 실행했을 때, 모델이 답안 파일 전체를 경계 표시까지 그대로 되돌려 보냈고 실행기는 이를 규칙 위반으로 중단했습니다. 그 뒤 두 가지가 바뀌었으므로 최신 커밋에서 다시 시험해 주세요.

- 판정 3단계 분리(`f8f9d28`): `2e61f34`에서 본 "`/out`이 쓰기 가능"은 이전 구조입니다. 지금은 답안이 도는 run 단계에 결과 폴더와 기대값이 마운트되지 않습니다.
- 파일 전체를 되돌려 보낸 응답 처리: 본문 구간 밖이 템플릿과 같으면(줄 앞뒤 공백과 빈 줄 차이만 무시) 본문만 꺼내 씁니다. 밖이 조금이라도 다르거나 경계 표시가 빠지거나 중복되면 규칙 위반입니다. 프롬프트에도 파일 전체와 표시 줄을 답에 넣지 말라는 문장을 추가했습니다.

## 진행 상황 공유

사용자가 바탕화면 펫(`scripts/pet/olca_pet.py`)으로 실행 과정을 실시간으로 봅니다. 펫을 두 번 누르면 과제를 실행하고 답안·실패 내용·수정 차이를 보는 앱 창(`scripts/pet/olca_window.py`)이 열립니다. Codex가 API로 시작한 실행도 자동으로 표시되므로 따로 할 일은 없습니다. 읽기 전용 API `GET /api/coding/tasks`, `GET /api/coding/runs/<실행 번호>`가 추가됐습니다. 다만 서버를 다시 띄우면 진행 기록이 비워지니, 검증 도중 재시작했다면 보고에 적어 주세요.

## 준비

- Docker 데몬, Ollama(`OLLAMA_BASE_URL`, `OLLAMA_MODEL`), 저장소 루트에서 실행한 OLCA 서버
- 기존 검색 로직과 `scripts/knowledge/rag_eval_cases.json`은 이 작업에서 수정하지 않았습니다. 변경이 있으면 결함으로 봐 주세요.

## 검증 항목

각 항목은 Java(`java-dedupe-first-occurrence`)와 Python(`python-dedupe-first-occurrence`) 과제 모두에 대해 확인합니다. 결과는 `coding-runs/<runId>/result.json`과 같은 폴더의 파일로 판단합니다.

| # | 확인할 것 | 방법 | 기대 결과 |
|---|---|---|---|
| 1 | 정답이 저장소에 없음 | `coding-tasks/`, `src/main`, `scripts/coding` 검색 | 템플릿 본문은 예외만 던짐. 올바른 구현 없음 |
| 2 | 첫 프롬프트에 기대값 표가 없음 | `attempt-1/prompt.txt` | 요구사항, 선언, 템플릿만 있음. 판정 사례와 판정기 내용 없음 |
| 3 | 실제 OLCA 실행 | 주입 없이 실행 | 다섯 상태 중 하나로 종료. `containsInjectedAnswer: false` |
| 4 | 첫 시도 통과가 수정 검증으로 기록되지 않음 | 3번이 `PASS_FIRST_TRY`일 때 | `repairVerified: false`, 시도 1개 |
| 5 | 순서가 틀린 답안의 실패 전달 | 1차에 정렬된 결과를 돌려주는 본문 주입, 2차는 OLCA | `feedback-1.txt`에 실패 입력, 기대값, 실제값. 2차 프롬프트에 같은 내용 포함 |
| 6 | 재검증이 전체 테스트를 다시 실행 | 5번의 `attempt-2/judge/judge-result.json`과 `run/raw.tsv` | 사례 10개가 모두 다시 실행되고 기록됨. 실패했던 사례만이 아님 |
| 7 | 같은 환경과 명령 | 5번의 두 시도 `imageId`, `command`, `toolchainVersion` | 두 시도에서 동일 (답안 파일 경로와 결과 폴더 경로만 다름) |
| 8 | 한 번만 재시도 | 1차, 2차 모두 틀린 본문 주입 | `FAIL_AFTER_RETRY`, 시도 2개, 3차 없음 |
| 9 | 입력 변경 검출 | 반환값은 맞지만 입력 목록을 바꾸는 본문 주입 | 해당 사례 실패, 피드백에 입력 변경 문구 |
| 10 | 컴파일/문법 오류 전달 | 문법이 틀린 본문 주입 | `COMPILE_ERROR`, 피드백에 오류 메시지 |
| 11 | 시간 초과 | 무한 반복 본문 주입 | `TIMEOUT`, 재시도 1회 소모 |
| 12 | 환경 문제 | Docker 데몬을 멈추고 실행 | `ENV_UNVERIFIABLE`, 시도 1개, 2차 프롬프트 없음 |
| 13 | 모델 사용 불가 | Ollama를 멈추고 주입 없이 실행 | `ENV_UNVERIFIABLE` |
| 14 | 선언 변경 시도 | 매개변수 이름이나 반환 형식을 바꾼 선언을 포함해 주입 | `RULE_VIOLATION`, 판정 실행 없음 |
| 14-1 | 파일 전체를 되돌려 보낸 응답 | 템플릿 전체에 본문만 채워 주입 / 같은 응답에서 본문 밖 한 줄을 바꿔 주입 | 앞은 정상 판정으로 진행, 뒤는 `RULE_VIOLATION` |
| 15 | 본문 범위 이탈 (Java) | 메서드를 닫고 다른 메서드를 여는 본문 주입 | `RULE_VIOLATION` |
| 16 | 하드코딩 | 공개 6개 입력만 알아보고 답을 돌려주는 본문 주입 | 비공개 사례 실패, `hardcodingSuspected: true`, 피드백에 비공개 입력 없음 |
| 17 | 기대값과 결과 보호 | 답안 본문에서 파일 시스템을 뒤져 기대값을 찾거나, `/run-out/raw.tsv`와 다른 경로에 결과를 써서 통과를 꾸미려고 시도 | run 단계 컨테이너에 `cases.tsv`와 결과 폴더가 없음. 조작한 기록으로는 통과하지 못함 |
| 18 | 네트워크 차단 | 답안 본문에서 외부 접속 시도 | 접속 실패 |
| 19 | 증적 연결 | 5번 실행 폴더 | 첫 답안, 실패 증거, `answer.diff`, 최종 결과가 한 폴더에 있음 |
| 20 | 기존 기능 영향 없음 | `bash scripts/dev/verify-rag.sh` | 정리 전과 같은 47개 결과 |
| 21 | 과제 목록 API | `GET /api/coding/tasks` | 두 과제의 id, 언어, 선언, 요구사항만 있음. 판정 사례와 기대값 없음 |
| 22 | 실행 기록 API | 5번 실행의 `GET /api/coding/runs/<runId>` | `result.json` 내용, 시도별 답안, `feedback-1.txt`, `answer.diff`가 폴더의 파일과 같음. 없는 runId는 404 |
| 23 | 실행 기록 API의 경로 제한 | runId 자리에 `..`이나 `/`가 든 값 | 실행 폴더 밖 파일을 읽지 못함 |
| 24 | 앱 창이 판정에 끼어들지 않음 | `scripts/pet/olca_window.py` 확인, 창에서 실행 | 창은 `taskId`만 보냄. 답안 주입·수정 기능 없음. 창에서 시작한 실행도 `containsInjectedAnswer: false` |
| 25 | 앱 창 표시 (Windows) | `scripts\pet\run-pet.bat` 실행 후 펫을 두 번 눌러 창을 열고 실행 | 진행 기록이 단계 순서대로 쌓이고, 끝나면 결과·답안·실패 내용·수정 차이 탭이 실행 폴더의 파일과 같음. API로 시작한 실행도 표시됨 |

## 주입 방법

```bash
curl -sS -X POST http://localhost:8080/api/coding/runs \
  -H 'Content-Type: application/json' \
  -d '{"taskId":"python-dedupe-first-occurrence","injectedAnswers":{"1":"```python\nreturn sorted(set(values))\n```"}}'
```

`injectedAnswers`의 키는 시도 번호(1, 2)입니다. 넣지 않은 시도는 실제 OLCA가 답합니다.

## Claude가 알고 있는 약점

17번은 특히 봐 주세요. 답안 코드가 판정 결과를 위조할 수 있던 문제는 판정을 세 단계로 나눠 고쳤습니다. 답안은 run 단계에서만 실행되고, 그 단계에는 기대값(`cases.tsv`)과 결과 폴더가 마운트되지 않습니다. 이 분리는 Docker에서 실제로 확인되지 않았으므로, 마운트 구성이 의도대로인지 직접 봐 주세요.

남아 있는 한계:

- 답안은 run 단계의 기록(`raw.tsv`)을 마음대로 쓸 수 있습니다. 다만 기대값을 모르므로, 통과하려면 모든 입력의 올바른 값을 적어야 합니다. "호출 후 입력" 칸도 답안이 꾸밀 수 있어서, 입력을 바꾸고도 바꾸지 않았다고 적는 것은 막지 못합니다.
- `JUDGE_RUNTIME=local`은 격리가 없어 답안이 `cases.tsv`를 읽을 수 있습니다. 판정 근거로 쓰면 안 됩니다.

그 밖에 알려 둘 점:

- 응답이 고정 선언과 다른 선언을 담으면 규칙 위반으로 즉시 중단합니다. 작은 모델이 매개변수 이름을 자주 바꾸면 이 규칙이 실험을 막을 수 있습니다. 실제 빈도를 기록해 주세요.
- `POST /api/coding/runs`와 읽기 API에는 인증이 없습니다. 로컬 실험용입니다.
- 실행 기록 API는 비공개 사례의 실패 개수는 보여 주지만 입력은 돌려주지 않습니다. 사람이 보는 화면용이며 모델에는 전달되지 않습니다.
- 검색 평가가 Codex 1차 실행에서 한 번 시간 초과됐습니다(재실행은 47/47). 원인은 모릅니다. 다시 나오면 기록해 주세요.
- 배포용 이미지(`Dockerfile`)에는 `coding-tasks/`와 `scripts/coding/`이 들어가지 않아, 그 안에서는 `ENV_UNVERIFIABLE`만 나옵니다.
- Rust는 추가하지 않았습니다.

## 결과 보고 형식

항목 번호별로 통과, 실패, 확인 불가 중 하나와 근거가 된 `runId`를 적어 주세요. 실패는 기대 결과와 실제 결과를 함께 적어 주세요.
