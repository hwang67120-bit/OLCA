# Qwen 2.5 3B에서 RAG 2단계가 코드 통과율에 미친 변화

2027-01-01 · [50개 과제 비교표](2027-01-01-coding-memory-v2-qwen.csv) · [이전 Qwen 실험](2027-01-01-coding-memory-qwen.md) · [검색기 검증](2027-01-01-coding-memory-retrieval-v2.md)

**최종 통과율은 오르지 않았다.** 50개 중 기존 RAG는 37개(74%), 2단계는 36개(72%), RAG를 끈 두 측정은 각각 41개(82%)가 통과했다. 2단계는 기존 RAG보다 1개, 이번 끔보다 5개 적었다.

**첫 후보와 최종 결과는 방향이 달랐다.** 기존 RAG에서 2단계로 바꾸자 첫 후보 통과는 26개에서 30개로 늘었다. 반면 둘째나 셋째 후보에서 추가로 통과한 과제는 11개에서 6개로 줄었다. 첫 후보에서 실패한 과제의 구성도 서로 달랐다.

## 어떻게 비교했나

이전 끔·기존 RAG는 [기존 100회 기록](../../experiments/coding-memory-2027-01-01/checked-full-qwen.json)에서 읽었다. 이번에는 각 과제에서 검색을 끈 뒤 2단계를 켜는 순서로 50쌍을 새로 실행했다. 조건별 분모는 50개다. 후보를 최대 3개 요청하며 공개 사례를 모두 통과한 첫 후보를 선택한다. 비공개 사례도 통과해야 최종 통과다. 검색을 켜고도 기억이 선택되지 않은 과제를 포함했다.

| 조건 | 첫 후보 통과 | 후속 후보 통과 | 최종 통과 | Java 최종 | Python 최종 |
| --- | --- | --- | --- | --- | --- |
| 이전 끔 | 30/50 (60%) | 11 | 41/50 (82%) | 22/25 (88%) | 19/25 (76%) |
| 기존 RAG | 26/50 (52%) | 11 | 37/50 (74%) | 19/25 (76%) | 18/25 (72%) |
| 이번 끔 | 30/50 (60%) | 11 | 41/50 (82%) | 22/25 (88%) | 19/25 (76%) |
| RAG 2단계 | 30/50 (60%) | 6 | 36/50 (72%) | 18/25 (72%) | 18/25 (72%) |

| 비교 방향 | 둘 다 통과 | 실패 → 통과 | 통과 → 실패 | 둘 다 실패 | 통과 수 차이 | 통과율 차이 |
| --- | --- | --- | --- | --- | --- | --- |
| 이전 끔 → 기존 RAG | 34 | 3 | 7 | 6 | -4 | -8%p |
| 기존 RAG → RAG 2단계 | 30 | 6 | 7 | 7 | -1 | -2%p |
| 이번 끔 → RAG 2단계 | 34 | 2 | 7 | 7 | -5 | -10%p |
| 이전 끔 → 이번 끔 | 41 | 0 | 0 | 9 | 0 | 0%p |

이전 끔과 이번 끔은 50개 모두 최종 상태와 후보별 판정 순서까지 같았다. 기존 RAG와 2단계의 **첫 후보**만 짝지으면 양쪽 통과 20개, 2단계만 통과 10개, 기존만 통과 6개, 양쪽 실패 14개다. 이번 끔과 2단계는 첫 후보 통과가 각각 30개이지만 통과와 실패가 서로 바뀐 과제가 방향별로 8개씩 있었다.

- Java에서 기존 RAG → 2단계 첫 후보 통과는 12 → 17개, 최종 통과는 19 → 18개였다.
- Python에서 첫 후보 통과는 14 → 13개, 최종 통과는 18 → 18개였다.
- 이번 끔과 비교해 2단계에서만 통과한 과제는 `java-collapse-runs`, `python-rotate-left`였다. 끔에서만 통과한 과제는 `java-chunk-sums`, `java-insert-position`, `java-most-frequent`, `java-remove-value`, `java-second-largest`, `python-evens-first`, `python-two-sum-indices`였다.

## 기존 RAG에서 2단계로 바뀐 13개 과제

앞의 6개는 실패에서 통과로, 뒤의 7개는 통과에서 실패로 바뀌었다. 화살표는 후보 순서다. ‘공개 실패’와 ‘비공개 실패’는 해당 쪽에만 실패가 있었음을 뜻한다.

