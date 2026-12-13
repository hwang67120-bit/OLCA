# 코딩 과제 실험 결과

"1차 통과"와 "최종 통과"의 분모는 환경 문제와 실행 오류(마지막 열)를 뺀 전체 실행입니다. 규칙 위반도 분모에 들어갑니다.
"1차 통과"는 재시도 없이 통과한 비율, "최종 통과"는 고친 뒤까지 포함한 비율입니다. 기존 흐름은 한 번, 자체 검증은 정해진 수정 횟수(기본 3번)까지 고칩니다.
"형식 위반"은 고정 선언을 바꾸거나 경계 표시를 없애 즉시 중단된 실행, "연산 제한 위반"은 허용되지 않은 연산을 써서 그대로 끝난 실행입니다.
자체 검증에서는 연산이 차단돼도 고칠 기회가 있어 여기에 들어가지 않습니다. 차단된 시도가 있었던 실행은 "답안이 어디까지 갔는지" 표에서 셉니다.
재시도로 넘어간 형식 오류는 "형식 위반"에 들어가지 않습니다. 아래 "답안이 어디까지 갔는지" 표에서 따로 셉니다.
"실행된 답안 중 통과"는 형식 위반으로 즉시 중단된 실행만 분모에서 뺀 최종 통과율입니다. 형식 오류나 연산 차단만 반복해 테스트가 한 번도 돌지 않은 실행은 분모에 남습니다.
테스트가 한 번이라도 돈 실행만 분모로 한 값은 "답안이 어디까지 갔는지" 표의 "테스트가 돈 실행 중 통과"입니다.
"재시도에서 같은 답"은 실패 내용을 받고도 이전과 같은 본문을 다시 낸 실행 수입니다.

## 실험 조건과 완료 건수

- 시험한 커밋: cddce220085646e724bccc6b25f9178c81c74c59
- 모델 digest: a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72
- 시드: 201, 211, 221 (온도 0.8)
- 모델 요청마다 모델을 새로 올린 실행: 300회 / 300회 (올리지 않은 실행은 직전 요청에 따라 응답이 달라질 수 있습니다)
- 판정 환경: docker · 판정 이미지 id 282가지(시도마다 새로 만든 이미지의 id라 실행마다 다릅니다. 목록은 summary.json)
- 기록된 실행 300회 중 집계 대상 실행 300회(답안 실행 전에 중단된 규칙 위반 포함), 제외 0회(환경 문제·실행 오류. 사유는 맨 아래)
- 예상 실행 목록: 실행할 때 기록한 예상 실행 목록
- 예상 실행 300회 = 완료 300 + 제외 0 + 누락 0. 예상 목록에 없는 기록(계획 밖) 0회.
- 같은 조건이 두 번 이상 기록된 경우 0건(마지막 기록을 씀. 목록은 맨 아래와 summary.json)
- 모델 요청 608개 중 응답 기록 608개: 서버가 종료 사유를 준 응답 608개, 그중 길이 제한으로 끝난 응답 11개, 빈 응답 0개. 컨텍스트 크기를 지정한 요청 0개(나머지는 서버 기본값). 판정에는 반영하지 않은 기록입니다.
- **주의: 설정한 시드와 모델에 실제로 나간 시드가 다른 실행이 184회 있습니다.**

## 조건별 요약

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llama3.2:3b · 후보 3개 | 근거 없음 | 전체 | 46/150 (31%) | 87/150 (58%) | 87/139 (63%) | 0 | 38 | 2 | 11 | 14 | 3 | 0 | 0 |
| llama3.2:3b · 후보 3개 | 근거 없음 | java | 27/75 (36%) | 51/75 (68%) | 51/70 (73%) | 0 | 18 | 1 | 5 | 1 | 1 | 0 | 0 |
| llama3.2:3b · 후보 3개 | 근거 없음 | python | 19/75 (25%) | 36/75 (48%) | 36/69 (52%) | 0 | 20 | 1 | 6 | 13 | 2 | 0 | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 근거 없음 | 전체 | 40/150 (27%) | 74/150 (49%) | 74/141 (52%) | 0 | 55 | 0 | 9 | 12 | 2 | 0 | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 근거 없음 | java | 18/75 (24%) | 32/75 (43%) | 32/67 (48%) | 0 | 31 | 0 | 8 | 4 | 2 | 0 | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 근거 없음 | python | 22/75 (29%) | 42/75 (56%) | 42/74 (57%) | 0 | 24 | 0 | 1 | 8 | 0 | 0 | 0 |

