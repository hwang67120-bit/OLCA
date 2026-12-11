# 길이 제한으로 끝난 응답의 요청별 집계

대상: `/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/lora-leak/eval/leak-s2` · 실행 50회 · 요청 52개 · model-requests.json이 없는 실행 0회

## 요청 종류별

종류는 요청의 purpose에서 시도 번호를 뗀 것입니다(answer: 답안, analysis: 원인 분석).

| 모델 | 흐름 | 종류 | 요청 | 응답 기록 | 길이 제한으로 끝남 | 생성 토큰이 한도와 같음 |
|---|---|---|---:|---:|---:|---:|
| lora-leak-s2 | off | answer | 52 | 52 | 2 | 2 |

## 잘린 응답이 있던 실행과 없던 실행

| 모델 | 흐름 | 잘린 응답 | 실행 | 최종 통과 |
|---|---|---|---:|---:|
| lora-leak-s2 | off | 없음 | 49 | 48 |
| lora-leak-s2 | off | 있음 | 1 | 0 |

## 잘린 요청 목록

| 모델 | 흐름 | 과제 | purpose | 한도 | 생성 토큰 | 실행의 최종 상태 | 실행 id |
|---|---|---|---|---:|---:|---|---|
| lora-leak-s2 | off | python-smallest-missing-positive | answer-1 | 1024 | 1024 | FAIL_AFTER_RETRY | 20261211T114145Z-python-smallest-missing-positive-40010a |
| lora-leak-s2 | off | python-smallest-missing-positive | answer-2 | 1024 | 1024 | FAIL_AFTER_RETRY | 20261211T114145Z-python-smallest-missing-positive-40010a |