| 과제 | 이번 끔 | 기존 RAG | 2단계 | 기존 기억 | 2단계 기억 |
| --- | --- | --- | --- | --- | --- |
| java-collapse-runs | 실패 | 공개·비공개 실패 → 공개·비공개 실패 → 형식 오류 | 통과 | java-order, bounds | java-order |
| java-majority-value | 첫 통과 | 비공개 실패 | 통과 | java-count, empty-range | java-count, bounds |
| java-smallest-missing-positive | 첫 통과 | 비공개 실패 | 통과 | java-count, empty-range | 없음 |
| python-insert-position | 2차 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 공개·비공개 실패 | 통과 | python-count, python-order | bounds, python-order |
| python-is-palindrome | 첫 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 공개·비공개 실패 | 공개·비공개 실패 → 통과 | python-order, empty-range | python-order |
| python-swap-pairs | 2차 통과 | 공개 실패 → 공개 실패 → 공개·비공개 실패 | 공개 실패 → 통과 | python-pairs, python-count | python-pairs |
| java-chunk-sums | 3차 통과 | 통과 | 컴파일 오류 → 컴파일 오류 → 형식 오류 | empty-range | java-order |
| java-insert-position | 첫 통과 | 공개·비공개 실패 → 통과 | 공개·비공개 실패 → 공개 실패 → 형식 오류 | java-count, java-order | bounds, java-order |
| java-remove-value | 첫 통과 | 통과 | 규칙 위반 | java-order, empty-range | java-order |
| java-second-largest | 첫 통과 | 공개·비공개 실패 → 통과 | 컴파일 오류 → 규칙 위반 | java-count, java-distinct | java-distinct |
| python-running-sum | 실패 | 통과 | 형식 오류 → 형식 오류 → 형식 오류 | empty-range | 없음 |
| python-second-largest | 실패 | 통과 | 공개·비공개 실패 → 형식 오류 → 공개·비공개 실패 | python-count, bounds | 없음 |
| python-two-sum-indices | 첫 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 공개·비공개 실패 | python-order, empty-range | positions, python-order |

## 검색 적합성 검토와 실제 통과의 관계

[검색 대조표](2027-01-01-coding-memory-retrieval-v2.csv)의 분류를 그대로 사용했다. 아래 표의 단위는 과제다. 같은 과제에 여러 기억이 들어가므로 마지막 네 그룹은 서로 겹친다. 앞선 검토의 ‘불필요’나 ‘누락’은 요구사항을 읽고 매긴 분류다.

| 과제 구분 | 과제 수 | 이전 끔 | 기존 RAG | 이번 끔 | 2단계 | 기존 RAG 실패 → 통과 | 기존 RAG 통과 → 실패 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 전체 | 50 | 41 | 37 | 41 | 36 | 6 | 7 |
| Java | 25 | 22 | 19 | 22 | 18 | 3 | 4 |
| Python | 25 | 19 | 18 | 19 | 18 | 3 | 3 |
| 2단계 기억 있음 | 37 | 32 | 27 | 32 | 27 | 5 | 5 |
| 2단계 기억 없음 | 13 | 9 | 10 | 9 | 9 | 1 | 2 |
| 기존 RAG와 ID·순서 동일 | 8 | 6 | 4 | 6 | 4 | 0 | 0 |
| 기존 RAG와 ID 또는 순서 변경 | 42 | 35 | 33 | 35 | 32 | 6 | 7 |
| 불필요 제외 | 26 | 22 | 20 | 22 | 17 | 4 | 7 |
| 누락 후보 회수 | 15 | 13 | 11 | 13 | 11 | 2 | 2 |
| 신규 미분류 | 6 | 5 | 6 | 5 | 5 | 0 | 1 |
| 보조 제외 | 13 | 10 | 10 | 10 | 12 | 2 | 0 |

- **기억을 넣은 37개**에서는 기존 RAG와 2단계가 각각 27개 통과했다. 새로 5개가 통과하고 5개가 실패했다. 기억 ID와 순서가 같던 8개에서는 후보별 판정도 모두 같았다.
- **기억을 넣지 않은 13개**는 이번 끔과 모든 후보의 판정 순서가 같았다. 기존 RAG 대비 `java-smallest-missing-positive`가 통과로 바뀌었고 `python-running-sum`과 `python-second-largest`가 실패로 바뀌었다. 이 그룹에서 최종 통과가 10개에서 9개로 줄었다.
- **누락 후보를 회수한 15개**에서는 기존 RAG와 2단계가 각각 11개 통과했다. `java-majority-value`와 `python-insert-position`은 통과로, `java-insert-position`과 `python-two-sum-indices`는 실패로 바뀌었다. 같은 삽입 위치 문제에서 두 언어 모두 `bounds`를 받았지만 통과 여부는 반대 방향으로 바뀌었다.
- 기존 불필요 34건을 제외한 과제 26개에서 통과는 20개에서 17개로 바뀌었다. 다른 기억이 함께 빠지거나 추가되기도 했다. 개별 기억 하나의 인과 효과는 분리할 수 없다.

