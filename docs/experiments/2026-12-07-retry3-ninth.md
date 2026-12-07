# OLCA 9차 시험 보고

작업 브랜치의 커밋 6c91c5cdb3c1c3402e6d7f3ac1a5b02f83462e32에서 600회를 완료했습니다. Gradle CodingRun 테스트 65개 통과, 실패·오류·건너뜀 0개. 과제 파일 검사 종료 코드 0.

| 모델 | off | retry3 | basic |
| --- | --- | --- | --- |
| qwen2.5 | 45 | 46 | 47 |
| qwen2.5:3b | 26 | 26 | 27 |
| llama3.2:3b | 24 | 26 | 30 |
| gemma2:2b | 25 | 25 | 25 |

각 조건의 분모는 50개 과제입니다. 이전 실측은 qwen2.5의 경우 7차, 나머지는 8차이며 모델별 digest도 동일했습니다.

## A. 실험 조건

```json
{
  "commit": "6c91c5cdb3c1c3402e6d7f3ac1a5b02f83462e32",
  "uncommittedChanges": false,
  "models": {
    "qwen2.5": "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e",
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
  "selfCheck": "off,retry3,basic",
  "selfCheckFixes": 3,
  "freshModel": true
}
```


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

- 시험한 커밋: 6c91c5cdb3c1c3402e6d7f3ac1a5b02f83462e32
- 모델 digest: 845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e, 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b, a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72, 8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7
- 시드: 101 (온도 0)
- 모델 요청마다 모델을 새로 올린 실행: 600회 / 600회 (올리지 않은 실행은 직전 요청에 따라 응답이 달라질 수 있습니다)
- 판정 환경: docker · 판정 이미지 id 560가지(시도마다 새로 만든 이미지의 id라 실행마다 다릅니다. 목록은 summary.json)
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
| gemma2:2b · 재시도 3회 | 근거 없음 | 전체 | 25/50 (50%) | 25/50 (50%) | 25/50 (50%) | 0 | 24 | 22 | 0 | 1 | 1 | 0 | 0 |
| gemma2:2b · 재시도 3회 | 근거 없음 | java | 11/25 (44%) | 11/25 (44%) | 11/25 (44%) | 0 | 14 | 12 | 0 | 0 | 0 | 0 | 0 |
| gemma2:2b · 재시도 3회 | 근거 없음 | python | 14/25 (56%) | 14/25 (56%) | 14/25 (56%) | 0 | 10 | 10 | 0 | 1 | 1 | 0 | 0 |
| llama3.2:3b | 근거 없음 | 전체 | 19/50 (38%) | 24/50 (48%) | 24/49 (49%) | 5 | 20 | 1 | 1 | 5 | 0 | 0 | 0 |
| llama3.2:3b | 근거 없음 | java | 14/25 (56%) | 15/25 (60%) | 15/25 (60%) | 1 | 10 | 1 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b | 근거 없음 | python | 5/25 (20%) | 9/25 (36%) | 9/24 (38%) | 4 | 10 | 0 | 1 | 5 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | 전체 | 19/50 (38%) | 30/50 (60%) | 30/49 (61%) | 11 | 19 | 11 | 1 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | java | 14/25 (56%) | 18/25 (72%) | 18/25 (72%) | 4 | 7 | 5 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | python | 5/25 (20%) | 12/25 (48%) | 12/24 (50%) | 7 | 12 | 6 | 1 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 재시도 3회 | 근거 없음 | 전체 | 19/50 (38%) | 26/50 (52%) | 26/49 (53%) | 7 | 16 | 5 | 1 | 7 | 0 | 0 | 0 |
| llama3.2:3b · 재시도 3회 | 근거 없음 | java | 14/25 (56%) | 16/25 (64%) | 16/25 (64%) | 2 | 9 | 3 | 0 | 0 | 0 | 0 | 0 |
| llama3.2:3b · 재시도 3회 | 근거 없음 | python | 5/25 (20%) | 10/25 (40%) | 10/24 (42%) | 5 | 7 | 2 | 1 | 7 | 0 | 0 | 0 |
| qwen2.5 | 근거 없음 | 전체 | 39/50 (78%) | 45/50 (90%) | 45/50 (90%) | 6 | 3 | 0 | 0 | 2 | 0 | 0 | 0 |
| qwen2.5 | 근거 없음 | java | 18/25 (72%) | 22/25 (88%) | 22/25 (88%) | 4 | 1 | 0 | 0 | 2 | 0 | 0 | 0 |
| qwen2.5 | 근거 없음 | python | 21/25 (84%) | 23/25 (92%) | 23/25 (92%) | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | 근거 없음 | 전체 | 39/50 (78%) | 47/50 (94%) | 47/50 (94%) | 8 | 3 | 2 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | 근거 없음 | java | 18/25 (72%) | 23/25 (92%) | 23/25 (92%) | 5 | 2 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 자체 검증 | 근거 없음 | python | 21/25 (84%) | 24/25 (96%) | 24/25 (96%) | 3 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | 근거 없음 | 전체 | 39/50 (78%) | 46/50 (92%) | 46/50 (92%) | 7 | 2 | 1 | 0 | 2 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | 근거 없음 | java | 18/25 (72%) | 22/25 (88%) | 22/25 (88%) | 4 | 1 | 0 | 0 | 2 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | 근거 없음 | python | 21/25 (84%) | 24/25 (96%) | 24/25 (96%) | 3 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | 전체 | 22/50 (44%) | 26/50 (52%) | 26/50 (52%) | 4 | 18 | 3 | 0 | 6 | 0 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | java | 13/25 (52%) | 14/25 (56%) | 14/25 (56%) | 1 | 10 | 1 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b | 근거 없음 | python | 9/25 (36%) | 12/25 (48%) | 12/25 (48%) | 3 | 8 | 2 | 0 | 5 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 전체 | 22/50 (44%) | 27/50 (54%) | 27/50 (54%) | 5 | 23 | 15 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | java | 13/25 (52%) | 14/25 (56%) | 14/25 (56%) | 1 | 11 | 6 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | python | 9/25 (36%) | 13/25 (52%) | 13/25 (52%) | 4 | 12 | 9 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | 전체 | 22/50 (44%) | 26/50 (52%) | 26/50 (52%) | 4 | 18 | 5 | 0 | 6 | 0 | 0 | 0 |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | java | 13/25 (52%) | 14/25 (56%) | 14/25 (56%) | 1 | 10 | 3 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | python | 9/25 (36%) | 12/25 (48%) | 12/25 (48%) | 3 | 8 | 2 | 0 | 5 | 0 | 0 | 0 |

