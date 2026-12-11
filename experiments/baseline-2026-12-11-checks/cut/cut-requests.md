# 길이 제한으로 끝난 응답의 요청별 집계

대상: `/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/baseline-2026-12-11` · 실행 800회 · 요청 1630개 · model-requests.json이 없는 실행 0회

## 요청 종류별

종류는 요청의 purpose에서 시도 번호를 뗀 것입니다(answer: 답안, analysis: 원인 분석).

| 모델 | 흐름 | 종류 | 요청 | 응답 기록 | 길이 제한으로 끝남 | 생성 토큰이 한도와 같음 |
|---|---|---|---:|---:|---:|---:|
| gemma2:2b | basic | answer | 119 | 119 | 0 | 0 |
| gemma2:2b | diagnose | analysis | 66 | 66 | 1 | 1 |
| gemma2:2b | diagnose | answer | 119 | 119 | 0 | 0 |
| gemma2:2b | off | answer | 73 | 73 | 0 | 0 |
| gemma2:2b | retry3 | answer | 119 | 119 | 0 | 0 |
| llama3.2:3b | basic | answer | 104 | 104 | 0 | 0 |
| llama3.2:3b | diagnose | analysis | 43 | 43 | 18 | 19 |
| llama3.2:3b | diagnose | answer | 110 | 110 | 0 | 0 |
| llama3.2:3b | off | answer | 72 | 72 | 0 | 0 |
| llama3.2:3b | retry3 | answer | 93 | 93 | 0 | 0 |
| qwen2.5 | basic | answer | 71 | 71 | 0 | 0 |
| qwen2.5 | diagnose | analysis | 9 | 9 | 0 | 0 |
| qwen2.5 | diagnose | answer | 66 | 66 | 0 | 0 |
| qwen2.5 | off | answer | 58 | 58 | 0 | 0 |
| qwen2.5 | retry3 | answer | 66 | 66 | 0 | 0 |
| qwen2.5:3b | basic | answer | 108 | 108 | 0 | 0 |
| qwen2.5:3b | diagnose | analysis | 41 | 41 | 4 | 4 |
| qwen2.5:3b | diagnose | answer | 109 | 109 | 0 | 0 |
| qwen2.5:3b | off | answer | 72 | 72 | 0 | 0 |
| qwen2.5:3b | retry3 | answer | 112 | 112 | 0 | 0 |

## 잘린 응답이 있던 실행과 없던 실행

| 모델 | 흐름 | 잘린 응답 | 실행 | 최종 통과 |
|---|---|---|---:|---:|
| gemma2:2b | basic | 없음 | 50 | 27 |
| gemma2:2b | diagnose | 없음 | 49 | 27 |
| gemma2:2b | diagnose | 있음 | 1 | 0 |
| gemma2:2b | off | 없음 | 50 | 27 |
| gemma2:2b | retry3 | 없음 | 50 | 27 |
| llama3.2:3b | basic | 없음 | 50 | 33 |
| llama3.2:3b | diagnose | 없음 | 38 | 29 |
| llama3.2:3b | diagnose | 있음 | 12 | 1 |
| llama3.2:3b | off | 없음 | 50 | 35 |
| llama3.2:3b | retry3 | 없음 | 50 | 37 |
| qwen2.5 | basic | 없음 | 50 | 44 |
| qwen2.5 | diagnose | 없음 | 50 | 47 |
| qwen2.5 | off | 없음 | 50 | 45 |
| qwen2.5 | retry3 | 없음 | 50 | 45 |
| qwen2.5:3b | basic | 없음 | 50 | 32 |
| qwen2.5:3b | diagnose | 없음 | 47 | 31 |
| qwen2.5:3b | diagnose | 있음 | 3 | 0 |
| qwen2.5:3b | off | 없음 | 50 | 29 |
| qwen2.5:3b | retry3 | 없음 | 50 | 29 |

## 잘린 요청 목록

| 모델 | 흐름 | 과제 | purpose | 한도 | 생성 토큰 | 실행의 최종 상태 | 실행 id |
|---|---|---|---|---:|---:|---|---|
| qwen2.5:3b | diagnose | java-smallest-missing-positive | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T215332Z-java-smallest-missing-positive-1c64a2 |
| qwen2.5:3b | diagnose | java-smallest-missing-positive | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T215332Z-java-smallest-missing-positive-1c64a2 |
| qwen2.5:3b | diagnose | python-insert-position | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T221412Z-python-insert-position-682b89 |
| qwen2.5:3b | diagnose | python-most-frequent | analysis-2 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T222222Z-python-most-frequent-d01890 |
| llama3.2:3b | diagnose | java-most-frequent | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T230149Z-java-most-frequent-75d657 |
| llama3.2:3b | diagnose | java-smallest-missing-positive | analysis-2 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T231729Z-java-smallest-missing-positive-123315 |
| llama3.2:3b | diagnose | java-smallest-missing-positive | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T231729Z-java-smallest-missing-positive-123315 |
| llama3.2:3b | diagnose | java-unique-only | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T232601Z-java-unique-only-178d46 |
| llama3.2:3b | diagnose | python-chunk-sums | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T232830Z-python-chunk-sums-d3681a |
| llama3.2:3b | diagnose | python-count-distinct | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T233144Z-python-count-distinct-1e1141 |
| llama3.2:3b | diagnose | python-count-distinct | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T233144Z-python-count-distinct-1e1141 |
| llama3.2:3b | diagnose | python-dedupe-first-occurrence | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T233443Z-python-dedupe-first-occurrence-c11fba |
| llama3.2:3b | diagnose | python-has-pair-sum | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T233725Z-python-has-pair-sum-68088f |
| llama3.2:3b | diagnose | python-has-pair-sum | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T233725Z-python-has-pair-sum-68088f |
| llama3.2:3b | diagnose | python-is-sorted | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T234029Z-python-is-sorted-706701 |
| llama3.2:3b | diagnose | python-is-sorted | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T234029Z-python-is-sorted-706701 |
| llama3.2:3b | diagnose | python-second-largest | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T235133Z-python-second-largest-e0409d |
| llama3.2:3b | diagnose | python-smallest-missing-positive | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T235323Z-python-smallest-missing-positive-35d669 |
| llama3.2:3b | diagnose | python-sum-evens | analysis-2 | 400 | 400 | PASS_AFTER_FIX | 20261210T235457Z-python-sum-evens-39e7f0 |
| llama3.2:3b | diagnose | python-sum-evens | analysis-3 | 400 | 400 | PASS_AFTER_FIX | 20261210T235457Z-python-sum-evens-39e7f0 |
| llama3.2:3b | diagnose | python-swap-pairs | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T235703Z-python-swap-pairs-9420f4 |
| llama3.2:3b | diagnose | python-swap-pairs | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T235703Z-python-swap-pairs-9420f4 |
| gemma2:2b | diagnose | python-swap-pairs | analysis-2 | 400 | 400 | FAIL_AFTER_RETRY | 20261211T014509Z-python-swap-pairs-3ad0d3 |