## 트러블슈팅

### 검색 결과가 실제로 전달됐는가

2단계를 켠 50개 과제 모두 사전 대조와 기억 ID, 순서, 점수, 주제, 출처가 같았다. 18개 과제에서 2건, 19개에서 1건, 13개에서 0건이 선택됐다. 총 55건, 머리글 포함 3,440자였다. 기존 RAG는 82건, 5,066자였다.

저장된 요청을 비교한 50쌍 모두 선택한 기억 문구 외에 차이가 없었다. 100회 모두 같은 실행 안에서 후보별 요청 문구가 같았고 피드백 파일은 없었다. 요청별 모델·시드·온도·새로 올리기 설정과 개별 판정 기록도 일치했다. 원문은 보고서와 CSV에 포함하지 않았다.

### 후보가 어디에서 멈췄나

과제별로 요청한 후보 수가 다르다. 아래의 한 건은 후보 하나다.

| 후보별 판정 | 이전 끔 | 기존 RAG | 이번 끔 | RAG 2단계 |
| --- | --- | --- | --- | --- |
| ANSWER_ABORTED | 1 | 1 | 1 | 1 |
| COMPILE_ERROR | 1 | 1 | 1 | 3 |
| FORMAT_ERROR | 12 | 8 | 12 | 13 |
| PASSED | 41 | 37 | 41 | 36 |
| RULE_VIOLATION | 2 | 1 | 2 | 3 |
| TESTS_FAILED | 23 | 35 | 23 | 24 |
| TIMEOUT | 1 | 0 | 1 | 0 |
| 생성 요청 합계 | 81 | 83 | 81 | 80 |

- 기존 RAG 대비 사례 실패는 35 → 24건, 형식 오류는 8 → 13건, 컴파일 오류는 1 → 3건, 규칙 위반은 1 → 3건이었다. 실행 전 단계에서 막힌 후보는 사례 검사에 도달하지 않는다.
- 이번 형식 오류 25건은 모두 본문 구간 밖이 고정 양식과 달랐다. `java-chunk-sums`는 2단계에서 컴파일 오류 두 번과 형식 오류 한 번으로 종료됐다.
- `python-sum-evens`는 이번 끔과 2단계 모두 둘째 후보에서 생성이 중단됐고 셋째까지 진행했다. `python-evens-first`는 끔 첫 후보에서 시간 초과가 발생한 뒤 셋째 후보에서 통과했다. 두 현상의 세부 원인은 확인하지 않았다.
- 이번 끔과 2단계의 길이 제한 종료는 각각 0건이었다. 공개 사례 통과 후 비공개 사례에서 실패한 실행도 양쪽 모두 0건이었다.

| 과제 | 이번 끔에서 차단 | 2단계에서 차단 | 2단계 기억 |
| --- | --- | --- | --- |
| java-remove-value | 없음 | java/util/List.removeIf | java-order |
| java-rotate-left | java/util/Collections.rotate | java/util/Collections.rotate | java-rotate, empty-range |
| java-second-largest | 없음 | java/util/stream/Stream.mapToInt | java-distinct |
| java-two-sum-indices | 고정 선언 변경 | 없음 | positions, java-order |

`java-rotate-left`는 2단계에서 `java-rotate`와 `empty-range`를 받았지만 회전 연산이 차단됐다. 허용되지 않은 연산과 존재하지 않는 API 호출은 다른 문제다. 이번에는 환각 빈도를 별도로 판정하지 않았다.

## 실행 환경과 검증 범위

