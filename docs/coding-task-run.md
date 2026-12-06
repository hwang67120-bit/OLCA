# 코딩 과제 실행 흐름

OLCA가 함수(메서드) 하나의 본문을 작성하고, 실행 결과를 보고 한 번 고치는 흐름입니다. 지원 언어는 Java와 Python입니다. 문서 검색 로직과 47개 평가셋과는 분리돼 있습니다.

## 역할

- 답안 본문: 실행 시점에 OLCA(Ollama 모델)만 작성합니다. 저장소에 정답 구현은 없습니다.
- 판정: `coding-tasks/<과제>/cases.tsv`의 고정된 기대값과 `scripts/coding/judge-tool.py`가 소유합니다. 반환값 비교와 호출 전후 입력 비교를 여기서 합니다.
- 실행기: 템플릿의 `OLCA_BODY_BEGIN`~`OLCA_BODY_END` 구간에만 답안을 넣습니다. 모델은 파일에 접근하지 않습니다.

## 과제

문제 13개가 각각 Java 과제와 Python 과제로 있어 과제는 모두 26개입니다. 과제 ID는 `java-<이름>`, `python-<이름>`입니다.

| 이름 | 하는 일 | 입력 | 반환 |
|---|---|---|---|
| `dedupe-first-occurrence` | 처음 등장한 값만 남기기 | 목록 | 목록 |
| `sum-evens` | 짝수의 합 | 목록 | 정수 |
| `running-sum` | 누적 합 | 목록 | 목록 |
| `rotate-left` | 왼쪽으로 k칸 돌리기 | 목록, k | 목록 |
| `second-largest` | 서로 다른 값 중 두 번째로 큰 값 | 목록 | 정수 |
| `most-frequent` | 가장 많이 나온 값(동률이면 먼저 나온 값) | 목록 | 정수 |
| `chunk-sums` | k개씩 묶은 합 | 목록, k | 목록 |
| `two-sum-indices` | 더해서 target이 되는 두 위치 | 목록, target | 목록 |
| `is-sorted` | 오름차순인지 | 목록 | 참/거짓 |
| `longest-run` | 같은 값이 이어진 가장 긴 길이 | 목록 | 정수 |
| `unique-only` | 한 번만 나온 값만 남기기 | 목록 | 목록 |
| `evens-first` | 짝수를 앞으로, 순서 유지 | 목록 | 목록 |
| `insert-position` | 정렬된 목록에 넣을 가장 앞 위치 | 목록, target | 정수 |

과제마다 판정 사례는 공개 6개, 비공개 4개이고, 모든 과제에서 입력 목록을 바꾸면 실패입니다. 입력이 두 개인 과제는 사례와 실패 내용에 `[1, 2, 3] | 2`처럼 적습니다. 참/거짓은 두 언어 모두 `true`, `false`로 기록합니다.

`dedupe-first-occurrence`를 뺀 12개는 `scripts/coding/task-specs.json`의 정의에서 `python3 scripts/coding/make-tasks.py`로 만든 것입니다. 과제를 늘리거나 고칠 때는 정의를 고치고 다시 만듭니다. 정의에는 요구사항, 이름, 사례만 있고 정답 구현은 없습니다. 답안이 쓸 수 있는 연산은 정수와 목록·집합·사전 범위로 제한되어 있어, 과제도 그 범위 안에서만 만들었습니다.

같은 이름의 Java 과제와 Python 과제는 요구사항과 판정 사례가 같습니다. Python은 컴파일 단계 대신 문법 검사를 하고, 들여쓰기를 본문 깊이로 다시 맞추기 때문에 본문이 함수 밖으로 나갈 수 없습니다.

## 판정 단계

답안 코드가 기대값을 읽거나 판정 결과를 직접 쓰지 못하도록, 시도 한 번을 세 단계로 나눠 각각 새 컨테이너에서 돌립니다.

| 단계 | 하는 일 | 답안 코드 실행 | 볼 수 있는 것 |
|---|---|---|---|
| prepare | 본문 구간 밖이 템플릿과 같은지 확인, 기대값을 뺀 입력 파일 생성 | 없음 | 과제 폴더, 답안 파일 |
| run | 답안을 컴파일하고 입력마다 호출해 반환값과 호출 후 입력을 기록 | 있음 | 템플릿, 실행 도우미, 입력 파일과 읽기 전용 검사 도구 |
| compare | 기록을 기대값과 비교해 `judge-result.json` 작성 | 없음 | 과제 폴더, 기록(읽기 전용) |