## 실행이 끝난 길

"형식 오류 후 통과"는 1차 응답이 형식 오류라 실행되지 않았고 재시도에서 통과한 실행입니다.
"고쳐서 통과"는 1차가 판정에서 실패한 뒤 본문을 고쳐 비공개 사례까지 통과한 실행입니다.
"같은 본문 반복 후 실패"는 실패 내용을 받고도 같은 본문을 다시 보내 실패한 실행입니다.

| 모델 | 근거 | 1차 통과 | 형식 오류 후 통과 | 고쳐서 통과 | 같은 본문 반복 후 실패 | 고쳤지만 실패 | 형식 오류 후 실패 | 형식 오류만 반복 | 규칙 위반 | 연산 제한 위반 | 공개 사례만 통과 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma2:2b | 근거 없음 | 25 | 0 | 0 | 18 | 3 | 0 | 2 | 0 | 1 | 1 |
| gemma2:2b · 자체 검증 | 근거 없음 | 25 | 0 | 0 | 22 | 0 | 0 | 2 | 0 | 0 | 1 |
| gemma2:2b · 재시도 3회 | 근거 없음 | 25 | 0 | 0 | 21 | 0 | 0 | 2 | 0 | 1 | 1 |
| llama3.2:3b | 근거 없음 | 19 | 0 | 5 | 1 | 18 | 1 | 0 | 1 | 5 | 0 |
| llama3.2:3b · 자체 검증 | 근거 없음 | 19 | 0 | 11 | 10 | 8 | 1 | 0 | 1 | 0 | 0 |
| llama3.2:3b · 재시도 3회 | 근거 없음 | 19 | 0 | 7 | 5 | 11 | 0 | 0 | 1 | 7 | 0 |
| qwen2.5 | 근거 없음 | 39 | 4 | 2 | 0 | 2 | 0 | 1 | 0 | 2 | 0 |
| qwen2.5 · 자체 검증 | 근거 없음 | 39 | 4 | 4 | 2 | 0 | 0 | 1 | 0 | 0 | 0 |
| qwen2.5 · 재시도 3회 | 근거 없음 | 39 | 4 | 3 | 1 | 0 | 0 | 1 | 0 | 2 | 0 |
| qwen2.5:3b | 근거 없음 | 22 | 1 | 3 | 3 | 4 | 1 | 10 | 0 | 6 | 0 |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 22 | 3 | 2 | 13 | 0 | 2 | 8 | 0 | 0 | 0 |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | 22 | 1 | 3 | 5 | 2 | 1 | 10 | 0 | 6 | 0 |

## 답안이 어디까지 갔는지

"형식 오류를 겪은 실행"은 어느 시도에서든 응답이 형식 오류로 실행되지 않은 적이 있는 실행입니다(뒤에 통과한 것 포함).
"연산이 차단된 적 있는 실행"은 자체 검증에서 허용되지 않은 연산 때문에 실행되지 않은 시도가 있었던 실행입니다(뒤에 통과한 것 포함).
"답안 테스트가 돈 실행"은 답안이 한 번이라도 판정 사례로 실행된 실행입니다. 나머지는 풀이를 재지 못했습니다.

| 모델 | 근거 | 집계 대상 | 형식 오류를 겪은 실행 | 연산이 차단된 적 있는 실행 | 답안 테스트가 돈 실행 | 근거 예제가 들어간 실행 | 최종 통과 | 테스트가 돈 실행 중 통과 |
|---|---|---|---|---|---|---|---|---|
| gemma2:2b | 근거 없음 | 50 | 2 | 0 | 46 | 0 | 25 | 25/46 (54%) |
| gemma2:2b · 자체 검증 | 근거 없음 | 50 | 2 | 2 | 46 | 0 | 25 | 25/46 (54%) |
| gemma2:2b · 재시도 3회 | 근거 없음 | 50 | 2 | 0 | 46 | 0 | 25 | 25/46 (54%) |
| llama3.2:3b | 근거 없음 | 50 | 2 | 0 | 42 | 0 | 24 | 24/42 (57%) |
| llama3.2:3b · 자체 검증 | 근거 없음 | 50 | 1 | 8 | 44 | 0 | 30 | 30/44 (68%) |
| llama3.2:3b · 재시도 3회 | 근거 없음 | 50 | 2 | 0 | 43 | 0 | 26 | 26/43 (60%) |
| qwen2.5 | 근거 없음 | 50 | 5 | 0 | 47 | 0 | 45 | 45/47 (96%) |
| qwen2.5 · 자체 검증 | 근거 없음 | 50 | 5 | 2 | 48 | 0 | 47 | 47/48 (98%) |
| qwen2.5 · 재시도 3회 | 근거 없음 | 50 | 5 | 0 | 47 | 0 | 46 | 46/47 (98%) |
| qwen2.5:3b | 근거 없음 | 50 | 13 | 0 | 34 | 0 | 26 | 26/34 (76%) |
| qwen2.5:3b · 자체 검증 | 근거 없음 | 50 | 13 | 6 | 38 | 0 | 27 | 27/38 (71%) |
| qwen2.5:3b · 재시도 3회 | 근거 없음 | 50 | 13 | 0 | 34 | 0 | 26 | 26/34 (76%) |

## 시드별 요약

