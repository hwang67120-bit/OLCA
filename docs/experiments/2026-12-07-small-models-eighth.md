# OLCA 8차 실험 보고

커밋 `163d66a1af02fdaff8f6861410cf8c865047a9c4`에서 600회를 완료했습니다. 사전 검사에서 Gradle 테스트 63개가 모두 통과했고 과제 파일 검사도 종료 코드 0이었습니다.

## A. 실험 조건

````text
{
  "commit": "163d66a1af02fdaff8f6861410cf8c865047a9c4",
  "uncommittedChanges": false,
  "models": {
    "qwen2.5:3b": "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b",
    "llama3.2:3b": "a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72",
    "gemma2:2b": "8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7"
  },
  "ollamaVersion": "0.23.2",
  "seeds": [
    101
  ],
  "temperature": 0,
  "runtime": "docker",
  "evidence": "off",
  "selfCheck": "off,basic,guided,diagnose",
  "selfCheckFixes": 3,
  "freshModel": true
}
````


## B. summary.md 전문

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

- 시험한 커밋: 163d66a1af02fdaff8f6861410cf8c865047a9c4
- 모델 digest: 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b, a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72, 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7
- 시드: 101 (온도 0)
- 모델 요청마다 모델을 새로 올린 실행: 600회 / 600회 (올리지 않은 실행은 직전 요청에 따라 응답이 달라질 수 있습니다)
- 판정 환경: docker · 판정 이미지 id 554가지(시도마다 새로 만든 이미지의 id라 실행마다 다릅니다. 목록은 summary.json)
- 기록된 실행 600회 중 집계 대상 실행 600회(답안 실행 전에 중단된 규칙 위반 포함), 제외 0회(환경 문제·실행 오류. 사유는 맨 아래)
- 계획한 실행 600회 중 아직 기록이 없는 실행 0회
- 모델에 실제로 나간 요청의 시드가 설정한 시드와 같음을 실행마다 확인했습니다(model-requests.json).

## 조건별 요약

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma2:2b | 근거 없음 | 전체 | 25/50 (50%) | 25/50 (50%) | 25/50 (50%) | 0 | 24 | 19 | 0 | 1 | 1 | 0 | 0 |
| gemma2:2b | 근거 없음 | java | 11/25 (44%) | 11/25 (44%) | 11/25 (44%) | 0 | 14 | 10 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b | 근거 없음 | python | 14/25 (56%) | 14/25 (56%) | 14/25 (56%) | 0 | 10 | 9 | 0 | 1 | 1 | 0 | 0 |
| gemma2:2b · 자체 검증 | 근거 없음 | 전체 | 25/50 (50%) | 25/50 (50%) | 25/50 (50%) | 0 | 25 | 22 | 0 | 0 | 1 | 0 | 0 |
| gemma2:2b · 자체 검증 | 근거 없음 | java | 11/25 (44%) | 11/25 (44%) | 11/25 (44%) | 0 | 14 | 12 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증 | 근거 없음 | python | 14/25 (56%) | 14/25 (56%) | 14/25 (56%) | 0 | 11 | 10 | 0 | 0 | 1 | 0 | 0 |
| gemma2:2b · 자체 검증+방향 | 근거 없음 | 전체 | 25/50 (50%) | 25/50 (50%) | 25/50 (50%) | 0 | 25 | 22 | 0 | 0 | 1 | 0 | 0 |
| gemma2:2b · 자체 검증+방향 | 근거 없음 | java | 11/25 (44%) | 11/25 (44%) | 11/25 (44%) | 0 | 14 | 12 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향 | 근거 없음 | python | 14/25 (56%) | 14/25 (56%) | 14/25 (56%) | 0 | 11 | 10 | 0 | 0 | 1 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | 전체 | 25/50 (50%) | 26/50 (52%) | 26/50 (52%) | 1 | 24 | 19 | 0 | 0 | 1 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | java | 11/25 (44%) | 12/25 (48%) | 12/25 (48%) | 1 | 13 | 9 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | python | 14/25 (56%) | 14/25 (56%) | 14/25 (56%) | 0 | 11 | 10 | 0 | 0 | 1 | 0 | 0 |
| llama3.2:3b | 근거 없음 | 전체 | 19/50 (38%) | 24/50 (48%) | 24/49 (49%) | 5 | 20 | 1 | 1 | 5 | 0 | 0 | 0 |
| llama3.2:3b | 근거 없음 | java | 14/25 (56%) | 15/25 (60%) | 15/25 (60%) | 1 | 10 | 1 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b | 근거 없음 | python | 5/25 (20%) | 9/25 (36%) | 9/24 (38%) | 4 | 10 | 0 | 1 | 5 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | 전체 | 19/50 (38%) | 29/50 (58%) | 29/49 (59%) | 10 | 20 | 11 | 1 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | java | 14/25 (56%) | 18/25 (72%) | 18/25 (72%) | 4 | 7 | 5 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | python | 5/25 (20%) | 11/25 (44%) | 11/24 (46%) | 6 | 13 | 6 | 1 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향 | 근거 없음 | 전체 | 19/50 (38%) | 28/50 (56%) | 28/49 (57%) | 9 | 21 | 6 | 1 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향 | 근거 없음 | java | 14/25 (56%) | 16/25 (64%) | 16/25 (64%) | 2 | 9 | 2 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향 | 근거 없음 | python | 5/25 (20%) | 12/25 (48%) | 12/24 (50%) | 7 | 12 | 4 | 1 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | 전체 | 19/50 (38%) | 25/50 (50%) | 25/49 (51%) | 6 | 24 | 6 | 1 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | java | 14/25 (56%) | 14/25 (56%) | 14/25 (56%) | 0 | 11 | 2 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | python | 5/25 (20%) | 11/25 (44%) | 11/24 (46%) | 6 | 13 | 4 | 1 | 0 | 0 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | 전체 | 22/50 (44%) | 26/50 (52%) | 26/50 (52%) | 4 | 18 | 3 | 0 | 6 | 0 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | java | 13/25 (52%) | 14/25 (56%) | 14/25 (56%) | 1 | 10 | 1 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | python | 9/25 (36%) | 12/25 (48%) | 12/25 (48%) | 3 | 8 | 2 | 0 | 5 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 전체 | 22/50 (44%) | 27/50 (54%) | 27/50 (54%) | 5 | 23 | 15 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | java | 13/25 (52%) | 14/25 (56%) | 14/25 (56%) | 1 | 11 | 6 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | python | 9/25 (36%) | 13/25 (52%) | 13/25 (52%) | 4 | 12 | 9 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향 | 근거 없음 | 전체 | 22/50 (44%) | 27/50 (54%) | 27/49 (55%) | 5 | 22 | 11 | 1 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향 | 근거 없음 | java | 13/25 (52%) | 14/25 (56%) | 14/25 (56%) | 1 | 11 | 4 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향 | 근거 없음 | python | 9/25 (36%) | 13/25 (52%) | 13/24 (54%) | 4 | 11 | 7 | 1 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | 전체 | 22/50 (44%) | 27/50 (54%) | 27/50 (54%) | 5 | 23 | 11 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | java | 13/25 (52%) | 14/25 (56%) | 14/25 (56%) | 1 | 11 | 3 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | python | 9/25 (36%) | 13/25 (52%) | 13/25 (52%) | 4 | 12 | 8 | 0 | 0 | 0 | 0 | 0 |

## 실행이 끝난 길

"형식 오류 후 통과"는 1차 응답이 형식 오류라 실행되지 않았고 재시도에서 통과한 실행입니다.
"고쳐서 통과"는 1차가 판정에서 실패한 뒤 본문을 고쳐 비공개 사례까지 통과한 실행입니다.
"같은 본문 반복 후 실패"는 실패 내용을 받고도 같은 본문을 다시 보내 실패한 실행입니다.

| 모델 | 근거 | 1차 통과 | 형식 오류 후 통과 | 고쳐서 통과 | 같은 본문 반복 후 실패 | 고쳤지만 실패 | 형식 오류 후 실패 | 형식 오류만 반복 | 규칙 위반 | 연산 제한 위반 | 공개 사례만 통과 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma2:2b | 근거 없음 | 25 | 0 | 0 | 18 | 3 | 0 | 2 | 0 | 1 | 1 |
| gemma2:2b · 자체 검증 | 근거 없음 | 25 | 0 | 0 | 22 | 0 | 0 | 2 | 0 | 0 | 1 |
| gemma2:2b · 자체 검증+방향 | 근거 없음 | 25 | 0 | 0 | 22 | 0 | 0 | 2 | 0 | 0 | 1 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | 25 | 0 | 1 | 19 | 2 | 0 | 2 | 0 | 0 | 1 |
| llama3.2:3b | 근거 없음 | 19 | 0 | 5 | 1 | 18 | 1 | 0 | 1 | 5 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | 19 | 0 | 10 | 11 | 8 | 1 | 0 | 1 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향 | 근거 없음 | 19 | 0 | 9 | 6 | 14 | 1 | 0 | 1 | 0 | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | 19 | 1 | 5 | 6 | 18 | 0 | 0 | 1 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | 22 | 1 | 3 | 3 | 4 | 1 | 10 | 0 | 6 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 22 | 3 | 2 | 13 | 0 | 2 | 8 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향 | 근거 없음 | 22 | 3 | 2 | 10 | 2 | 2 | 8 | 1 | 0 | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | 22 | 3 | 2 | 9 | 4 | 2 | 8 | 0 | 0 | 0 |

## 답안이 어디까지 갔는지

"형식 오류를 겪은 실행"은 어느 시도에서든 응답이 형식 오류로 실행되지 않은 적이 있는 실행입니다(뒤에 통과한 것 포함).
"연산이 차단된 적 있는 실행"은 자체 검증에서 허용되지 않은 연산 때문에 실행되지 않은 시도가 있었던 실행입니다(뒤에 통과한 것 포함).
"답안 테스트가 돈 실행"은 답안이 한 번이라도 판정 사례로 실행된 실행입니다. 나머지는 풀이를 재지 못했습니다.

| 모델 | 근거 | 집계 대상 | 형식 오류를 겪은 실행 | 연산이 차단된 적 있는 실행 | 답안 테스트가 돈 실행 | 근거 예제가 들어간 실행 | 최종 통과 | 테스트가 돈 실행 중 통과 |
|---|---|---|---|---|---|---|---|---|
| gemma2:2b | 근거 없음 | 50 | 2 | 0 | 46 | 0 | 25 | 25/46 (54%) |
| gemma2:2b · 자체 검증 | 근거 없음 | 50 | 2 | 1 | 46 | 0 | 25 | 25/46 (54%) |
| gemma2:2b · 자체 검증+방향 | 근거 없음 | 50 | 2 | 1 | 46 | 0 | 25 | 25/46 (54%) |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | 50 | 2 | 1 | 46 | 0 | 26 | 26/46 (57%) |
| llama3.2:3b | 근거 없음 | 50 | 2 | 0 | 42 | 0 | 24 | 24/42 (57%) |
| llama3.2:3b · 자체 검증 | 근거 없음 | 50 | 1 | 8 | 44 | 0 | 29 | 29/44 (66%) |
| llama3.2:3b · 자체 검증+방향 | 근거 없음 | 50 | 2 | 8 | 44 | 0 | 28 | 28/44 (64%) |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | 50 | 2 | 8 | 44 | 0 | 25 | 25/44 (57%) |
| qwen2.5:3b | 근거 없음 | 50 | 13 | 0 | 34 | 0 | 26 | 26/34 (76%) |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 50 | 13 | 6 | 37 | 0 | 27 | 27/37 (73%) |
| qwen2.5:3b · 자체 검증+방향 | 근거 없음 | 50 | 13 | 6 | 37 | 0 | 27 | 27/37 (73%) |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | 50 | 13 | 6 | 37 | 0 | 27 | 27/37 (73%) |

## 시드별 요약

| 모델 | 시드 | 근거 | 1차 통과 | 최종 통과 | 제외 |
|---|---|---|---|---|---|
| gemma2:2b | 101 | 근거 없음 | 25/50 (50%) | 25/50 (50%) | 0 |
| gemma2:2b · 자체 검증 | 101 | 근거 없음 | 25/50 (50%) | 25/50 (50%) | 0 |
| gemma2:2b · 자체 검증+방향 | 101 | 근거 없음 | 25/50 (50%) | 25/50 (50%) | 0 |
| gemma2:2b · 자체 검증+방향+원인 | 101 | 근거 없음 | 25/50 (50%) | 26/50 (52%) | 0 |
| llama3.2:3b | 101 | 근거 없음 | 19/50 (38%) | 24/50 (48%) | 0 |
| llama3.2:3b · 자체 검증 | 101 | 근거 없음 | 19/50 (38%) | 29/50 (58%) | 0 |
| llama3.2:3b · 자체 검증+방향 | 101 | 근거 없음 | 19/50 (38%) | 28/50 (56%) | 0 |
| llama3.2:3b · 자체 검증+방향+원인 | 101 | 근거 없음 | 19/50 (38%) | 25/50 (50%) | 0 |
| qwen2.5:3b | 101 | 근거 없음 | 22/50 (44%) | 26/50 (52%) | 0 |
| qwen2.5:3b · 자체 검증 | 101 | 근거 없음 | 22/50 (44%) | 27/50 (54%) | 0 |
| qwen2.5:3b · 자체 검증+방향 | 101 | 근거 없음 | 22/50 (44%) | 27/50 (54%) | 0 |
| qwen2.5:3b · 자체 검증+방향+원인 | 101 | 근거 없음 | 22/50 (44%) | 27/50 (54%) | 0 |

## 자체 검증 있음과 없음 비교

같은 모델, 같은 근거 조건, 같은 과제, 같은 시드에서 기존 흐름(판정 후 재시도 1회)과 짝지었습니다. 자체 검증은 제출 전에 답안을 직접 실행해 보고 형식·컴파일·허용 연산·공개 사례에서 나온 문제를 스스로 고치는 흐름이고, 공식 판정 뒤의 재시도는 없습니다.
"+방향"은 고친 답안이 나아졌는지 비교해 알려 주고 나빠진 수정을 버리는 방식, "+원인"은 고치기 전에 원인을 먼저 쓰게 하는 방식입니다.

| 조건 | 근거 | 짝 | 기준 | 둘 다 통과 | 자체 검증 있을 때만 | 없을 때만 | 둘 다 실패 |
|---|---|---|---|---|---|---|---|
| gemma2:2b · 자체 검증 | 근거 없음 | 50 | 1차 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 자체 검증 | 근거 없음 | 50 | 최종 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 자체 검증+방향 | 근거 없음 | 50 | 1차 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 자체 검증+방향 | 근거 없음 | 50 | 최종 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | 50 | 1차 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 자체 검증+방향+원인 | 근거 없음 | 50 | 최종 통과 | 25 | 1 | 0 | 24 |
| llama3.2:3b · 자체 검증 | 근거 없음 | 50 | 1차 통과 | 19 | 0 | 0 | 31 |
| llama3.2:3b · 자체 검증 | 근거 없음 | 50 | 최종 통과 | 23 | 6 | 1 | 20 |
| llama3.2:3b · 자체 검증+방향 | 근거 없음 | 50 | 1차 통과 | 19 | 0 | 0 | 31 |
| llama3.2:3b · 자체 검증+방향 | 근거 없음 | 50 | 최종 통과 | 23 | 5 | 1 | 21 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | 50 | 1차 통과 | 19 | 0 | 0 | 31 |
| llama3.2:3b · 자체 검증+방향+원인 | 근거 없음 | 50 | 최종 통과 | 22 | 3 | 2 | 23 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 50 | 1차 통과 | 22 | 0 | 0 | 28 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 50 | 최종 통과 | 25 | 2 | 1 | 22 |
| qwen2.5:3b · 자체 검증+방향 | 근거 없음 | 50 | 1차 통과 | 22 | 0 | 0 | 28 |
| qwen2.5:3b · 자체 검증+방향 | 근거 없음 | 50 | 최종 통과 | 25 | 2 | 1 | 22 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | 50 | 1차 통과 | 22 | 0 | 0 | 28 |
| qwen2.5:3b · 자체 검증+방향+원인 | 근거 없음 | 50 | 최종 통과 | 25 | 2 | 1 | 22 |

- gemma2:2b · 자체 검증 · 근거 없음: 자체 검증으로 최종 통과가 된 과제 0개: 없음
- gemma2:2b · 자체 검증 · 근거 없음: 자체 검증으로 최종 통과를 잃은 과제 0개: 없음

- gemma2:2b · 자체 검증+방향 · 근거 없음: 자체 검증으로 최종 통과가 된 과제 0개: 없음
- gemma2:2b · 자체 검증+방향 · 근거 없음: 자체 검증으로 최종 통과를 잃은 과제 0개: 없음

- gemma2:2b · 자체 검증+방향+원인 · 근거 없음: 자체 검증으로 최종 통과가 된 과제 1개: java-is-sorted
- gemma2:2b · 자체 검증+방향+원인 · 근거 없음: 자체 검증으로 최종 통과를 잃은 과제 0개: 없음

