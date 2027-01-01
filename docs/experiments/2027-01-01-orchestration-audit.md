# OLCA의 Python·Java 실행 흐름과 결과 기록 점검

**Qwen 본 측정에서 Python이 지시한 실행 100건과 Java가 기록한 결과 100건은 일치했다.** 실제 사례 비교까지 진행된 후보 136건에서도 양쪽 판정이 갈린 건은 없었다. 다만 Python 요약표 한 곳이 후보 선택 결과 41건을 빠뜨렸고, 정상적인 시드 변경 40건에 경고를 냈다. 학습 자료를 만들 때는 기억을 넣은 요청도 근거 없는 요청으로 취급할 위험이 있다.

- 검토한 작업 브랜치는 `claude/pensive-mendel-wqjv1v`, 저장소 기준은 `0b48e8b`, [본 측정](2027-01-01-coding-memory-qwen.md)의 실행 기준은 `110b1a9`다. 두 커밋 사이 `src`, `ml`, `scripts`, `build.gradle`, `memory`, `coding-tasks-v2`에 차이가 없다. Windows 모니터에는 측정 당시 전체 실행 옵션이 추가돼 있었다.
- [조건](../../experiments/coding-memory-2027-01-01/full-qwen/conditions.json)은 `qwen2.5:3b`, `select3`, 온도 0.8, 시작 시드 201, Java·Python 각 25과제, 기억 검색 끔·켬이다. [100건 대조 자료](../../experiments/coding-memory-2027-01-01/checked-full-qwen.json)와 노트북 원본을 읽었다.
- 노트북 원본 위치는 `/home/mycom/work/olca-rag-qwen-20270101/code/experiments/coding-memory-2027-01-01/full-qwen`이다. `runs.jsonl`의 SHA-256은 `7b2e133eb58cd2b23ca16030a5259d088b2616e9826f342b8239d024dde346ef`다.
- 이번 점검은 소스와 저장된 기록 대조다. 새 빌드, 시험, 모델 호출, Docker 판정, 학습, LIVE 실행은 하지 않았다. 현재 서버의 가동 상태와 장애 후 재개 동작은 확인 범위 밖이다.

## 1. 어느 부품이 무엇을 결정하는가

현재 [Gradle 설정](../../build.gradle)은 Java 21을 사용한다. Spring Boot 플러그인과 Spring 애플리케이션 진입점은 없다. [정리 이력](../removed.md)에 따르면 초기 Java/Spring 공식 문서 검색 챗봇의 마지막 커밋은 `6ca8988`이다. 현재 시범 웹 서버는 JDK의 `HttpServer`를 사용한다.

| 단계 | 담당 | 다음 단계로 넘기는 것 |
|---|---|---|
| 화면에서 측정 시작 | Windows [LIVE 모니터](../../tools/test-live/monitor.py) | SSH로 노트북의 `ml/run.py evaluation.run_matrix`를 시작하고 이벤트를 받아 브라우저에 표시한다. |
| 측정 계획과 반복 | Python [run_matrix.py](../../ml/src/olca_ml/evaluation/run_matrix.py) 303–368, 878–963행 | 모델·과제·시드·흐름·검색 조건 조합별로 Java CLI를 호출한다. 실행 목록, 조건 일치 확인, 완료 기록, 요약을 관리한다. |
| 단일 과제 설정 | Java [CodingRunCli](../../src/main/java/com/example/olca/coding/cli/CodingRunCli.java) 110–163행 | Python의 옵션을 후보 수, 판정 정책, 모델 옵션으로 변환한다. 검색을 켠 경우에만 기억 파일과 해시를 넘긴다. |
| 검색과 요청 구성 | Java [CodingMemory](../../src/main/java/com/example/olca/coding/core/CodingMemory.java)와 [CodingRunner](../../src/main/java/com/example/olca/coding/core/CodingRunner.java) 101–154행 | 과제 언어와 요구사항으로 한 번 검색해 선택 내역을 `memory.json`에 남긴다. 같은 실행의 후보들이 같은 기억을 사용한다. |
| 생성과 후보 선택 | Java [OllamaHttpModel](../../src/main/java/com/example/olca/coding/cli/OllamaHttpModel.java)과 `CodingRunner` | Java가 Windows Ollama에 요청한다. 답안 범위를 검사하고 판정에 넘긴다. `select3`는 공개 사례를 처음 모두 통과한 후보를 선택한다. 최종 통과에는 비공개 사례도 필요하다. |
| 격리 실행과 비교 | [JudgeRunner](../../src/main/java/com/example/olca/coding/core/JudgeRunner.java) → [judge-attempt.sh](../../scripts/coding/judge-attempt.sh) → Docker와 [judge-tool.py](../../scripts/coding/judge-tool.py) | 준비·실행·비교를 분리한다. Python이 실제 출력과 기대값을 비교해 `judge-result.json`을 쓴다. Java는 판정 결과로 다음 후보 요청 여부와 최종 상태를 정한다. |
| 결과 전달과 분석 | Java [CodingRunResult](../../src/main/java/com/example/olca/coding/core/CodingRunResult.java) → Python `run_matrix.py` | Java가 `result.json`과 표준 출력에 최종 결과를 남긴다. Python이 검색·모델 요청 기록을 결합해 `runs.jsonl`과 요약표를 만든다. |

