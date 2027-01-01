# 별도 문제 검증 · 측정 전 조건

[연구 계획표](../coding-memory-research-plan.md) · [경험 기억의 검토 절차](2027-01-01-coding-memory-review.md)

기존 문제로 조건을 개발한 뒤 새로운 문제에서 동시점의 RAG 끔과 8단계 전체 구성을 비교한다. 8단계의 검증이 실패하면 새 문제 측정에 들어가지 않는다. 결과에 따라 문제나 검색 조건을 교체하지 않는다.

| 고정 항목 | 값 |
|---|---|
| 문제 | 양쪽 합이 같은 첫 위치, 같은 값 사이 최소 거리, 0을 제외한 부호 변화 횟수, 원래 순서의 조밀 순위 |
| 분리 | 문제 단위로 Java와 Python을 묶어 배정한다. 개발용 문제와 이름·요구 문장·함수명 중복을 검사하고 정의를 별도로 보관한다. |
| 모델 | qwen2.5:3b, gemma2:2b 순서 |
| 실행 | 각 모델 8과제 × 검색 끔·켬, 총 32회. 시작 시드 301, 온도 0.8, select3, 후보별 모델 새로 올림, 정책 2판, Docker |
| 대조 | 동일 모델·언어·문제의 최종 통과와 양방향 전환을 먼저 센다. 첫 후보, 후속 복구, 검색 이력, 요청 횟수, 토큰과 경과 시간도 남긴다. |
| 중단·누락 | 환경 오류·기록 누락은 해당 쌍의 통과나 실패로 채우지 않는다. 검증은 LIVE 연결 후 수행한다. |
| 해석 범위 | 개발 문제와 구별한 소규모 확인이다. 사전학습 노출 여부는 알 수 없다. 전체 구성과 끔을 비교하므로 검색 문구, 구조화와 재검색의 효과를 따로 추정할 수 없다. |

문제 정의와 판정 사례는 기존 과제 경로 밖에 놓는다. 사례 값과 답안은 보고서에 옮기지 않는다. 언어별 과제를 독립적인 문제로 계산하지 않는다.

## 검증 결과

[실행별 비교표](2027-01-01-coding-memory-pilot.csv) · 2027-01-01 22:15:17 ~ 22:29:27 KST

**최종 통과는 Qwen에서 2/8 → 3/8, Gemma에서 3/8 → 2/8이었다.** 두 모델의 16개 조건을 기술적으로 합산하면 양쪽 모두 5개가 통과했다. 새 통과와 새 실패는 각각 2개다. 같은 4문제에서 언어와 모델을 바꾼 관측이므로 독립적인 16문제의 결과로 보지 않는다.

- Qwen은 `python-dense-ranks`에서 처음에 `python-order`를 받았고 이후 두 번은 검색 항목이 없었다. 세 번째 후보가 통과했다.
- Gemma는 `java-first-balance-index`가 새로 통과했고 `closest-equal-gap`에서 Java와 Python 양쪽이 실패로 바뀌었다. 새로 통과한 과제의 세 요청에서는 검색된 기억이 없었고 구조화한 요구사항만 추가됐다.
- 검색 켬 조건에서 형식 오류가 없어 7·8단계의 경험 기억과 언어별 연결은 한 번도 작동할 기회가 없었다. 이 대조로 두 규칙의 효과를 판정할 수 없다.
- 입력 토큰 합계는 두 모델 모두 늘었다. 통과당 시간은 Qwen에서 79.9초에서 62.7초로 줄었고, Gemma에서 91.8초에서 113.2초로 늘었다. Qwen의 8과제 전체 처리 시간은 늘었고 Gemma는 줄었다. 전체 시간과 통과당 시간은 별도로 구분했다.

### 조건별 실행과 후보

| 모델 | RAG | 첫 통과 | 후속 복구 | 최종 통과 | Java | Python | 후보 | 규칙 위반 | 형식 오류 | 컴파일 오류 | 사례 실패 | 생성 중단 | 시간 초과 | 입력 변경 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen2.5:3b | 끔 | 1 | 1 | 2 | 1 | 1 | 16 | 2 | 3 | 2 | 7 | 0 | 0 | 1 |
| qwen2.5:3b | 켬 | 2 | 1 | 3 | 1 | 2 | 17 | 1 | 0 | 2 | 11 | 0 | 0 | 1 |
| gemma2:2b | 끔 | 1 | 2 | 3 | 1 | 2 | 19 | 0 | 1 | 0 | 15 | 0 | 0 | 1 |
| gemma2:2b | 켬 | 0 | 2 | 2 | 1 | 1 | 21 | 1 | 0 | 1 | 17 | 0 | 0 | 1 |

한 행은 8과제다. Java와 Python은 언어별 최종 통과 수다. 후보 열 이후의 실패 및 입력 변경은 후보별 횟수이며 중복될 수 있다.

| 모델 | 양쪽 통과 | 켬만 통과 | 끔만 통과 | 양쪽 미통과 |
| --- | --- | --- | --- | --- |
| qwen2.5:3b | 2 | 1 | 0 | 5 |
| gemma2:2b | 1 | 1 | 2 | 4 |

### 과제별 판정 순서