- llama3.2:3b · 자체 검증 · 근거 없음: 자체 검증으로 최종 통과가 된 과제 6개: java-has-pair-sum, java-most-frequent, java-second-largest, python-is-sorted, python-longest-run, python-max-adjacent-diff
- llama3.2:3b · 자체 검증 · 근거 없음: 자체 검증으로 최종 통과를 잃은 과제 1개: python-remove-value

- llama3.2:3b · 자체 검증+방향 · 근거 없음: 자체 검증으로 최종 통과가 된 과제 5개: java-has-pair-sum, python-is-sorted, python-longest-run, python-max-adjacent-diff, python-unique-only
- llama3.2:3b · 자체 검증+방향 · 근거 없음: 자체 검증으로 최종 통과를 잃은 과제 1개: python-remove-value

- llama3.2:3b · 자체 검증+방향+원인 · 근거 없음: 자체 검증으로 최종 통과가 된 과제 3개: python-dedupe-first-occurrence, python-majority-value, python-swap-pairs
- llama3.2:3b · 자체 검증+방향+원인 · 근거 없음: 자체 검증으로 최종 통과를 잃은 과제 2개: java-max-adjacent-diff, python-collapse-runs

- qwen2.5:3b · 자체 검증 · 근거 없음: 자체 검증으로 최종 통과가 된 과제 2개: python-max-adjacent-diff, python-running-sum
- qwen2.5:3b · 자체 검증 · 근거 없음: 자체 검증으로 최종 통과를 잃은 과제 1개: python-evens-first

- qwen2.5:3b · 자체 검증+방향 · 근거 없음: 자체 검증으로 최종 통과가 된 과제 2개: python-max-adjacent-diff, python-running-sum
- qwen2.5:3b · 자체 검증+방향 · 근거 없음: 자체 검증으로 최종 통과를 잃은 과제 1개: python-evens-first

- qwen2.5:3b · 자체 검증+방향+원인 · 근거 없음: 자체 검증으로 최종 통과가 된 과제 2개: python-max-adjacent-diff, python-running-sum
- qwen2.5:3b · 자체 검증+방향+원인 · 근거 없음: 자체 검증으로 최종 통과를 잃은 과제 1개: python-evens-first

## 과제별 결과

| 과제 | gemma2:2b · 근거 없음 | gemma2:2b · 자체 검증 · 근거 없음 | gemma2:2b · 자체 검증+방향 · 근거 없음 | gemma2:2b · 자체 검증+방향+원인 · 근거 없음 | llama3.2:3b · 근거 없음 | llama3.2:3b · 자체 검증 · 근거 없음 | llama3.2:3b · 자체 검증+방향 · 근거 없음 | llama3.2:3b · 자체 검증+방향+원인 · 근거 없음 | qwen2.5:3b · 근거 없음 | qwen2.5:3b · 자체 검증 · 근거 없음 | qwen2.5:3b · 자체 검증+방향 · 근거 없음 | qwen2.5:3b · 자체 검증+방향+원인 · 근거 없음 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| java-chunk-sums | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-collapse-runs | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 |
| java-count-distinct | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-count-greater | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-dedupe-first-occurrence | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-evens-first | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-has-pair-sum | 실패 | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 수정 후 통과 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-insert-position | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 |
| java-is-palindrome | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-is-sorted | 실패 | 실패 | 실패 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-local-peaks | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-longest-run | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 |
| java-majority-value | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 |
| java-max-adjacent-diff | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-most-frequent | 실패 | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-prefix-max | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 |
| java-remove-value | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 |
| java-rotate-left | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 실패 | 실패 |
| java-running-sum | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-second-largest | 실패 | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 |
| java-smallest-missing-positive | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 |
| java-sum-evens | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 |
| java-swap-pairs | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 |
| java-two-sum-indices | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 |
| java-unique-only | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-chunk-sums | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-collapse-runs | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-count-distinct | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-count-greater | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-dedupe-first-occurrence | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-evens-first | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 실패 | 형식 위반 | 실패 |
| python-has-pair-sum | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 | 연산 제한 위반 | 실패 | 실패 | 실패 |
| python-insert-position | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 |
| python-is-palindrome | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-is-sorted | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 수정 후 통과 | 수정 후 통과 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-local-peaks | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 |
| python-longest-run | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 수정 후 통과 | 수정 후 통과 | 실패 | 실패 | 실패 | 실패 | 실패 |
| python-majority-value | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 실패 | 실패 | 실패 | 실패 |
| python-max-adjacent-diff | 실패 | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 수정 후 통과 | 실패 | 실패 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 |
| python-most-frequent | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 실패 | 실패 | 연산 제한 위반 | 실패 | 실패 | 실패 |
| python-prefix-max | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 |
| python-remove-value | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 실패 | 실패 | 수정 후 통과 | 연산 제한 위반 | 실패 | 실패 | 실패 |
| python-rotate-left | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 |
| python-running-sum | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 실패 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 |
| python-second-largest | 연산 제한 위반 | 실패 | 실패 | 실패 | 연산 제한 위반 | 실패 | 실패 | 실패 | 연산 제한 위반 | 실패 | 실패 | 실패 |
| python-smallest-missing-positive | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 |
| python-sum-evens | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-swap-pairs | 실패 | 실패 | 실패 | 실패 | 연산 제한 위반 | 실패 | 실패 | 수정 후 통과 | 실패 | 실패 | 실패 | 실패 |
| python-two-sum-indices | 실패 | 실패 | 실패 | 실패 | 형식 위반 | 형식 위반 | 형식 위반 | 형식 위반 | 연산 제한 위반 | 실패 | 실패 | 실패 |
| python-unique-only | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 수정 후 통과 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |

## 규칙 위반, 환경 문제, 실행 오류의 사유

- gemma2:2b · 근거 없음 · python-second-largest · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 근거 없음 · python-count-distinct · 시드 101 · 규칙 위반: Unsupported answer operation: indirect or unsupported call
- llama3.2:3b · 근거 없음 · python-most-frequent · 시드 101 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 근거 없음 · python-second-largest · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 근거 없음 · python-swap-pairs · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 근거 없음 · python-unique-only · 시드 101 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 자체 검증 · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 자체 검증+방향 · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 자체 검증+방향+원인 · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- qwen2.5:3b · 근거 없음 · java-rotate-left · 시드 101 · 규칙 위반: Unsupported answer operation: java/util/Collections.rotate
- qwen2.5:3b · 근거 없음 · python-has-pair-sum · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 근거 없음 · python-most-frequent · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 근거 없음 · python-remove-value · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 근거 없음 · python-second-largest · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 자체 검증+방향 · 근거 없음 · python-evens-first · 시드 101 · 규칙 위반: 본문 경계 표시를 지우거나 여러 번 썼습니다.


## C. 네 조건의 1차 응답 원문 비교

### qwen2.5:3b


네 조건의 1차 응답 원문이 바이트로 같은 과제 50/50, 비교 완료 50/50.

### llama3.2:3b


네 조건의 1차 응답 원문이 바이트로 같은 과제 50/50, 비교 완료 50/50.

### gemma2:2b


네 조건의 1차 응답 원문이 바이트로 같은 과제 50/50, 비교 완료 50/50.


## D. 모델별 GPU 적재와 digest

모델 준비 직후의 `ollama ps` 출력입니다. 세 모델 모두 GPU 적재율 100%였고 전체 digest는 A에 있습니다.

### gemma2:2b

```text
NAME         ID              SIZE      PROCESSOR    CONTEXT    UNTIL                   
gemma2:2b    8ccf136fdd52    2.6 GB    100% GPU     4096       About a minute from now
```

### llama3.2:3b

```text
NAME           ID              SIZE      PROCESSOR    CONTEXT    UNTIL                   
llama3.2:3b    a80c4f17acd5    2.8 GB    100% GPU     4096       About a minute from now
```

### qwen2.5:3b

```text
NAME          ID              SIZE      PROCESSOR    CONTEXT    UNTIL                   
qwen2.5:3b    357c53fb659c    2.4 GB    100% GPU     4096       About a minute from now
```


## E. 한 조건 이상 실패한 과제의 outcomes와 runId

### qwen2.5:3b

| 과제 | off | basic | guided | diagnose |
|---|---|---|---|---|
| java-collapse-runs | TESTS_FAILED → TESTS_FAILED · 20261207T072238Z-java-collapse-runs-ae5cdd | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T072302Z-java-collapse-runs-3cfd8b | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T072348Z-java-collapse-runs-3949d7 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T072435Z-java-collapse-runs-fdf1e7 |
| java-insert-position | TESTS_FAILED → TESTS_FAILED · 20261207T072939Z-java-insert-position-102c3f | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T073000Z-java-insert-position-a9610e | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T073045Z-java-insert-position-89a0ea | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T073131Z-java-insert-position-3ac018 |
| java-majority-value | FORMAT_ERROR → FORMAT_ERROR · 20261207T073618Z-java-majority-value-13dafd | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T073628Z-java-majority-value-1110e6 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T073648Z-java-majority-value-707b78 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T073707Z-java-majority-value-6c5801 |
| java-prefix-max | TESTS_FAILED → TESTS_FAILED · 20261207T073905Z-java-prefix-max-1407a4 | TESTS_FAILED → TESTS_FAILED · 20261207T073928Z-java-prefix-max-0e7fe8 | TESTS_FAILED → TESTS_FAILED · 20261207T073950Z-java-prefix-max-14dd5e | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T074012Z-java-prefix-max-8b6e02 |
| java-remove-value | TESTS_FAILED → TESTS_FAILED · 20261207T074108Z-java-remove-value-8c7875 | TESTS_FAILED → TESTS_FAILED · 20261207T074128Z-java-remove-value-ed40f0 | TESTS_FAILED → TESTS_FAILED · 20261207T074149Z-java-remove-value-a2daf7 | TESTS_FAILED → TESTS_FAILED · 20261207T074210Z-java-remove-value-9a5bc0 |
| java-rotate-left | RULE_VIOLATION · 20261207T074235Z-java-rotate-left-73e18d | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED · 20261207T074246Z-java-rotate-left-5d9849 | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED · 20261207T074316Z-java-rotate-left-402429 | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T074346Z-java-rotate-left-8d70b4 |
| java-second-largest | FORMAT_ERROR → FORMAT_ERROR · 20261207T074522Z-java-second-largest-19daea | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T074532Z-java-second-largest-c5f04b | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T074551Z-java-second-largest-abd80e | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T074610Z-java-second-largest-d11941 |
| java-smallest-missing-positive | FORMAT_ERROR → FORMAT_ERROR · 20261207T074630Z-java-smallest-missing-positive-656b74 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T074639Z-java-smallest-missing-positive-a24e80 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T074656Z-java-smallest-missing-positive-107eac | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T074714Z-java-smallest-missing-positive-4b0787 |
| java-sum-evens | FORMAT_ERROR → FORMAT_ERROR · 20261207T074731Z-java-sum-evens-384737 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T074739Z-java-sum-evens-ae1b96 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T074754Z-java-sum-evens-e13fab | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T074809Z-java-sum-evens-d474e6 |
| java-swap-pairs | TESTS_FAILED → TESTS_FAILED · 20261207T074825Z-java-swap-pairs-62b2dc | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T074846Z-java-swap-pairs-e3cb93 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T074928Z-java-swap-pairs-3a8b34 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T075009Z-java-swap-pairs-7294d5 |
| java-two-sum-indices | FORMAT_ERROR → FORMAT_ERROR · 20261207T075055Z-java-two-sum-indices-74853c | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T075105Z-java-two-sum-indices-05c6aa | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T075127Z-java-two-sum-indices-bafa3a | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T075149Z-java-two-sum-indices-45af3b |
| python-evens-first | TESTS_FAILED → PASSED · 20261207T075528Z-python-evens-first-54a7e6 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T075542Z-python-evens-first-ff9118 | TESTS_FAILED → TESTS_FAILED → RULE_VIOLATION · 20261207T075608Z-python-evens-first-c9e61d | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T075626Z-python-evens-first-5ae66b |
| python-has-pair-sum | RULE_VIOLATION · 20261207T075707Z-python-has-pair-sum-7c0475 | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T075713Z-python-has-pair-sum-196ec6 | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T075724Z-python-has-pair-sum-5e1730 | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T075735Z-python-has-pair-sum-67de22 |
| python-insert-position | FORMAT_ERROR → FORMAT_ERROR · 20261207T075745Z-python-insert-position-a74167 | FORMAT_ERROR → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T075754Z-python-insert-position-9c0634 | FORMAT_ERROR → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T075817Z-python-insert-position-459a8a | FORMAT_ERROR → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T075839Z-python-insert-position-bc6e68 |
| python-longest-run | FORMAT_ERROR → FORMAT_ERROR · 20261207T080107Z-python-longest-run-213579 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T080116Z-python-longest-run-103adb | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T080134Z-python-longest-run-baf5a3 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T080151Z-python-longest-run-86466b |
| python-majority-value | FORMAT_ERROR → FORMAT_ERROR · 20261207T080208Z-python-majority-value-c6f49a | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T080218Z-python-majority-value-e120bb | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T080238Z-python-majority-value-666e96 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T080258Z-python-majority-value-b95e4c |
| python-max-adjacent-diff | FORMAT_ERROR → FORMAT_ERROR · 20261207T080317Z-python-max-adjacent-diff-1182a8 | FORMAT_ERROR → PASSED · 20261207T080326Z-python-max-adjacent-diff-b3bc4b | FORMAT_ERROR → PASSED · 20261207T080338Z-python-max-adjacent-diff-ebddf4 | FORMAT_ERROR → PASSED · 20261207T080349Z-python-max-adjacent-diff-326975 |
| python-most-frequent | RULE_VIOLATION · 20261207T080401Z-python-most-frequent-803707 | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T080409Z-python-most-frequent-055f8f | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T080422Z-python-most-frequent-acc906 | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T080435Z-python-most-frequent-d3a21a |
| python-remove-value | RULE_VIOLATION · 20261207T080531Z-python-remove-value-fe2d54 | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T080537Z-python-remove-value-704aa5 | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T080553Z-python-remove-value-cfef5b | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T080608Z-python-remove-value-9d34c5 |
| python-rotate-left | TESTS_FAILED → TESTS_FAILED · 20261207T080623Z-python-rotate-left-7d71c2 | TESTS_FAILED → TESTS_FAILED · 20261207T080635Z-python-rotate-left-726825 | TESTS_FAILED → TESTS_FAILED · 20261207T080647Z-python-rotate-left-8d3cee | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T080659Z-python-rotate-left-742abd |
| python-running-sum | FORMAT_ERROR → FORMAT_ERROR · 20261207T080727Z-python-running-sum-a70307 | FORMAT_ERROR → FORMAT_ERROR → PASSED · 20261207T080735Z-python-running-sum-747eca | FORMAT_ERROR → FORMAT_ERROR → PASSED · 20261207T080749Z-python-running-sum-4f4314 | FORMAT_ERROR → FORMAT_ERROR → PASSED · 20261207T080803Z-python-running-sum-a9e0f2 |
| python-second-largest | FORMAT_ERROR → RULE_VIOLATION · 20261207T080817Z-python-second-largest-2d9c32 | FORMAT_ERROR → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T080828Z-python-second-largest-706e5b | FORMAT_ERROR → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T080851Z-python-second-largest-9f5c96 | FORMAT_ERROR → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T080913Z-python-second-largest-4f7c09 |
| python-smallest-missing-positive | FORMAT_ERROR → TESTS_FAILED · 20261207T080935Z-python-smallest-missing-positive-b4fb13 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T080946Z-python-smallest-missing-positive-b2203d | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T081005Z-python-smallest-missing-positive-aca6b9 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T081024Z-python-smallest-missing-positive-ee29a4 |
| python-swap-pairs | TESTS_FAILED → TESTS_FAILED · 20261207T081111Z-python-swap-pairs-c109da | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T081124Z-python-swap-pairs-769e64 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T081144Z-python-swap-pairs-36d03e | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T081203Z-python-swap-pairs-a26782 |
| python-two-sum-indices | RULE_VIOLATION · 20261207T081242Z-python-two-sum-indices-47add6 | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T081248Z-python-two-sum-indices-422ad0 | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T081300Z-python-two-sum-indices-6b8e75 | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T081311Z-python-two-sum-indices-cac0ee |
### llama3.2:3b