run 단계의 호스트 마운트는 모두 읽기 전용입니다. 답안을 호출하기 전에 Java 클래스의 바이트코드 또는 Python 함수의 구문 트리를 검사합니다. 목록·집합·사전·반복·정수 계산 등 허용한 연산을 사용해야 합니다. 파일과 프로세스 접근, 리플렉션, 지원하지 않는 호출은 규칙 위반입니다. 정상적인 언어 기능이라도 허용 목록 밖이면 실행할 수 있습니다.

실행 도우미는 반환값과 호출 후 입력을 관측합니다. 감독 스크립트가 끝나면 호스트 수집기가 고정된 이름의 기록만 저장하며, 별도 compare 컨테이너가 통과 여부를 결정합니다. 첫 Docker 판정에서 빌드한 이미지의 ID는 실행 폴더의 `image-id.txt`에 고정됩니다. 같은 실행의 모든 단계와 재시도는 이 ID를 사용합니다. 이미지가 사라지면 환경 오류로 중단합니다.

## 실행

서버가 떠 있고 Docker와 Ollama를 쓸 수 있어야 합니다. 저장소 루트에서 서버를 실행해야 `coding-tasks/`와 `scripts/coding/`을 찾습니다.

```bash
curl -sS -X POST http://localhost:8080/api/coding/runs \
  -H 'Content-Type: application/json' \
  -d '{"taskId":"java-dedupe-first-occurrence"}'
```

## 서버 없이 명령줄로 실행

실험을 반복해서 돌릴 때는 서버를 띄우지 않고 과제 하나를 바로 실행합니다. 판정, 실패 전달, 재시도, 근거, 증적은 서버로 실행할 때와 같은 코드이고, 스프링·데이터베이스·서비스 계층은 거치지 않습니다. 필요한 것은 Ollama와 Docker뿐입니다.

```bash
./gradlew -q codingRun --args="--task java-dedupe-first-occurrence --model qwen2.5"
```

- 진행 상황은 표준 오류로, 최종 결과(`result.json`과 같은 내용 한 줄)는 표준 출력으로 나옵니다. 둘 다 UTF-8입니다.
- 종료 코드: 0은 실행이 끝나 결과가 기록됨(통과 여부와 무관), 2는 인자 오류, 1은 그 밖의 오류.
- `--no-evidence`: 공식 문서 근거 없이 과제 글만으로 답안을 요청합니다. 근거 있을 때와 없을 때를 비교하는 실험에 씁니다.
- `--model`, `--ollama-url`: 모델과 Ollama 주소. 없으면 환경 변수 `OLLAMA_MODEL`, `OLLAMA_BASE_URL`을 씁니다.
- `--runtime docker|local`: 판정 환경. `local`은 격리되지 않는 개발용입니다.
- `--inject-1 <파일>`, `--inject-2 <파일>`: 해당 시도의 답안을 파일 내용으로 대체합니다(검증용, 결과에 표시됨).
- `--tasks-dir`, `--runs-dir`, `--evidence-dir`, `--root`, `--quiet`

펫과 앱 창은 서버의 진행 기록을 읽으므로 명령줄 실행은 표시하지 않습니다.

## 실험: 통과율 표 만들기

과제 전체를 모델과 근거 조건별로 돌리고 통과율을 집계합니다. 실행 하나는 위의 명령줄 실행기를 한 번 부르는 것입니다.

```bash
bash scripts/evidence/build-evidence.sh
python3 scripts/experiments/run-matrix.py --models qwen2.5 --out experiments/first
```

- 기본은 과제 26개 × 근거 없음·있음이라 모델 하나에 52번 실행합니다. `--tasks`, `--evidence on|off|both`, `--models a,b`로 줄이거나 늘립니다.
- 결과는 `experiments/<이름>/runs.jsonl`에 한 줄씩 쌓이고, 끝나면 `summary.md`(표)와 `summary.json`이 만들어집니다. 실행별 증적은 같은 폴더의 `coding-runs/`에 있습니다. `experiments/`는 저장소에 올리지 않습니다.
- 중간에 멈춰도 같은 명령을 다시 돌리면 끝난 조건은 건너뜁니다. `--summarize-only`는 새로 돌리지 않고 표만 다시 만듭니다.