**별도 경로**인 [DemoServer](../../src/main/java/com/example/olca/coding/demo/DemoServer.java) 347–363행은 브라우저 요청을 받아 Java 실행기를 직접 호출한다. 이때 사용하는 `CodingRunner.run`의 세 인자 버전은 기억 객체에 `null`을 전달한다. 같은 판정기를 쓰지만 이 화면에서 실행한 결과로 RAG가 켜진 본 측정을 재현할 수 없다. 시범 화면과 개발자 LIVE 화면도 별개다.

## 2. 저장된 기록을 양방향으로 대조한 결과

| 대조 지점 | 관측 결과 |
|---|---|
| 계획과 실행 | 서로 다른 과제·검색 조건 100개, 서로 다른 실행 ID 100개. 계획 밖·중복·누락·환경 오류·실행 오류 모두 0건 |
| Java → Python | `runId`로 연결해 과제, 런타임, 상태, 시도 수, 판정 순서, 첫 판정, 마지막 공개·비공개 실패 수가 100/100건 일치 |
| 검색 → 실행 목록 | `memory.json` 존재 여부와 검색 설정, 기억 ID 순서가 100/100건 일치. 켬 50건 중 48건에 기억이 있었고 2건은 검색 결과가 비었다. |
| 설정 → 요청 | `model-requests.json`에서 모델, 온도, 새로 올리기, 요청 순번과 실제 시드 순서를 확인했다. 100/100건 일치. 후보 요청 164건, 완료 응답 162건, 생성 중단 2건 |
| 판정 단계 | 시간 기록이 있는 판정 141건. 정책 파일 141개 모두 2판. 사례 비교 결과가 있는 136건은 통과 78건과 사례 실패 58건 |
| Python → Java | 136개 `judge-result.json`의 사례별 통과 여부에서 공개·비공개 실패 수를 각각 세고 `allPassed` 및 Java 시도 결과와 대조했다. 136/136건 일치 |
| 후보 중단 조건 | 공개 통과 뒤 추가 후보를 요청한 기록 0건. 공개만 통과하고 비공개에서 실패해 선택을 끝낸 실행 2건은 모두 최종 실패로 기록됐다. |

전체 후보 164건에서 사례 비교 결과가 없는 나머지는 형식 오류 20건, 규칙 위반 3건, 컴파일 오류 2건, 생성 중단 2건, 시간 초과 1건이다. 이 점검은 저장된 판정의 전달과 집계를 확인했다. 각 기대값 자체의 정확성을 독립적으로 재판정한 것은 아니다.

## 3. 기록에서 확인된 두 가지 집계 오류

### 3.1 후보 선택이 끝난 경로 41건이 요약표에서 빠진다