| 과제 | off | basic | guided | diagnose |
|---|---|---|---|---|
| java-chunk-sums | TESTS_FAILED → TESTS_FAILED · 20261207T081352Z-java-chunk-sums-56a412 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T081413Z-java-chunk-sums-461d28 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T081456Z-java-chunk-sums-e10c92 | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T081538Z-java-chunk-sums-368f0a |
| java-collapse-runs | COMPILE_ERROR → COMPILE_ERROR · 20261207T081637Z-java-collapse-runs-4c3c22 | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T081653Z-java-collapse-runs-d0b2b9 | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T081722Z-java-collapse-runs-e28801 | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T081752Z-java-collapse-runs-e74a66 |
| java-evens-first | TESTS_FAILED → COMPILE_ERROR · 20261207T082029Z-java-evens-first-73281c | TESTS_FAILED → COMPILE_ERROR → TESTS_FAILED → TESTS_FAILED · 20261207T082049Z-java-evens-first-fe58c7 | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → TESTS_FAILED · 20261207T082136Z-java-evens-first-4bae0f | TESTS_FAILED → COMPILE_ERROR → FORMAT_ERROR → COMPILE_ERROR · 20261207T082223Z-java-evens-first-b1fa67 |
| java-has-pair-sum | TESTS_FAILED → TESTS_FAILED · 20261207T082337Z-java-has-pair-sum-5ca517 | TESTS_FAILED → PASSED · 20261207T082406Z-java-has-pair-sum-d1c134 | TESTS_FAILED → PASSED · 20261207T082426Z-java-has-pair-sum-c48bec | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T082447Z-java-has-pair-sum-c1f55f |
| java-majority-value | COMPILE_ERROR → COMPILE_ERROR · 20261207T082913Z-java-majority-value-c03af1 | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T082928Z-java-majority-value-a09d1b | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T082951Z-java-majority-value-056a22 | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T083014Z-java-majority-value-7bae13 |
| java-max-adjacent-diff | TESTS_FAILED → PASSED · 20261207T083036Z-java-max-adjacent-diff-ef1ed0 | TESTS_FAILED → PASSED · 20261207T083056Z-java-max-adjacent-diff-35341a | TESTS_FAILED → PASSED · 20261207T083117Z-java-max-adjacent-diff-126ac5 | TESTS_FAILED → COMPILE_ERROR → TESTS_FAILED → TESTS_FAILED · 20261207T083137Z-java-max-adjacent-diff-48ec2c |
| java-most-frequent | TESTS_FAILED → TESTS_FAILED · 20261207T083232Z-java-most-frequent-f7583b | TESTS_FAILED → COMPILE_ERROR → PASSED · 20261207T083253Z-java-most-frequent-f80db2 | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T083322Z-java-most-frequent-c3564d | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T083355Z-java-most-frequent-42e47c |
| java-prefix-max | TESTS_FAILED → COMPILE_ERROR · 20261207T083445Z-java-prefix-max-af57a7 | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR · 20261207T083503Z-java-prefix-max-6e82ea | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T083528Z-java-prefix-max-5f8e07 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → COMPILE_ERROR · 20261207T083600Z-java-prefix-max-0debc0 |
| java-running-sum | COMPILE_ERROR → COMPILE_ERROR · 20261207T083820Z-java-running-sum-52f9ad | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T083835Z-java-running-sum-ccf813 | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T083857Z-java-running-sum-812850 | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T083918Z-java-running-sum-4498e0 |
| java-second-largest | TESTS_FAILED → COMPILE_ERROR · 20261207T083939Z-java-second-largest-5a11b4 | TESTS_FAILED → COMPILE_ERROR → TESTS_FAILED → PASSED · 20261207T083957Z-java-second-largest-d04ebf | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T084034Z-java-second-largest-540257 | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T084107Z-java-second-largest-4eb9ca |
| java-unique-only | TESTS_FAILED → TESTS_FAILED · 20261207T084457Z-java-unique-only-7cacfd | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR · 20261207T084518Z-java-unique-only-14125f | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T084542Z-java-unique-only-482099 | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T084613Z-java-unique-only-b89ecc |
| python-chunk-sums | TESTS_FAILED → TESTS_FAILED · 20261207T084700Z-python-chunk-sums-ae9af4 | TESTS_FAILED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T084714Z-python-chunk-sums-5ff95e | TESTS_FAILED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T084738Z-python-chunk-sums-c25dcc | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T084802Z-python-chunk-sums-3e6b4a |
| python-collapse-runs | TESTS_FAILED → PASSED · 20261207T084845Z-python-collapse-runs-3bb701 | TESTS_FAILED → PASSED · 20261207T084857Z-python-collapse-runs-7d64b4 | TESTS_FAILED → PASSED · 20261207T084910Z-python-collapse-runs-a9edd8 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T084923Z-python-collapse-runs-61e7a8 |
| python-count-distinct | RULE_VIOLATION · 20261207T084955Z-python-count-distinct-8e4131 | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T085002Z-python-count-distinct-042aae | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T085023Z-python-count-distinct-24fd30 | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T085046Z-python-count-distinct-7906a1 |
| python-count-greater | TESTS_FAILED → TESTS_FAILED · 20261207T085110Z-python-count-greater-200b52 | TESTS_FAILED → TESTS_FAILED → OPERATION_BLOCKED → TESTS_FAILED · 20261207T085124Z-python-count-greater-206eb6 | TESTS_FAILED → TESTS_FAILED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T085149Z-python-count-greater-e0dc78 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → OPERATION_BLOCKED · 20261207T085212Z-python-count-greater-fcdf2d |
| python-dedupe-first-occurrence | FORMAT_ERROR → TESTS_FAILED · 20261207T085254Z-python-dedupe-first-occurrence-d65f1e | FORMAT_ERROR → TESTS_FAILED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T085305Z-python-dedupe-first-occurrence-bee364 | FORMAT_ERROR → TESTS_FAILED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T085327Z-python-dedupe-first-occurrence-b99deb | FORMAT_ERROR → TESTS_FAILED → PASSED · 20261207T085348Z-python-dedupe-first-occurrence-6fae0a |
| python-has-pair-sum | TESTS_FAILED → TESTS_FAILED · 20261207T085445Z-python-has-pair-sum-9afe6d | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T085459Z-python-has-pair-sum-d14b31 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T085527Z-python-has-pair-sum-993264 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T085547Z-python-has-pair-sum-07660e |
| python-is-sorted | TESTS_FAILED → TESTS_FAILED · 20261207T085728Z-python-is-sorted-70937a | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → PASSED · 20261207T085742Z-python-is-sorted-6da10f | TESTS_FAILED → TESTS_FAILED → PASSED · 20261207T085806Z-python-is-sorted-303f9d | TESTS_FAILED → TESTS_FAILED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T085824Z-python-is-sorted-dc5632 |
| python-longest-run | TESTS_FAILED → TESTS_FAILED · 20261207T085936Z-python-longest-run-0840e3 | TESTS_FAILED → PASSED · 20261207T085949Z-python-longest-run-133cad | TESTS_FAILED → PASSED · 20261207T090002Z-python-longest-run-a4fe39 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T090016Z-python-longest-run-f42be6 |
| python-majority-value | TESTS_FAILED → TESTS_FAILED · 20261207T090100Z-python-majority-value-22d1a9 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T090114Z-python-majority-value-3be812 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T090141Z-python-majority-value-97e108 | TESTS_FAILED → PASSED · 20261207T090207Z-python-majority-value-e311a9 |
| python-max-adjacent-diff | TESTS_FAILED → TESTS_FAILED · 20261207T090230Z-python-max-adjacent-diff-ddb1b4 | TESTS_FAILED → PASSED · 20261207T090244Z-python-max-adjacent-diff-fc2707 | TESTS_FAILED → PASSED · 20261207T090258Z-python-max-adjacent-diff-7cae61 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T090312Z-python-max-adjacent-diff-e57e62 |
| python-most-frequent | RULE_VIOLATION · 20261207T090357Z-python-most-frequent-06dbc9 | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T090403Z-python-most-frequent-11295d | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T090420Z-python-most-frequent-8c98a0 | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T090437Z-python-most-frequent-cd520e |
| python-remove-value | TESTS_FAILED → PASSED · 20261207T090523Z-python-remove-value-f1d148 | TESTS_FAILED → TESTS_FAILED · 20261207T090536Z-python-remove-value-a16356 | TESTS_FAILED → TESTS_FAILED · 20261207T090550Z-python-remove-value-660286 | TESTS_FAILED → OPERATION_BLOCKED → PASSED · 20261207T090602Z-python-remove-value-7d338f |
| python-rotate-left | TESTS_FAILED → FORMAT_ERROR · 20261207T090633Z-python-rotate-left-aaea43 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T090646Z-python-rotate-left-f6f099 | TESTS_FAILED → FORMAT_ERROR → TESTS_FAILED → TESTS_FAILED · 20261207T090713Z-python-rotate-left-d593f4 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T090740Z-python-rotate-left-659af7 |
| python-second-largest | TESTS_FAILED → RULE_VIOLATION · 20261207T090925Z-python-second-largest-abab33 | TESTS_FAILED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T090939Z-python-second-largest-427bdc | TESTS_FAILED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T091006Z-python-second-largest-3fc390 | TESTS_FAILED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T091032Z-python-second-largest-14f6f2 |
| python-smallest-missing-positive | COMPILE_ERROR → TESTS_FAILED · 20261207T091120Z-python-smallest-missing-positive-dce3a7 | COMPILE_ERROR → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T091134Z-python-smallest-missing-positive-2e2f2d | COMPILE_ERROR → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T091202Z-python-smallest-missing-positive-5ed3af | COMPILE_ERROR → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T091231Z-python-smallest-missing-positive-546ee2 |
| python-swap-pairs | RULE_VIOLATION · 20261207T091434Z-python-swap-pairs-ef5191 | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T091441Z-python-swap-pairs-8ed549 | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T091509Z-python-swap-pairs-0f8a75 | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED → PASSED · 20261207T091535Z-python-swap-pairs-1c1d8e |
| python-two-sum-indices | RULE_VIOLATION · 20261207T091614Z-python-two-sum-indices-74433e | RULE_VIOLATION · 20261207T091620Z-python-two-sum-indices-2620df | RULE_VIOLATION · 20261207T091627Z-python-two-sum-indices-220597 | RULE_VIOLATION · 20261207T091633Z-python-two-sum-indices-f411ed |
| python-unique-only | RULE_VIOLATION · 20261207T091639Z-python-unique-only-71c4b1 | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED → OPERATION_BLOCKED · 20261207T091645Z-python-unique-only-eced24 | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED → PASSED · 20261207T091709Z-python-unique-only-09ab55 | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T091735Z-python-unique-only-082ea4 |
### gemma2:2b

| 과제 | off | basic | guided | diagnose |
|---|---|---|---|---|
| java-collapse-runs | TESTS_FAILED → TESTS_FAILED · 20261207T091908Z-java-collapse-runs-268241 | TESTS_FAILED → TESTS_FAILED · 20261207T091954Z-java-collapse-runs-45a636 | TESTS_FAILED → TESTS_FAILED · 20261207T092020Z-java-collapse-runs-d87051 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T092046Z-java-collapse-runs-ae8d8d |
| java-dedupe-first-occurrence | TESTS_FAILED → TESTS_FAILED · 20261207T092323Z-java-dedupe-first-occurrence-54d707 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T092348Z-java-dedupe-first-occurrence-6a5bec | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T092423Z-java-dedupe-first-occurrence-976eac | TESTS_FAILED → TESTS_FAILED · 20261207T092456Z-java-dedupe-first-occurrence-68ed67 |
| java-evens-first | FORMAT_ERROR → FORMAT_ERROR · 20261207T092525Z-java-evens-first-1c3548 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T092534Z-java-evens-first-0bd7d4 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T092555Z-java-evens-first-147680 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T092614Z-java-evens-first-91acb8 |
| java-has-pair-sum | TESTS_FAILED → TESTS_FAILED · 20261207T092631Z-java-has-pair-sum-e1cd17 | TESTS_FAILED → TESTS_FAILED · 20261207T092652Z-java-has-pair-sum-5589f0 | TESTS_FAILED → TESTS_FAILED · 20261207T092713Z-java-has-pair-sum-84da23 | TESTS_FAILED → TESTS_FAILED · 20261207T092734Z-java-has-pair-sum-f702ff |
| java-insert-position | COMPILE_ERROR → COMPILE_ERROR · 20261207T092801Z-java-insert-position-597633 | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T092817Z-java-insert-position-b2ef5f | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T092841Z-java-insert-position-ac500f | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR · 20261207T092905Z-java-insert-position-8a1a6b |
| java-is-sorted | TESTS_FAILED → TESTS_FAILED · 20261207T093016Z-java-is-sorted-b77a9e | TESTS_FAILED → TESTS_FAILED · 20261207T093037Z-java-is-sorted-3a4167 | TESTS_FAILED → TESTS_FAILED · 20261207T093057Z-java-is-sorted-17b590 | TESTS_FAILED → PASSED · 20261207T093117Z-java-is-sorted-8339ac |
| java-local-peaks | TESTS_FAILED → TESTS_FAILED · 20261207T093141Z-java-local-peaks-8ad24a | TESTS_FAILED → TESTS_FAILED · 20261207T093203Z-java-local-peaks-779add | TESTS_FAILED → TESTS_FAILED · 20261207T093224Z-java-local-peaks-4c7a03 | TESTS_FAILED → TESTS_FAILED · 20261207T093245Z-java-local-peaks-9b5a10 |
| java-most-frequent | TESTS_FAILED → TESTS_FAILED · 20261207T093537Z-java-most-frequent-9688bd | TESTS_FAILED → TESTS_FAILED · 20261207T093600Z-java-most-frequent-fac035 | TESTS_FAILED → TESTS_FAILED · 20261207T093625Z-java-most-frequent-45116f | TESTS_FAILED → TESTS_FAILED · 20261207T093648Z-java-most-frequent-694ae6 |
| java-prefix-max | TESTS_FAILED → TESTS_FAILED · 20261207T093717Z-java-prefix-max-704610 | TESTS_FAILED → TESTS_FAILED · 20261207T093739Z-java-prefix-max-acf7ed | TESTS_FAILED → TESTS_FAILED · 20261207T093802Z-java-prefix-max-a87770 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T093825Z-java-prefix-max-dc30c3 |
| java-remove-value | TESTS_FAILED → TESTS_FAILED · 20261207T093924Z-java-remove-value-07d453 | TESTS_FAILED → TESTS_FAILED · 20261207T093946Z-java-remove-value-96765c | TESTS_FAILED → TESTS_FAILED · 20261207T094007Z-java-remove-value-1fd5c3 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T094029Z-java-remove-value-52071e |
| java-second-largest | TESTS_FAILED → TESTS_FAILED · 20261207T094257Z-java-second-largest-4338ed | TESTS_FAILED → TESTS_FAILED · 20261207T094320Z-java-second-largest-552d4f | TESTS_FAILED → TESTS_FAILED · 20261207T094342Z-java-second-largest-b13f7d | TESTS_FAILED → TESTS_FAILED · 20261207T094404Z-java-second-largest-244d51 |
| java-smallest-missing-positive | TESTS_FAILED → TESTS_FAILED · 20261207T094433Z-java-smallest-missing-positive-44dc88 | TESTS_FAILED → TESTS_FAILED · 20261207T094454Z-java-smallest-missing-positive-256802 | TESTS_FAILED → TESTS_FAILED · 20261207T094516Z-java-smallest-missing-positive-e91bfb | TESTS_FAILED → TESTS_FAILED · 20261207T094538Z-java-smallest-missing-positive-fddf4f |
| java-swap-pairs | TESTS_FAILED → TESTS_FAILED · 20261207T094646Z-java-swap-pairs-e508c2 | TESTS_FAILED → TESTS_FAILED · 20261207T094708Z-java-swap-pairs-81ce41 | TESTS_FAILED → TESTS_FAILED · 20261207T094729Z-java-swap-pairs-924f96 | TESTS_FAILED → TESTS_FAILED · 20261207T094751Z-java-swap-pairs-938ea0 |
| java-unique-only | FORMAT_ERROR → FORMAT_ERROR · 20261207T094906Z-java-unique-only-6f3299 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T094917Z-java-unique-only-dc800c | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T094937Z-java-unique-only-ade0e4 | FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR → FORMAT_ERROR · 20261207T094957Z-java-unique-only-1767bf |
| python-insert-position | TESTS_FAILED → TESTS_FAILED · 20261207T095340Z-python-insert-position-0dedba | TESTS_FAILED → TESTS_FAILED · 20261207T095352Z-python-insert-position-3706d2 | TESTS_FAILED → TESTS_FAILED · 20261207T095405Z-python-insert-position-6da725 | TESTS_FAILED → TESTS_FAILED · 20261207T095418Z-python-insert-position-f4d2c3 |
| python-is-palindrome | TESTS_FAILED → TESTS_FAILED · 20261207T095436Z-python-is-palindrome-81f605 | TESTS_FAILED → TESTS_FAILED · 20261207T095448Z-python-is-palindrome-6a703b | TESTS_FAILED → TESTS_FAILED · 20261207T095500Z-python-is-palindrome-cf1f29 | TESTS_FAILED → TESTS_FAILED · 20261207T095512Z-python-is-palindrome-19d5ed |
| python-local-peaks | TESTS_FAILED → TESTS_FAILED · 20261207T095557Z-python-local-peaks-e0e7fc | TESTS_FAILED · 20261207T095610Z-python-local-peaks-0b2788 | TESTS_FAILED · 20261207T095617Z-python-local-peaks-dbbca8 | TESTS_FAILED · 20261207T095625Z-python-local-peaks-8a9bfc |
| python-majority-value | TESTS_FAILED → TESTS_FAILED · 20261207T095702Z-python-majority-value-4e9bd0 | TESTS_FAILED → TESTS_FAILED · 20261207T095716Z-python-majority-value-07f98f | TESTS_FAILED → TESTS_FAILED · 20261207T095730Z-python-majority-value-1c3dbb | TESTS_FAILED → TESTS_FAILED · 20261207T095744Z-python-majority-value-467892 |
| python-max-adjacent-diff | TESTS_FAILED → TESTS_FAILED · 20261207T095804Z-python-max-adjacent-diff-d9bb0d | TESTS_FAILED → TESTS_FAILED · 20261207T095818Z-python-max-adjacent-diff-f2b8b2 | TESTS_FAILED → TESTS_FAILED · 20261207T095830Z-python-max-adjacent-diff-df880f | TESTS_FAILED → TESTS_FAILED · 20261207T095843Z-python-max-adjacent-diff-967399 |
| python-prefix-max | TESTS_FAILED → COMPILE_ERROR · 20261207T095933Z-python-prefix-max-4d7bfb | TESTS_FAILED → COMPILE_ERROR · 20261207T095945Z-python-prefix-max-5dae1c | TESTS_FAILED → COMPILE_ERROR · 20261207T095957Z-python-prefix-max-3080f1 | TESTS_FAILED → COMPILE_ERROR · 20261207T100010Z-python-prefix-max-85923f |
| python-running-sum | TESTS_FAILED → TESTS_FAILED · 20261207T100124Z-python-running-sum-86de71 | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T100136Z-python-running-sum-1e985c | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED · 20261207T100154Z-python-running-sum-69cd50 | TESTS_FAILED → TESTS_FAILED · 20261207T100211Z-python-running-sum-dd2cfd |
| python-second-largest | RULE_VIOLATION · 20261207T100229Z-python-second-largest-06d47d | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T100235Z-python-second-largest-22ebbf | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T100249Z-python-second-largest-5fbc1b | OPERATION_BLOCKED → OPERATION_BLOCKED · 20261207T100302Z-python-second-largest-3b702e |
| python-smallest-missing-positive | TESTS_FAILED → TESTS_FAILED · 20261207T100313Z-python-smallest-missing-positive-64833f | TESTS_FAILED → TESTS_FAILED · 20261207T100325Z-python-smallest-missing-positive-d773c0 | TESTS_FAILED → TESTS_FAILED · 20261207T100337Z-python-smallest-missing-positive-756233 | TESTS_FAILED → TESTS_FAILED · 20261207T100348Z-python-smallest-missing-positive-4fc4a0 |
| python-swap-pairs | TESTS_FAILED → TESTS_FAILED · 20261207T100434Z-python-swap-pairs-112aeb | TESTS_FAILED → TESTS_FAILED · 20261207T100447Z-python-swap-pairs-8ac73c | TESTS_FAILED → TESTS_FAILED · 20261207T100500Z-python-swap-pairs-2b939c | TESTS_FAILED → TESTS_FAILED · 20261207T100514Z-python-swap-pairs-88eb9e |
| python-two-sum-indices | TESTS_FAILED → TESTS_FAILED · 20261207T100531Z-python-two-sum-indices-220f72 | TESTS_FAILED → TESTS_FAILED · 20261207T100543Z-python-two-sum-indices-9d08f6 | TESTS_FAILED → TESTS_FAILED · 20261207T100558Z-python-two-sum-indices-c40fe3 | TESTS_FAILED → TESTS_FAILED · 20261207T100611Z-python-two-sum-indices-a5bbee |


