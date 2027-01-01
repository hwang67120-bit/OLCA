# RAG 5단계 구조화 · Qwen 2.5 3B

[연구 계획표](../coding-memory-research-plan.md) · [과제별 비교표](2027-01-01-coding-memory-stage5.csv)

**4단계 제약문 대비 최종 통과는 36/50 → 40/50이었다.** 첫 후보 통과는 29 → 31개였다. 기준 조건의 기존 기록을 과제별로 연결했다.

8개가 새로 통과하고 4개가 실패로 바뀌었다. 형식 오류 후보는 12개에서 4개로, 입력 변경이 확인된 후보는 2개에서 0개로 줄었다. 2단계보다 최종 통과가 4개 많고, RAG를 끈 41개보다는 1개 적었다. 이 조건만으로 기억의 효과와 명시적 제약의 효과를 분리할 수 없다.

모든 과제에서 입력·반환형과 입력 변경 금지를 추출했고, 2개 과제에서 빈 입력 없음까지 표시했다. 문구를 공개 요구사항 및 선언과 대조했다. 추가 문구는 최대 204자였다. `java-dedupe-first-occurrence`는 `java/util/List.forEach`가 차단됐다. 원본 변경 금지 위반과 구분했다. `java-rotate-left`도 회전 연산이 다시 차단됐다.

### 단위 시험 중 확인한 문제

첫 16건 중 `triggersOnlyChangeReselection` 한 건이 실패했다. 새 시험의 ‘회전하지’가 등록 표현과 일치하지 않아 `java-rotate`가 빠졌다. 실제 검색기와 기대값은 그대로 두고 이 시험의 예문을 등록된 ‘돌린’으로 바꿔 재실행했다. 미등록 표현 누락은 남은 한계다. 최초 시험과 재시험 모두 LIVE 표시 누락과 연결 중단은 없었다.

## 비교

| 기준 → 현재 | 양쪽 통과 | 새 통과 | 새 실패 | 양쪽 미통과 |
| --- | --- | --- | --- | --- |
| 첫 후보 | 22 | 9 | 7 | 12 |
| 최종 | 32 | 8 | 4 | 6 |

| 단계 | 첫 통과 | 최종 통과 | Java | Python | 후보 수 | 규칙 위반 | 형식 오류 | 컴파일 오류 | 사례 실패 | 생성 중단 | 시간 초과 | 입력 변경 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 기존 RAG | 26 | 37 | 19 | 18 | 83 | 1 | 8 | 1 | 35 | 1 | 0 | 2 |
| 2단계 | 30 | 36 | 18 | 18 | 80 | 3 | 13 | 3 | 24 | 1 | 0 | 2 |
| RAG 끔 | 30 | 41 | 22 | 19 | 81 | 2 | 12 | 1 | 23 | 1 | 1 | 3 |
| 4단계 제약문 | 29 | 36 | 18 | 18 | 80 | 5 | 12 | 3 | 23 | 1 | 0 | 2 |
| 5단계 구조화 | 31 | 40 | 20 | 20 | 73 | 4 | 4 | 1 | 24 | 0 | 0 | 0 |

첫 통과와 최종 통과의 단위는 과제다. Java와 Python은 언어별 최종 통과 수다. 후보 수 이후 열은 후보 단위다. 입력 변경은 사례 검사 기록에서 확인된 후보만 센다. 서로 다른 실패 이유가 함께 관측될 수 있다.

### 최종 통과 여부가 바뀐 과제

| 과제 | 기준 후보 순서 | 현재 후보 순서 | 현재 첫 기억 |
| --- | --- | --- | --- |
| java-chunk-sums | COMPILE_ERROR → COMPILE_ERROR → RULE_VIOLATION | PASSED | java-order |
| java-collapse-runs | RULE_VIOLATION | PASSED | java-order |
| java-second-largest | COMPILE_ERROR → TESTS_FAILED → FORMAT_ERROR | COMPILE_ERROR → PASSED | java-distinct |
| java-two-sum-indices | TESTS_FAILED → RULE_VIOLATION | PASSED | positions, java-order |
| python-local-peaks | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | PASSED | python-pairs, bounds |
| python-rotate-left | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → PASSED | empty-range, bounds |
| python-running-sum | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR | TESTS_FAILED → TESTS_FAILED → PASSED | 없음 |
| python-second-largest | TESTS_FAILED → FORMAT_ERROR → TESTS_FAILED | FORMAT_ERROR → PASSED | 없음 |
| java-dedupe-first-occurrence | PASSED | RULE_VIOLATION | java-distinct, java-order |
| java-swap-pairs | PASSED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | 없음 |
| python-has-pair-sum | PASSED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | positions, python-order |
| python-two-sum-indices | PASSED | FORMAT_ERROR → TESTS_FAILED → FORMAT_ERROR | positions, python-order |

## 추출 근거와 범위

[과제별 첫 요청의 추출 결과와 시간](2027-01-01-coding-memory-stage5-fields.csv)에는 공개된 고정 선언에서 읽은 입력 및 반환형과 요구사항에서 읽은 금지·경계 조건을 구분했다. 입력을 바꾸지 않는다는 문장과 목록이 비어 있지 않다는 문장만 정확히 일치할 때 추가한다. 그 외의 조건은 구조화 범위 밖에 두며 이를 자동으로 준수했다고 보지 않는다. 경과 시간은 Java 측정치이며 CPU 사용 시간은 별도로 측정하지 않았다.

## 조건과 기록 확인

- 2027-01-01 21:39:47 ~ 21:53:39 KST · Windows Ollama 0.40.26 · qwen2.5:3b · 모델 해시 `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- 노트북 `/home/mycom/work/olca-s5-St2t4jIK/code` · 기반 커밋 `f7498307eca0d65df541912af13ae62611f3da81` · 실험 사본의 미커밋 변경 표시 `True` · 실험용 목록 SHA-256 `8886d40135be4c7108d3aeea2e56e32f1ab72d6788229d2b1c0305fbb7c3921e`
- 실험 목록의 첫 줄에 `# request-mode=STRUCTURED`를 추가했다. [RequestContext](../../src/main/java/com/example/olca/coding/core/RequestContext.java)가 고정 선언과 공개 요구사항에서 필드를 추출한다. 4단계와 기억 ID 및 순서가 50개 모두 같았다.
- 같은 과제·언어·시드 기준으로 50건의 실행 ID와 판정, 과제 해시, 요청별 시드와 전달 문구를 대조했다. 검색 켬, select3, 온도 0.8, 시드 201부터 후보별 1씩 증가, 매 요청 새 모델, 과제 2판, 정책 2판, Docker `olca-rerun-verifier:local`을 사용했다.
- 생성 LIVE 진행 수신 50/50회, 응답 조각 6598개, 후보별 표시 확인 73/73개, 연결 중단 0회, 표시 미확인 실행.후보 번호 없음. 별도 검증 LIVE 50건, 불일치 0건, 연결 중단 0회, 표시 미확인 0건.
- 실행 시간 합계 831.8초, 시작 전 GPU 3938 MiB, 장치 전체 사용량 표본 최댓값 6897 MiB. 모델 전용 메모리와 분리하지 않았다.
- Windows 기록 `experiments/coding-memory-stage5-2027-01-01/`의 `audit.json`, `audit-live.json`, `live-full-qwen/`과 노트북 같은 상대 경로의 `full-qwen/`을 사용했다. 이번 비교는 같은 개발 과제와 한 시작 시드에 한정한다. 모델이 기억을 실제로 사용했는지 직접 관측할 수 없다.
- LIVE 단위 시험 16건, 오류 0건, 표시 미확인 0건.