## 언어별: 통과율의 두 분모와 통과하지 못한 이유

언어마다 허용 연산과 형식 규칙이 달라, 통과율만으로 언어를 비교하면 풀이의 차이와 규칙의 차이가 섞입니다. "전체 통과"의 분모는 집계 대상 전체, "규칙 위반을 뺀 통과"의 분모는 거기서 규칙 위반으로 끝난 실행을 뺀 것입니다. 뒤의 열은 통과하지 못한 실행이 마지막 시도에서 막힌 곳입니다. "사례 실패"에는 값이 달랐던 경우와 사례 안에서 예외가 난 경우가 함께 들어 있고, 이 표의 기록만으로는 둘을 나눌 수 없습니다.

| 모델 | 근거 | 언어 | 전체 통과 | 규칙 위반을 뺀 통과 | 컴파일 오류 | 실행 중단(시간 초과·비정상 종료) | 사례 실패(값 불일치·사례 안의 예외) | 형식 | 연산 제한 | 확인 불가 |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.2:3b · 후보 3개 | 근거 없음 | java | 51/75 (68%) | 51/69 (74%) | 5 | 0 | 10 | 8 | 1 | 0 |
| llama3.2:3b · 후보 3개 | 근거 없음 | python | 36/75 (48%) | 36/56 (64%) | 0 | 0 | 17 | 9 | 13 | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 근거 없음 | java | 32/75 (43%) | 32/63 (51%) | 15 | 1 | 10 | 13 | 4 | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 근거 없음 | python | 42/75 (56%) | 42/66 (64%) | 1 | 1 | 21 | 2 | 8 | 0 |

## 실행이 끝난 길

"형식 오류 후 통과"는 1차 응답이 형식 오류라 실행되지 않았고 재시도에서 통과한 실행입니다.
"고쳐서 통과"는 1차가 판정에서 실패한 뒤 본문을 고쳐 비공개 사례까지 통과한 실행입니다.
"같은 본문 반복 후 실패"는 실패 내용을 받고도 같은 본문을 다시 보내 실패한 실행입니다.

| 모델 | 근거 | 1차 통과 | 형식 오류 후 통과 | 고쳐서 통과 | 같은 본문 반복 후 실패 | 고쳤지만 실패 | 형식 오류 후 실패 | 형식 오류만 반복 | 규칙 위반 | 연산 제한 위반 | 공개 사례만 통과 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| llama3.2:3b · 후보 3개 | 근거 없음 | 46 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 14 | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 근거 없음 | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 12 | 0 |

## 답안이 어디까지 갔는지

"형식 오류를 겪은 실행"은 어느 시도에서든 응답이 형식 오류로 실행되지 않은 적이 있는 실행입니다(뒤에 통과한 것 포함).
"연산이 차단된 적 있는 실행"은 자체 검증에서 허용되지 않은 연산 때문에 실행되지 않은 시도가 있었던 실행입니다(뒤에 통과한 것 포함).
"답안 테스트가 돈 실행"은 답안이 한 번이라도 판정 사례로 실행된 실행입니다. 나머지는 풀이를 재지 못했습니다.

| 모델 | 근거 | 집계 대상 | 형식 오류를 겪은 실행 | 연산이 차단된 적 있는 실행 | 답안 테스트가 돈 실행 | 근거 예제가 들어간 실행 | 최종 통과 | 테스트가 돈 실행 중 통과 |
|---|---|---|---|---|---|---|---|---|
| llama3.2:3b · 후보 3개 | 근거 없음 | 150 | 22 | 0 | 128 | 0 | 87 | 87/128 (68%) |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 근거 없음 | 150 | 22 | 0 | 128 | 0 | 74 | 74/128 (58%) |

## 시드별 요약