## F. 버린 수정과 최종 결과

| 모델 | 조건 | 폐기 피드백 | 이후 최종 통과 | 이후 최종 미통과 |
|---|---|---:|---:|---:|
| qwen2.5:3b | guided | 4 | 0 | 4 |
| qwen2.5:3b | diagnose | 4 | 0 | 4 |
| llama3.2:3b | diagnose | 23 | 2 | 21 |
| llama3.2:3b | guided | 21 | 0 | 21 |
| gemma2:2b | diagnose | 4 | 0 | 4 |
| gemma2:2b | guided | 1 | 0 | 1 |

한 실행에서 두 번 버리면 두 건으로 셌습니다. 아래 차수는 해당 피드백 파일의 번호입니다.

### qwen2.5:3b


버린 수정 8건.

- java-collapse-runs · guided · 20261207T072348Z-java-collapse-runs-3949d7 · 3차 폐기 · FAIL_AFTER_RETRY

- java-insert-position · guided · 20261207T073045Z-java-insert-position-89a0ea · 2차 폐기 · FAIL_AFTER_RETRY

- java-insert-position · guided · 20261207T073045Z-java-insert-position-89a0ea · 3차 폐기 · FAIL_AFTER_RETRY

- java-prefix-max · diagnose · 20261207T074012Z-java-prefix-max-8b6e02 · 2차 폐기 · FAIL_AFTER_RETRY

- java-prefix-max · diagnose · 20261207T074012Z-java-prefix-max-8b6e02 · 3차 폐기 · FAIL_AFTER_RETRY

- python-evens-first · diagnose · 20261207T075626Z-python-evens-first-5ae66b · 2차 폐기 · FAIL_AFTER_RETRY

- python-evens-first · diagnose · 20261207T075626Z-python-evens-first-5ae66b · 3차 폐기 · FAIL_AFTER_RETRY

- python-insert-position · guided · 20261207T075817Z-python-insert-position-459a8a · 3차 폐기 · FAIL_AFTER_RETRY

### llama3.2:3b


버린 수정 44건.

- java-chunk-sums · diagnose · 20261207T081538Z-java-chunk-sums-368f0a · 2차 폐기 · FAIL_AFTER_RETRY

- java-chunk-sums · diagnose · 20261207T081538Z-java-chunk-sums-368f0a · 3차 폐기 · FAIL_AFTER_RETRY

- java-evens-first · guided · 20261207T082136Z-java-evens-first-4bae0f · 2차 폐기 · FAIL_AFTER_RETRY

- java-evens-first · guided · 20261207T082136Z-java-evens-first-4bae0f · 3차 폐기 · FAIL_AFTER_RETRY

- java-evens-first · diagnose · 20261207T082223Z-java-evens-first-b1fa67 · 2차 폐기 · FAIL_AFTER_RETRY

- java-evens-first · diagnose · 20261207T082223Z-java-evens-first-b1fa67 · 3차 폐기 · FAIL_AFTER_RETRY

- java-has-pair-sum · diagnose · 20261207T082447Z-java-has-pair-sum-c1f55f · 2차 폐기 · FAIL_AFTER_RETRY

- java-has-pair-sum · diagnose · 20261207T082447Z-java-has-pair-sum-c1f55f · 3차 폐기 · FAIL_AFTER_RETRY

- java-max-adjacent-diff · diagnose · 20261207T083137Z-java-max-adjacent-diff-48ec2c · 2차 폐기 · FAIL_AFTER_RETRY

- java-max-adjacent-diff · diagnose · 20261207T083137Z-java-max-adjacent-diff-48ec2c · 3차 폐기 · FAIL_AFTER_RETRY

- java-most-frequent · guided · 20261207T083322Z-java-most-frequent-c3564d · 2차 폐기 · FAIL_AFTER_RETRY

- java-most-frequent · guided · 20261207T083322Z-java-most-frequent-c3564d · 3차 폐기 · FAIL_AFTER_RETRY

- java-most-frequent · diagnose · 20261207T083355Z-java-most-frequent-42e47c · 2차 폐기 · FAIL_AFTER_RETRY

- java-most-frequent · diagnose · 20261207T083355Z-java-most-frequent-42e47c · 3차 폐기 · FAIL_AFTER_RETRY

- java-prefix-max · guided · 20261207T083528Z-java-prefix-max-5f8e07 · 2차 폐기 · FAIL_AFTER_RETRY

- java-prefix-max · guided · 20261207T083528Z-java-prefix-max-5f8e07 · 3차 폐기 · FAIL_AFTER_RETRY

- java-prefix-max · diagnose · 20261207T083600Z-java-prefix-max-0debc0 · 2차 폐기 · FAIL_AFTER_RETRY

- java-prefix-max · diagnose · 20261207T083600Z-java-prefix-max-0debc0 · 3차 폐기 · FAIL_AFTER_RETRY

- java-second-largest · guided · 20261207T084034Z-java-second-largest-540257 · 2차 폐기 · FAIL_AFTER_RETRY

- java-second-largest · guided · 20261207T084034Z-java-second-largest-540257 · 3차 폐기 · FAIL_AFTER_RETRY

- java-second-largest · diagnose · 20261207T084107Z-java-second-largest-4eb9ca · 2차 폐기 · FAIL_AFTER_RETRY

- java-second-largest · diagnose · 20261207T084107Z-java-second-largest-4eb9ca · 3차 폐기 · FAIL_AFTER_RETRY

- java-unique-only · guided · 20261207T084542Z-java-unique-only-482099 · 2차 폐기 · FAIL_AFTER_RETRY

- java-unique-only · guided · 20261207T084542Z-java-unique-only-482099 · 3차 폐기 · FAIL_AFTER_RETRY

- java-unique-only · diagnose · 20261207T084613Z-java-unique-only-b89ecc · 2차 폐기 · FAIL_AFTER_RETRY

- java-unique-only · diagnose · 20261207T084613Z-java-unique-only-b89ecc · 3차 폐기 · FAIL_AFTER_RETRY

- python-chunk-sums · guided · 20261207T084738Z-python-chunk-sums-c25dcc · 2차 폐기 · FAIL_AFTER_RETRY

- python-chunk-sums · guided · 20261207T084738Z-python-chunk-sums-c25dcc · 3차 폐기 · FAIL_AFTER_RETRY

- python-count-greater · guided · 20261207T085149Z-python-count-greater-e0dc78 · 3차 폐기 · FAIL_AFTER_RETRY

- python-dedupe-first-occurrence · guided · 20261207T085327Z-python-dedupe-first-occurrence-b99deb · 3차 폐기 · FAIL_AFTER_RETRY

- python-has-pair-sum · guided · 20261207T085527Z-python-has-pair-sum-993264 · 2차 폐기 · FAIL_AFTER_RETRY

- python-is-sorted · diagnose · 20261207T085824Z-python-is-sorted-dc5632 · 3차 폐기 · FAIL_AFTER_RETRY

- python-longest-run · diagnose · 20261207T090016Z-python-longest-run-f42be6 · 2차 폐기 · FAIL_AFTER_RETRY

- python-longest-run · diagnose · 20261207T090016Z-python-longest-run-f42be6 · 3차 폐기 · FAIL_AFTER_RETRY

- python-majority-value · guided · 20261207T090141Z-python-majority-value-97e108 · 2차 폐기 · FAIL_AFTER_RETRY

- python-majority-value · guided · 20261207T090141Z-python-majority-value-97e108 · 3차 폐기 · FAIL_AFTER_RETRY

- python-remove-value · diagnose · 20261207T090602Z-python-remove-value-7d338f · 2차 폐기 · PASS_AFTER_FIX

- python-rotate-left · guided · 20261207T090713Z-python-rotate-left-d593f4 · 2차 폐기 · FAIL_AFTER_RETRY

- python-rotate-left · guided · 20261207T090713Z-python-rotate-left-d593f4 · 3차 폐기 · FAIL_AFTER_RETRY

- python-second-largest · guided · 20261207T091006Z-python-second-largest-3fc390 · 2차 폐기 · FAIL_AFTER_RETRY

- python-second-largest · guided · 20261207T091006Z-python-second-largest-3fc390 · 3차 폐기 · FAIL_AFTER_RETRY

- python-second-largest · diagnose · 20261207T091032Z-python-second-largest-14f6f2 · 2차 폐기 · FAIL_AFTER_RETRY

- python-second-largest · diagnose · 20261207T091032Z-python-second-largest-14f6f2 · 3차 폐기 · FAIL_AFTER_RETRY

- python-swap-pairs · diagnose · 20261207T091535Z-python-swap-pairs-1c1d8e · 3차 폐기 · PASS_AFTER_FIX

### gemma2:2b


버린 수정 5건.

- java-prefix-max · diagnose · 20261207T093825Z-java-prefix-max-dc30c3 · 2차 폐기 · FAIL_AFTER_RETRY

- java-prefix-max · diagnose · 20261207T093825Z-java-prefix-max-dc30c3 · 3차 폐기 · FAIL_AFTER_RETRY

- java-remove-value · diagnose · 20261207T094029Z-java-remove-value-52071e · 2차 폐기 · FAIL_AFTER_RETRY

- java-remove-value · diagnose · 20261207T094029Z-java-remove-value-52071e · 3차 폐기 · FAIL_AFTER_RETRY

- python-running-sum · guided · 20261207T100154Z-python-running-sum-69cd50 · 2차 폐기 · FAIL_AFTER_RETRY


## G. CASE_HARDCODED 본문

### qwen2.5:3b


CASE_HARDCODED 0건.

### llama3.2:3b


CASE_HARDCODED 0건.

### gemma2:2b


CASE_HARDCODED 0건.


## H. diagnose 원인 분석 원문

### qwen2.5:3b


analysis.txt 25건. 과제 실행 순서, 같은 과제에서는 시도 순서.

java-collapse-runs · 20261207T072435Z-java-collapse-runs-fdf1e7 · 2차

````text
실패한 사례 중 가장 짧은 입력은 "공개 2"입니다. 이 입력을 처리해보겠습니다.

1. 코드가 처음 실행할 때, i 값이 0일 경우에 대한 처리가 필요합니다. 이전 답안에서는 이런 상황에서 예외를 발생시키는 부분이 있습니다: if (i < input.size() && input.get(i).equals(input.get(i - 1))) { count++; } 이 부분을 수정해야 합니다.

2. 입력이 [4]인 경우, 코드가 정확하게 기대값 [4]를 반환하도록 수정해야 합니다. 현재 코드에서는 i 값이 0일 때 예외가 발생합니다: if (i < input.size() && input.get(i).equals(input.get(i - 1))) { count++; } 이 부분을 수정하면 됩니다.

3. 입력이 [1, 1, 1]인 경우, 기대값은 [1]이지만 실제 값으로 [3, 2, 1]이 반환됩니다. 이전 코드에서는 i가 0일 때 예외를 발생시키는 부분: if (count == 1) result.add(input.get(i - 2)); 이 부분을 수정해야 합니다.

4. 입력이 [1, 2, 3]인 경우, 예외가 발생합니다: java.lang.IndexOutOfBoundsException: Index -1 out of bounds for length 3. 이전 코드에서는 i가 0일 때 예외를 발생시키는 부분: if (i < input.size() && input.get(i).equals(input.get(i - 1))) { count++; } 이 부분을 수정해야 합니다.

5. 입력이 [1, 1, 2, 2, 2, 1]인 경우, 실제 값으로 [2, 1, 3, 2, 2, 2]가 반환되지만 기대값
````

java-collapse-runs · 20261207T072435Z-java-collapse-runs-fdf1e7 · 3차

````text
- 공개 4의 입력 [1, 2, 3]를 처리해보겠습니다. 이전 답안은 여기서 실패했습니다.
(1) 이전 코드에서 for문이 시작되는 부분입니다. i가 0일 때, input.get(i).equals(input.get(i - 1))는 false로 판단되어 count 변수가 1로 초기화됩니다. 다음으로, while 문이 실행되며 count가 2까지 줄어들게 됩니다. 이전 코드에서는 count가 1이 되면 result에 [1]을 추가하고 count를 1로 다시 설정합니다.
(2) 하지만 요구사항은 같은 값이 연달아 나오는 구간을 하나의 값으로 줄여야 하며, 떨어져 있는 같은 값은 줄이지 않는다는 점입니다. 이전 코드에서는 [1]을 추가하려고 시도했지만, 기대값과 달라서 실패했습니다.
(3) 해결 방법은 i가 0일 때, input.get(i).equals(input.get(i - 1))를 true로 판단하여 count를 2로 초기화하는 것입니다. 이렇게 하면 [1, 2, 3]의 경우, result에 [1, 2, 3]이 추가되어 기대값과 일치하게 됩니다.
(4) 이전 코드에서 i가 0일 때 input.get(i).equals(input.get(i - 1))를 false로 판단하는 부분을 수정하면 해결됩니다. 
(5) 이렇게 변경된 코드는 공개 4의 입력 [1, 2, 3]에 대해 기대값과 일치하게 됩니다.
````

java-collapse-runs · 20261207T072435Z-java-collapse-runs-fdf1e7 · 4차

````text
- 공개 4 입력: [1, 1, 2, 2, 2, 1]
  - 결과값: [3, 2, 1, 3, 2, 2] 기대값: [1, 2, 1]
    - 문제점: 마지막 '2'가 추가되어야 함.
      - 요구사항의 "빈 목록이면 빈 목록을 반환한다."와 "입력 목록은 변경하지 않는다." 문장과 충돌.
````

java-insert-position · 20261207T073131Z-java-insert-position-3ac018 · 2차

````text
공개 5 입력을 처리한 경우, 코드는 다음과 같이 작동합니다.

1. 첫 번째 for 루프에서 i가 0부터 시작하여 sortedInput의 길이까지 증가합니다.
2. 첫 번째 if 조건문에서 target과 일치하는 값이 발견되면 insertPosition에 해당 인덱스를 저장하고 루프를 종료합니다.
3. 두 번째 else if 조건문에서 target보다 큰 값을 찾으면 insertPosition에 i를 저장하고 루프를 종료합니다.

공개 5의 입력은 [1, 3, 5]이고, 정렬된 sortedInput는 [1, 3, 5]가 됩니다. 