[run_matrix.py](../../ml/src/olca_ml/evaluation/run_matrix.py) 457–469행의 `path()`는 ‘후보 선택 후 통과’와 ‘후보 선택 실패’를 반환한다. 559행과 748–755행이 사용하는 `PATHS`에는 두 항목이 없다. 따라서 [summary.json](../../experiments/coding-memory-2027-01-01/full-qwen/summary.json)의 `conditions[].paths`와 [summary.md](../../experiments/coding-memory-2027-01-01/full-qwen/summary.md)의 ‘실행이 끝난 길’에서 두 상태가 빠진다.

| 기억 검색 | 판정 실행 | 경로 표에 표시 | 빠진 후보 선택 통과 | 빠진 후보 선택 실패 | 빠진 합계 | 조건별 최종 통과 |
|---|---:|---:|---:|---:|---:|---:|
| 끔 | 50 | 32 | 11 | 7 | 18 | 41/50 |
| 켬 | 50 | 27 | 11 | 12 | 23 | 37/50 |

최종 통과 집계는 [통과 상태 목록](../../ml/src/olca_ml/domain/status.py)에 `PASS_SELECTED`를 포함한다. 끔은 첫 통과 30건과 후보 선택 통과 11건, 켬은 첫 통과 26건과 후보 선택 통과 11건으로 원본과 일치한다. **41건 누락은 경로 표에 한정된다.** 또한 `select3`의 실패는 공개·비공개 구분보다 먼저 ‘후보 선택 실패’로 분류돼 ‘공개 사례만 통과’ 열에서도 위 2건을 확인할 수 없다.

### 3.2 후보별 시드 증가를 설정 불일치로 경고한다

[Java CLI](../../src/main/java/com/example/olca/coding/cli/CodingRunCli.java) 127–138행은 후보 선택에서 `seedPerAttempt()`를 켠다. [모델 호출부](../../src/main/java/com/example/olca/coding/cli/OllamaHttpModel.java) 96–98행은 시작 시드에 후보 순번에서 1을 뺀 값을 더한다. 반면 Python 234–238행은 시드를 중복 제거하고 정렬한 뒤 553–554행에서 시작 시드 하나와만 비교한다. 이 방식은 순서와 반복 횟수도 잃는다.

| 요청 원본에서 확인한 시드 순서 | 검색 끔 | 검색 켬 | 요약 경고 |
|---|---:|---:|---:|
| 201 | 31 | 29 | 0 |
| 201 → 202 | 7 | 9 | 16 |
| 201 → 202 → 203 | 12 | 12 | 24 |

경고 40건은 모두 두 번째 이후 후보를 요청한 실행이다. 요청 원본의 시드 순서가 Java 규칙과 다른 실행은 0건이다.

## 4. 다른 경로로 기록을 넘길 때 생기는 문제