| 모델 | 시드 | 근거 | 1차 통과 | 최종 통과 | 제외 |
|---|---|---|---|---|---|
| gemma2:2b | 101 | 근거 없음 | 25/50 (50%) | 25/50 (50%) | 0 |
| gemma2:2b · 자체 검증 | 101 | 근거 없음 | 25/50 (50%) | 25/50 (50%) | 0 |
| gemma2:2b · 재시도 3회 | 101 | 근거 없음 | 25/50 (50%) | 25/50 (50%) | 0 |
| llama3.2:3b | 101 | 근거 없음 | 19/50 (38%) | 24/50 (48%) | 0 |
| llama3.2:3b · 자체 검증 | 101 | 근거 없음 | 19/50 (38%) | 30/50 (60%) | 0 |
| llama3.2:3b · 재시도 3회 | 101 | 근거 없음 | 19/50 (38%) | 26/50 (52%) | 0 |
| qwen2.5 | 101 | 근거 없음 | 39/50 (78%) | 45/50 (90%) | 0 |
| qwen2.5 · 자체 검증 | 101 | 근거 없음 | 39/50 (78%) | 47/50 (94%) | 0 |
| qwen2.5 · 재시도 3회 | 101 | 근거 없음 | 39/50 (78%) | 46/50 (92%) | 0 |
| qwen2.5:3b | 101 | 근거 없음 | 22/50 (44%) | 26/50 (52%) | 0 |
| qwen2.5:3b · 자체 검증 | 101 | 근거 없음 | 22/50 (44%) | 27/50 (54%) | 0 |
| qwen2.5:3b · 재시도 3회 | 101 | 근거 없음 | 22/50 (44%) | 26/50 (52%) | 0 |

## 자체 검증 있음과 없음 비교

같은 모델, 같은 근거 조건, 같은 과제, 같은 시드에서 "비교 대상" 조건과 짝지었습니다. 자체 검증은 제출 전에 답안을 직접 실행해 보고 형식·컴파일·허용 연산·공개 사례에서 나온 문제를 스스로 고치는 흐름이고, 공식 판정 뒤의 재시도는 없습니다.
"재시도 N회"는 자체 검증 없이 기존 흐름의 재시도 횟수만 늘린 조건입니다. 자체 검증과 수정 횟수가 같을 때 자체 검증을 이 조건과 짝지은 줄이 "더 많이 고쳐서"가 아닌 차이를 보여 줍니다.
"+방향"은 고친 답안이 나아졌는지 비교해 알려 주고 나빠진 수정을 버리는 방식, "+원인"은 고치기 전에 원인을 먼저 쓰게 하는 방식입니다.

| 조건 | 비교 대상 | 근거 | 짝 | 기준 | 둘 다 통과 | 조건에서만 | 비교 대상에서만 | 둘 다 실패 |
|---|---|---|---|---|---|---|---|---|
| gemma2:2b · 재시도 3회 | gemma2:2b | 근거 없음 | 50 | 1차 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 재시도 3회 | gemma2:2b | 근거 없음 | 50 | 최종 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 자체 검증 | gemma2:2b | 근거 없음 | 50 | 1차 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 자체 검증 | gemma2:2b | 근거 없음 | 50 | 최종 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 자체 검증 | gemma2:2b · 재시도 3회 | 근거 없음 | 50 | 1차 통과 | 25 | 0 | 0 | 25 |
| gemma2:2b · 자체 검증 | gemma2:2b · 재시도 3회 | 근거 없음 | 50 | 최종 통과 | 25 | 0 | 0 | 25 |
| llama3.2:3b · 재시도 3회 | llama3.2:3b | 근거 없음 | 50 | 1차 통과 | 19 | 0 | 0 | 31 |
| llama3.2:3b · 재시도 3회 | llama3.2:3b | 근거 없음 | 50 | 최종 통과 | 24 | 2 | 0 | 24 |
| llama3.2:3b · 자체 검증 | llama3.2:3b | 근거 없음 | 50 | 1차 통과 | 19 | 0 | 0 | 31 |
| llama3.2:3b · 자체 검증 | llama3.2:3b | 근거 없음 | 50 | 최종 통과 | 24 | 6 | 0 | 20 |
| llama3.2:3b · 자체 검증 | llama3.2:3b · 재시도 3회 | 근거 없음 | 50 | 1차 통과 | 19 | 0 | 0 | 31 |
| llama3.2:3b · 자체 검증 | llama3.2:3b · 재시도 3회 | 근거 없음 | 50 | 최종 통과 | 25 | 5 | 1 | 19 |
| qwen2.5 · 재시도 3회 | qwen2.5 | 근거 없음 | 50 | 1차 통과 | 39 | 0 | 0 | 11 |
| qwen2.5 · 재시도 3회 | qwen2.5 | 근거 없음 | 50 | 최종 통과 | 45 | 1 | 0 | 4 |
| qwen2.5 · 자체 검증 | qwen2.5 | 근거 없음 | 50 | 1차 통과 | 39 | 0 | 0 | 11 |
| qwen2.5 · 자체 검증 | qwen2.5 | 근거 없음 | 50 | 최종 통과 | 44 | 3 | 1 | 2 |
| qwen2.5 · 자체 검증 | qwen2.5 · 재시도 3회 | 근거 없음 | 50 | 1차 통과 | 39 | 0 | 0 | 11 |
| qwen2.5 · 자체 검증 | qwen2.5 · 재시도 3회 | 근거 없음 | 50 | 최종 통과 | 45 | 2 | 1 | 2 |
| qwen2.5:3b · 재시도 3회 | qwen2.5:3b | 근거 없음 | 50 | 1차 통과 | 22 | 0 | 0 | 28 |
| qwen2.5:3b · 재시도 3회 | qwen2.5:3b | 근거 없음 | 50 | 최종 통과 | 26 | 0 | 0 | 24 |
| qwen2.5:3b · 자체 검증 | qwen2.5:3b | 근거 없음 | 50 | 1차 통과 | 22 | 0 | 0 | 28 |
| qwen2.5:3b · 자체 검증 | qwen2.5:3b | 근거 없음 | 50 | 최종 통과 | 25 | 2 | 1 | 22 |
| qwen2.5:3b · 자체 검증 | qwen2.5:3b · 재시도 3회 | 근거 없음 | 50 | 1차 통과 | 22 | 0 | 0 | 28 |
| qwen2.5:3b · 자체 검증 | qwen2.5:3b · 재시도 3회 | 근거 없음 | 50 | 최종 통과 | 25 | 2 | 1 | 22 |