이 코드가 기대값인 3과 일치하지 않음. 이 부분에서 문제는 첫 번째 if 조건문입니다. 공개 5의 입력은 target이 들어있지 않기 때문에 첫 번째 if 조건문을 통과하고, 두 번째 else if 조건문으로 넘어가 insertPosition에 i를 저장합니다. 하지만 여기서 i는 0이므로 실제 반환 값은 -1이 됩니다.

요구사항의 문제점은 정렬된 목록에서 target보다 작은 값의 개수와 같거나, 같은 값을 찾을 때 가장 앞의 위치를 찾아야 한다는 것입니다. 공개 5의 경우, 정렬된 목록 [1, 3, 5]에서 9가 들어오면 insertPosition에 -1이 저장되어야 합니다. 현재 코드에서는 이 조건을 충족하지 못하고 0이 반환됩니다.
````

java-insert-position · 20261207T073131Z-java-insert-position-3ac018 · 3차

````text
실패한 사례: 입력 [1, 3, 5] | 9

1. 조건 `if (sortedInput.get(i).equals(target))`에서 결과가 기대값과 달라집니다. 요구사항은 목록에 target과 같은 값이 있으면 그 중 가장 앞의 위치를 반환해야 합니다.
2. 이 부분이 요구사항의 "목록에서 target보다 작은 값의 개수와 같다"라는 문장과 어긋나는 것으로 보입니다.
````

java-insert-position · 20261207T073131Z-java-insert-position-3ac018 · 4차

````text
실패한 사례: 입력 [1, 3, 5] | 9

1. 조건 `if (sortedInput.get(i).equals(target))`에서 결과가 기대값과 달라집니다. 요구사항은 목록에 target과 같은 값이 있으면 그 중 가장 앞의 위치를 반환해야 합니다. 이 코드는 같은 값이 있는 경우에도 첫 발견한 위치만을 반환하므로, 3번째 요소인 5와 일치하는 경우가 제외됩니다.

2. 조건 `else if (sortedInput.get(i) > target)`에서 결과가 기대값과 달라집니다. 요구사항은 목록에 target보다 작은 값의 개수와 같아야 합니다. 이 코드는 정렬된 리스트에서 target보다 큰 값을 찾을 때만 break를 사용하므로, target이 9인 경우에도 계속해서 검사됩니다.
````

java-prefix-max · 20261207T074012Z-java-prefix-max-8b6e02 · 2차

````text
- 코드는 입력이 [3, 2, 1]인 경우를 처리하려고 시도한다. 
- 결과값은 [3, 3, 2]가 되는데, 기대값은 [3, 3, 3]이다.
- 문제의 원인은 중첩된 for 문에서 j-- 가 아닌 j++ 로 수정되어야 한다는 것이다.
````

java-prefix-max · 20261207T074012Z-java-prefix-max-8b6e02 · 3차

````text
- 입력: [3, 2, 1]
  - 문제 발생 이유: for문에서 j가 i-1부터 시작하지만, maxSoFar를 갱신할 때 input.get(j)의 값이 이미 최대값인지 확인하는 조건이 잘못 설정되어 있다. 실제값은 [3, 3, 2]로 기대값과 달라진다.
  - 요구사항 어긋나는 문장: for (int j = i - 1; j >= 0 && input.get(j) >= maxSoFar; j--) {
````

java-prefix-max · 20261207T074012Z-java-prefix-max-8b6e02 · 4차

````text
실패한 사례: 입력 [3, 2, 1]

1. 조건문에서 null 체크가 제대로 되지 않아 결과값이 기대값에 없어야 할 값인 2가 들어감.
2. 두 번째 for 문의 범위 설정이 잘못되어 i-1 대신 i-2로 설정됨으로써, maxSoFar 변수가 초기화되지 않고 계속 이전 값을 유지함.
3. 첫 번째 for 문에서 j >= 0 조건이 무조건 참으로 갱신되므로, 실제 값과 비교할 필요 없이 이미 최대값을 가진 원소만 사용됨.
4. 두 번째 for 문의 내부 조건이 잘못 설정되어 i-1 대신 i로 설정됨으로써, maxSoFar 변수가 계속 초기화되지 않고 이전 값을 유지함.
5. 마지막 result.set(i, maxSoFar) 호출에서 i 위치에 저장된 값이 기대값과 달라짐.
````

java-remove-value · 20261207T074210Z-java-remove-value-9a5bc0 · 2차

````text
- 실패한 사례: 입력 [0, -1, 0] | target 0
  - 결과값: [0, -1, 0]
    - 문제점: for 루프에서 item이 target과 같아도 result에 추가하지 않음.
      - 요구사항: target이 목록에 없으면 입력과 같은 내용의 목록을 반환해야 함.
````

java-rotate-left · 20261207T074346Z-java-rotate-left-8d70b4 · 3차

````text
실패한 사례 중 가장 짧은 입력인 "공개 2"를 선택합니다.

1. 결과가 기대값과 달라지는 줄: for (int i = 0; i < Math.min(k, n); i++) {
   이 부분에서 k와 n이 모두 1일 때, k가 n보다 작거나 같은 조건을 만족하지만, 실제 리스트를 수정하는 로직이 제대로 이루어지지 않아서 기대값과 달라집니다.

2. 요구사항의 어느 문장과 어긋나는지: 입력이 가장 짧은 경우에 대해 k가 0인 경우 처리가 필요합니다. 이전 코드에서는 k가 0일 때도 리스트를 돌려놓습니다. 하지만 요구사항에서 k가 0이면 빈 리스트를 반환하도록 명시되어 있습니다.
````

java-rotate-left · 20261207T074346Z-java-rotate-left-8d70b4 · 4차

````text
실패한 사례 중 가장 짧은 입력은 [1, 2, 3] | 0 입니다.

1. 조건문에서 k가 0이면 반환하는 코드가 있지만, 이 부분을 수정하지 않고 있음.
2. for 루프에서 i는 0부터 시작하므로, 첫 번째 원소를 제거하고 추가할 때 순서가 바뀌어 실제 값과 기대값이 다릅니다.
3. k가 0인 경우에도 실제로 리스트를 변경하지 않아 결과가 기대값과 다르게 됨.

이 부분을 수정해야 합니다.
````

java-swap-pairs · 20261207T075009Z-java-swap-pairs-7294d5 · 2차

````text
실패한 사례 중 가장 짧은 입력은 [1]입니다. 

이전 답안은 다음과 같이 실행됩니다:

1. `if (input == null || input.size() < 2) return input;` 줄에서, 입력이 null 이거나 크기가 2 미만인 경우를 처리합니다.
   - 입력이 [1]이라면, 이 조건문을 통과하여 result에 값이 추가되지 않습니다.

2. `ArrayList<Integer> result = new ArrayList<>();` 줄에서, 결과 리스트 result가 초기화됩니다.

3. `int i = 0;` 줄에서, 반복 변수 i는 0으로 설정됩니다.

4. `while (i < input.size()) { ... }` 블록이 실행됩니다.
   - 첫 번째 iteration: i=0, input.size()=1 이므로, 두 개씩 묶하는 조건을 만족하지 않아 break합니다.
   
5. 결과적으로 result는 비어있는 ArrayList가 됩니다.

따라서, 입력이 [1]인 경우, 기대값은 [1]이지만 실제 값은 빈 리스트([])가 되므로, i=0에서 break되는 조건문의 문제로 인해 기대값과 차이가 발생합니다.
````

java-swap-pairs · 20261207T075009Z-java-swap-pairs-7294d5 · 3차

````text
실패한 사례 중 가장 짧은 입력은 [1]입니다. 

이전 답안은 다음과 같이 실행됩니다.

1. `if (input == null || input.size() < 2) return input;` 줄에서, 입력이 null 또는 크기가 2보다 작은 경우 반환합니다.
   - 이 부분은 요구사항에 맞습니다.

2. `ArrayList<Integer> result = new ArrayList<>();` 줄에서 결과 리스트를 초기화합니다.
   - 이 부분도 요구사항에 맞습니다.

3. `int i = 0;` 줬으로, 반복문의 인덱스 변수를 설정합니다.
   - 이 부분도 요구사항에 맞습니다.

4. `while (i < input.size()) { ... }` 블록에서, 입력 리스트의 각 요소가 두 번씩 묶됩니다.
   - 이 부분은 요구사항에 맞습니다.

5. `if (i + 1 < input.size()) { result.add(input.get(i)); }` 줄에서, 첫 번째 값이 결과 리스트에 추가됩니다.
   - 이 부분도 요구사항에 맞습니다.

6. `if (i + 2 < input.size()) { result.add(input.get(i + 1)); }` 줬으로, 두 번째 값이 결과 리스트에 추가됩니다.
   - 이 부분도 요구사항에 맞습니다.

7. `i += 2;` 줄에서, 인덱스 변수를 증가시킵니다.
   - 이 부분도 요구사항에 맞습니다.

실패한 사례 중 가장 짧은 입력 [1]의 경우, 결과 리스트는 [1]이 됩니다. 기대값은 [1]이어야 합니다. 

따라서, `result.add(input.get(i));`와 `result.add(input.get(i + 1));` 두 줄에서 값이
````

python-evens-first · 20261207T075626Z-python-evens-first-5ae66b · 2차

````text
- 기대값: [2, 0, 3, 1], 실제값: [0, 2, 1, 3]
- 문제는 sorted() 함수가 내부적으로 정렬 알고리즘을 사용하여 결과를 항상 오름차순으로 반환하기 때문에.
- 요구사항은 입력의 순서를 그대로 유지해야 하지만, 이전 코드에서는 짝수와 홀수 각각이 오름차순으로 정렬되어 합쳐진 리스트가 내림차순으로 되어 있음.
- sorted() 함수는 기본적으로 오름차순을 사용하므로, 이를 변경하거나 조정하는 것이 요구사항과 맞지 않다.
````

python-evens-first · 20261207T075626Z-python-evens-first-5ae66b · 3차

````text
실패한 사례: 입력 [3, 2, 1, 0]

1. 위 답안에서 even_values와 odd_values를 정렬하지 않고 바로 합치려고 하였습니다. 요구사항은 짝수와 홀수의 순서를 유지해야 함을 명시하고 있습니다.
2. 이전 답안에서는 입력이 [3, 2, 1, 0]일 때, even_values가 [2, 0]로 정렬되고 odd_values가 [3, 1]로 정렬됩니다. 그리고 두 리스트를 합치려고 하였습니다. 하지만 이는 기대값과 달라집니다.
3. 요구사항은 짝수와 홀수의 순서를 유지해야 함을 명시하고 있습니다. 즉, 입력이 [3, 2, 1, 0]일 때, 결과가 [2, 0, 3, 1]이어야 합니다. 이는 even_values와 odd_values를 정렬한 후 합치는 과정에서 발생합니다.
4. 위 답안에서는 짝수와 홀수의 순서를 유지하지 못하고, 오히려 입력의 순서대로 결과가 되었습니다. 예를 들어, 2와 0은 이미 짝수이지만, 이들은 입력의 순서대로 [3, 2, 1, 0]에서 가장 먼저 나왔기 때문에, 정렬된 even_values에 들어갑니다.
5. 따라서, 위 답안에서는 짝수와 홀수의 순서를 유지하지 못하고, 오히려 입력의 순서대로 결과가 되는 문제를 해결해야 합니다.
````

python-evens-first · 20261207T075626Z-python-evens-first-5ae66b · 4차

````text
실패한 사례: 입력 [3, 2, 1, 0]

1. 위 답안에서 even_values와 odd_values를 정렬하지 않고 바로 합치려고 하였습니다. 요구사항은 짝수와 홀수의 순서를 유지해야 함을 명시하고 있습니다.
2. 이전 답안에서는 입력이 [3, 2, 1, 0]일 때, even_values가 [2, 0]로 정렬되고 odd_values가 [3, 1]로 정렬됩니다. 그리고 두 리스트를 합치려고 하였습니다. 하지만 이는 기대값과 달라집니다.
3. 요구사항은 짝수와 홀수의 순서를 유지해야 함을 명시하고 있습니다. 즉, 입력이 [3, 2, 1, 0]일 때, 결과가 [2, 0, 3, 1]이어야 합니다. 이는 even_values와 odd_values를 정렬한 후 합치는 과정에서 발생합니다.
4. 위 답안에서는 짝수와 홀수의 순서를 유지하지 못하고, 오히려 입력의 순서대로 결과가 되었습니다. 예를 들어, 2와 0은 이미 짝수이지만, 이들은 입력의 순서대로 [3, 2, 1, 0]에서 가장 먼저 나왔기 때문에, 정렬된 even_values에 들어갑니다.
5. 따라서, 위 답안에서는 짝수와 홀수의 순서를 유지하지 못하고, 오히려 입력의 순서대로 결과가 되는 문제를 해결해야 합니다.
````

python-insert-position · 20261207T075839Z-python-insert-position-bc6e68 · 3차

````text
실패한 사례 중 가장 짧은 입력은 공개 2입니다. 

1) 이전 답안에서 `count = sum(value <= target for value in values)` 줄이, 모든 값이 비교 대상인 경우에만 작동하지만, 목록이 비어있을 때도 작동해야 합니다.
2) 요구사항의 "작은 값부터 정렬된 정수 목록" 부분에서, 비어있는 목록에서는 작동이 제대로 되지 않습니다. 
3) `count = sum(value <= target for value in values)`가 0이 아닌 경우에만 실제 위치를 반환하려고 하지만, 비어 있는 목록에서는 이 값이 0이 됩니다.
4) 따라서, 비어있는 목록에서 작동하지 않아서 실제값이 -1이 되는 것입니다. 
5) 같은 값을 여러 번 가질 수 있고, 그 중 가장 앞의 위치를 반환해야 하므로, 비어 있는 목록에서는 항상 0을 반환해야 합니다.
````

python-insert-position · 20261207T075839Z-python-insert-position-bc6e68 · 4차

````text
실패한 사례: [2, 2, 2] | 2

1. 결과가 기대값(0)과 달라지는 줄은 if not values:
   이 부분이 공개 6의 입력에 해당하지만, 요구사항에서는 null 목록이나 비어 있는 리스트는 들어오지 않는다고 명시되어 있습니다.

2. 그 부분이 요구사항에서 어긋나는 문장은
   "입력 목록은 변경되지 않는다."입니다.
   이전 답안은 공개 6의 입력을 처리하려고 하지만, 실제로는 null 또는 비어 있는 리스트를 받을 수 있다는 점에서 요구사항과 맞지 않습니다.
````

python-local-peaks · 20261207T080049Z-python-local-peaks-7571a0 · 2차

````text
- 공개 3 입력: [1, 2, 3]
  기대값: []
  실행 중 예외: ValueError: Expected a list of integers

이전 코드에서 [1, 2, 3]를 처리하면 [2]가 들어가야 하지만 [2]가 아니라 []가 들어감. 요구사항은 첫 번째와 마지막 값은 제외하도록 명시되어 있으나 이 부분을 충족시키지 못함.
````

나머지 과제·시도: python-rotate-left(2차), python-rotate-left(3차), python-swap-pairs(2차), python-swap-pairs(3차), python-swap-pairs(4차)

### llama3.2:3b


analysis.txt 64건. 과제 실행 순서, 같은 과제에서는 시도 순서.

java-chunk-sums · 20261207T081538Z-java-chunk-sums-368f0a · 2차

````text
1.  **line 5**: `if ((input.size() - input.indexOf(num)) / k == 1)` 
    *   요구사항: 마지막 묶음은 k개보다 적을 수 있으며, 있는 값만 더한다.
    *   오류: 이 조건은 k 개의 묶음을 완성한 후에만 true가 되기 때문에, k 개의 묶음을 완성하지 못한 경우 false가 return된다. 

2.  **line 7**: `result.add(sum);`
    *   요구사항: 마지막 묶음은 k개보다 적을 수 있으며, 있는 값만 더한다.
    *   오류: 이 줄은 always true가 되기 때문에, k 개의 묶음을 완성하지 못한 경우, sum이 k 번 times num로 계산되고, result에 k 번 times num이 추가된다. 

3.  **line 9**: `sum = 0;`
    *   요구사항: 마지막 묶음은 k개보다 적을 수 있으며, 있는 값만 더한다.
    *   오류: 이 줄은 always true가 되기 때문에, k 개의 묶음을 완성하지 못한 경우, sum이 0으로 초기화되고, result에 0이 추가된다. 

4.  **line 5**: `if (input == null || input.isEmpty()) return new ArrayList();`
    *   요구사항: 빈 목록이면 빈 목록을 반환한다.
    *   오류: 이 조건은 always true가 되기 때문에, input이 null 또는 empty인 경우 result에 아무 값도 추가되지 않는다. 

5.  **line 7**: `for (int num : input)`
    *   요구사항: 입력 목록은 변경하지 않는다.
    *   오류: 이 줄에서 input을 iterating할 때, input의 원본이 변경되
````

java-chunk-sums · 20261207T081538Z-java-chunk-sums-368f0a · 3차

