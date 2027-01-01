# 코딩 과제 실험 결과

"1차 통과"와 "최종 통과"의 분모는 환경 문제와 실행 오류(마지막 열)를 뺀 전체 실행입니다. 규칙 위반도 분모에 들어갑니다.
"1차 통과"는 재시도 없이 통과한 비율, "최종 통과"는 고친 뒤까지 포함한 비율입니다. 기존 흐름은 한 번, 자체 검증은 정해진 수정 횟수(기본 3번)까지 고칩니다.
"형식 위반"은 고정 선언을 바꾸거나 경계 표시를 없애 즉시 중단된 실행, "연산 제한 위반"은 허용되지 않은 연산을 써서 그대로 끝난 실행입니다.
자체 검증에서는 연산이 차단돼도 고칠 기회가 있어 여기에 들어가지 않습니다. 차단된 시도가 있었던 실행은 "답안이 어디까지 갔는지" 표에서 셉니다.
재시도로 넘어간 형식 오류는 "형식 위반"에 들어가지 않습니다. 아래 "답안이 어디까지 갔는지" 표에서 따로 셉니다.
"실행된 답안 중 통과"는 형식 위반으로 즉시 중단된 실행만 분모에서 뺀 최종 통과율입니다. 형식 오류나 연산 차단만 반복해 테스트가 한 번도 돌지 않은 실행은 분모에 남습니다.
테스트가 한 번이라도 돈 실행만 분모로 한 값은 "답안이 어디까지 갔는지" 표의 "테스트가 돈 실행 중 통과"입니다.
"재시도에서 같은 답"은 실패 내용을 받고도 이전과 같은 본문을 다시 낸 실행 수입니다.

이 실험의 ‘근거 있음’은 기억 검색을 켠 조건입니다. 실제로 검색 결과를 넣은 건수는 evidenceCount가 1 이상인 실행으로 구분합니다. 검색 결과가 없으면 요청은 기본 조건과 같습니다.

## 실험 조건과 완료 건수

- 시험한 커밋: 110b1a967d8504432441e965db08321077ea9cee
- 모델 digest: 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b
- 시드: 201 (온도 0.8)
- 모델 요청마다 모델을 새로 올린 실행: 100회 / 100회 (올리지 않은 실행은 직전 요청에 따라 응답이 달라질 수 있습니다)
- 판정 환경: docker · 판정 이미지 id 95가지(시도마다 새로 만든 이미지의 id라 실행마다 다릅니다. 목록은 summary.json)
- 기록된 실행 100회 중 집계 대상 실행 100회(답안 실행 전에 중단된 규칙 위반 포함), 제외 0회(환경 문제·실행 오류. 사유는 맨 아래)
- 예상 실행 목록: 실행할 때 기록한 예상 실행 목록
- 예상 실행 100회 = 완료 100 + 제외 0 + 누락 0. 예상 목록에 없는 기록(계획 밖) 0회.
- 같은 조건이 두 번 이상 기록된 경우 0건(마지막 기록을 씀. 목록은 맨 아래와 summary.json)
- 모델 요청 164개 중 응답 기록 162개: 서버가 종료 사유를 준 응답 162개, 그중 길이 제한으로 끝난 응답 0개, 빈 응답 0개. 컨텍스트 크기를 지정한 요청 0개(나머지는 서버 기본값). 판정에는 반영하지 않은 기록입니다.
- **주의: 설정한 시드와 모델에 실제로 나간 시드가 다른 실행이 40회 있습니다.**