| 모델 | 과제 | RAG 끔 | RAG 켬 | 켬에서 후보별 기억 ID |
| --- | --- | --- | --- | --- |
| qwen2.5:3b | java-closest-equal-gap | FORMAT_ERROR → RULE_VIOLATION | COMPILE_ERROR → TESTS_FAILED → RULE_VIOLATION | positions, java-order / java-order / positions |
| qwen2.5:3b | java-dense-ranks | COMPILE_ERROR → COMPILE_ERROR → RULE_VIOLATION | TESTS_FAILED → COMPILE_ERROR → TESTS_FAILED | java-order / 없음 / java-order |
| qwen2.5:3b | java-first-balance-index | PASSED | PASSED | 없음 |
| qwen2.5:3b | java-sign-switches | TESTS_FAILED | TESTS_FAILED | 없음 |
| qwen2.5:3b | python-closest-equal-gap | FORMAT_ERROR → TESTS_FAILED → FORMAT_ERROR | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | positions, python-order / positions / positions |
| qwen2.5:3b | python-dense-ranks | TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → PASSED | python-order / 없음 / 없음 |
| qwen2.5:3b | python-first-balance-index | TESTS_FAILED → PASSED | PASSED | 없음 |
| qwen2.5:3b | python-sign-switches | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED | python-pairs / python-pairs |
| gemma2:2b | java-closest-equal-gap | TESTS_FAILED → PASSED | RULE_VIOLATION | positions, java-order |
| gemma2:2b | java-dense-ranks | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → COMPILE_ERROR → TESTS_FAILED | java-order / 없음 / java-order |
| gemma2:2b | java-first-balance-index | TESTS_FAILED → TESTS_FAILED → FORMAT_ERROR | TESTS_FAILED → TESTS_FAILED → PASSED | 없음 / 없음 / 없음 |
| gemma2:2b | java-sign-switches | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | 없음 / 없음 / 없음 |
| gemma2:2b | python-closest-equal-gap | PASSED | TESTS_FAILED → TESTS_FAILED | positions, python-order / positions |
| gemma2:2b | python-dense-ranks | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | python-order / 없음 / 없음 |
| gemma2:2b | python-first-balance-index | TESTS_FAILED → PASSED | TESTS_FAILED → TESTS_FAILED → PASSED | 없음 / 없음 / 없음 |
| gemma2:2b | python-sign-switches | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | python-pairs / python-pairs / python-pairs |

켜짐 조건의 첫 요청 16건 중 10건에 검색 결과가 있었다. 기억이 없는 경우에도 요구사항 구조화는 사용했다. 추가 문구 최대 181자. 후속 검색 계기별 건수는 COMPILE 3, PUBLIC_FAILURE 19.

### 비용

| 모델 | RAG | 입력 토큰 | 출력 토큰 | 통과당 입력 | 통과당 출력 | 검색 합계 ms | 합계 초 | 통과당 초 | 장치 최대 MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen2.5:3b | 끔 | 7982 | 2031 | 3991.0 | 1015.5 | 0.0 | 159.8 | 79.9 | 4165 |
| qwen2.5:3b | 켬 | 9396 | 2190 | 3132.0 | 730.0 | 370.98 | 188.1 | 62.7 | 4021 |
| gemma2:2b | 끔 | 9988 | 2904 | 3329.3 | 968.0 | 0.0 | 275.5 | 91.8 | 6237 |
| gemma2:2b | 켬 | 12074 | 2236 | 6037.0 | 1118.0 | 387.8 | 226.3 | 113.2 | 6133 |

토큰은 Ollama가 보낸 계수다. 통과당 비용은 실패 비용을 포함한 합계를 최종 통과 수로 나눴다. 검색 시간은 Java의 경과 시간이다. GPU 수치는 Windows 장치 전체 표본의 최대 사용량이며 모델 전용 사용량이나 연산 횟수의 측정값으로 해석할 수 없다. 조건은 매 과제마다 끔, 켬 순서로 실행했다.

### 실행 환경과 원본

- 노트북 `/home/mycom/work/olca-s9-j0A1KZnU/code`, 기반 커밋 `f7498307eca0d65df541912af13ae62611f3da81`. 8단계와 동일한 실험용 Java 파일과 목록을 덧씌운 별도 사본이다. 목록 SHA-256 `85c2744a769437d24cb180fea3605e9564044b6751232e5aa2534f7af4fd0b26`, 시험 문제 정의 SHA-256 `6c90da1f0edfe3ac066666c1b2ff245d4f99f50510f24c886949c5580a64aa71`.
- Ollama 0.40.26 · qwen2.5:3b 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b, gemma2:2b 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7 · Docker `olca-rerun-verifier:local`.
- 노트북 `experiments/coding-memory-stage9-2027-01-01/pilot`과 Windows `experiments/coding-memory-stage9-2027-01-01/live-pilot`, `audit.json`에 기록했다. 새 과제 정의는 두 사본의 `experiments/coding-memory-stage9-2027-01-01/holdout.json`에 별도로 보존했다.
- LIVE 생성 진행 32회, 표시 확인 73/73개, 표시 미확인 없음, 연결 중단 0회. 사후 대조 32건, 오류 0건, 표시 미확인 0건, 연결 중단 0회.

### 과제 목록 대조 중단과 재확인

최초 확인은 개발 문제 목록이 25개라고 가정했다. `scripts/coding/task-specs-v2.json`은 24개만 수록했고 `dedupe-first-occurrence`는 과제 폴더에 별도로 있었다. 이 때문에 묶음 크기 검사 1건이 실패해 모델 호출 전에 중단했다. 새 문제 개별 중복 검사는 통과했다. 이후 실제 개발용 과제 50개 폴더에서 선언과 공개 요구사항을 읽어 25쌍을 확인했다. 이름과 함수명, 요구 문장, 첫 문장을 대조하고 새 과제 생성과 `make-tasks.py --check`까지 7건을 통과했다. 양쪽 검사의 LIVE 표시 누락과 연결 중단은 없었다. 개발 과제와 신규 문제의 정의는 바꾸지 않았다. 중복 검사는 의미적 유사성이나 사전학습 노출까지 판별하지 못한다.
