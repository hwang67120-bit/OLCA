# 10단계 · 기억 사용 판단기와 50개 과제 대조

2027-01-01 · [연구 계획](../coding-memory-research-plan.md) · [9단계 분석](2027-01-01-coding-memory-stage9.md) · [50개 과제의 변경](2027-01-01-coding-memory-stage10.csv) · [120개 후보별 판단과 근거](2027-01-01-coding-memory-stage10-decisions.csv)

**동일한 50개 과제의 첫 요청에 넣기로 한 기억이 55개에서 38개로 줄었다.** 기존 검토표의 적합 20개와 누락 후보 15개를 모두 유지했다. 보조 13개와 미분류 4개를 덜 선택했다. 이번에는 요청만 구성했으며 모델과 Docker 판정을 호출하지 않았다. 실제 통과율이나 추론 성능에 관한 결과는 없다.

## 무엇을 비교했나

[2단계 검색 결과](2027-01-01-coding-memory-retrieval-v2.csv)의 선택 ID·순서가 현재 기본 검색기로 재현되는지 확인했다. 이어 [6단계](2027-01-01-coding-memory-stage6.md)와 같은 문구 및 구조화 필드를 사용해 두 방식의 첫 요청을 다시 구성했다. 대조군은 RESELECT, 새 조건은 DECIDE다. 새 조건에 들어 있는 형식 규칙은 첫 요청에서 검색되지 않는다. 모든 과제에서 검색 후보 ID와 순서, 입력·반환형 및 공개 제약 필드가 같았다.

| 항목 | 기존 선택 | 10단계 |
|---|---:|---:|
| Java 선택 기억 | 27 | 16 |
| Python 선택 기억 | 28 | 22 |
| 기억 0개인 과제 | 13 | 20 |
| 기억 1개인 과제 | 19 | 22 |
| 기억 2개인 과제 | 18 | 8 |
| 구조화 필드 포함 추가 문구 합계 | 6,558자 | 5,591자 |

10개 과제에서 2개 중 하나를 남겼고 7개 과제에서는 한 개도 남기지 않았다. 나머지 33개 과제의 첫 요청 추가 문구는 같았다. 10단계의 기억 문구만 합하면 2,511자, 구조화 필드까지 포함한 과제별 최대 길이는 203자였다. 이 길이는 Java 문자열 길이다. 기억이 0개여도 구조화 정보가 남아 있으므로 RAG 전체를 끈 조건과는 다르다.

## 후보별 판단

한 건은 한 과제에서 검색된 기억 ID 하나다. 기존의 ‘누락 후보’는 [1단계 검토표](2027-01-01-coding-memory-relevance.csv)에서 추가 검토가 필요하다고 지목한 기억이다. 효과가 입증된 정답으로 취급하지 않는다.

| 기존 분류 | 후보 | 기존 선택 | 사용 | 보류 | 제외 |
|---|---:|---:|---:|---:|---:|
| 적합 | 20 | 20 | 20 | 0 | 0 |
| 누락 후보 | 15 | 15 | 15 | 0 | 0 |
| 보조 | 28 | 14 | 1 | 15 | 12 |
| 불필요 | 34 | 0 | 0 | 0 | 34 |
| 미분류 | 23 | 6 | 2 | 6 | 15 |
| 합계 | 120 | 55 | 38 | 21 | 61 |

기존 불필요 34건은 2단계에서도 이미 선택하지 않았다. 10단계에서 추가로 줄인 17건을 불필요하다고 단정하지 않는다. 남은 보조 항목은 `java-collapse-runs`의 `java-order`다. 미분류 두 건은 `python-local-peaks`와 `python-longest-run`의 `python-pairs`다.

| 과제 | 6단계 | 10단계 | 판단 근거 |
|---|---|---|---|
| python-evens-first | python-order | 없음 | 그룹 내 순서 유지 지시만으로 집합 변환 경고를 보내지 않음 |
| python-has-pair-sum | positions, python-order | 동일 | 같은 값의 서로 다른 위치가 허용돼 집합 변환으로 중복 정보를 잃을 수 있음 |
| java-has-pair-sum | positions, java-order | positions | 먼저 선택한 위치 규칙과 일반 List 설명이 겹침 |
| python-two-sum-indices | positions, python-order | positions | 위치 쌍을 반환하라는 직접 단서는 있지만 일반적인 순서 조언은 보류 |
| python-rotate-left | empty-range, bounds | empty-range | 길이로 나누는 연산과 값을 선택하는 비교 경계를 구분 |
| python-local-peaks | python-pairs, bounds | 동일 | 추가 순서 조언은 두 개의 상한으로 보류 |

## 구현과 사용 범위