## 조건별 요약

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:3b · 후보 3개 | 근거 있음 | 전체 | 26/50 (52%) | 37/50 (74%) | 37/50 (74%) | 0 | 12 | 0 | 0 | 1 | 2 | 48 | 0 |
| qwen2.5:3b · 후보 3개 | 근거 있음 | java | 12/25 (48%) | 19/25 (76%) | 19/25 (76%) | 0 | 5 | 0 | 0 | 1 | 2 | 24 | 0 |
| qwen2.5:3b · 후보 3개 | 근거 있음 | python | 14/25 (56%) | 18/25 (72%) | 18/25 (72%) | 0 | 7 | 0 | 0 | 0 | 0 | 24 | 0 |
| qwen2.5:3b · 후보 3개 | 근거 없음 | 전체 | 30/50 (60%) | 41/50 (82%) | 41/49 (84%) | 0 | 7 | 0 | 1 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 후보 3개 | 근거 없음 | java | 19/25 (76%) | 22/25 (88%) | 22/24 (92%) | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 후보 3개 | 근거 없음 | python | 11/25 (44%) | 19/25 (76%) | 19/25 (76%) | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 |

## 언어별: 통과율의 두 분모와 통과하지 못한 이유

언어마다 허용 연산과 형식 규칙이 달라, 통과율만으로 언어를 비교하면 풀이의 차이와 규칙의 차이가 섞입니다. "전체 통과"의 분모는 집계 대상 전체, "규칙 위반을 뺀 통과"의 분모는 거기서 규칙 위반으로 끝난 실행을 뺀 것입니다. 뒤의 열은 통과하지 못한 실행이 마지막 시도에서 막힌 곳입니다. "사례 실패"에는 값이 달랐던 경우와 사례 안에서 예외가 난 경우가 함께 들어 있고, 이 표의 기록만으로는 둘을 나눌 수 없습니다.

| 모델 | 근거 | 언어 | 전체 통과 | 규칙 위반을 뺀 통과 | 컴파일 오류 | 실행 중단(시간 초과·비정상 종료) | 사례 실패(값 불일치·사례 안의 예외) | 형식 | 연산 제한 | 확인 불가 |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:3b · 후보 3개 | 근거 있음 | java | 19/25 (76%) | 19/24 (79%) | 0 | 0 | 2 | 3 | 1 | 0 |
| qwen2.5:3b · 후보 3개 | 근거 있음 | python | 18/25 (72%) | 18/25 (72%) | 0 | 0 | 5 | 2 | 0 | 0 |
| qwen2.5:3b · 후보 3개 | 근거 없음 | java | 22/25 (88%) | 22/23 (96%) | 0 | 0 | 1 | 1 | 1 | 0 |
| qwen2.5:3b · 후보 3개 | 근거 없음 | python | 19/25 (76%) | 19/25 (76%) | 0 | 0 | 2 | 4 | 0 | 0 |

## 실행이 끝난 길

"형식 오류 후 통과"는 1차 응답이 형식 오류라 실행되지 않았고 재시도에서 통과한 실행입니다.
"고쳐서 통과"는 1차가 판정에서 실패한 뒤 본문을 고쳐 비공개 사례까지 통과한 실행입니다.
"같은 본문 반복 후 실패"는 실패 내용을 받고도 같은 본문을 다시 보내 실패한 실행입니다.

| 모델 | 근거 | 1차 통과 | 형식 오류 후 통과 | 고쳐서 통과 | 같은 본문 반복 후 실패 | 고쳤지만 실패 | 형식 오류 후 실패 | 형식 오류만 반복 | 규칙 위반 | 연산 제한 위반 | 공개 사례만 통과 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:3b · 후보 3개 | 근거 있음 | 26 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| qwen2.5:3b · 후보 3개 | 근거 없음 | 30 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 |

## 답안이 어디까지 갔는지

"형식 오류를 겪은 실행"은 어느 시도에서든 응답이 형식 오류로 실행되지 않은 적이 있는 실행입니다(뒤에 통과한 것 포함).
"연산이 차단된 적 있는 실행"은 자체 검증에서 허용되지 않은 연산 때문에 실행되지 않은 시도가 있었던 실행입니다(뒤에 통과한 것 포함).
"답안 테스트가 돈 실행"은 답안이 한 번이라도 판정 사례로 실행된 실행입니다. 나머지는 풀이를 재지 못했습니다.