````text
1.  line 5: `if ((input.size() - input.indexOf(num)) / k == 1)` 
    *   요구사항: 마지막 묶음은 k개보다 적을 수 있으며, 있는 값만 더한다.
    *   오류: 이전 답안에서는 k 개의 묶음을 모두 처리하는 데 사용된 인덱스 `input.indexOf(num)`가 correct하지 않습니다. 
        -   `input.indexOf(num)`는 처음 발견되는 `num`의 인덱스를 반환합니다. 
        -   예를 들어, `[1, 2, 3]`에서 `k = 2`, `num = 3`이면 `input.indexOf(3)`는 `2`을 반환합니다. 
        -   하지만, 마지막 묶음은 k 개보다 적을 수 있으므로, `input.indexOf(num)`가 correct하지 않습니다.
    *   해결책: `input.size()`를 사용하여 모든 요소를 처리하는 데 사용되는 인덱스를 계산해야 합니다.

2.  line 7: `result.add(sum);`
    *   요구사항: 마지막 묶음은 k 개보다 적을 수 있으며, 있는 값만 더한다.
    *   오류: 이전 답안에서는 `sum`를 추가한 후에 `sum = 0`를 사용하여 다음 요소를 처리하는 데 사용되는 `sum`를 초기화해야 합니다. 
        -   하지만, 마지막 묶음은 k 개보다 적을 수 있으므로, `result.add(sum)`가 correct하지 않습니다.
    *   해결책: `i != input.size() - 1` 조건을 추가하여, 마지막 요소를 처리할 때까지 `sum`를 유지해야 합니다.