| 경로 | 확인한 차이 | 영향 범위 |
|---|---|---|
| 학습 자료 선별 | [build_dataset.py](../../ml/src/olca_ml/data/build_dataset.py) 81–90행과 [build_repair_dataset.py](../../ml/src/olca_ml/data/build_repair_dataset.py) 64–72행은 `result.json`에 `evidenceCount`가 없으면 0으로 읽는다. Java 결과 100건 모두 이 필드가 없었다. 실제 검색 건수는 Python이 `memory.json`을 읽어 `runs.jsonl`에 추가한다. | 기억이 들어간 48건도 ‘근거 없음’ 필터를 통과한다. 두 도구는 통과 답안 선별 전에 프롬프트 후보를 모아 과제별 최신 것을 고른다. 이 48건이 최종 학습 자료에 포함됐는지는 확인하지 않았다. 이번 점검에서 학습은 진행하지 않았다. |
| 학습 자료의 흐름과 과제 | 수정 자료 생성기는 `result.json`의 `selfCheckMode`를 읽고 없으면 `base`로 기록한다. 100건 모두 해당 키가 없고 `runs.jsonl`의 `selfCheck`는 `select3`다. 두 생성기 기본 과제 경로는 현재 없는 `coding-tasks`다. | 수정 쌍은 `PASS_AFTER_FIX`만 받으므로 이 측정의 후보 선택 통과를 수정 성공으로 세지는 않는다. 현행 실행기의 기본 경로는 `coding-tasks-v2`다. |
| 분석의 분모 | [select_flow_report](../../ml/src/olca_ml/analysis/select_flow_report.py) 32행, [unsolved_tasks](../../ml/src/olca_ml/analysis/unsolved_tasks.py) 47행, 해당 읽기 함수를 쓰는 [blocked_reasons](../../ml/src/olca_ml/analysis/blocked_reasons.py), [temperature_compare](../../ml/src/olca_ml/analysis/temperature_compare.py) 36행은 검색 켬을 제외한다. | 이 혼합 폴더의 검색 켬 50건은 해당 필터에서 빠진다. [time_breakdown](../../ml/src/olca_ml/analysis/time_breakdown.py) 44·91행은 두 조건을 읽지만 같은 모델·흐름·언어로 합친다. |
| 반복 실험 조건 | [compare_repeats](../../ml/src/olca_ml/analysis/compare_repeats.py) 14–26행은 검색 여부로 실행을 짝짓지만 설정 비교 목록에는 `memorySha256`과 `liveStream`이 없다. | 같은 검색 설정이라도 기억 파일 또는 스트리밍 방식의 차이가 조건 표에 나타나지 않을 수 있다. |
| 화면과 모델 서버 | [모니터](../../tools/test-live/monitor.py) 215–227행은 Qwen 관문·본 측정 조건을 지정한다. [serve_hf](../../ml/src/olca_ml/inference/serve_hf.py) 93–97행과 [serve_replay](../../ml/src/olca_ml/inference/serve_replay.py) 97–100행은 스트리밍 또는 0이 아닌 온도를 거부한다. | 현재 LIVE 조건을 두 서버에 그대로 보내면 HTTP 400을 반환하는 분기가 있다. 이번 측정은 Ollama를 썼다. |

이 표는 소스에서 읽은 처리 조건과 기존 파일에 해당 키가 있는지 확인한 결과다. 별도 학습·재생 서버·분석 모듈을 새로 가동해 발생시킨 오류는 없다.

## 5. 중복으로 보이는 처리와 실제 역할

- **실행 계획과 후보 반복**은 단위가 다르다. Python은 100개의 독립 조건을 관리하고 Java는 조건 안에서 후보를 최대 세 번 요청한다. 164건은 각각 후보 순번과 연결된다. 두 언어가 같은 후보를 따로 생성한 흔적은 없다.
- **검색과 검증**에서 Python은 기억 파일의 해시를 고정하고 결과를 확인한다. 검색 순위와 전달 문구는 Java가 정한다. [기억 적합성 검토](2027-01-01-coding-memory-relevance.md)의 불필요한 기억 34건은 전달 자체의 누락과 구별해야 한다.
- **답안 검사**에서 Java는 허용된 위치에 본문을 적용하고 Python은 격리 실행 전에 고정 부분을 다시 확인한다. [Java 정책](../../scripts/coding/AnswerPolicy.java)과 [Python 정책](../../scripts/coding/answer-policy.py)은 대상 언어가 다르다. 저장된 사례 판정 사이의 불일치는 없었다.
- **같은 값의 별도 정의**도 있다. Java 모델 요청과 Python [일괄 생성](../../ml/src/olca_ml/inference/generate_batch.py)의 답안 토큰 상한은 각각 1,024다. 일괄 생성과 재생 서버가 각각 가진 프롬프트 해시 계산식도 현재 같다. 이 값들의 변경이 자동으로 동기화되지는 않는다.
- **LIVE 표시와 실제 완료**는 별도다. Java가 진행과 생성 조각을 보내는 동안 Python은 이를 전달한다. 후보별 상세 `verdict`는 Java가 최종 결과를 반환한 후 Python이 모아서 보낸다. [기존 LIVE 기록](2027-01-01-coding-memory-qwen.md)에서 실행 진행 이벤트는 100/100건이었고 브라우저가 생성 중 표시를 확인한 후보는 149/164건이었다. 나머지 15건의 화면 표시 여부는 확인되지 않았다.