| 모델 | 근거 | 집계 대상 | 형식 오류를 겪은 실행 | 연산이 차단된 적 있는 실행 | 답안 테스트가 돈 실행 | 근거 예제가 들어간 실행 | 최종 통과 | 테스트가 돈 실행 중 통과 |
|---|---|---|---|---|---|---|---|---|
| qwen2.5:3b · 후보 3개 | 근거 있음 | 50 | 5 | 0 | 47 | 48 | 37 | 37/47 (79%) |
| qwen2.5:3b · 후보 3개 | 근거 없음 | 50 | 7 | 0 | 46 | 0 | 41 | 41/46 (89%) |

## 시드별 요약

| 모델 | 시드 | 근거 | 1차 통과 | 최종 통과 | 제외 |
|---|---|---|---|---|---|
| qwen2.5:3b · 후보 3개 | 201 | 근거 없음 | 30/50 (60%) | 41/50 (82%) | 0 |
| qwen2.5:3b · 후보 3개 | 201 | 근거 있음 | 26/50 (52%) | 37/50 (74%) | 0 |

## 근거 있음과 없음 비교

같은 모델, 같은 과제, 같은 시드에서 두 조건이 모두 집계 대상인 경우를 짝지었습니다. 형식 오류나 규칙 위반으로 답안 테스트가 한 번도 돌지 않은 실행도 짝에 들어갑니다.

### qwen2.5:3b · 후보 3개 (짝 50개)

- 분모: 양쪽 모두 집계 대상인 짝 50개. 근거 있음만 기록된 조건 0개, 근거 없음만 기록된 조건 0개, 양쪽 다 기록됐지만 한쪽이 환경 문제·실행 오류라 뺀 짝 0개
- 근거를 넣어 1차 통과로 바뀐 과제 9개: java-chunk-sums, java-evens-first, python-collapse-runs, python-count-distinct, python-count-greater, python-has-pair-sum, python-majority-value, python-running-sum, python-second-largest
- 근거를 넣어 1차 통과를 잃은 과제 13개: java-count-greater, java-dedupe-first-occurrence, java-insert-position, java-is-sorted, java-majority-value, java-second-largest, java-smallest-missing-positive, java-swap-pairs, java-unique-only, python-is-palindrome, python-max-adjacent-diff, python-two-sum-indices, python-unique-only
- 근거를 넣어 최종 통과로 바뀐 과제 3개: python-rotate-left, python-running-sum, python-second-largest
- 근거를 넣어 최종 통과를 잃은 과제 7개: java-majority-value, java-most-frequent, java-smallest-missing-positive, python-evens-first, python-insert-position, python-is-palindrome, python-swap-pairs

| 시드 | 짝 | 기준 | 둘 다 통과 | 근거 있을 때만 | 근거 없을 때만 | 둘 다 실패 |
|---|---|---|---|---|---|---|
| 201 | 50 | 1차 통과 | 17 | 9 | 13 | 11 |
| 201 | 50 | 최종 통과 | 34 | 3 | 7 | 6 |
| 전체 | 50 | 1차 통과 | 17 | 9 | 13 | 11 |
| 전체 | 50 | 최종 통과 | 34 | 3 | 7 | 6 |

근거 예제가 실제로 들어간 짝 48개만 보면(최종 통과): 둘 다 통과 33, 근거 있을 때만 3, 근거 없을 때만 7, 둘 다 실패 5


## 과제별·시드별 짝 비교 (qwen2.5:3b · 후보 3개)

칸은 "근거 없음 → 근거 있음" 순서입니다.