표에 나오는 것:

- 조건별(모델 × 근거 유무, 전체·언어별): 1차 통과율, 최종 통과율, 수정으로 통과한 수, 재시도 후 실패, 규칙 위반, 하드코딩 의심, 근거가 실제로 들어간 실행 수
- 근거 있음과 없음 비교: 같은 모델과 과제를 짝지어, 근거를 넣어 통과로 바뀐 과제와 통과를 잃은 과제
- 과제별 결과와, 규칙 위반·환경 문제의 사유

읽을 때 주의할 점:

- "환경 문제로 검증 불가"와 실행 오류는 모델의 성적이 아니므로 분모에서 빼고, 다시 돌릴 때 재시도합니다.
- 재시도 효과는 따로 돌리지 않습니다. 실행 한 번에 1차 결과와 최종 결과가 함께 남으므로 "1차 통과"와 "최종 통과"의 차이가 재시도의 효과입니다.
- 온도가 0이라 같은 조건을 반복해도 대체로 같은 답이 나옵니다. `--repeats`는 그 흔들림을 볼 때만 씁니다.
- 과제가 26개라 과제 한두 개의 차이로 비율이 크게 움직입니다. 비율보다 "어느 과제가 바뀌었는지"를 함께 보세요.
- `--runtime local`은 격리되지 않아 결과를 근거로 쓰면 안 되고, 표 맨 위에 경고가 붙습니다.

## 공식 문서 근거

답안을 요청하기 전에 공식 문서의 예제 코드에서 과제와 관련된 것을 찾아 프롬프트에 넣습니다. 기존 지식 검색(47개 평가셋 대상)과는 자료도 검색 방식도 따로이며, 기존 쪽은 건드리지 않습니다.

근거 자료 만들기 (처음 한 번, 문서 목록을 바꿨을 때 다시):

```bash
bash scripts/evidence/build-evidence.sh
```

1. 수집: `scripts/evidence/sources.tsv`에 적힌 공식 문서(docs.python.org, docs.oracle.com만 허용)에서 코드 블록과 바로 앞 설명, 제목, 주소를 모읍니다.
2. 검사: 코드를 하나씩 확인해 통과한 것만 `coding-evidence/<언어>.jsonl`에 남깁니다. 실행 결과 출력이나 그림처럼 코드가 아닌 블록은 여기서 버려집니다.
   - `executed`: 네트워크가 끊긴 컨테이너에서 실제로 실행됨(파이썬 대화형 예시는 출력까지 문서와 같음)
   - `syntax`: 앞뒤 문맥에 기대는 조각이라 문법만 확인됨
   - Docker가 없으면 `EVIDENCE_RUNTIME=syntax`로 실행 없이 문법만 봅니다. 문서에서 받은 코드를 컨테이너 밖에서 실행하는 방법은 없습니다.

`coding-evidence/`는 저장소에 올리지 않습니다. 문서 내용을 저장소에 복사해 두지 않고, 실행하는 쪽에서 직접 받아 만듭니다.

실행 중 근거를 쓰는 순서:

1. 과제 글이 한국어이고 문서는 영어라서, 먼저 모델에게 찾아볼 영어 이름(클래스, 함수, 개념)을 최대 8개 묻습니다.
2. 그 낱말로 근거 자료를 점수 매겨 위에서 3건까지 고릅니다. 낱말이 2개 이상 맞은 것만 후보입니다. 무엇이 뽑히는지는 모델이 아니라 점수가 정합니다.
3. 뽑힌 근거를 출처 주소, 확인 수준과 함께 1차와 2차 프롬프트의 `[참고 근거]`에 넣습니다.
4. 검색어 응답, 검색어, 뽑힌 근거를 `evidence.json`에 남기고 `result.json`의 `evidenceCount`에 건수를 적습니다.