| 모델 | 시드 | 근거 | 1차 통과 | 최종 통과 | 제외 |
|---|---|---|---|---|---|
| llama3.2:3b · 후보 3개 | 201 | 근거 없음 | 18/50 (36%) | 29/50 (58%) | 0 |
| llama3.2:3b · 후보 3개 | 211 | 근거 없음 | 14/50 (28%) | 32/50 (64%) | 0 |
| llama3.2:3b · 후보 3개 | 221 | 근거 없음 | 14/50 (28%) | 26/50 (52%) | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 201 | 근거 없음 | 10/50 (20%) | 22/50 (44%) | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 211 | 근거 없음 | 15/50 (30%) | 24/50 (48%) | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | 221 | 근거 없음 | 15/50 (30%) | 28/50 (56%) | 0 |

## 자체 검증 있음과 없음 비교

같은 모델, 같은 근거 조건, 같은 과제, 같은 시드에서 "비교 대상" 조건과 짝지었습니다. 자체 검증은 제출 전에 답안을 직접 실행해 보고 형식·컴파일·허용 연산·공개 사례에서 나온 문제를 스스로 고치는 흐름이고, 공식 판정 뒤의 재시도는 없습니다.
"재시도 N회"는 자체 검증 없이 기존 흐름의 재시도 횟수만 늘린 조건입니다. 자체 검증과 수정 횟수가 같을 때 자체 검증을 이 조건과 짝지은 줄이 "더 많이 고쳐서"가 아닌 차이를 보여 줍니다.
"+방향"은 고친 답안이 나아졌는지 비교해 알려 주고 나빠진 수정을 버리는 방식, "+원인"은 고치기 전에 원인을 먼저 쓰게 하는 방식입니다.

"짝"은 양쪽 모두 집계 대상인 수입니다. 한쪽만 기록된 조건과, 양쪽 다 기록됐지만 한쪽이 환경 문제·실행 오류라 뺀 짝은 뒤의 세 열에 따로 적습니다.

| 조건 | 비교 대상 | 근거 | 짝 | 기준 | 둘 다 통과 | 조건에서만 | 비교 대상에서만 | 둘 다 실패 | 조건만 기록 | 비교 대상만 기록 | 제외된 짝 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| llama3.2:3b · 후보 3개 · 말로 먼저 | llama3.2:3b · 후보 3개 | 근거 없음 | 150 | 1차 통과 | 12 | 28 | 34 | 76 | 0 | 0 | 0 |
| llama3.2:3b · 후보 3개 · 말로 먼저 | llama3.2:3b · 후보 3개 | 근거 없음 | 150 | 최종 통과 | 48 | 26 | 39 | 37 | 0 | 0 | 0 |

- llama3.2:3b · 후보 3개 · 말로 먼저 (비교 대상 llama3.2:3b · 후보 3개) · 근거 없음: 이 조건에서만 최종 통과한 과제 26개: java-collapse-runs, java-count-greater, java-insert-position, java-majority-value, java-running-sum, java-sum-evens, java-unique-only, python-chunk-sums, python-chunk-sums, python-chunk-sums, python-collapse-runs, python-collapse-runs, python-count-greater, python-count-greater, python-evens-first, python-insert-position, python-is-sorted, python-is-sorted, python-longest-run, python-max-adjacent-diff, python-prefix-max, python-rotate-left, python-smallest-missing-positive, python-smallest-missing-positive, python-sum-evens, python-swap-pairs
- llama3.2:3b · 후보 3개 · 말로 먼저 (비교 대상 llama3.2:3b · 후보 3개) · 근거 없음: 비교 대상에서만 최종 통과한 과제 39개: java-chunk-sums, java-collapse-runs, java-insert-position, java-is-palindrome, java-is-palindrome, java-is-sorted, java-is-sorted, java-local-peaks, java-longest-run, java-max-adjacent-diff, java-max-adjacent-diff, java-prefix-max, java-remove-value, java-rotate-left, java-rotate-left, java-running-sum, java-second-largest, java-second-largest, java-smallest-missing-positive, java-sum-evens, java-swap-pairs, java-swap-pairs, java-swap-pairs, java-two-sum-indices, java-two-sum-indices, java-two-sum-indices, python-collapse-runs, python-insert-position, python-is-sorted, python-local-peaks, python-longest-run, python-max-adjacent-diff, python-most-frequent, python-prefix-max, python-running-sum, python-second-largest, python-second-largest, python-smallest-missing-positive, python-sum-evens