| 항목 | 확인 결과 |
|---|---|
| Windows LIVE 수신 시각 | 2027-01-01 19:55:16 ~ 2027-01-01 20:23:14 KST |
| 이번 실행 | `f7498307eca0d65df541912af13ae62611f3da81` · 노트북 별도 사본 · 추적 파일 변경 없음 |
| 이전 실행 | `110b1a967d8504432441e965db08321077ea9cee` |
| 모델 | Ollama 0.40.26 · qwen2.5:3b · `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` |
| 요청 | select3 · 온도 0.8 · 시작 시드 201 · 후보별 201, 202, 203 · 매 요청 모델 새로 올림 · 스트리밍 |
| 과제 및 판정 | coding-tasks-v2 · Java 25개, Python 25개 · Docker `olca-rerun-verifier:local` · 정책 파일 133개 모두 2판 |
| 2단계 기억 목록 | `context-v2` · SHA-256 `49bf850a650688721537d3e929e09e55adf072be34ea82bcf857d372261dc519` |
| 실행 완료 | 예상 100 · 완료 100 · 제외, 누락, 계획 밖, 중복, 판정 환경 오류, 실행 오류 모두 0 · 종료 코드 0 |
| LIVE | 진행 이벤트 수신 100/100 · 생성 조각 13,573개 · 후보별 화면 표시 확인 161/161 · 5초 초과 폴링 중단 0회 |
| Windows GPU 메모리 | 시작 전 1,874 MiB · 이번 끔 최고 4,267 MiB · 2단계 최고 4,317 MiB · 표본 15,744개 |
| 실행별 경과 시간 합계 | 이번 끔 848.7초 · 2단계 829.6초 |

[Windows LIVE 모니터](../../tools/test-live/monitor.py)의 전 과제 실행 설정에서 기존 기록을 보호하기 위해 새 출력 경로를 지정했다. 아래는 노트북에서 사용한 실행 조건이다. `CP`는 같은 사본에서 `./gradlew --offline -q codingClasspath`로 얻은 값이다.

```sh
export VERIFY_IMAGE_NAME=olca-rerun-verifier:local
/usr/bin/python3.12 -B -u ml/run.py evaluation.run_matrix --dev-events \
  --models qwen2.5:3b --memory both --flow select3 --fresh-model \
  --temperature 0.8 --seeds 201 --tasks-dir coding-tasks-v2 --policy-version 2 \
  --runtime docker --ollama-url http://192.168.0.6:11434 \
  --out experiments/coding-memory-v2-2027-01-01/full-qwen --classpath "$CP"
```

- 노트북 실행 사본은 `/home/mycom/work/olca-memory2-B9umtgUJ/code`이다. Windows의 `experiments/coding-memory-v2-2027-01-01/`에 실행별 대조 기록 `checked-full-qwen.json`, 조건과 요약 `full-qwen/`, 모니터 집계 `live-full-qwen/`을 보관했다. 개별 판정과 실행 목록, LIVE 최종 상태가 100회 모두 일치했다.
- 두 측정의 조건 파일에서 커밋과 기억 파일 해시만 달랐다. 과제별 해시 50개, 모델 해시, 실행 계획, 옵션이 같았다. 이번 판정 이미지 ID는 94개였고 언어별 도구 버전 파일의 해시는 이전 기록과 같았다. 모든 이미지의 층이 동일한지는 확인하지 않았다.
- 화면 표시 확인은 생성 중인 후보별로 한 번 이상 화면에 그려졌다는 브라우저 신호다. 모든 문자의 표시 여부를 확인한 것은 아니다. GPU 사용량은 전체 장치의 실행 구간 표본이며 모델 전용 수치가 아니다. 양쪽의 후보 수와 실행 순서가 달라 시간과 메모리 차이를 검색 비용으로만 해석할 수 없다.
- 같은 50개 과제의 요구사항을 보고 검색 규칙을 개선했다. 한 모델과 시작 시드 하나에서 관측한 결과이며 새 과제나 다른 시드에서의 성능은 확인하지 않았다. 첫 후보 통과율과 최종 통과율은 이 과제 집합의 관측값이다.

## 50개 과제별 최종 결과

‘첫 통과’는 첫 후보, ‘2차 통과’와 ‘3차 통과’는 해당 순번에서 통과했다는 뜻이다. [CSV](2027-01-01-coding-memory-v2-qwen.csv)에는 네 조건의 실행 ID, 상태, 후보별 판정과 기억 ID를 담았다.

