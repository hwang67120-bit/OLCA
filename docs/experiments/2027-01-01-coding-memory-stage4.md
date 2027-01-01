# RAG 4단계 제약문 · Qwen 2.5 3B

[연구 계획표](../coding-memory-research-plan.md) · [과제별 비교표](2027-01-01-coding-memory-stage4.csv)

**2단계 대비 최종 통과는 36/50 → 36/50이었다.** 첫 후보 통과는 30 → 29개였다. 기준 조건의 기존 기록을 과제별로 연결했다.

50개 모두 기존 2단계와 기억 ID·순서가 같았다. 기억을 넣은 37개에서 문장 표현을 바꿨고 기억이 없던 13개는 후보 판정 순서가 이전과 같았다. 기존 기록에는 후보별 프롬프트 해시가 없어 같은 끔 기록과 각각 대조했다. 문장 길이까지 동일하게 맞추지는 않았다.

제약문 적용 후 3개가 새로 통과하고 3개가 실패로 바뀌었다. 규칙 위반 후보가 3개에서 5개로 늘었고 `java-rotate-left`에서는 회전 금지 문구를 직접 써도 금지 연산이 다시 차단됐다. 이 조건에서 최종 통과 개선은 없었다.

## 비교

| 기준 → 현재 | 양쪽 통과 | 새 통과 | 새 실패 | 양쪽 미통과 |
| --- | --- | --- | --- | --- |
| 첫 후보 | 24 | 5 | 6 | 15 |
| 최종 | 33 | 3 | 3 | 11 |

| 단계 | 첫 통과 | 최종 통과 | Java | Python | 후보 수 | 규칙 위반 | 형식 오류 | 컴파일 오류 | 사례 실패 | 생성 중단 | 시간 초과 | 입력 변경 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 기존 RAG | 26 | 37 | 19 | 18 | 83 | 1 | 8 | 1 | 35 | 1 | 0 | 2 |
| 2단계 | 30 | 36 | 18 | 18 | 80 | 3 | 13 | 3 | 24 | 1 | 0 | 2 |
| RAG 끔 | 30 | 41 | 22 | 19 | 81 | 2 | 12 | 1 | 23 | 1 | 1 | 3 |
| 4단계 제약문 | 29 | 36 | 18 | 18 | 80 | 5 | 12 | 3 | 23 | 1 | 0 | 2 |

첫 통과와 최종 통과의 단위는 과제다. Java와 Python은 언어별 최종 통과 수다. 후보 수 이후 열은 후보 단위다. 입력 변경은 사례 검사 기록에서 확인된 후보만 센다. 서로 다른 실패 이유가 함께 관측될 수 있다.

### 최종 통과 여부가 바뀐 과제

| 과제 | 기준 후보 순서 | 현재 후보 순서 | 현재 첫 기억 |
| --- | --- | --- | --- |
| java-insert-position | TESTS_FAILED → TESTS_FAILED → FORMAT_ERROR | PASSED | bounds, java-order |
| python-most-frequent | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → PASSED | python-count |
| python-two-sum-indices | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | PASSED | positions, python-order |
| java-collapse-runs | PASSED | RULE_VIOLATION | java-order |
| python-local-peaks | PASSED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | python-pairs, bounds |
| python-rotate-left | PASSED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | empty-range, bounds |

## 기억의 표현 대조

검색 목록의 문구를 ID별로 나타낸다. 같은 제약을 유지하면서 서술 방식과 어순을 변경했다. 이 표는 전체 목록이며 과제별 전달 항목은 비교표에 남겼다.