| 과제 | 시드 201 |
|---|---|
| java-chunk-sums | 후보 선택 후 통과 → 1차 통과 |
| java-collapse-runs | 후보 선택 실패 → 후보 선택 실패 |
| java-count-distinct | 1차 통과 → 1차 통과 |
| java-count-greater | 1차 통과 → 후보 선택 후 통과 |
| java-dedupe-first-occurrence | 1차 통과 → 후보 선택 후 통과 |
| java-evens-first | 후보 선택 후 통과 → 1차 통과 |
| java-has-pair-sum | 1차 통과 → 1차 통과 |
| java-insert-position | 1차 통과 → 후보 선택 후 통과 |
| java-is-palindrome | 1차 통과 → 1차 통과 |
| java-is-sorted | 1차 통과 → 후보 선택 후 통과 |
| java-local-peaks | 1차 통과 → 1차 통과 |
| java-longest-run | 1차 통과 → 1차 통과 |
| java-majority-value | 1차 통과 → 후보 선택 실패 |
| java-max-adjacent-diff | 1차 통과 → 1차 통과 |
| java-most-frequent | 후보 선택 후 통과 → 후보 선택 실패 |
| java-prefix-max | 1차 통과 → 1차 통과 |
| java-remove-value | 1차 통과 → 1차 통과 |
| java-rotate-left | 연산 제한 위반 → 연산 제한 위반 |
| java-running-sum | 1차 통과 → 1차 통과 |
| java-second-largest | 1차 통과 → 후보 선택 후 통과 |
| java-smallest-missing-positive | 1차 통과 → 후보 선택 실패 |
| java-sum-evens | 1차 통과 → 1차 통과 |
| java-swap-pairs | 1차 통과 → 후보 선택 후 통과 |
| java-two-sum-indices | 규칙 위반 → 후보 선택 실패 |
| java-unique-only | 1차 통과 → 후보 선택 후 통과 |
| python-chunk-sums | 1차 통과 → 1차 통과 |
| python-collapse-runs | 후보 선택 후 통과 → 1차 통과 |
| python-count-distinct | 후보 선택 후 통과 → 1차 통과 |
| python-count-greater | 후보 선택 후 통과 → 1차 통과 |
| python-dedupe-first-occurrence | 1차 통과 → 1차 통과 |
| python-evens-first | 후보 선택 후 통과 → 후보 선택 실패 |
| python-has-pair-sum | 후보 선택 후 통과 → 1차 통과 |
| python-insert-position | 후보 선택 후 통과 → 후보 선택 실패 |
| python-is-palindrome | 1차 통과 → 후보 선택 실패 |
| python-is-sorted | 1차 통과 → 1차 통과 |
| python-local-peaks | 1차 통과 → 1차 통과 |
| python-longest-run | 1차 통과 → 1차 통과 |
| python-majority-value | 후보 선택 후 통과 → 1차 통과 |
| python-max-adjacent-diff | 1차 통과 → 후보 선택 후 통과 |
| python-most-frequent | 후보 선택 실패 → 후보 선택 실패 |
| python-prefix-max | 1차 통과 → 1차 통과 |
| python-remove-value | 1차 통과 → 1차 통과 |
| python-rotate-left | 후보 선택 실패 → 후보 선택 후 통과 |
| python-running-sum | 후보 선택 실패 → 1차 통과 |
| python-second-largest | 후보 선택 실패 → 1차 통과 |
| python-smallest-missing-positive | 후보 선택 실패 → 후보 선택 실패 |
| python-sum-evens | 후보 선택 실패 → 후보 선택 실패 |
| python-swap-pairs | 후보 선택 후 통과 → 후보 선택 실패 |
| python-two-sum-indices | 1차 통과 → 후보 선택 후 통과 |
| python-unique-only | 1차 통과 → 후보 선택 후 통과 |

## 과제별 결과