- gemma2:2b · 재시도 3회 (비교 대상 gemma2:2b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- gemma2:2b · 재시도 3회 (비교 대상 gemma2:2b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- gemma2:2b · 자체 검증 (비교 대상 gemma2:2b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- gemma2:2b · 자체 검증 (비교 대상 gemma2:2b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- gemma2:2b · 자체 검증 (비교 대상 gemma2:2b · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- gemma2:2b · 자체 검증 (비교 대상 gemma2:2b · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- llama3.2:3b · 재시도 3회 (비교 대상 llama3.2:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 2개: java-chunk-sums, python-is-sorted
- llama3.2:3b · 재시도 3회 (비교 대상 llama3.2:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- llama3.2:3b · 자체 검증 (비교 대상 llama3.2:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 6개: java-has-pair-sum, java-most-frequent, java-second-largest, python-is-sorted, python-longest-run, python-max-adjacent-diff
- llama3.2:3b · 자체 검증 (비교 대상 llama3.2:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- llama3.2:3b · 자체 검증 (비교 대상 llama3.2:3b · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 5개: java-has-pair-sum, java-most-frequent, java-second-largest, python-longest-run, python-max-adjacent-diff
- llama3.2:3b · 자체 검증 (비교 대상 llama3.2:3b · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 1개: java-chunk-sums

- qwen2.5 · 재시도 3회 (비교 대상 qwen2.5) · 근거 없음: 이 조건에서만 최종 통과한 과제 1개: python-prefix-max
- qwen2.5 · 재시도 3회 (비교 대상 qwen2.5) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5 · 자체 검증 (비교 대상 qwen2.5) · 근거 없음: 이 조건에서만 최종 통과한 과제 3개: java-sum-evens, python-most-frequent, python-prefix-max
- qwen2.5 · 자체 검증 (비교 대상 qwen2.5) · 근거 없음: 비교 대상에서만 최종 통과한 과제 1개: python-unique-only

- qwen2.5 · 자체 검증 (비교 대상 qwen2.5 · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 2개: java-sum-evens, python-most-frequent
- qwen2.5 · 자체 검증 (비교 대상 qwen2.5 · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 1개: python-unique-only

- qwen2.5:3b · 재시도 3회 (비교 대상 qwen2.5:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 0개: 없음
- qwen2.5:3b · 재시도 3회 (비교 대상 qwen2.5:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 0개: 없음

- qwen2.5:3b · 자체 검증 (비교 대상 qwen2.5:3b) · 근거 없음: 이 조건에서만 최종 통과한 과제 2개: python-max-adjacent-diff, python-running-sum
- qwen2.5:3b · 자체 검증 (비교 대상 qwen2.5:3b) · 근거 없음: 비교 대상에서만 최종 통과한 과제 1개: python-evens-first

- qwen2.5:3b · 자체 검증 (비교 대상 qwen2.5:3b · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 2개: python-max-adjacent-diff, python-running-sum
- qwen2.5:3b · 자체 검증 (비교 대상 qwen2.5:3b · 재시도 3회) · 근거 없음: 비교 대상에서만 최종 통과한 과제 1개: python-evens-first

## 과제별 결과

| 과제 | gemma2:2b · 근거 없음 | gemma2:2b · 자체 검증 · 근거 없음 | gemma2:2b · 재시도 3회 · 근거 없음 | llama3.2:3b · 근거 없음 | llama3.2:3b · 자체 검증 · 근거 없음 | llama3.2:3b · 재시도 3회 · 근거 없음 | qwen2.5 · 근거 없음 | qwen2.5 · 자체 검증 · 근거 없음 | qwen2.5 · 재시도 3회 · 근거 없음 | qwen2.5:3b · 근거 없음 | qwen2.5:3b · 자체 검증 · 근거 없음 | qwen2.5:3b · 재시도 3회 · 근거 없음 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| java-chunk-sums | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-collapse-runs | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| java-count-distinct | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-count-greater | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-dedupe-first-occurrence | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-evens-first | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-has-pair-sum | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-insert-position | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| java-is-palindrome | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-is-sorted | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-local-peaks | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-longest-run | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 |
| java-majority-value | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 실패 | 실패 | 실패 |
| java-max-adjacent-diff | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-most-frequent | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 실패 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-prefix-max | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| java-remove-value | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| java-rotate-left | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 연산 제한 위반 |
| java-running-sum | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| java-second-largest | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| java-smallest-missing-positive | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 연산 제한 위반 | 실패 | 실패 | 실패 |
| java-sum-evens | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 수정 후 통과 | 연산 제한 위반 | 실패 | 실패 | 실패 |
| java-swap-pairs | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| java-two-sum-indices | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 실패 | 실패 | 실패 |
| java-unique-only | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-chunk-sums | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-collapse-runs | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-count-distinct | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 연산 제한 위반 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-count-greater | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 연산 제한 위반 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-dedupe-first-occurrence | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 연산 제한 위반 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-evens-first | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 실패 | 수정 후 통과 |
| python-has-pair-sum | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 연산 제한 위반 |
| python-insert-position | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| python-is-palindrome | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-is-sorted | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 수정 후 통과 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-local-peaks | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 |
| python-longest-run | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 수정 후 통과 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| python-majority-value | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 실패 | 실패 | 실패 |
| python-max-adjacent-diff | 실패 | 실패 | 실패 | 실패 | 수정 후 통과 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 수정 후 통과 | 실패 |
| python-most-frequent | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 연산 제한 위반 | 실패 | 수정 후 통과 | 실패 | 연산 제한 위반 | 실패 | 연산 제한 위반 |
| python-prefix-max | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 |
| python-remove-value | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 연산 제한 위반 |
| python-rotate-left | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| python-running-sum | 실패 | 실패 | 실패 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 수정 후 통과 | 실패 |
| python-second-largest | 연산 제한 위반 | 실패 | 연산 제한 위반 | 연산 제한 위반 | 실패 | 연산 제한 위반 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 연산 제한 위반 |
| python-smallest-missing-positive | 실패 | 실패 | 실패 | 실패 | 실패 | 실패 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| python-sum-evens | 1차 통과 | 1차 통과 | 1차 통과 | 수정 후 통과 | 수정 후 통과 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 | 1차 통과 |
| python-swap-pairs | 실패 | 실패 | 실패 | 연산 제한 위반 | 실패 | 연산 제한 위반 | 1차 통과 | 1차 통과 | 1차 통과 | 실패 | 실패 | 실패 |
| python-two-sum-indices | 실패 | 실패 | 실패 | 형식 위반 | 형식 위반 | 형식 위반 | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 연산 제한 위반 |
| python-unique-only | 1차 통과 | 1차 통과 | 1차 통과 | 연산 제한 위반 | 실패 | 연산 제한 위반 | 수정 후 통과 | 실패 | 수정 후 통과 | 1차 통과 | 1차 통과 | 1차 통과 |

## 규칙 위반, 환경 문제, 실행 오류의 사유

- gemma2:2b · 근거 없음 · python-second-largest · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- gemma2:2b · 재시도 3회 · 근거 없음 · python-second-largest · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 근거 없음 · python-count-distinct · 시드 101 · 규칙 위반: Unsupported answer operation: indirect or unsupported call
- llama3.2:3b · 근거 없음 · python-most-frequent · 시드 101 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 근거 없음 · python-second-largest · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 근거 없음 · python-swap-pairs · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 근거 없음 · python-unique-only · 시드 101 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 자체 검증 · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 재시도 3회 · 근거 없음 · python-count-distinct · 시드 101 · 규칙 위반: Unsupported answer operation: indirect or unsupported call
- llama3.2:3b · 재시도 3회 · 근거 없음 · python-count-greater · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 재시도 3회 · 근거 없음 · python-dedupe-first-occurrence · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 재시도 3회 · 근거 없음 · python-most-frequent · 시드 101 · 규칙 위반: Unsupported answer operation: ImportFrom
- llama3.2:3b · 재시도 3회 · 근거 없음 · python-second-largest · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 재시도 3회 · 근거 없음 · python-swap-pairs · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- llama3.2:3b · 재시도 3회 · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: 고정된 함수 선언을 다른 형태로 바꿔 보냈습니다.
- llama3.2:3b · 재시도 3회 · 근거 없음 · python-unique-only · 시드 101 · 규칙 위반: Unsupported answer operation: ImportFrom
- qwen2.5 · 근거 없음 · java-smallest-missing-positive · 시드 101 · 규칙 위반: Unsupported answer operation: java/util/List.removeIf
- qwen2.5 · 근거 없음 · java-sum-evens · 시드 101 · 규칙 위반: Unsupported answer operation: java/util/stream/Stream.mapToInt
- qwen2.5 · 재시도 3회 · 근거 없음 · java-smallest-missing-positive · 시드 101 · 규칙 위반: Unsupported answer operation: java/util/List.removeIf
- qwen2.5 · 재시도 3회 · 근거 없음 · java-sum-evens · 시드 101 · 규칙 위반: Unsupported answer operation: java/util/stream/Stream.mapToInt
- qwen2.5:3b · 근거 없음 · java-rotate-left · 시드 101 · 규칙 위반: Unsupported answer operation: java/util/Collections.rotate
- qwen2.5:3b · 근거 없음 · python-has-pair-sum · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 근거 없음 · python-most-frequent · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 근거 없음 · python-remove-value · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 근거 없음 · python-second-largest · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 재시도 3회 · 근거 없음 · java-rotate-left · 시드 101 · 규칙 위반: Unsupported answer operation: java/util/Collections.rotate
- qwen2.5:3b · 재시도 3회 · 근거 없음 · python-has-pair-sum · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 재시도 3회 · 근거 없음 · python-most-frequent · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 재시도 3회 · 근거 없음 · python-remove-value · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 재시도 3회 · 근거 없음 · python-second-largest · 시드 101 · 규칙 위반: Unsupported answer operation: Raise
- qwen2.5:3b · 재시도 3회 · 근거 없음 · python-two-sum-indices · 시드 101 · 규칙 위반: Unsupported answer operation: Raise


## C. off 1차 응답 바이트 재현성

| 모델 | 동일 | 다른 과제 |
| --- | --- | --- |
| qwen2.5 | 50/50 | 없음 |
| qwen2.5:3b | 50/50 | 없음 |
| llama3.2:3b | 50/50 | 없음 |
| gemma2:2b | 50/50 | 없음 |


## D. off 최종 상태와 시도별 판정 재현성

| 모델 | 최종 상태와 시도별 결과가 모두 동일 | 다른 과제 |
| --- | --- | --- |
| qwen2.5 | 50/50 | 없음 |
| qwen2.5:3b | 50/50 | 없음 |
| llama3.2:3b | 50/50 | 없음 |
| gemma2:2b | 50/50 | 없음 |


## E. basic에서 달라진 과제와 실행 기록

과거 대비 시도별 판정이 달라진 조건은 39개입니다. 최종 실패에서 통과로 바뀐 것은 llama3.2:3b의 python-remove-value 한 건입니다. 아래 두 표는 모델과 과제로 짝지을 수 있습니다.

| 모델 | 과제 | 이전 outcomes | 9차 outcomes |
| --- | --- | --- | --- |
| qwen2.5 | java-smallest-missing-positive | OPERATION_BLOCKED → OPERATION_BLOCKED | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED |
| qwen2.5 | python-unique-only | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| qwen2.5:3b | java-prefix-max | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| qwen2.5:3b | java-remove-value | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| qwen2.5:3b | java-rotate-left | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED | OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| qwen2.5:3b | python-has-pair-sum | OPERATION_BLOCKED → OPERATION_BLOCKED | OPERATION_BLOCKED → OPERATION_BLOCKED → TESTS_FAILED → TESTS_FAILED |
| qwen2.5:3b | python-most-frequent | OPERATION_BLOCKED → OPERATION_BLOCKED | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED |
| qwen2.5:3b | python-remove-value | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED |
| qwen2.5:3b | python-rotate-left | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| qwen2.5:3b | python-swap-pairs | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| qwen2.5:3b | python-two-sum-indices | OPERATION_BLOCKED → OPERATION_BLOCKED | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED |
| llama3.2:3b | java-majority-value | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR |
| llama3.2:3b | java-prefix-max | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR |
| llama3.2:3b | java-running-sum | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR |
| llama3.2:3b | java-unique-only | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR | TESTS_FAILED → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR |
| llama3.2:3b | python-most-frequent | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED |
| llama3.2:3b | python-remove-value | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → PASSED |
| gemma2:2b | java-collapse-runs | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-dedupe-first-occurrence | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-has-pair-sum | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-insert-position | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR | COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR → COMPILE_ERROR |
| gemma2:2b | java-is-sorted | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-local-peaks | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-most-frequent | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-prefix-max | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-remove-value | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-second-largest | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-smallest-missing-positive | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | java-swap-pairs | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | python-insert-position | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | python-is-palindrome | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | python-majority-value | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | python-max-adjacent-diff | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | python-prefix-max | TESTS_FAILED → COMPILE_ERROR | TESTS_FAILED → COMPILE_ERROR → TESTS_FAILED → COMPILE_ERROR |
| gemma2:2b | python-running-sum | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | python-second-largest | OPERATION_BLOCKED → OPERATION_BLOCKED | OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED → OPERATION_BLOCKED |
| gemma2:2b | python-smallest-missing-positive | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |
| gemma2:2b | python-swap-pairs | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → OPERATION_BLOCKED |
| gemma2:2b | python-two-sum-indices | TESTS_FAILED → TESTS_FAILED | TESTS_FAILED → TESTS_FAILED → TESTS_FAILED → TESTS_FAILED |

| 모델 | 과제 | 이전 runId | 9차 runId |
| --- | --- | --- | --- |
| qwen2.5 | java-smallest-missing-positive | 20261207T064550Z-java-smallest-missing-positive-09f730 | 20261207T105814Z-java-smallest-missing-positive-b0d8a3 |
| qwen2.5 | python-unique-only | 20261207T070724Z-python-unique-only-e1fc24 | 20261207T111351Z-python-unique-only-028ebe |
| qwen2.5:3b | java-prefix-max | 20261207T073928Z-java-prefix-max-0e7fe8 | 20261207T112659Z-java-prefix-max-b512d7 |
| qwen2.5:3b | java-remove-value | 20261207T074128Z-java-remove-value-ed40f0 | 20261207T112838Z-java-remove-value-50446d |
| qwen2.5:3b | java-rotate-left | 20261207T074246Z-java-rotate-left-5d9849 | 20261207T112937Z-java-rotate-left-e29c63 |
| qwen2.5:3b | python-has-pair-sum | 20261207T075713Z-python-has-pair-sum-196ec6 | 20261207T113846Z-python-has-pair-sum-fd919c |
| qwen2.5:3b | python-most-frequent | 20261207T080409Z-python-most-frequent-055f8f | 20261207T114327Z-python-most-frequent-fed3e3 |
| qwen2.5:3b | python-remove-value | 20261207T080537Z-python-remove-value-704aa5 | 20261207T114435Z-python-remove-value-089091 |
| qwen2.5:3b | python-rotate-left | 20261207T080635Z-python-rotate-left-726825 | 20261207T114529Z-python-rotate-left-e7aafa |
| qwen2.5:3b | python-swap-pairs | 20261207T081124Z-python-swap-pairs-769e64 | 20261207T114857Z-python-swap-pairs-6111ec |
| qwen2.5:3b | python-two-sum-indices | 20261207T081248Z-python-two-sum-indices-422ad0 | 20261207T114935Z-python-two-sum-indices-c8b430 |
| llama3.2:3b | java-majority-value | 20261207T082928Z-java-majority-value-a09d1b | 20261207T120219Z-java-majority-value-4ca5ac |
| llama3.2:3b | java-prefix-max | 20261207T083503Z-java-prefix-max-6e82ea | 20261207T120625Z-java-prefix-max-5928dc |
| llama3.2:3b | java-running-sum | 20261207T083835Z-java-running-sum-ccf813 | 20261207T120901Z-java-running-sum-a7ad08 |
| llama3.2:3b | java-unique-only | 20261207T084518Z-java-unique-only-14125f | 20261207T121422Z-java-unique-only-bd2f72 |
| llama3.2:3b | python-most-frequent | 20261207T090403Z-python-most-frequent-11295d | 20261207T122600Z-python-most-frequent-6f5d62 |
| llama3.2:3b | python-remove-value | 20261207T090536Z-python-remove-value-a16356 | 20261207T122716Z-python-remove-value-1b12f3 |
| gemma2:2b | java-collapse-runs | 20261207T091954Z-java-collapse-runs-45a636 | 20261207T123537Z-java-collapse-runs-e08026 |
| gemma2:2b | java-dedupe-first-occurrence | 20261207T092348Z-java-dedupe-first-occurrence-6a5bec | 20261207T123856Z-java-dedupe-first-occurrence-8eaef3 |
| gemma2:2b | java-has-pair-sum | 20261207T092652Z-java-has-pair-sum-5589f0 | 20261207T124146Z-java-has-pair-sum-7e6d27 |
| gemma2:2b | java-insert-position | 20261207T092817Z-java-insert-position-b2ef5f | 20261207T124319Z-java-insert-position-019318 |
| gemma2:2b | java-is-sorted | 20261207T093037Z-java-is-sorted-3a4167 | 20261207T124524Z-java-is-sorted-0a24ca |
| gemma2:2b | java-local-peaks | 20261207T093203Z-java-local-peaks-779add | 20261207T124704Z-java-local-peaks-81ae39 |
| gemma2:2b | java-most-frequent | 20261207T093600Z-java-most-frequent-fac035 | 20261207T125041Z-java-most-frequent-46b0b1 |
| gemma2:2b | java-prefix-max | 20261207T093739Z-java-prefix-max-acf7ed | 20261207T125233Z-java-prefix-max-0569a7 |
| gemma2:2b | java-remove-value | 20261207T093946Z-java-remove-value-96765c | 20261207T125420Z-java-remove-value-86ec6e |
| gemma2:2b | java-second-largest | 20261207T094320Z-java-second-largest-552d4f | 20261207T125717Z-java-second-largest-58c28c |
| gemma2:2b | java-smallest-missing-positive | 20261207T094454Z-java-smallest-missing-positive-256802 | 20261207T125904Z-java-smallest-missing-positive-c7104a |
| gemma2:2b | java-swap-pairs | 20261207T094708Z-java-swap-pairs-81ce41 | 20261207T130123Z-java-swap-pairs-e87b97 |
| gemma2:2b | python-insert-position | 20261207T095352Z-python-insert-position-3706d2 | 20261207T130642Z-python-insert-position-c9a1e0 |
| gemma2:2b | python-is-palindrome | 20261207T095448Z-python-is-palindrome-6a703b | 20261207T130740Z-python-is-palindrome-147a9b |
| gemma2:2b | python-majority-value | 20261207T095716Z-python-majority-value-07f98f | 20261207T131010Z-python-majority-value-ab7e7c |
| gemma2:2b | python-max-adjacent-diff | 20261207T095818Z-python-max-adjacent-diff-f2b8b2 | 20261207T131114Z-python-max-adjacent-diff-2e9d2d |
| gemma2:2b | python-prefix-max | 20261207T095945Z-python-prefix-max-5dae1c | 20261207T131236Z-python-prefix-max-21f6b7 |
| gemma2:2b | python-running-sum | 20261207T100136Z-python-running-sum-1e985c | 20261207T131416Z-python-running-sum-9f507c |
| gemma2:2b | python-second-largest | 20261207T100235Z-python-second-largest-22ebbf | 20261207T131453Z-python-second-largest-33bafc |
| gemma2:2b | python-smallest-missing-positive | 20261207T100325Z-python-smallest-missing-positive-d773c0 | 20261207T131552Z-python-smallest-missing-positive-5e9e2e |
| gemma2:2b | python-swap-pairs | 20261207T100447Z-python-swap-pairs-8ac73c | 20261207T131717Z-python-swap-pairs-8a4a61 |
| gemma2:2b | python-two-sum-indices | 20261207T100543Z-python-two-sum-indices-9d08f6 | 20261207T131821Z-python-two-sum-indices-f63cf4 |


## F. 같은 본문 안내 이후 결과

| 모델 | 안내 발송 | 다음 본문 변경 | 본문 비교 불가 | 안내받은 실행 | 그중 최종 통과 | 통과 실행의 안내 발송 |
| --- | --- | --- | --- | --- | --- | --- |
| qwen2.5 | 4 | 0 | 0 | 2 | 0 | 0 |
| qwen2.5:3b | 13 | 3 | 0 | 9 | 0 | 0 |
| llama3.2:3b | 6 | 2 | 0 | 6 | 1 | 1 |
| gemma2:2b | 37 | 4 | 0 | 22 | 0 | 0 |

안내가 실제 포함된 요청을 세고, 그 요청의 응답 본문을 직전 시도의 본문과 공백을 제외하고 비교했습니다. 최종 통과는 실행 단위로 중복을 제거했습니다.


## G. retry3 통과 시점과 즉시 중단

| 모델 | 2번째 통과 | 3번째 통과 | 4번째 통과 | 연산 차단 종료 | 형식 위반 종료 | 첫 답안 연산 차단 | 첫 답안 형식 위반 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen2.5 | 6 | 0 | 1 | 2 | 0 | 2 | 0 |
| qwen2.5:3b | 4 | 0 | 0 | 6 | 0 | 5 | 0 |
| llama3.2:3b | 5 | 1 | 1 | 7 | 1 | 4 | 1 |
| gemma2:2b | 0 | 0 | 0 | 1 | 0 | 1 | 0 |

차단 종료는 위반 시점에 추가 수정 없이 끝난 실행입니다. 마지막 두 열은 그중 첫 답안에서 끝난 실행입니다. 재시도 가능한 FORMAT_ERROR는 즉시 형식 위반에서 제외했습니다.


## H. 비공개 사례의 요청 포함 여부

| 모델 | 조건 | 검사한 요청 | 공개 사례와 대조한 블록 | 비공개 실패 수 포함 요청 |
| --- | --- | --- | --- | --- |
| qwen2.5 | off | 59 | 5 | 2 |
| qwen2.5 | retry3 | 65 | 11 | 5 |
| qwen2.5 | basic | 69 | 15 | 0 |
| qwen2.5:3b | off | 73 | 24 | 5 |
| qwen2.5:3b | retry3 | 109 | 64 | 15 |
| qwen2.5:3b | basic | 125 | 82 | 0 |
| llama3.2:3b | off | 76 | 83 | 18 |
| llama3.2:3b | retry3 | 113 | 154 | 39 |
| llama3.2:3b | basic | 124 | 162 | 0 |
| gemma2:2b | off | 74 | 58 | 20 |
| gemma2:2b | retry3 | 122 | 166 | 58 |
| gemma2:2b | basic | 122 | 169 | 0 |

모델 요청 기록과 프롬프트 파일을 시도별로 대조했습니다. basic 440개, off 282개, retry3 409개를 검사했습니다. 기록 불일치와 공개 사례 사양에 대응하지 않는 피드백 입력·기대값 블록은 각각 0개였습니다. basic에서 비공개 실패 수를 전달한 요청은 0개, off는 45개, retry3는 117개였습니다.

비공개 입력을 공백 없이 검색하면 qwen2.5의 python-prefix-max, retry3 세 번째 요청에서 [0, 0, 0]이 한 번 일치합니다. 직전 피드백을 대조하면 공개 6의 입력 [-4, -2, -9]에 대한 실제 출력이며 공개 기대값은 [-4, -2, -2]입니다. 같은 문자열이 비공개 1의 입력·기대값과 겹칩니다. 검사한 요청에서 비공개 사례의 판정 입력·기대값을 피드백으로 전달한 흔적은 없었습니다.


## I. 모델별 소요 시간과 제외 사유

| 모델 | 실행 | 실행별 시간 합 | 실행 오류 | 환경 문제 |
| --- | --- | --- | --- | --- |
| qwen2.5 | 150 | 0시간 30분 35.2초 | 0 | 0 |
| qwen2.5:3b | 150 | 0시간 35분 58.0초 | 0 | 0 |
| llama3.2:3b | 150 | 0시간 43분 28.1초 | 0 | 0 |
| gemma2:2b | 150 | 0시간 45분 23.2초 | 0 | 0 |

전체 명령 경과 2시간 35분 31.5초.
환경 문제·실행 오류로 집계에서 제외된 실행은 0개입니다.


## J. 문서와 실제 동작

문서에는 자체 검증에서 고정 선언을 바꾸면 RULE_VIOLATION으로 중단한다고 적혀 있습니다. 실제로 llama3.2:3b의 python-two-sum-indices가 이 상태로 끝났습니다. 같은 절의 상태 설명에서 “그 밖은 FAIL_AFTER_RETRY”라고 한 문장은 이 예외를 포함하지 못합니다.

검사한 기본 자체 검증 요청에서는 비공개 실패 수를 전달하지 않았고, 같은 본문 안내 뒤에도 남은 횟수 안에서 재요청했습니다. retry3의 연산 차단은 즉시 종료로 기록됐습니다.


## Claude의 해석 (보고를 받은 뒤 덧붙임)

위 A~J는 Codex의 보고 그대로이고, 아래는 그 자료를 읽은 것입니다.

**1. 실험이 통째로 재현됩니다.** 기존 흐름 200회의 1차 응답이 이전 실측과 200/200개 바이트까지 같았고(C), 시도별 판정과 최종 상태도 200/200개 같았습니다(D). 다른 날, 다른 커밋, 다른 실행 순서에서 나온 결과입니다. 요청마다 모델을 새로 올리면 조건 사이의 차이를 실행 순서나 우연 탓으로 돌릴 필요가 없습니다.

**2. 네 모델 합계 (과제 200개)**

| | 기존 흐름 | 재시도 3회 | basic |
|---|---|---|---|
| 최종 통과 | 120 | 123 | 129 |

**3. 고치는 횟수를 늘린 효과는 작습니다.** 재시도를 1번에서 3번으로 늘려 얻은 과제는 3개이고 잃은 과제는 없습니다. 재시도 3회에서 통과한 실행의 대부분(15/18)은 2번째 답안에서 나왔습니다(G). 처음 고쳐서 안 되면 더 시켜도 거의 안 됩니다.

**4. 수정 횟수를 맞춰도 `basic`이 조금 앞서지만 확실하지 않습니다.** 재시도 3회와 짝지으면 `basic`만 통과 9개, 재시도 3회만 통과 3개입니다(부호 검정 양측 p 약 0.15). 9개 중 연산 차단 뒤 고칠 기회로 설명되는 것은 1개(`java-sum-evens`)이고, 나머지 8개는 두 흐름의 다른 점, 즉 피드백의 문구와 비공개 사례 실패 개수를 알리는지 여부에서 나왔습니다. 어느 쪽 때문인지는 이번 설계로 가를 수 없습니다.

**5. 같은 본문을 받아도 멈추지 않게 한 변경은 효과가 거의 없었습니다.** 안내를 60번 보냈고 다음 본문이 달라진 것은 9번, 그 실행이 통과한 것은 1건입니다(F). `gemma2:2b`는 37번 안내받아 4번만 다른 본문을 냈고 통과는 없습니다. `basic`의 합계는 128에서 129가 됐습니다. 8차에서 "멈춤 규칙이 수정 기회를 버린다"고 읽었지만, 기회를 줘도 이 모델들은 같은 답을 냅니다. 한계는 규칙이 아니라 모델 쪽에 있었습니다.

**6. Python의 `raise` 차단이 기존 흐름에서 계속 실행을 끝냅니다.** 연산 제한으로 끝난 실행은 기존 흐름 14건, 재시도 3회 16건이고 그중 `raise`가 각각 8건, 10건입니다. 자체 검증에서는 고칠 기회가 있어 이 손해가 없습니다. 4번의 차이 일부가 여기서 나옵니다.

**7. 이 숫자로 말할 수 있는 범위.** 모델 넷, 과제 50개, 시드 하나. 응답이 재현되므로 표본은 과제 × 모델 200개이고, 조건 사이의 차이는 그중 3~12개 과제에서 나옵니다. "자체 검증이 기존 흐름보다 낫다"는 방향은 7·8·9차에서 일관되지만 크기는 작고(200개 중 6~9개), 통계적으로 확실한 수준은 아닙니다.

**8. 고친 것 (보고의 지적).** 자체 검증의 상태 설명에서 "그 밖은 `FAIL_AFTER_RETRY`"가 고정 선언 변경의 `RULE_VIOLATION`을 빠뜨리고 있어 문서를 고쳤습니다.
