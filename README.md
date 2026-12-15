# OLCA — 작은 로컬 모델의 코드 생성을 재는 평가 도구

작은 로컬 모델(2~3B)이 쓴 코드를 격리된 환경에서 실행해, 숨겨 둔 사례까지 맞아야 통과로 보는 평가 도구입니다. 이 도구로 "무엇을 더해 주면 통과가 느는가"를 쟀습니다.

전체 내용은 [docs/summary.md](docs/summary.md) 한 문서에 정리돼 있습니다.

## 결과 요약

과제 50개(문제 25개 × Java·Python) 기준 통과 수입니다. 온도 0.8, 시드 3개 평균이고, 출처는 [docs/experiments/2026-12-13-select-flow-run.md](docs/experiments/2026-12-13-select-flow-run.md)입니다.

| 모델 | 실패 내용을 주고 고치게 하기 | 답을 3개까지 받아 고르기 |
|---|---:|---:|
| qwen2.5:3b | 27.3 | 39.7 |
| gemma2:2b | 22.7 | 32.0 |
| llama3.2:3b | 22.0 | 29.0 |

- 효과가 있었던 것은 답을 여러 개 받아 고르는 것 하나였습니다.
- 근거 문서 넣기, 스스로 검증하게 하기, 풀이를 말로 먼저 쓰게 하기, 예시를 처음부터 보여 주기, LoRA 학습은 통과 수를 믿을 만하게 올리지 못했습니다.
- 내세울 수 있는 것은 모델 성능이 아니라 측정을 믿을 수 있게 만든 과정입니다. 같은 요청에 응답이 달라지는 원인을 찾아 없앴고, 학습 뒤 오른 점수가 외운 것임을 따로 재서 뺐습니다.

## 동작 흐름

```text
과제(메서드 선언, 설명) -> 모델에 요청 -> 응답에서 메서드 본문만 추출
-> 허용 범위 검사(선언·테스트 변경, 금지 연산이면 중단)
-> 컨테이너에서 컴파일·실행 -> 공개 사례와 숨겨 둔 사례로 판정
-> 실패하면 다음 후보를 받거나 실패 내용을 주고 다시 요청
```

모델은 지정된 메서드 본문만 쓸 수 있습니다. 실제 과제의 정답 코드는 저장소에 없고, 테스트는 시험 전용 과제만 씁니다.

## 저장소 구조

| 폴더 | 언어 | 내용 |
|---|---|---|
| `src/main/java/.../coding/core` | Java | 실행기: 요청, 답 추출, 범위 검사, 재시도와 후보 선택, 기록 |
| `src/main/java/.../coding/cli` | Java | 명령줄 진입점과 Ollama 호출 |
| `src/main/java/.../coding/demo` | Java | 시범 화면 서버 ([docs/demo.md](docs/demo.md)) |
| `scripts/coding/` | 셸·Python·Java | 격리 실행과 판정, 허용 연산 검사, 과제 생성기 |
| `coding-tasks-v2/` | 자료 | 과제 50개 |
| `ml/` | Python | 측정·집계·분석과 LoRA 학습 패키지 `olca_ml` ([ml/README.md](ml/README.md)) |
| `experiments/` | 기록 | 측정 결과 원본 (읽기 전용) |
| `docs/` | 문서 | 절차와 보고서. 색인은 [docs/experiments/README.md](docs/experiments/README.md) |

## 필요한 것

- JDK 21
- Python 3.10 이상 (측정·집계 도구. 추가 설치 없이 돕니다)
- Docker (판정을 격리해 실행)
- Ollama와 모델 (`qwen2.5:3b`, `gemma2:2b`, `llama3.2:3b`)

LoRA 학습을 다시 돌릴 때만 GPU와 `ml/requirements.txt`의 패키지가 필요합니다.

## 실행

테스트 (Docker와 Ollama 없이 돕니다):

```bash
./gradlew test
```

```bash
python3 -m unittest discover -s ml/tests -p "test_*.py"
```

과제 하나 실행:

```bash
./gradlew -q codingRun --args="--task java-count-distinct --model qwen2.5:3b --candidates 3 --temperature 0.8 --seed 201 --fresh-model"
```

시범 화면 (브라우저에서 `http://127.0.0.1:8090/`):

```bash
CP=$(./gradlew -q codingClasspath | sed -n 's/^CODING_CLASSPATH=//p')
java -cp "$CP" com.example.olca.coding.demo.DemoServer
```

조건 조합을 돌려 통과율 표를 만드는 방법은 [docs/coding-task-run.md](docs/coding-task-run.md)의 "실험: 통과율 표 만들기"에 있습니다.

## 문서

| 알고 싶은 것 | 문서 |
|---|---|
| 한 일과 결과 전체, 한계, 면접에서 설명할 것 | [docs/summary.md](docs/summary.md) |
| 차수별 측정 보고서와 틀렸던 해석 | [docs/experiments/README.md](docs/experiments/README.md) |
| 실행기 구조와 옵션 | [docs/coding-task-run.md](docs/coding-task-run.md) |
| 표의 숫자를 원본 기록까지 따라가는 방법 | [docs/code-walkthrough.md](docs/code-walkthrough.md) |
| 시간이 드는 곳과 줄인 것 | [docs/run-time.md](docs/run-time.md) |
| 시범 화면 | [docs/demo.md](docs/demo.md) |

## 걷어낸 것

저장소에는 최종 흐름(재시도, 후보 선택)과 LoRA 학습 코드만 남겼습니다. 나머지는 Git 기록에 있습니다.

| 걷어낸 것 | 마지막으로 들어 있는 커밋 |
|---|---|
| 처음의 Java/Spring 공식 문서 검색(RAG) 챗봇, 그 평가셋(47개), 배포용 Docker 설정 | `6ca8988` |
| 효과가 없던 실험 흐름: 근거 문서 넣기, 자체 검증, 풀이 먼저 쓰기, 예시 먼저 보여 주기 | `02c9e16` |
| 일회성 추적·재채점 도구, 첫 판 과제 폴더 `coding-tasks/` | `02c9e16` |

- 그 실험들의 결과와 해석은 `docs/experiments/`에, 측정 원본은 `experiments/`에 그대로 있습니다. 집계 도구는 그 원본을 다시 집계할 수 있습니다.
- 2026-12-15 이전의 보고서에 나오는 경로와 명령(`scripts/dev/`, `scripts/knowledge/`, `coding-tasks/`, `--self-check`, `--no-evidence` 등)은 위 커밋 기준입니다.
- 판정용 이미지 정의는 `scripts/dev/ai-verification-sandbox.Dockerfile`에서 `scripts/coding/judge.Dockerfile`로 옮겼습니다.

## 라이선스

MIT