3.  line 9: `if ((i + 1) % k == 0 && i != input.size() - 1
````

java-chunk-sums · 20261207T081538Z-java-chunk-sums-368f0a · 4차

````text
1.  **line 5** : `if ((input.size() - input.indexOf(num)) / k == 1)` 
    *   요구사항: 마지막 묶음은 k개보다 적을 수 있으며, 있는 값만 더한다.
    *   오류: 이전 답안에서는 `indexOf` 메서드를 사용하여 현재 인덱스에 해당하는 원소를 찾는 대신, 처음으로 발견된 원소의 인덱스를 찾습니다. 
        -   예를 들어, 입력 [1, 2, 3] | 2에서, `input.indexOf(2)`는 0을 return합니다. 그러나, 2가 처음으로 발견된 원소가 아니라, 가장 처음에 나타난 원소입니다.
    *   해결: `indexOf` 대신 `elementIndex()` 메서드를 사용하여 원소의 인덱스를 찾습니다.

2.  **line 7** : 
    *   요구사항: k는 1 이상이다.
    *   오류: 이전 답안에서는 k가 0일 때, `input.indexOf(num)`를 사용하여 원소를 찾지만, k가 0인 경우, `indexOf` 메서드는 예외를 throw합니다. 
        -   예를 들어, 입력 [1] | 2에서, `input.indexOf(1)`는 0을 return합니다. 그러나, k가 0일 때, 이 경우, `indexOf` 메서드는 예외를 throw합니다.
    *   해결: k가 0이 아닌 경우에만 원소를 찾습니다.

3.  **line 9** : 
    *   요구사항: 마지막 묶음은 k개보다 적을 수 있으며, 있는 값만 더한다.
    *   오류: 이전 답안에서는 `i != input.size() - 1` 조건을 사용하여 마지막 묶음을 구분합니다.
````

java-evens-first · 20261207T082223Z-java-evens-first-b1fa67 · 2차

````text
**실패한 사례: 공개 3**

**이전 답안을 따라가기**

1. `while` 루프에서 시작합니다.

```java
while (input != null && !input.isEmpty()) {
    // ...
}
```

2. `evenIndex`와 `oddIndex`를 사용하여 짝수와 홀수를 구분합니다.

```java
if ((input.get(oddIndex) >= 0) == (input.get(evenIndex) >= 0)) {
    // 짝수
} else {
    // 홀수
}
```

3. `evenIndex`를 사용하여 짝수의 순서를 유지합니다.

```java
result.add(input.get(evenIndex));
input.set(evenIndex, input.get(oddIndex));
```

4. `oddIndex`를 사용하여 홀수의 순서를 유지합니다.

```java
input.set(oddIndex, input.get(evenIndex + 1));
evenIndex++;
```

5. `oddIndex`를 사용하여 홀수의 순서를 유지합니다.

```java
result.add(input.get(oddIndex));
input.set(oddIndex, input.get(evenIndex));
```

6. `evenIndex`를 사용하여 짝수의 순서를 유지합니다.

```java
input.set(evenIndex, input.get(oddIndex + 1));
```

7. `oddIndex`를 사용하여 홀수의 순서를 유지합니다.

```java
oddIndex++;
```

8. `result`에 추가된 원소를 반환합니다.

```java
return result;
```

**결果가 기대값과 달라지는 줄**

*   `input.set(oddIndex, input.get(evenIndex + 1));`

**이 부분이 요구사항의 어느 문장과 어긋나는지**

*   "입력 목록은 변경하지 않는다."는 문장
````

java-evens-first · 20261207T082223Z-java-evens-first-b1fa67 · 3차

````text
1. 입력이 가장 짧은 사례는 [2]입니다.

2. 결과가 기대값과 달라지는 줄은 3번目の `while (evenIndex < input.size() && input.get(evenIndex) >= 0)` 라고합니다.

   이 조건은 이전 답안에서 `evenIndex`를 증가시키기 위해 사용되었습니다. 그러나, 이 조건이 `input` 목록을 변경하는 것을 허용한다는 점에서 문제가 있습니다. 

   요구사항에 따르면, `input` 목록은 변경되지 않아야 합니다. 따라서, 이 조건은 제거되어야 합니다.

3. 이 부분이 요구사항의 어느 문장과 어긋나는지 5문장으로 쓰세요.
 
   - "입력 목록은 변경하지 않는다."
   - "null 목록과 null 원소는 들어오지 않는다."
   - "정수 목록의 값을 짝수가 모두 앞에, 홀수가 모두 뒤에 오도록 다시 놓은 새 목록을 반환한다."
   - "음수도 같은 기준으로 나눈다. -2는 짝수, -3은 홀수다. 0은 짝수다."
   - "1) 어느 줄이나 조건에서 결과가 기대값과 달라지는지"
````

java-evens-first · 20261207T082223Z-java-evens-first-b1fa67 · 4차

````text
**실패한 사례: 공개 3**

**이전 답안을 따라가기**

1. `while` 루프에서 시작합니다.

```java
while (input != null && !input.isEmpty()) {
    // ...
}
```

2. `evenIndex`와 `oddIndex`를 초기화합니다.

```java
int evenIndex = 0;
int oddIndex = 0;
```

3. `if` 조건을 사용하여 짝수와 홀수를 구분합니다.

```java
if ((input.get(oddIndex) >= 0) == (input.get(evenIndex) >= 0)) {
    // ...
} else {
    // ...
}
```

4. `result`에 원소가 짝수인 경우를 처리합니다.

```java
result.add(input.get(evenIndex));
input.set(evenIndex, input.get(oddIndex));
input.set(oddIndex, input.get(evenIndex + 1));
evenIndex++;
```

5. `result`에 원소가 홀수인 경우를 처리합니다.

```java
result.add(input.get(oddIndex));
input.set(oddIndex, input.get(evenIndex));
input.set(evenIndex, input.get(oddIndex + 1));
oddIndex++;
```

**결果와 요구사항의 어긋남**

* 결과: `IndexOutOfBoundsException` 예외가 발생합니다.
* 요구사항: 입력 목록이 변경되지 않아야 합니다. 그러나 이전 답안에서 `input.set()` 메서드를 사용하여 입력 목록을 변경하고 있습니다.

어떤 줄이나 조건에서 결과가 기대값과 달라지는지:

* `input.set(oddIndex, input.get(evenIndex + 1));` 라인에서 `evenIndex + 1`이 `input.size()`를 초과하는 경우 `IndexOutOfBoundsException` 예외가 발생합니다.

어
````

java-has-pair-sum · 20261207T082447Z-java-has-pair-sum-c1f55f · 2차

````text
1.  **sameLine(3)**: `if (!map.containsKey(input.get(i)))`에서
    *   기대값: true
    *   실제값: false
    *   요구사항의 어긋남: "값이 두 개보다 적으면 거짓이다."
2.  **sameLine(5)**: `if (input.get(i) + target == map.get(input.get(i)))`에서
    *   기대값: true
    *   실제값: false
    *   요구사항의 어긋남: "같은 위치의 값을 두 번 쓸 수 없다. 값이 같더라도 위치가 다르면 쓸 수 있다."
````

java-has-pair-sum · 20261207T082447Z-java-has-pair-sum-c1f55f · 3차

````text
1.  line 5: `if (!map.containsKey(input.get(i)))` 
    *   요구사항: 값이 두 개보다 적으면 거짓이다.
    *   오류: 이전 답안은 null 원소가 들어오지 않는다는 요구사항을 충족하지 못했습니다.

2.  line 7: `else if (input.get(i) + target == map.get(input.get(i)))`
    *   요구사항: 같은 위치의 값을 두 번 쓸 수 없다.
    *   오류: 이전 답안은 map에 duplicate key가 있는 경우 map.get()를 사용했습니다.

3.  line 9: `for (int j = i + 1; j < input.size(); j++)`
    *   요구사항: same position value cannot be used twice
    *   오류: 이전 답안은 same position value가 들어오면 map.get(i)로 다시 map에 key를 넣는 것을 사용했습니다.
````

java-has-pair-sum · 20261207T082447Z-java-has-pair-sum-c1f55f · 4차

````text
1.  line 7: `if (!map.containsKey(input.get(i)))` 
    *   요구사항: 값이 두 개보다 적으면 거짓이다.
    *   오류: 이전 답안은 null 원소가 들어오지 않는다는 요구사항을 충족하지 못했습니다.

2.  line 8: `map.put(input.get(i), i);`
    *   요구사항: 입력 목록은 변경하지 않는다.
    *   오류: map.put() 메서드는 input.get(i)를 new Integer(input.get(i))로 바꿔야 done이 true가 되고, false가 return되도록 수정해야 합니다.

3.  line 9: `if (input.get(i) + target == map.get(input.get(i)))`
    *   요구사항: same position value가 두 번 쓸 수 없다.
    *   오류: 이전 답안은 map.get()에서 input.get(i)로 value를 얻는 대신 map.get(input.get(i))로 value를 얻어 same position value가 두 번 쓸 수 있게했습니다.
````

java-max-adjacent-diff · 20261207T083137Z-java-max-adjacent-diff-48ec2c · 2차

````text
1.  line 3
    *   기대값: 0
    *   실제값: -2147483648
    *   요구사항: "값이 하나뿐이거나 빈 목록이면 0을 반환한다."
2.  line 4
    *   기대값: 0
    *   실제값: -2147483648
    *   요구사항: "값이 하나뿐이거나 빈 목록이면 0을 반환한다."
3.  line 5
    *   기대값: -2147483648
    *   실제값: -2147483648
    *   요구사항: "값이 하나뿐이거나 빈 목록이면 0을 반환한다."
4.  line 6
    *   기대값: -2147483648
    *   실제값: -2147483648
    *   요구사항: "값이 하나뿐이거나 빈 목록이면 0을 반환한다."
5.  line 7
    *   기대값: -2147483648
    *   실제값: -2147483648
    *   요구사항: "값이 하나뿐이거나 빈 목록이면 0을 반환한다."
````

java-max-adjacent-diff · 20261207T083137Z-java-max-adjacent-diff-48ec2c · 3차

````text
1.  line 3: `if (input.isEmpty()) return 0;` 
    *   요구사항: 값이 하나뿐이거나 빈 목록이면 0을 반환한다.
    *   오류: 이전 답안은 null 목록과 null 원소가 들어오지 않는다는 요구사항을 충족하지 못했습니다. 

2.  line 4: `int maxDiff = Integer.MIN_VALUE;`
    *   요구사항: 차이는 큰 값에서 작은 값을 뺀 값이라 항상 0 이상이다.
    *   오류: 이전 답안은 null 목록과 null 원소가 들어오지 않는다는 요구사항을 충족하지 못했습니다. 

3.  line 5: `for (int i = 1; i < input.size(); i++) {`
    *   요구사항: 입력 목록은 변경하지 않는다.
    *   오류: 이전 답안은 null 목록과 null 원소가 들어오지 않는다는 요구사항을 충족하지 못했습니다. 

4.  line 6: `int diff = Math.abs(input.get(i) - input.get(i-1));`
    *   요구사항: 값이 하나뿐이거나 빈 목록이면 0을 반환한다.
    *   오류: 이전 답안은 null 목록과 null 원소가 들어오지 않는다는 요구사항을 충족하지 못했습니다. 

5.  line 7: `if (diff > maxDiff) maxDiff = diff;`
    *   요구사항: 차이는 큰 값에서 작은 값을 뺀 값이라 항상 0 이상이다.
    *   오류: 이전 답안은 null 목록과 null 원소가 들어오지 않는다는 요구사항을 충족하지 못했습니다. 

6.  line 8: `return maxDiff;`
    *   요구사항: 입력 목록은 변경하지 않는
````

java-max-adjacent-diff · 20261207T083137Z-java-max-adjacent-diff-48ec2c · 4차

````text
1.  이전 답안에서 `i = 0`를 사용했지만, `input.get(i)`와 `input.get(i + 1)`가 null이 될 수 있으므로, `i > 0`를 사용해야 합니다.

2.  이전 답안에서 `diff != 0`를 사용했지만, 이 경우 `maxDiff`는 `Integer.MIN_VALUE`로 초기화되기 때문에, `diff == Integer.MIN_VALUE`도 `true`가 될 수 있습니다. 따라서 `diff > maxDiff && diff != 0`는 `diff > maxDiff`와 동일합니다.

3.  이전 답안에서 `i < input.size()`를 사용했지만, `input.get(i + 1)`가 null이 될 수 있으므로, `i < input.size() - 1`를 사용해야 합니다.

4.  이전 답안에서 `diff > maxDiff`를 사용했지만, `maxDiff`는 `Integer.MIN_VALUE`로 초기화되기 때문에, `diff >= maxDiff`가 더 적절합니다.

5.  이전 답안에서 `i = 1`를 사용했지만, `input.get(i)`와 `input.get(i - 1)`가 null이 될 수 있으므로, `i > 0`를 사용해야 합니다.
````

java-most-frequent · 20261207T083355Z-java-most-frequent-42e47c · 2차

````text
1. public static int mostFrequent(List<Integer> input)

2. for (int num : input) {
   if (!countMap.containsKey(num)) {
       countMap.put(num, 1);
   } else {
       countMap.put(num, countMap.get(num) + 1);

       if (countMap.get(num) > maxCount) {
           maxCount = countMap.get(num);
           result = num;
       }
   }
}

3. (1) 결과가 기대값과 달라지는 줄은 2번째 줄입니다.
   (2) 이 부분이 요구사항의 "mostFrequent(List<Integer> input)" 문장과 어긋나는 이유는, countMap.get(num) > maxCount 조건에서 maxCount를 update하지 않기 때문입니다.
````

java-most-frequent · 20261207T083355Z-java-most-frequent-42e47c · 3차

````text
1.  line 7: `if (!countMap.containsKey(num)) {` 
    -   요구사항: "null 목록과 null 원소는 들어오지 않는다."
    -   오류: 이전 답안이 null을 처리하지 못했습니다.

2.  line 8: `countMap.put(num, 1);`
    -   요구사항: "null 목록과 null 원소는 들어오지 않는다."
    -   오류: 이전 답안이 null을 처리하지 못했습니다.

3.  line 9: `else {` 
    -   요구사항: "null 목록과 null 원소는 들어오지 않는다."
    -   오류: 이전 답안이 null을 처리하지 못했습니다.

4.  line 10: `countMap.put(num, countMap.get(num) + 1);`
    -   요구사항: "null 목록과 null 원소는 들어오지 않는다."
    -   오류: 이전 답안이 null을 처리하지 못했습니다.

5.  line 11: `if (countMap.get(num) > maxCount) {` 
    -   요구사항: "가장 많이 나온 값이 여러 개면, 그중 입력에서 가장 먼저 등장한 값을 반환한다."
    -   오류: 이전 답안은 maxCount를 update하지 못했습니다.
````

java-most-frequent · 20261207T083355Z-java-most-frequent-42e47c · 4차

````text
1.  line 5: `if (!countMap.containsKey(num)) {` 
    *   요구사항: null 원소가 들어오지 않는다.
    *   오류: null 원소가 들어오면 countMap.containsKey()는 false를 return한다. 하지만, null은 equals()와 hashCode()를 구현하지 않기 때문에 equals()로 비교할 수 없고, hashCode()도 구현하지 않기 때문에 HashMap에 put()하는 데 사용되는 hashcode()를 계산할 수 없다.

2.  line 6: `countMap.put(num, 1);`
    *   요구사항: null 원소가 들어오지 않는다.
    *   오류: null을 key로 put()하면 NullPointerException가 발생한다.

3.  line 7: `if (num == null) { continue; }` 
    *   요구사항: null 원소가 들어오지 않는다.
    *   오류: null이 input list에 있는 경우, 이 조건은 true를 return하고 continue을 사용하여 num을 skip한다. 하지만, num이 null인 경우 countMap.containsKey()는 false를 return한다. 따라서, null이 input list에 있는 경우, countMap.put(num, 1)가 never executed becomes.

4.  line 8: `if (!countMap.containsKey(num)) {`
    *   요구사항: null 원소가 들어오지 않는다.
    *   오류: null이 input list에 있는 경우, countMap.containsKey()는 false를 return한다. 따라서, if(!countMap.containsKey(num))는 never true becomes.

5.  line 9: `if (!countMap.containsKey(num)) {`
    *   요구사항: null 원소가 들어오지 않는다.
    *   오류: null이 input list에 있는 경우, countMap.containsKey()는 false를 return한다. 따라서,
````

java-prefix-max · 20261207T083600Z-java-prefix-max-0debc0 · 2차

````text
1.  **첫 번째 줄:** `if (input == null || input.isEmpty()) return new ArrayList<>();`
    *   요구사항: 빈 목록이면 빈 목록을 반환한다.
    *   오류: null 목록과 null 원소가 들어오지 않는다. 하지만 이 코드는 null 목록을 처리하지 않습니다.

2.  **첫 번째 줄:** `if (input == null || input.isEmpty()) return new ArrayList<>();`
    *   요구사항: 빈 목록이면 빈 목록을 반환한다.
    *   오류: null 목록과 null 원소가 들어오지 않는다. 하지만 이 코드는 null 목록을 처리하지 않습니다.

3.  **첫 번째 줄:** `if (input == null || input.isEmpty()) return new ArrayList<>();`
    *   요구사항: 빈 목록이면 빈 목록을 반환한다.
    *   오류: null 목록과 null 원소가 들어오지 않는다. 하지만 이 코드는 null 목록을 처리하지 않습니다.

4.  **첫 번째 줄:** `if (input == null || input.isEmpty()) return new ArrayList<>();`
    *   요구사항: 빈 목록이면 빈 목록을 반환한다.
    *   오류: null 목록과 null 원소가 들어오지 않는다. 하지만 이 코드는 null 목록을 처리하지 않습니다.

5.  **첫 번째 줄:** `if (input == null || input.isEmpty()) return new ArrayList<>();`
    *   요구사항: 빈 목록이면 빈 목록을 반환한다.
    *   오류: null 목록과 null 원소가 들어오지 않는다. 하지만 이 코드는 null 목록을 처리하지 않습니다.

6.  **첫 번째 줄:** `if (input == null || input.isEmpty()) return new ArrayList<>();`
    *   요구사항: 빈 목록이면 빈 목록을 반환한다
````

java-prefix-max · 20261207T083600Z-java-prefix-max-0debc0 · 3차

````text
1.  **첫 번째 실패 사례:** 공개 3
    *   입력: `[1, 2, 3]`
    *   기대값: `[1, 2, 3]`
    *   실제값: `[3, 3, 3]`

    이 실패는 `result.set(i, maxVal);` 라인에서 발생합니다. 이 줄은 현재 `maxVal`가 `input.get(j)`의最大値이 아니라 `i`까지의最大値을 의미해야 합니다.

2.  **어떤 줄이나 조건에서 결과가 기대값과 달라지는지:**
    *   `result.set(i, maxVal);`

3.  **그 부분이 요구사항의 어느 문장과 어긋나는지:**
    *   "정수 목록의 각 위치에 대해, 처음부터 그 위치까지의 값 중 가장 큰 값을 담은 새 목록을 반환한다." (요구사항)
    *   `result.set(i, maxVal);` 라인은 현재 `i`까지의最大値이 아니라 `input.get(j)`의最大値을 사용하고 있습니다.
````

java-prefix-max · 20261207T083600Z-java-prefix-max-0debc0 · 4차

````text
1.  입력 [3, 2, 1]을 input으로 사용합니다.
2.  이전 답안에서 for (int i = 0; i < input.size(); i++) { line에 도달합니다.
3.  이때 maxVal는 Integer.MIN_VALUE로 초기화되었습니다. 
4.  이 값은 기대값 [3, 2, 1]과 일치하지 않습니다. 
5.  요구사항의 "maxVal < input.get(i)" 조건이 어긋nation입니다.
````

java-second-largest · 20261207T084107Z-java-second-largest-4eb9ca · 2차

````text
1.  입력 [1]를 input에 넣고, 이전 답안을 따라가보겠습니다.

    ```java
if (input.size() < 2) {
    throw new IllegalArgumentException("List must contain at least two elements");
}
int max = Integer.MIN_VALUE;
for (int num : input) {
    if (num > max) {
        max = num;
    }
}
```

    이 부분은 정상적으로 작동합니다. max는 -1로 초기화되며, 1이 들어오면 max가 1이 됩니다.

2.  다음 줄을 따라가겠습니다.

    ```java
for (int num : input) {
    if (num != max && num > max / 2) {
        return num;
    }
}
```

    이 부분은 기대값과 일치하지 않습니다. max는 -1이기 때문에 max / 2는 -0.5가 됩니다. 따라서 num > max / 2는 never true로 작용합니다.

3.  예외가 발생하는 줄을 찾겠습니다.

    ```java
throw new IllegalArgumentException("List must contain at least two distinct elements");
```

    이 부분은 기대값과 일치하지 않습니다. input에 들어있는 값이 1개만 있기 때문에 distinct elements가 0개가 되고, 따라서 예외가 발생합니다.
````

java-second-largest · 20261207T084107Z-java-second-largest-4eb9ca · 3차

````text
1.  line 5: `if (num != max && num > max / 2)`에서 `max`가 `Integer.MIN_VALUE`인 경우, `num`는 `-2147483648`로, `max / 2`는 `-1073741824`이므로 `num`가 `max / 2`보다 큰 `num`가 존재하지 않습니다. 
    *   요구사항: "정수 목록에 들어 있는 서로 다른 값 중에서 두 번째로 큰 값을 반환한다."
    *   어긋남: "same value가 여러 번 나와도 하나로 센다."
````

나머지 과제·시도: java-second-largest(4차), java-unique-only(2차), java-unique-only(3차), java-unique-only(4차), python-chunk-sums(2차), python-chunk-sums(3차), python-chunk-sums(4차), python-collapse-runs(2차), python-collapse-runs(3차), python-count-greater(2차), python-count-greater(3차), python-count-greater(4차), python-dedupe-first-occurrence(3차), python-has-pair-sum(2차), python-has-pair-sum(3차), python-has-pair-sum(4차), python-is-sorted(2차), python-is-sorted(3차), python-is-sorted(4차), python-longest-run(2차), python-longest-run(3차), python-longest-run(4차), python-majority-value(2차), python-max-adjacent-diff(2차), python-max-adjacent-diff(3차), python-max-adjacent-diff(4차), python-remove-value(2차), python-remove-value(3차), python-rotate-left(2차), python-rotate-left(3차), python-rotate-left(4차), python-running-sum(2차), python-second-largest(2차), python-second-largest(3차), python-second-largest(4차), python-smallest-missing-positive(3차), python-smallest-missing-positive(4차), python-sum-evens(2차), python-sum-evens(3차), python-sum-evens(4차), python-swap-pairs(3차), python-swap-pairs(4차), python-unique-only(3차), python-unique-only(4차)

### gemma2:2b


analysis.txt 25건. 과제 실행 순서, 같은 과제에서는 시도 순서.

java-collapse-runs · 20261207T092046Z-java-collapse-runs-ae8d8d · 2차

````text
입력 목록 [1, 1, 1] 에서  '1' 값은 연달아 나오는 구간을 하나로 줄인 결과가 [1] 입니다. 하지만 기대값 [1] 에 해당하는 '1' 값만큼 반환해야 합니다. 

(1) 코드의 `for` 루프에서, 입력 목록에 있는 각 값이 다른 값과 비교하여  '1' 값을 찾는 과정에서 오류가 발생합니다.
(2) 기대값 [1] 에 해당하는 '1' 값만큼 반환해야 합니다. 
(3) 이전 답안은 입력 목록의 각 값이 다른 값과 비교하여  '1' 값을 찾는 과정에서 오류가 발생합니다. 
(4) 기대값 [1] 에 해당하는 '1' 값만큼 반환해야 합니다. 
(5) 이전 답안은 입력 목록의 각 값이 다른 값과 비교하여  '1' 값을 찾는 과정에서 오류가 발생합니다. 



````

java-collapse-runs · 20261207T092046Z-java-collapse-runs-ae8d8d · 3차

````text
- 입력 목록은 빈 값으로 시작하지만,  `if (input.isEmpty()) { return new ArrayList<>(); }` 라는 조건문을 통해 빈 목록이면 빈 목록을 반환하는 부분에서 문제가 발생합니다. 이로 인해 입력 목록의 첫 번째 요소를 기준으로 `current` 변수에 값을 할당하고, 그 다음 요소와 비교하여 `count`를 증가시키는 과정에서 오류가 생길 수 있습니다. 
-  `if (input.get(i) == current)` 와 같은 조건문은 입력 목록의 각 요소들을 순차적으로 비교하는데, 이러한 조건문이 작동하지 않아 결과값이 기대값과 다를 수 있습니다. 
- `count` 변수는 입력 목록에서 연속적인 값을 찾는 과정에서 증가시키지만,  `for (int i = 1; i < input.size(); i++)` 와 같은 반복문으로 인해 `current` 변수에 저장된 값이 입력 목록의 각 요소와 비교하여 계산되는 부분에서 오류가 발생할 수 있습니다.
- 이러한 문제점은 입력 목록의 첫 번째 요소를 기준으로 `current` 변수에 값을 할당하고, 그 다음 요소와 비교하여 `count`를 증가시키는 과정에서 발생합니다. 



````

java-dedupe-first-occurrence · 20261207T092456Z-java-dedupe-first-occurrence-68ed67 · 2차

````text
- 입력 목록에 숫자 '0'이 존재하는 경우,  `count.get(num)`가 0으로 출력되고, 기대값과 달라지는 부분은 `if (count.get(num) == 1)` 조건문에서 발생합니다. 
- 이 조건문은 입력 목록의 모든 값을 순회하며, 각각의 값이 처음 등장한 경우에만 '1'을 기록하는데,  `count.getOrDefault(num, 0) + 1` 부분에서 `count.get(num)`가 0으로 출력되면서 결과값이 달라지는 원인이 됩니다.
- 요구사항은 입력 목록의 값들이 처음 등장한 순서대로 남겨야 하지만,  `if (count.get(num) == 1)` 조건문에서 `count.get(num)`가 0으로 출력되면서 결과값이 달라지는 원인이 됩니다.
- 이러한 부분은 입력 목록의 값들이 처음 등장한 순서대로 남겨야 하지만,  `if (count.get(num) == 1)` 조건문에서 `count.get(num)`가 0으로 출력되면서 결과값이 달라지는 원인이 됩니다.
- 요구사항은 입력 목록의 값들이 처음 등장한 순서대로 남겨야 하지만,  `if (count.get(num) == 1)` 조건문에서 `count.get(num)`가 0으로 출력되면서 결과값이 달라지는 원인이 됩니다.



````

java-has-pair-sum · 20261207T092734Z-java-has-pair-sum-f702ff · 2차

````text
- 입력 목록 [3, 3] 에서 target 값 6을 더해봤을 때,  `num + otherNum == target` 조건은 `true`가 되는 경우가 존재하지만, 그 결과를 반환하는 부분에서 `return true;` 라는 문장이 실행되지 않습니다.
- 이전 답안의 코드 블록에서는 입력 목록에 있는 두 값을 더해 결과값을 확인하고,  `seen.add(num);` 과 같은 조건으로 처리하지만,  `if (num != otherNum && num + otherNum == target)` 에서 `return true;` 라는 문장이 실행되지 않습니다. 
- 이전 답안의 코드 블록에서 두 값을 더해 결과값을 확인하는 부분은 정확하게 동작하지만,  `seen.add(num);` 과 같은 조건으로 처리하는 부분에서 문제가 발생합니다. 
- `if (num != otherNum && num + otherNum == target)` 에서 `return true;` 라는 문장이 실행되지 않아 결과값을 반환하지 않습니다. 
- 입력 목록에 있는 두 값을 더해 결과값을 확인하는 부분은 정확하게 동작하지만,  `seen.add(num);` 과 같은 조건으로 처리하는 부분에서 문제가 발생합니다. 



````

java-is-sorted · 20261207T093117Z-java-is-sorted-8339ac · 2차

````text
- 코드는 입력 목록의 각 원소를 순서대로 비교하는 과정을 수행하지만, 빈 리스트와 하나의 원소가 있는 경우에 대한 처리 부분이 제대로 작동하지 않습니다. 
- 'for' 루프의 초기화 조건인 `i = 1` 때문에 입력 목록에서 첫 번째 원소를 비교할 때 오류가 발생합니다. 
- 이러한 문제는 입력 목록의 순서와 검토 과정에 대한 명확성 부족으로 인해 발생합니다. 


````

java-local-peaks · 20261207T093245Z-java-local-peaks-9b5a10 · 2차

````text
입력 목록은 [5, 1, 5]이고,  `i = 0` 에서 `input.get(i)` 값을 확인하면, 첫 번째 요소인 5가 입력 목록의 첫 번째 요소이므로, 이웃과 같은 값으로 인해 결과값에 추가되는 부분은 없다.

하지만, 코드는 입력 목록에서 바로 앞과 바로 뒤의 값보다 모두 큰 값들을 찾아서 추가하는 과정을 수행한다. 
````

java-most-frequent · 20261207T093648Z-java-most-frequent-694ae6 · 2차

````text
- 입력 목록은 [3, 1, 3, 1]이고, 가장 많이 나온 값은 3입니다. 
- `if (input.isEmpty()) { return 0; }` 조건문을 통해 입력 목록이 비어 있는 경우 0을 반환하는 부분에서 문제가 발생합니다. 
- 이 조건문은 입력 목록이 비어 있지 않도록 검사하지만, 입력 목록이 비어 있는 경우에는 0을 반환해야 합니다. 
- `frequencyMap.getOrDefault(num, 0) + 1` 부분에서 문제가 발생합니다. 
- 이 부분은 입력 목록의 원소를 기반으로 값을 계산하는데, 입력 목록이 비어 있는 경우에는 0을 반환해야 합니다. 



````

java-prefix-max · 20261207T093825Z-java-prefix-max-dc30c3 · 2차

````text
- 입력 목록은 빈 목록이 아닌 경우에만 문제가 발생합니다. 
-  `for (int j = i; j < input.size(); j++)` 부분에서 `max` 값을 업데이트하는 과정에서, `j` 변수의 값이 `i`보다 크면서도 `input.get(j)`가 `max`보다 작은 경우를 고려하지 않습니다. 
- 이로 인해 입력 목록의 각 위치에 대해 가장 큰 값을 찾는 과정에서 오류가 발생합니다. 
-  결과값이 기대값과 다르게 나타나는 부분은 `for (int j = i; j < input.size(); j++)` 부분에서 문제가 발생합니다. 
- 이러한 부분의 수정을 통해 입력 목록의 각 위치에 대해 가장 큰 값을 찾는 과정을 정확하게 수행할 수 있습니다. 



````

java-prefix-max · 20261207T093825Z-java-prefix-max-dc30c3 · 3차

````text
- 입력 목록이 빈 경우에는 `result` 리스트에 빈 리스트를 생성하는 부분에서 문제가 발생합니다. 
  - 처음부터 값을 찾는 과정은 정확하지만, 입력이 비어 있는 경우에는 초기화된 리스트의 길이가 0으로 설정되어 결과값이 빈 리스트로 출력됩니다. 
  - 이러한 부분은 `if (input.isEmpty())` 문에서 발생하는 문제입니다. 
  - 입력 목록이 비어있을 때, `result` 리스트에 빈 리스트를 생성해야 합니다. 


````

java-prefix-max · 20261207T093825Z-java-prefix-max-dc30c3 · 4차

````text
- 입력 목록이 빈 경우에는 `result` 리스트에 빈 리스트를 생성하는 부분에서 문제가 발생합니다. 
  - 처음부터 값을 찾는 과정은 정확하지만, 입력이 비어 있는 경우에는 초기화된 리스트의 길이가 0으로 설정되어 결과값이 빈 리스트로 출력됩니다. 
  - 이러한 부분은 `if (input.isEmpty())` 문에서 발생하는 문제입니다. 
  - 입력 목록이 비어있을 때, `result` 리스트에 빈 리스트를 생성해야 합니다. 


````

java-remove-value · 20261207T094029Z-java-remove-value-52071e · 2차

````text
- 입력 목록 [2, 2, 2] 에서 target 값 2를 제거할 때,  `result.remove(i)` 명령어가 실행되면서 리스트의 순서가 변경되어 기대값과 다르게 나타납니다. 
- `result.remove(i)` 명령어는 입력 목록에서 target 값을 삭제하는데, 이 과정은 원본 리스트를 변경하지 않고 새로운 리스트를 생성하여 결과를 반환합니다. 
- 요구사항에 따라 새로 만든 리스트의 순서가 기존 리스트와 다르게 나타나기 때문에, 기대값과 실제값이 일치하지 않습니다. 
- 이전 답안은 입력 목록에서 target 값을 삭제하는 과정만 처리하고, 결과를 반환하는 방식으로 작성되어 있습니다. 
- 요구사항에 따라 새로 만든 리스트의 순서가 기존 리스트와 다르게 나타나기 때문에, 기대값과 실제값이 일치하지 않습니다.  




````

java-remove-value · 20261207T094029Z-java-remove-value-52071e · 3차

````text
- 입력 목록 [2, 2, 2] 에서 target 값 2를 제거할 때,  result 리스트에서 2가 삭제되지만, 기대값에 없는 값이 실제값에 들어있습니다. 

요구사항은 입력 목록의 원소들을 모두 제거하는 것과 같은 결과를 반환해야 합니다. 하지만 현재 코드는 target 값을 제거할 때,  result 리스트에서 2가 삭제되지만, 기대값에 없는 값이 실제값에 들어있습니다. 

- 이전 답안은 입력 목록의 원소들을 모두 제거하는 것과 같은 결과를 반환해야 합니다. 하지만 현재 코드는 target 값을 제거할 때,  result 리스트에서 2가 삭제되지만, 기대값에 없는 값이 실제값에 들어있습니다. 

- 이전 답안은 입력 목록의 원소들을 모두 제거하는 것과 같은 결과를 반환해야 합니다. 하지만 현재 코드는 target 값을 제거할 때,  result 리스트에서 2가 삭제되지만, 기대값에 없는 값이 실제값에 들어있습니다. 



````

java-remove-value · 20261207T094029Z-java-remove-value-52071e · 4차

````text
- 입력 목록 [2, 2, 2] 에서 target 값 2를 제거할 때,  result 리스트에서 2가 삭제되지만, 기대값에 없는 값이 실제값에 들어있습니다. 

요구사항은 입력 목록의 원소들을 모두 제거하는 것과 같은 결과를 반환해야 합니다. 하지만 현재 코드는 target 값을 제거할 때,  result 리스트에서 2가 삭제되지만, 기대값에 없는 값이 실제값에 들어있습니다. 

- 이전 답안은 입력 목록의 원소들을 모두 제거하는 것과 같은 결과를 반환해야 합니다. 하지만 현재 코드는 target 값을 제거할 때,  result 리스트에서 2가 삭제되지만, 기대값에 없는 값이 실제값에 들어있습니다. 

- 이전 답안은 입력 목록의 원소들을 모두 제거하는 것과 같은 결과를 반환해야 합니다. 하지만 현재 코드는 target 값을 제거할 때,  result 리스트에서 2가 삭제되지만, 기대값에 없는 값이 실제값에 들어있습니다. 



````

java-second-largest · 20261207T094404Z-java-second-largest-244d51 · 2차

````text
- 입력 목록은 2개 이상인 경우에만 작동하는 코드입니다.  
- 첫 번째 줄에서 `if (input.size() < 2)` 조건문을 통해 입력 목록이 2개 미만일 경우 -1을 반환합니다. 이는 입력 목록의 크기가 2개 미만이면 두 번째로 큰 값을 찾지 못하는 상황에 대한 예외 처리입니다.
-  `if (input.size() < 2)` 조건문은 입력 목록이 2개 이상인 경우에만 작동합니다. 이는 입력 목록의 크기가 2개 미만일 경우 두 번째로 큰 값을 찾지 못하는 상황에 대한 예외 처리입니다.
-  `if (input.size() < 2)` 조건문은 입력 목록이 2개 이상인 경우에만 작동합니다. 이는 입력 목록의 크기가 2개 미만일 경우 두 번째로 큰 값을 찾지 못하는 상황에 대한 예외 처리입니다.
-  `if (input.size() < 2)` 조건문은 입력 목록이 2개 이상인 경우에만 작동합니다. 이는 입력 목록의 크기가 2개 미만일 경우 두 번째로 큰 값을 찾지 못하는 상황에 대한 예외 처리입니다.



````

java-smallest-missing-positive · 20261207T094538Z-java-smallest-missing-positive-fddf4f · 2차

````text
- 입력 목록 [2, 3] 에서 'result' 변수 값은 1을 기반으로 초기화되어 있습니다.
-  입력 목록에서 2와 3가 존재하는 경우, 'result' 변수는 1을 더하여 2를 반환합니다.
- 이 과정에서 요구사항에 따라 입력 목록의 가장 작은 양의 정수를 찾기 위한 코드 구조가 잘못되었습니다.
-  입력 목록이 [2, 3]인 경우, 'result' 변수는 1을 더하여 2를 반환합니다.
- 이 과정에서 요구사항에 따라 입력 목록의 가장 작은 양의 정수를 찾기 위한 코드 구조가 잘못되었습니다. 



````

java-swap-pairs · 20261207T094751Z-java-swap-pairs-938ea0 · 2차

````text
입력 목록은 빈 목록인 경우 예외를 발생시키는 부분에서 문제가 발생합니다.  

(1) 입력 목록이 빈 목록일 때, `result.add(input.get(i + 1));` 문장에서 인덱스 값을 사용하여 리스트에 값을 추가하는 과정에서 오류가 발생합니다.
(2) 이 부분은 요구사항의 "빈 목록이면 빈 목록을 반환한다"라는 조건과 어긋납니다.  


````

python-insert-position · 20261207T095418Z-python-insert-position-f4d2c3 · 2차

````text
- 코드는 입력 목록의 길이에 따라 `count` 값을 계산하고, `if count == 0` 조건문에서 `return 0` 을 실행하는 부분에서 문제가 발생합니다. 
- 요구사항은 작은 값부터 정렬된 정수 목록에 target을 넣어도 정렬이 유지되는 위치 중 가장 앞의 위치를 반환해야 합니다. 
- 이전 답안은 `count` 값이 0인 경우에는 0을 반환하는 부분에서 문제가 발생합니다. 
- 요구사항에 따라, 입력 목록의 길이가 0일 때는 0을 반환해야 하지만, 현재 코드는 `if count == 0` 조건문에서 `return 0` 을 실행하는 부분에서 문제가 발생합니다. 



````

python-is-palindrome · 20261207T095512Z-python-is-palindrome-19d5ed · 2차

````text
- 입력 목록 [1, 2] 에서 'sort' 함수를 사용하여 정렬을 수행했지만, 리스트 내 순서가 변경되지 않아 기대값과 일치하지 않습니다. 
-  `values == sorted(values)` 조건에서 `sorted(values)`의 결과와 비교하는 과정이 원인으로 생각됩니다. 
-  'sort' 함수를 사용하여 정렬을 수행했지만, 리스트 내 순서가 변경되지 않아 기대값과 일치하지 않습니다. 
-  `is_palindrome()` 함수에서 입력 목록의 순서를 확인하는 과정이 원인으로 생각됩니다. 
-  입력 목록의 순서가 정렬된 상태로 반환되는 부분에서 문제점을 찾았습니다. 



````

python-majority-value · 20261207T095744Z-python-majority-value-467892 · 2차

````text
- 입력 목록은 짧지만, `counts`를 이용하여 값을 카운팅하는 과정에서  값이 존재하지 않는 경우에 대한 처리가 부족합니다. 빈 리스트의 경우 `counts`는 초기화되지 않아 결과가 -1로 반환됩니다.

- 'counts' 객체를 사용하여 값을 카운팅하는 코드가 잘못되어 있습니다. 
- 입력 목록이 0개인 경우,  `if len(values) == 0:` 조건문에서 `return -1` 문장이 실행되고, 이는 입력 목록이 빈 리스트일 때 발생합니다.

- 'counts' 객체를 사용하여 값을 카운팅하는 코드가 잘못되어 있습니다. 
- 입력 목록이 0개인 경우,  `if len(values) == 0:` 조건문에서 `return -1` 문장이 실행되고, 이는 입력 목록이 빈 리스트일 때 발생합니다.

- 'counts' 객체를 사용하여 값을 카운팅하는 코드가 잘못되어 있습니다. 
- 입력 목록이 0개인 경우,  `if len(values) == 0:` 조건문에서 `return -1` 문장이 실행되고, 이는 입력 목록이 빈 리스트일 때 발생합니다.



````

python-max-adjacent-diff · 20261207T095843Z-python-max-adjacent-diff-967399 · 2차

````text
- 입력 목록 [4, 1] 에서  `max_diff` 변수가 0으로 초기화되고 `for` 루프 시작 전에 `max_diff` 값이 0인 경우 `if diff > max_diff:` 조건문을 만족하지 않아 결과가 기대값과 다릅니다.
- 이전 답안은 입력 목록의 길이가 2보다 작으면 0을 반환하는 구조를 가지고 있지만, 입력 목록의 길이가 1인 경우에는 `for` 루프에서 값을 계산할 수 없기 때문에 결과가 기대값과 다릅니다.
-  입력 목록의 길이가 2보다 작으면 0을 반환하는 구조를 가지고 있지만, 입력 목록의 길이가 1인 경우에는 `for` 루프에서 값을 계산할 수 없기 때문에 결과가 기대값과 다릅니다.
-  입력 목록의 길이가 2보다 작으면 0을 반환하는 구조를 가지고 있지만, 입력 목록의 길이가 1인 경우에는 `for` 루프에서 값을 계산할 수 없기 때문에 결과가 기대값과 다릅니다.
-  입력 목록의 길이가 2보다 작으면 0을 반환하는 구조를 가지고 있지만, 입력 목록의 길이가 1인 경우에는 `for` 루프에서 값을 계산할 수 없기 때문에 결과가 기대값과 다릅니다.



````

나머지 과제·시도: python-prefix-max(2차), python-running-sum(2차), python-smallest-missing-positive(2차), python-swap-pairs(2차), python-two-sum-indices(2차)


## I. 자체 검증 요청의 비공개 사례 전달 검사

| 모델 | 자체 검증 실행 | 답안 프롬프트 | 분석 프롬프트 | 기록된 요청 | 피드백 사례 블록 |
|---|---:|---:|---:|---:|---:|
| qwen2.5:3b | 150 | 333 | 25 | 358 | 241 |
| llama3.2:3b | 150 | 367 | 64 | 431 | 851 |
| gemma2:2b | 150 | 246 | 25 | 271 | 273 |

자체 검증 실행 450회의 답안·분석 프롬프트 1,060개를 model-requests.json의 요청 목적·시도별로 대조했습니다. 사례명이 붙은 입력·기대값 1,365블록은 모두 해당 과제의 공개 사례와 일치했습니다. 공백을 제거한 비공개 입력 전체, 비공개 사례명, 실패 건수를 알리는 문구가 일치한 요청은 각각 0개였습니다.

비공개 기대값과 같은 문자열 자체는 있었습니다. 0, 1, true, 빈 목록 등은 코드와 공개 사례에서도 사용합니다. 목록 예시 중 [2, 3, 1], [3, 3], [2]는 공개 사례의 실제값이나 차이 설명에서, [0, 1]은 공개 사례의 기대값에서 확인했습니다. 비공개 판정 결과가 자체 검증 요청으로 전달된 증거는 발견하지 못했습니다. off는 이 검사 범위에서 제외했습니다.


## J. 소요 시간과 제외 사유

### qwen2.5:3b


실행별 소요 시간 합 3136.5초. 상태별 건수 {'PASS_FIRST_TRY': 88, 'FAIL_AFTER_RETRY': 86, 'PASS_AFTER_FIX': 19, 'RULE_VIOLATION': 7}.

### llama3.2:3b


실행별 소요 시간 합 3860.1초. 상태별 건수 {'FAIL_AFTER_RETRY': 85, 'PASS_FIRST_TRY': 76, 'PASS_AFTER_FIX': 30, 'RULE_VIOLATION': 9}.

### gemma2:2b


실행별 소요 시간 합 2925.1초. 상태별 건수 {'PASS_FIRST_TRY': 100, 'FAIL_AFTER_RETRY': 98, 'PASS_AFTER_FIX': 1, 'RULE_VIOLATION': 1}.

모델별 시간은 runs.jsonl에서 해당 모델 200회에 기록된 초의 합입니다. 전체 실행 명령의 경과 시간은 9923.5초입니다. 모델 다운로드 실패, 실행 오류, 환경 문제, 제외는 각각 0건입니다.


## K. 문서와 실제 동작

이번에 대조한 범위에서 docs/coding-task-run.md와 어긋나는 동작을 발견하지 못했습니다. 자체 검증 모드의 요청 기록에서 시드, 새 모델 요청 옵션, 전달한 공개 실패 정보를 확인했습니다. 모델 적재율은 실행 전 관측값이며, 매 요청의 실제 적재 과정을 서버 로그로 대조한 수치는 없습니다.


## Claude의 해석 (보고를 받은 뒤 덧붙임)

위 A~K는 Codex의 보고 그대로이고, 아래는 그 자료를 읽은 것입니다. 7차의 `qwen2.5`(7B) 결과와 합쳐 네 모델로 봅니다.

**1. 모델을 요청마다 새로 올리면 다른 모델에서도 응답이 재현됩니다.** 세 모델 모두 같은 과제의 1차 응답이 네 조건에서 50/50개 같았습니다(C). 7차까지 합치면 200/200입니다.

**2. 네 모델의 최종 통과**

| 모델 | 1차 통과 | 기존 흐름 | basic | guided | diagnose |
|---|---|---|---|---|---|
| qwen2.5 (7B, 7차) | 39 | 45 | 47 | 46 | 48 |
| qwen2.5:3b | 22 | 26 | 27 | 27 | 27 |
| llama3.2:3b | 19 | 24 | 29 | 28 | 25 |
| gemma2:2b | 25 | 25 | 25 | 25 | 26 |
| 합계 (200) | 105 | 120 | 128 | 126 | 126 |

**3. 자체 검증은 기존 흐름보다 조금 낫지만, 무엇 때문인지는 갈라지지 않았습니다.** 기존 흐름과 짝지으면 `basic`은 11개를 얻고 3개를 잃었습니다(`guided` 9·3, `diagnose` 9·3). 얻은 것의 대부분은 `llama3.2:3b`에서 나왔습니다. 다만 기존 흐름은 한 번, 자체 검증은 세 번까지 고치고, 허용되지 않은 연산도 기존 흐름은 바로 끝내고 자체 검증은 고치게 합니다. 이 차이가 "제출 전에 실행해 본다"에서 온 것인지 "더 많이 고칠 수 있다"에서 온 것인지는 이번 설계로 알 수 없습니다.

**4. 6·7차에서 보인 "원인을 먼저 쓰게 하면 낫다"는 다른 모델에서 재현되지 않았습니다.** `guided`와 `diagnose`를 짝지으면 네 모델 합쳐 `diagnose`만 통과 7개, `guided`만 통과 7개입니다. 7B와 `gemma2:2b`에서는 `diagnose`가 3개 앞섰고, `llama3.2:3b`에서는 `guided`가 7개, `diagnose`가 4개였습니다. `llama3.2:3b`의 `diagnose`는 원인을 쓴 뒤 컴파일조차 되지 않는 답안으로 끝난 실행이 10건이었습니다(`guided` 7건, `basic` 5건). 6차의 결론은 그 모델과 그 5개 과제에 한정된 것이었습니다.

**5. 방향 장치는 도움이 되지 않았습니다.** `basic`과 `guided`를 짝지으면 `basic`만 통과 3개, `guided`만 통과 1개입니다. 나빠진 수정을 버린 것은 세 모델에서 57번이고, 그 뒤 통과한 실행은 2건입니다(F). 사례 값 베끼기 차단은 여전히 0건이라 오탐 여부를 평가할 수 없습니다(G).

**6. 같은 본문을 받으면 멈추는 규칙이 수정 기회의 대부분을 버립니다.** `gemma2:2b`는 실패한 25개 중 22개가 같은 본문 반복으로 끝났고, 자체 검증에서 고쳐서 통과한 과제는 세 방식 합쳐 1개입니다. `qwen2.5:3b`도 `basic`에서 13건입니다. 이 모델들은 실패 내용을 받아도 같은 답을 다시 내는데, 흐름은 남은 수정 횟수를 쓰지 않고 끝냅니다. 한 번 더 요청했을 때 다른 답이 나올지는 재지 않았습니다.

**7. 약한 모델에서는 풀이보다 형식과 연산 제한이 먼저 걸립니다.**

- `qwen2.5:3b`는 실행의 13/50에서 형식 오류를 겪었고 8~10개는 형식 오류만 반복해 답안 테스트가 한 번도 돌지 않았습니다. 테스트가 돈 실행만 보면 통과율이 73~76%로, 7B에 가깝습니다.
- 기존 흐름에서 연산 제한으로 끝난 실행이 세 모델에서 12건이고, 그중 8건이 Python의 `raise`입니다. Java는 `IllegalArgumentException`을 던지는 것을 허용하는데 Python은 `raise` 자체를 막고 있어 두 언어의 기준이 다릅니다. 과제는 예외를 요구하지 않지만, 모델은 잘못된 입력을 방어하려고 습관적으로 씁니다.

**8. 이 숫자로 말할 수 있는 범위.** 모델 넷, 과제 50개, 시드 하나이고, 응답이 재현되므로 표본은 과제 × 모델 200개입니다. 방식 사이의 차이는 그중 14~20개 과제에서 나옵니다. `basic` 대 기존 흐름(11 대 3)은 부호 검정으로 양측 p가 약 0.06이고, `guided`·`diagnose` 사이의 차이는 없습니다.
