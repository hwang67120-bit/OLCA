# 길이 제한으로 끝난 응답의 요청별 집계

대상: `/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/temperature/t08` · 실행 600회 · 요청 852개 · model-requests.json이 없는 실행 0회

## 요청 종류별

종류는 요청의 purpose에서 시도 번호를 뗀 것입니다(answer: 답안, analysis: 원인 분석).

| 모델 | 흐름 | 종류 | 요청 | 응답 기록 | 길이 제한으로 끝남 | 생성 토큰이 한도와 같음 |
|---|---|---|---:|---:|---:|---:|
| gemma2:2b | off | answer | 224 | 224 | 0 | 0 |
| llama3.2:3b | off | answer | 233 | 233 | 1 | 1 |
| qwen2.5 | off | answer | 174 | 174 | 0 | 0 |
| qwen2.5:3b | off | answer | 221 | 221 | 0 | 0 |

## 잘린 응답이 있던 실행과 없던 실행

| 모델 | 흐름 | 잘린 응답 | 실행 | 최종 통과 |
|---|---|---|---:|---:|
| gemma2:2b | off | 없음 | 150 | 77 |
| llama3.2:3b | off | 없음 | 149 | 70 |
| llama3.2:3b | off | 있음 | 1 | 0 |
| qwen2.5 | off | 없음 | 150 | 134 |
| qwen2.5:3b | off | 없음 | 150 | 81 |

## 잘린 요청 목록

| 모델 | 흐름 | 과제 | purpose | 한도 | 생성 토큰 | 실행의 최종 상태 | 실행 id |
|---|---|---|---|---:|---:|---|---|
| llama3.2:3b | off | python-swap-pairs | answer-2 | 1024 | 1024 | FAIL_AFTER_RETRY | 20261211T143920Z-python-swap-pairs-cb2015 |
