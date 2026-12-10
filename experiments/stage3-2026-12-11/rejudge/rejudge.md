# 저장된 답안의 재채점

원본 기록: `experiments/aa-2026-12-10/run1`
새 과제 폴더: `coding-tasks-v2` · 기준 과제 폴더: `/home/mycom/work/olca-rerun-h3WWDymx/code/coding-tasks` · 판정 환경: docker

모델은 부르지 않았고, 저장된 본문을 그대로 넣어 1차 판정만 읽었습니다. 같은 본문은 한 번만 채점했습니다.

## 과제 버전 대조

| 과제 | 모델 요청에 들어가는 것 | 사례 수(기준 → 새) | 유지 | 삭제 | 추가 |
|---|---|---|---:|---:|---:|
| java-is-palindrome | 같음 | 10 → 15 | 10 | 0 | 5 |
| python-is-palindrome | 같음 | 10 → 15 | 10 | 0 | 5 |

모델 요청에 들어가는 것이 다르면 저장된 답안은 다른 요청에 대한 답이므로, 재채점 결과를 새 측정 대신 쓸 수 없습니다.

## 판정 변화 (고유 본문 수 / 그 본문이 나온 시도 수)

| 과제 | 원래 판정 | 새 판정 | 고유 본문 | 시도 | 동일성 비교 후보가 있는 본문 |
|---|---|---|---:|---:|---:|
| java-is-palindrome | PASSED | PASSED | 1 | 4 | 0 |
| java-is-palindrome | PASSED | TESTS_FAILED | 2 | 8 | 2 |
| java-is-palindrome | TESTS_FAILED | TESTS_FAILED | 1 | 14 | 1 |
| python-is-palindrome | PASSED | PASSED | 3 | 9 | 0 |
| python-is-palindrome | TESTS_FAILED | TESTS_FAILED | 5 | 27 | 0 |

동일성 비교 후보: Java는 상자에 든 정수 둘을 `==`/`!=`로, Python은 None·참·거짓이 아닌 값을 `is`로 견주는 줄이 있는 본문입니다. 타입 정보 없이 글자만 보고 고른 것이라 놓치거나 잘못 잡을 수 있습니다.

## 원래 통과했다가 새 버전에서 통과하지 못한 본문

| 과제 | 본문 SHA-256 앞 12자 | 새 판정 | 공개 실패 | 비공개 실패 | 원래 통과한 시도 수 | 동일성 비교 후보 줄 수 | 예시 실행 id (시도) |
|---|---|---|---:|---:|---:|---:|---|
| java-is-palindrome | 76b6e65f4d92 | TESTS_FAILED | 0 | 4 | 4 | 1 | 20261210T091737Z-java-is-palindrome-596f55 (1) |
| java-is-palindrome | ccec4dc3771f | TESTS_FAILED | 0 | 4 | 4 | 1 | 20261210T075824Z-java-is-palindrome-8e6616 (1) |

## 원래 통과하지 못했다가 새 버전에서 통과한 본문

0개. 사례를 더하기만 했다면 0이어야 합니다.

## 다시 채점하지 못한 것

재채점 중 환경 문제로 판정을 얻지 못한 본문 0개.
