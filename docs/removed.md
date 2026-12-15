# 저장소에서 걷어낸 것

2026-12-15에 정리했습니다.

저장소에는 최종 흐름(재시도, 후보 선택)과 LoRA 학습 코드만 남겼습니다. 나머지는 Git 기록에 있습니다.

| 걷어낸 것 | 마지막으로 들어 있는 커밋 |
|---|---|
| 처음의 Java/Spring 공식 문서 검색(RAG) 챗봇, 그 평가셋(47개), 배포용 Docker 설정 | `6ca8988` |
| 효과가 없던 실험 흐름: 근거 문서 넣기, 자체 검증, 풀이 먼저 쓰기, 예시 먼저 보여 주기 | `02c9e16` |
| 일회성 추적·재채점 도구, 첫 판 과제 폴더 `coding-tasks/` | `02c9e16` |

- 그 실험들의 결과와 해석은 `docs/experiments/`에, 측정 원본은 `experiments/`에 그대로 있습니다. 집계 도구는 그 원본을 다시 집계할 수 있습니다.
- 2026-12-15 이전의 보고서에 나오는 경로와 명령(`scripts/dev/`, `scripts/knowledge/`, `coding-tasks/`, `--self-check`, `--no-evidence` 등)은 위 커밋 기준입니다.
- 판정용 이미지 정의는 `scripts/dev/ai-verification-sandbox.Dockerfile`에서 `scripts/coding/judge.Dockerfile`로 옮겼습니다.