| 과제 | qwen2.5:3b · 후보 3개 · 근거 있음 | qwen2.5:3b · 후보 3개 · 근거 없음 |
|---|---|---|
| java-chunk-sums | 1차 통과 | 후보 선택 후 통과 |
| java-collapse-runs | 실패 | 실패 |
| java-count-distinct | 1차 통과 | 1차 통과 |
| java-count-greater | 후보 선택 후 통과 | 1차 통과 |
| java-dedupe-first-occurrence | 후보 선택 후 통과 | 1차 통과 |
| java-evens-first | 1차 통과 | 후보 선택 후 통과 |
| java-has-pair-sum | 1차 통과 | 1차 통과 |
| java-insert-position | 후보 선택 후 통과 | 1차 통과 |
| java-is-palindrome | 1차 통과 | 1차 통과 |
| java-is-sorted | 후보 선택 후 통과 | 1차 통과 |
| java-local-peaks | 1차 통과 | 1차 통과 |
| java-longest-run | 1차 통과 | 1차 통과 |
| java-majority-value | 실패 | 1차 통과 |
| java-max-adjacent-diff | 1차 통과 | 1차 통과 |
| java-most-frequent | 실패 | 후보 선택 후 통과 |
| java-prefix-max | 1차 통과 | 1차 통과 |
| java-remove-value | 1차 통과 | 1차 통과 |
| java-rotate-left | 연산 제한 위반 | 연산 제한 위반 |
| java-running-sum | 1차 통과 | 1차 통과 |
| java-second-largest | 후보 선택 후 통과 | 1차 통과 |
| java-smallest-missing-positive | 실패 | 1차 통과 |
| java-sum-evens | 1차 통과 | 1차 통과 |
| java-swap-pairs | 후보 선택 후 통과 | 1차 통과 |
| java-two-sum-indices | 실패 | 형식 위반 |
| java-unique-only | 후보 선택 후 통과 | 1차 통과 |
| python-chunk-sums | 1차 통과 | 1차 통과 |
| python-collapse-runs | 1차 통과 | 후보 선택 후 통과 |
| python-count-distinct | 1차 통과 | 후보 선택 후 통과 |
| python-count-greater | 1차 통과 | 후보 선택 후 통과 |
| python-dedupe-first-occurrence | 1차 통과 | 1차 통과 |
| python-evens-first | 실패 | 후보 선택 후 통과 |
| python-has-pair-sum | 1차 통과 | 후보 선택 후 통과 |
| python-insert-position | 실패 | 후보 선택 후 통과 |
| python-is-palindrome | 실패 | 1차 통과 |
| python-is-sorted | 1차 통과 | 1차 통과 |
| python-local-peaks | 1차 통과 | 1차 통과 |
| python-longest-run | 1차 통과 | 1차 통과 |
| python-majority-value | 1차 통과 | 후보 선택 후 통과 |
| python-max-adjacent-diff | 후보 선택 후 통과 | 1차 통과 |
| python-most-frequent | 실패 | 실패 |
| python-prefix-max | 1차 통과 | 1차 통과 |
| python-remove-value | 1차 통과 | 1차 통과 |
| python-rotate-left | 후보 선택 후 통과 | 실패 |
| python-running-sum | 1차 통과 | 실패 |
| python-second-largest | 1차 통과 | 실패 |
| python-smallest-missing-positive | 실패 | 실패 |
| python-sum-evens | 실패 | 실패 |
| python-swap-pairs | 실패 | 후보 선택 후 통과 |
| python-two-sum-indices | 후보 선택 후 통과 | 1차 통과 |
| python-unique-only | 후보 선택 후 통과 | 1차 통과 |

## 규칙 위반, 환경 문제, 실행 오류의 사유

- qwen2.5:3b · 후보 3개 · 근거 없음 · java-rotate-left · 시드 201 · 규칙 위반: Unsupported answer operation: java/util/Collections.rotate
- qwen2.5:3b · 후보 3개 · 근거 없음 · java-two-sum-indices · 시드 201 · 규칙 위반: 고정된 메서드 선언을 다른 형태로 바꿔 보냈습니다.
- qwen2.5:3b · 후보 3개 · 근거 있음 · java-rotate-left · 시드 201 · 규칙 위반: Unsupported answer operation: java/util/Collections.rotate