| 과제 | 이전 끔 | 기존 RAG | 이번 끔 | RAG 2단계 | 2단계 기억 |
| --- | --- | --- | --- | --- | --- |
| java-chunk-sums | 3차 통과 | 첫 통과 | 3차 통과 | 실패 | java-order |
| java-collapse-runs | 실패 | 실패 | 실패 | 첫 통과 | java-order |
| java-count-distinct | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | java-distinct |
| java-count-greater | 첫 통과 | 2차 통과 | 첫 통과 | 첫 통과 | bounds |
| java-dedupe-first-occurrence | 첫 통과 | 2차 통과 | 첫 통과 | 첫 통과 | java-distinct, java-order |
| java-evens-first | 2차 통과 | 첫 통과 | 2차 통과 | 첫 통과 | java-order |
| java-has-pair-sum | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | positions, java-order |
| java-insert-position | 첫 통과 | 2차 통과 | 첫 통과 | 실패 | bounds, java-order |
| java-is-palindrome | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | java-order |
| java-is-sorted | 첫 통과 | 2차 통과 | 첫 통과 | 첫 통과 | bounds, java-order |
| java-local-peaks | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | bounds, java-order |
| java-longest-run | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | 없음 |
| java-majority-value | 첫 통과 | 실패 | 첫 통과 | 첫 통과 | java-count, bounds |
| java-max-adjacent-diff | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | 없음 |
| java-most-frequent | 2차 통과 | 실패 | 2차 통과 | 실패 | java-count |
| java-prefix-max | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | 없음 |
| java-remove-value | 첫 통과 | 첫 통과 | 첫 통과 | 규칙 위반 | java-order |
| java-rotate-left | 규칙 위반 | 규칙 위반 | 규칙 위반 | 규칙 위반 | java-rotate, empty-range |
| java-running-sum | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | 없음 |
| java-second-largest | 첫 통과 | 2차 통과 | 첫 통과 | 규칙 위반 | java-distinct |
| java-smallest-missing-positive | 첫 통과 | 실패 | 첫 통과 | 첫 통과 | 없음 |
| java-sum-evens | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | 없음 |
| java-swap-pairs | 첫 통과 | 2차 통과 | 첫 통과 | 첫 통과 | 없음 |
| java-two-sum-indices | 규칙 위반 | 실패 | 규칙 위반 | 실패 | positions, java-order |
| java-unique-only | 첫 통과 | 2차 통과 | 첫 통과 | 2차 통과 | java-count, java-order |
| python-chunk-sums | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | python-order |
| python-collapse-runs | 3차 통과 | 첫 통과 | 3차 통과 | 첫 통과 | python-pairs, python-order |
| python-count-distinct | 2차 통과 | 첫 통과 | 2차 통과 | 2차 통과 | 없음 |
| python-count-greater | 2차 통과 | 첫 통과 | 2차 통과 | 첫 통과 | bounds |
| python-dedupe-first-occurrence | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | python-order |
| python-evens-first | 3차 통과 | 실패 | 3차 통과 | 실패 | python-order |
| python-has-pair-sum | 3차 통과 | 첫 통과 | 3차 통과 | 첫 통과 | positions, python-order |
| python-insert-position | 2차 통과 | 실패 | 2차 통과 | 첫 통과 | bounds, python-order |
| python-is-palindrome | 첫 통과 | 실패 | 첫 통과 | 2차 통과 | python-order |
| python-is-sorted | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | python-pairs, bounds |
| python-local-peaks | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | python-pairs, bounds |
| python-longest-run | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | python-pairs |
| python-majority-value | 2차 통과 | 첫 통과 | 2차 통과 | 첫 통과 | python-count, bounds |
| python-max-adjacent-diff | 첫 통과 | 2차 통과 | 첫 통과 | 첫 통과 | python-pairs |
| python-most-frequent | 실패 | 실패 | 실패 | 실패 | python-count |
| python-prefix-max | 첫 통과 | 첫 통과 | 첫 통과 | 첫 통과 | 없음 |
| python-remove-value | 첫 통과 | 첫 통과 | 첫 통과 | 2차 통과 | python-order |
| python-rotate-left | 실패 | 2차 통과 | 실패 | 첫 통과 | empty-range, bounds |
| python-running-sum | 실패 | 첫 통과 | 실패 | 실패 | 없음 |
| python-second-largest | 실패 | 첫 통과 | 실패 | 실패 | 없음 |
| python-smallest-missing-positive | 실패 | 실패 | 실패 | 실패 | 없음 |
| python-sum-evens | 실패 | 실패 | 실패 | 실패 | 없음 |
| python-swap-pairs | 2차 통과 | 실패 | 2차 통과 | 2차 통과 | python-pairs |
| python-two-sum-indices | 첫 통과 | 3차 통과 | 첫 통과 | 실패 | positions, python-order |
| python-unique-only | 첫 통과 | 3차 통과 | 첫 통과 | 3차 통과 | python-count, python-order |