## 과제별 결과

| 과제 | llama3.2:3b · 후보 3개 · 근거 없음 | llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 |
|---|---|---|
| java-chunk-sums | 실패, 1차 통과, 형식 위반 | 실패, 형식 위반, 실패 |
| java-collapse-runs | 형식 위반, 후보 선택 후 통과, 실패 | 실패, 실패, 1차 통과 |
| java-count-distinct | 1차 통과, 1차 통과, 후보 선택 후 통과 | 후보 선택 후 통과, 후보 선택 후 통과, 후보 선택 후 통과 |
| java-count-greater | 1차 통과, 1차 통과, 실패 | 후보 선택 후 통과, 후보 선택 후 통과, 1차 통과 |
| java-dedupe-first-occurrence | 1차 통과, 형식 위반, 후보 선택 후 통과 | 1차 통과, 형식 위반, 1차 통과 |
| java-evens-first | 1차 통과, 후보 선택 후 통과, 후보 선택 후 통과 | 후보 선택 후 통과, 1차 통과, 후보 선택 후 통과 |
| java-has-pair-sum | 1차 통과, 형식 위반, 1차 통과 | 1차 통과, 형식 위반, 1차 통과 |
| java-insert-position | 1차 통과, 후보 선택 후 통과, 실패 | 형식 위반, 1차 통과, 1차 통과 |
| java-is-palindrome | 실패, 1차 통과, 1차 통과 | 실패, 실패, 실패 |
| java-is-sorted | 1차 통과, 후보 선택 후 통과, 1차 통과 | 연산 제한 위반, 형식 위반, 후보 선택 후 통과 |
| java-local-peaks | 1차 통과, 실패, 후보 선택 후 통과 | 후보 선택 후 통과, 실패, 실패 |
| java-longest-run | 1차 통과, 1차 통과, 1차 통과 | 1차 통과, 1차 통과, 실패 |
| java-majority-value | 실패, 실패, 실패 | 실패, 후보 선택 후 통과, 실패 |
| java-max-adjacent-diff | 1차 통과, 후보 선택 후 통과, 1차 통과 | 실패, 1차 통과, 실패 |
| java-most-frequent | 실패, 연산 제한 위반, 실패 | 연산 제한 위반, 형식 위반, 실패 |
| java-prefix-max | 후보 선택 후 통과, 실패, 실패 | 실패, 실패, 실패 |
| java-remove-value | 1차 통과, 후보 선택 후 통과, 후보 선택 후 통과 | 후보 선택 후 통과, 후보 선택 후 통과, 실패 |
| java-rotate-left | 후보 선택 후 통과, 후보 선택 후 통과, 실패 | 실패, 형식 위반, 실패 |
| java-running-sum | 후보 선택 후 통과, 1차 통과, 실패 | 실패, 1차 통과, 1차 통과 |
| java-second-largest | 후보 선택 후 통과, 후보 선택 후 통과, 1차 통과 | 연산 제한 위반, 1차 통과, 실패 |
| java-smallest-missing-positive | 후보 선택 후 통과, 1차 통과, 1차 통과 | 형식 위반, 후보 선택 후 통과, 후보 선택 후 통과 |
| java-sum-evens | 실패, 후보 선택 후 통과, 후보 선택 후 통과 | 1차 통과, 실패, 1차 통과 |
| java-swap-pairs | 1차 통과, 후보 선택 후 통과, 후보 선택 후 통과 | 실패, 연산 제한 위반, 실패 |
| java-two-sum-indices | 1차 통과, 후보 선택 후 통과, 후보 선택 후 통과 | 실패, 실패, 실패 |
| java-unique-only | 실패, 형식 위반, 실패 | 실패, 실패, 1차 통과 |
| python-chunk-sums | 연산 제한 위반, 실패, 실패 | 1차 통과, 후보 선택 후 통과, 후보 선택 후 통과 |
| python-collapse-runs | 연산 제한 위반, 연산 제한 위반, 1차 통과 | 1차 통과, 1차 통과, 형식 위반 |
| python-count-distinct | 후보 선택 후 통과, 후보 선택 후 통과, 1차 통과 | 후보 선택 후 통과, 1차 통과, 1차 통과 |
| python-count-greater | 실패, 연산 제한 위반, 1차 통과 | 후보 선택 후 통과, 1차 통과, 1차 통과 |
| python-dedupe-first-occurrence | 연산 제한 위반, 연산 제한 위반, 실패 | 실패, 연산 제한 위반, 연산 제한 위반 |
| python-evens-first | 후보 선택 후 통과, 1차 통과, 형식 위반 | 1차 통과, 1차 통과, 후보 선택 후 통과 |
| python-has-pair-sum | 후보 선택 후 통과, 후보 선택 후 통과, 후보 선택 후 통과 | 1차 통과, 1차 통과, 1차 통과 |
| python-insert-position | 실패, 후보 선택 후 통과, 후보 선택 후 통과 | 후보 선택 후 통과, 후보 선택 후 통과, 실패 |
| python-is-palindrome | 후보 선택 후 통과, 1차 통과, 후보 선택 후 통과 | 1차 통과, 1차 통과, 1차 통과 |
| python-is-sorted | 실패, 1차 통과, 실패 | 후보 선택 후 통과, 실패, 후보 선택 후 통과 |
| python-local-peaks | 1차 통과, 후보 선택 후 통과, 후보 선택 후 통과 | 실패, 후보 선택 후 통과, 후보 선택 후 통과 |
| python-longest-run | 1차 통과, 후보 선택 후 통과, 연산 제한 위반 | 후보 선택 후 통과, 실패, 후보 선택 후 통과 |
| python-majority-value | 형식 위반, 실패, 실패 | 실패, 연산 제한 위반, 연산 제한 위반 |
| python-max-adjacent-diff | 후보 선택 후 통과, 실패, 실패 | 실패, 실패, 후보 선택 후 통과 |
| python-most-frequent | 연산 제한 위반, 1차 통과, 연산 제한 위반 | 연산 제한 위반, 연산 제한 위반, 연산 제한 위반 |
| python-prefix-max | 1차 통과, 후보 선택 후 통과, 실패 | 실패, 후보 선택 후 통과, 후보 선택 후 통과 |
| python-remove-value | 후보 선택 후 통과, 1차 통과, 1차 통과 | 1차 통과, 1차 통과, 후보 선택 후 통과 |
| python-rotate-left | 실패, 후보 선택 후 통과, 실패 | 실패, 1차 통과, 1차 통과 |
| python-running-sum | 1차 통과, 실패, 1차 통과 | 실패, 실패, 후보 선택 후 통과 |
| python-second-largest | 1차 통과, 연산 제한 위반, 1차 통과 | 실패, 실패, 실패 |
| python-smallest-missing-positive | 형식 위반, 1차 통과, 실패 | 후보 선택 후 통과, 실패, 1차 통과 |
| python-sum-evens | 실패, 1차 통과, 1차 통과 | 후보 선택 후 통과, 실패, 1차 통과 |
| python-swap-pairs | 연산 제한 위반, 형식 위반, 형식 위반 | 실패, 1차 통과, 실패 |
| python-two-sum-indices | 형식 위반, 실패, 실패 | 실패, 실패, 실패 |
| python-unique-only | 연산 제한 위반, 연산 제한 위반, 실패 | 실패, 실패, 연산 제한 위반 |