- [검색기](../../src/main/java/com/example/olca/coding/core/CodingMemory.java)가 활성 상태와 언어를 먼저 확인한다. [판단기](../../src/main/java/com/example/olca/coding/core/MemoryDecisionEngine.java)는 허용된 ID·언어·주제 조합과 [분석 신호](2027-01-01-coding-memory-stage9.md), 요청 계기를 사용한다. 검토표와 과제 ID는 판단기에 입력되지 않는다. 승인 목록은 메타데이터를 검사하며 문장 내용의 안전성을 자동 심사하지 않는다.
- 사용은 이번 요청에 넣는 항목이다. 보류는 직접 단서가 부족하거나 길이와 개수 제한에 걸린 경우다. 제외는 문맥 불일치, 충돌, 중복 등이다. 보류와 제외 모두 현재 요청에는 들어가지 않는다. 다음 후보에서 현재 계기에 맞춰 다시 판단한다.
- 형식 오류 직후에는 검토한 `body-only`만 허용한다. 상세 원인을 확인할 수 없는 컴파일 오류는 일반 기억을 보류한다. 공개 실패 후에는 강한 직접 단서만 다시 검토한다. 비공개 결과를 검색 근거로 넘기지 않는다. 후속 조건은 단위 시험으로 확인했고 이번 50개 대조의 집계는 첫 요청에 한정했다.
- [실행기](../../src/main/java/com/example/olca/coding/core/CodingRunner.java)는 DECIDE의 후보별 `memory-decision.json`과 진행 이벤트에 결정 근거를 남긴다. 모델용 문구와 판정 기준은 분리했다. 요청에는 최대 두 항목, 구조화 정보와 합쳐 최대 240자를 허용한다. 기본 `memory/coding.tsv`는 유지했다.
- 실험 목록은 [제약문](../../memory/coding-constraints.tsv)과 [형식 경험](../../memory/format-experience.tsv)을 LF로 이어 붙이고 첫 행에 `# request-mode=DECIDE`를 쓴다. 검증기는 임시 폴더에서만 이 목록을 만든다. 6단계 목록 SHA-256은 `ba52973a9a60d896aad9f099285f5bbb8e9cc001926d62a78882e33e67b41000`, 새 목록은 `36c8768db0cb79d916a39bc11dd6a8bfc58cef80e10ea3467564a238016592b9`다.

## 트러블슈팅과 실행 이력

| 순서 | LIVE 작업 | 결과 | 종료 코드 |
|---|---|---|---:|
| 1 | 9단계 Java 시험 | 25/25 | 0 |
| 2 | 9단계 공개 요구사항 대조 | 50/50 | 0 |
| 3 | 10단계 Java 시험 | 34/34 | 0 |
| 4 | 10단계 검색·사용 판단 대조 | 50/50 | 0 |
| 5 | 부정문과 위치 반환 구분 시험 추가 | 35/37, 두 부정문 오인 | 1 |
| 6 | 부정문 처리 수정과 요청 단위 회귀 시험 추가 | 38/38 | 0 |
| 7 | 9단계 재대조 | 50/50 | 0 |
| 8 | 10단계 재대조와 6단계 문구 길이 비교 | 50/50 | 0 |

두 부정문의 원인·수정은 [9단계 보고서](2027-01-01-coding-memory-stage9.md)에 남겼다. 추가한 통합 시험은 빈도를 무시하고 중복을 제거하지 말라는 복합 문장에서 해당 기억을 보내지 않는지 확인했다. 모든 세션은 Windows LIVE 화면이 표시된 뒤 시작했다. 실패한 시험을 포함해 화면 표시 미확인과 연결 중단은 각 0건이었다. 모델 생성 스트림은 이번 검증에 해당하지 않는다.

## 재현 환경

Windows 작업 사본의 기준 커밋은 `f7498307eca0d65df541912af13ae62611f3da81`이다. 노트북에 같은 커밋의 독립 사본을 만들어 작업 중인 Java 파일, 단위 시험, 실험용 목록, [공개 자료 대조 도구](../../tools/test-live/MemoryAudit.java)를 적용하고 파일별 전송 해시를 확인했다. 마지막 검증 경로는 `/home/mycom/work/olca-analysis10-PD1hHWE5/code`다. 기존 측정 원본과 IntelliJ 사본은 사용하지 않았다.

- Windows `tools/test-live/check_memory_tests.py`에서 `--policy-stage 10 --expected 38`을 지정했다. 노트북에서 Gradle 오프라인 모드와 `--rerun-tasks`로 CodingMemoryTest, RequestContextTest, RequirementAnalyzerTest, MemoryDecisionEngineTest를 실행했다. 전체 저장소 회귀 시험은 수행하지 않았다.
- Windows [review_policy.py](../../tools/test-live/review_policy.py)에 `--policy-stage 9`와 `--policy-stage 10`을 각각 지정했다. 두 도구 모두 `--ssh`, `--identity`, `--repo`가 필요하다. 시험 결과에는 새 `--log`, 대조에는 새 `--out`을 사용한다. 실제 검증은 노트북의 공개 과제 선언과 요구사항을 이용했다.
- Windows `experiments/coding-memory-policy-2027-01-01/`에 각 검증 기록을 보존했다. 최종 대조는 `review-9-2`, `review-10-2`다. 50/50은 정해진 검사 항목의 일치 수다. 새 문제 일반화, 모델 정답률, 실제 토큰 수와 VRAM 변화는 확인하지 않았다.