근거 자료가 없거나, 검색어를 받지 못했거나, 맞는 것이 없으면 근거 없이 그대로 진행하고 이유를 `evidence.json`의 `note`에 적습니다. 근거 검색 실패는 실행을 멈추지 않습니다.

재시도 때 전달하는 실패 내용에는, 기대값과 실제값이 둘 다 목록이면 틀린 종류도 한 줄 붙습니다("들어 있는 값은 같고 순서만 다릅니다", "값의 종류는 같지만 개수가 다릅니다"). 답은 알려 주지 않습니다.

## 진행 상황 펫

바탕화면 위에 작은 캐릭터를 띄우고, 실행이 어느 단계에 있는지 말풍선으로 보여 줍니다. 누가 실행을 시작했는지와 무관해서, Codex가 `curl`로 시작한 실행도 그대로 나타납니다.

서버를 띄운 뒤 실행합니다. Python 3만 있으면 되고 추가 설치는 없습니다.

```bash
python scripts/pet/olca_pet.py
```

Windows에서는 `scripts\pet\run-pet.bat`을 더블클릭해도 됩니다. 서버 주소가 다르면 `--url http://주소:포트`를 붙입니다.

- 말풍선: 지금 하는 일, 과제 이름, 몇 차 시도인지, 단계(답안 요청, 본문 확인, 입력 준비, 컴파일·실행, 기대값 비교, 판정, 실패 내용 전달)
- 캐릭터 동작: 답안을 기다릴 때 생각, 판정 중 노트북, 실패 내용 전달 때 달리기, 통과하면 환호
- 조작: 끌어서 이동, 두 번 눌러 앱 창 열기, 오른쪽 버튼 메뉴(창 열기, 말풍선 숨기기/보이기, 종료)
- 서버가 꺼져 있으면 연결할 수 없다고 알려 주고, 다시 뜨면 자동으로 이어집니다.

### 앱 창

펫을 두 번 누르면 창이 열립니다. 브라우저 없이 이 창에서 과제를 실행하고 결과를 봅니다.

- 위: 과제 선택, 실행 버튼, 현재 상태, 고른 과제의 메서드 선언과 요구사항
- 왼쪽: 진행 기록(다른 곳에서 API로 시작한 실행도 함께 표시)
- 오른쪽 탭: 결과(최종 결과와 시도별 판정), 근거(검색어와 참고한 공식 문서 예제), 1차 답안, 실패 내용(모델에 전달한 그대로), 2차 답안, 수정 차이

창은 서버 API만 부릅니다. 답안 생성과 판정은 전과 같이 서버가 하고, 창은 답안을 넣거나 고치지 못합니다. 창이 쓰는 API는 `GET /api/coding/tasks`, `POST /api/coding/runs`, `GET /api/coding/runs/<실행 번호>`입니다.

진행 기록은 서버 메모리에 최근 300건만 남고 서버를 다시 띄우면 비워집니다. 판정 근거는 `coding-runs/`의 증적입니다. 펫이 읽는 API는 `GET /api/coding/progress?since=<번호>`입니다.

캐릭터 그림을 바꾸려면 `scripts/pet/sprites-source.webp`를 같은 배치(가로 8칸)로 교체하고 `python scripts/pet/build-sprites.py`를 실행합니다(Pillow 필요).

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

종료 코드는 0 판정 완료, 20 답안 컴파일/문법 오류, 30 시간 초과, 40 실행 기록 없음, 50 본문 구간 밖 변경, 51 답안 연산 제한 위반, 10·90 환경 문제입니다. 답안 파일은 템플릿의 본문 구간만 바꾼 것이어야 합니다. `JUDGE_RUNTIME=local`은 컨테이너 없이 같은 단계를 돌리는 개발용이며 격리되지 않습니다.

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
    judge/               judge-result.json, 실행 명령, 이미지 ID
      stage/inputs.tsv   답안 실행 단계에 준 입력 (기대값 없음)
      run/               컴파일·실행 로그와 실행 도우미의 관측 기록(raw.tsv)
```

## 테스트

```bash
./gradlew test --tests '*CodingRunnerTest'
```

흐름 테스트는 테스트 전용 과제(`src/test/resources/coding-tasks/java-sum`, `python-sum`)를 쓰고, 실제 과제에는 틀린 답안만 넣습니다.