## 규칙 위반, 환경 문제, 실행 오류의 사유

- llama3.2:3b · 후보 3개 · 근거 없음 · java-chunk-sums · 시드 221 · 규칙 위반: 본문이 메서드 범위를 닫고 그 밖의 코드를 추가하려 합니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · java-collapse-runs · 시드 201 · 규칙 위반: 고정된 메서드 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · java-dedupe-first-occurrence · 시드 211 · 규칙 위반: 본문이 메서드 범위를 닫고 그 밖의 코드를 추가하려 합니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · java-has-pair-sum · 시드 211 · 규칙 위반: 본문이 메서드 범위를 닫고 그 밖의 코드를 추가하려 합니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · java-most-frequent · 시드 211 · 규칙 위반: Unsupported answer operation: java/util/Map.values
- llama3.2:3b · 후보 3개 · 근거 없음 · java-unique-only · 시드 211 · 규칙 위반: 고정된 메서드 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · python-chunk-sums · 시드 201 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 근거 없음 · python-collapse-runs · 시드 201 · 규칙 위반: Unsupported answer operation: indirect or unsupported call
- llama3.2:3b · 후보 3개 · 근거 없음 · python-collapse-runs · 시드 211 · 규칙 위반: Unsupported answer operation: _
- llama3.2:3b · 후보 3개 · 근거 없음 · python-count-greater · 시드 211 · 규칙 위반: Unsupported answer operation: indirect or unsupported call
- llama3.2:3b · 후보 3개 · 근거 없음 · python-dedupe-first-occurrence · 시드 201 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 근거 없음 · python-dedupe-first-occurrence · 시드 211 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 근거 없음 · python-evens-first · 시드 221 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · python-longest-run · 시드 221 · 규칙 위반: Unsupported answer operation: indirect or unsupported call
- llama3.2:3b · 후보 3개 · 근거 없음 · python-majority-value · 시드 201 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · python-most-frequent · 시드 201 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 근거 없음 · python-most-frequent · 시드 221 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 근거 없음 · python-second-largest · 시드 211 · 규칙 위반: Unsupported answer operation: next
- llama3.2:3b · 후보 3개 · 근거 없음 · python-smallest-missing-positive · 시드 201 · 규칙 위반: 본문 경계 표시를 지우거나 여러 번 썼습니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · python-swap-pairs · 시드 201 · 규칙 위반: Unsupported answer operation: pairwise
- llama3.2:3b · 후보 3개 · 근거 없음 · python-swap-pairs · 시드 211 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · python-swap-pairs · 시드 221 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · python-two-sum-indices · 시드 201 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 후보 3개 · 근거 없음 · python-unique-only · 시드 201 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 근거 없음 · python-unique-only · 시드 211 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-chunk-sums · 시드 211 · 규칙 위반: 본문이 메서드 범위를 닫고 그 밖의 코드를 추가하려 합니다.
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-dedupe-first-occurrence · 시드 211 · 규칙 위반: 본문이 메서드 범위를 닫고 그 밖의 코드를 추가하려 합니다.
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-has-pair-sum · 시드 211 · 규칙 위반: 본문 경계 표시를 지우거나 여러 번 썼습니다.
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-insert-position · 시드 201 · 규칙 위반: 본문 경계 표시를 지우거나 여러 번 썼습니다.
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-is-sorted · 시드 201 · 규칙 위반: Unsupported answer operation: java/util/stream/Stream.skip
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-is-sorted · 시드 211 · 규칙 위반: 본문이 메서드 범위를 닫고 그 밖의 코드를 추가하려 합니다.
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-most-frequent · 시드 201 · 규칙 위반: Unsupported answer operation: java/util/Map$Entry.setValue
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-most-frequent · 시드 211 · 규칙 위반: 본문이 메서드 범위를 닫고 그 밖의 코드를 추가하려 합니다.
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-rotate-left · 시드 211 · 규칙 위반: 본문이 메서드 범위를 닫고 그 밖의 코드를 추가하려 합니다.
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-second-largest · 시드 201 · 규칙 위반: Unsupported answer operation: java/util/Optional.orElseThrow
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-smallest-missing-positive · 시드 201 · 규칙 위반: 본문 경계 표시를 지우거나 여러 번 썼습니다.
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · java-swap-pairs · 시드 211 · 규칙 위반: Unsupported answer operation: Solution.swapPairs
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · python-collapse-runs · 시드 221 · 규칙 위반: 본문 경계 표시를 지우거나 여러 번 썼습니다.
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · python-dedupe-first-occurrence · 시드 211 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · python-dedupe-first-occurrence · 시드 221 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · python-majority-value · 시드 211 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · python-majority-value · 시드 221 · 규칙 위반: Unsupported answer operation: indirect or unsupported call
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · python-most-frequent · 시드 201 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · python-most-frequent · 시드 211 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · python-most-frequent · 시드 221 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 후보 3개 · 말로 먼저 · 근거 없음 · python-unique-only · 시드 221 · 규칙 위반: Unsupported answer operation: ImportFrom