| 기억 ID | 2단계 설명문 | 4단계 제약문 |
| --- | --- | --- |
| java-order | List는 순서와 중복을 보존한다. 같은 값이 여러 위치에 있을 수 있다. | 같은 값이 여러 위치에 있을 수 있으므로 List의 순서와 중복 보존 성질을 확인하세요. |
| java-distinct | Set은 중복을 허용하지 않는다. HashSet 순회 순서는 입력 순서와 다를 수 있다. | Set은 중복을 허용하지 않으며 HashSet 순회 순서가 입력 순서와 다를 수 있음에 유의하세요. |
| java-count | Map에서 같은 키에 다시 저장하면 이전 값이 대체된다. 키가 없는 경우와 값이 0인 경우를 구분한다. | Map에서 같은 키에 다시 저장하면 이전 값이 대체됨에 유의하고 키가 없는 경우와 값이 0인 경우를 구분하세요. |
| java-rotate | Collections.rotate는 여기서 허용되지 않는다. 원본을 바꾸는 라이브러리 호출을 피한다. | Collections.rotate를 사용하지 마세요. 원본을 바꾸는 라이브러리 호출을 피하세요. |
| python-pairs | 이 환경에서는 외부 모듈을 가져올 수 없다. 이웃한 위치를 읽을 때 양 끝의 범위를 확인한다. | 외부 모듈을 가져오지 마세요. 이웃한 위치를 읽을 때 양 끝의 범위를 확인하세요. |
| python-count | 외부 모듈의 Counter를 가져올 수 없다. 내장 dict와 get은 허용된다. | 외부 모듈의 Counter를 가져오지 마세요. 내장 dict와 get은 사용할 수 있습니다. |
| python-order | 순서나 중복이 중요하면 집합으로 바꿀 때 잃는 정보를 먼저 확인한다. | 순서나 중복이 중요하면 집합 변환으로 잃는 정보를 먼저 확인하세요. |
| empty-range | 길이가 0이면 첫 원소와 마지막 원소는 없으며 길이를 나눗셈의 제수로 쓸 수 없다. | 길이가 0이면 첫 원소와 마지막 원소에 접근하지 말고 길이를 나눗셈의 제수로 쓰지 마세요. |
| bounds | 비교 경계에 같은 값이 포함되는지, 구간 끝이 포함되는지 요구사항에서 확인한다. | 비교 경계의 같은 값과 구간 끝을 포함하는지 요구사항에서 확인하세요. |
| positions | 값이 같은 것과 위치가 같은 것은 별개다. 값과 인덱스 중 무엇을 반환하는지 확인한다. | 값이 같아도 위치가 같다는 뜻은 아닙니다. 값과 인덱스 중 무엇을 반환하는지 확인하세요. |

## 조건과 기록 확인

- 2027-01-01 21:24:07 ~ 21:38:01 KST · Windows Ollama 0.40.26 · qwen2.5:3b · 모델 해시 `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- 노트북 `/home/mycom/work/olca-s4-1BCMQAfx/code` · 기반 커밋 `f7498307eca0d65df541912af13ae62611f3da81` · 실험 사본의 미커밋 변경 표시 `True` · 실험용 목록 SHA-256 `3a4e570bf53cf29473b86719e3cc31fecc3fdb8e346df1e2a055e81f42c8119c`
- [제약문 목록](../../memory/coding-constraints.tsv)을 실험 사본의 `memory/coding.tsv`로만 적용했다. 검색기와 허용 연산 정책은 그대로 두었다.
- 같은 과제·언어·시드 기준으로 50건의 실행 ID와 판정, 과제 해시, 요청별 시드와 전달 문구를 대조했다. 검색 켬, select3, 온도 0.8, 시드 201부터 후보별 1씩 증가, 매 요청 새 모델, 과제 2판, 정책 2판, Docker `olca-rerun-verifier:local`을 사용했다.
- 생성 LIVE 진행 수신 50/50회, 응답 조각 7015개, 후보별 표시 확인 80/80개, 연결 중단 0회, 표시 미확인 실행.후보 번호 없음. 별도 검증 LIVE 50건, 불일치 0건, 연결 중단 0회, 표시 미확인 0건.
- 실행 시간 합계 833.9초, 시작 전 GPU 4497 MiB, 장치 전체 사용량 표본 최댓값 6812 MiB. 모델 전용 메모리와 분리하지 않았다.
- Windows 기록 `experiments/coding-memory-stage4-2027-01-01/`의 `audit.json`, `audit-live.json`, `live-full-qwen/`과 노트북 같은 상대 경로의 `full-qwen/`을 사용했다. 이번 비교는 같은 개발 과제와 한 시작 시드에 한정한다. 모델이 기억을 실제로 사용했는지 직접 관측할 수 없다.
