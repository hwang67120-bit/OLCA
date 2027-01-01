# ml — 학습·추론·평가·분석 (Python)

자바 실행기(`src/`)와 분리한 파이썬 코드입니다. 2026-12-13에 `scripts/finetune`, `scripts/experiments`, `tools/runpod-sweep`에서 옮겼습니다. 옮기면서 동작은 바꾸지 않았습니다.

## 구조

```text
ml/
├── run.py                 설치 없이 모듈을 실행하는 진입점
├── pyproject.toml         패키지 정의 (pip install -e ml)
├── requirements.txt       학습·생성에 쓰는 버전 고정
├── src/olca_ml/
│   ├── paths.py           저장소 안의 위치
│   ├── domain/            실행 기록에 쓰이는 이름 (상태 등)
│   ├── data/              학습 자료를 만들고 검사
│   ├── training/          LoRA 학습, 조합 실행
│   ├── inference/         답안 생성, 모델 서버(HF·재생)
│   ├── evaluation/        OLCA 실행기를 돌려 판정 기록을 만듦
│   └── analysis/          기록을 읽어 비교·집계 (새로 실행하지 않음)
├── tests/                 GPU 없이 도는 시험 61개
└── runpod/                빌린 GPU로 파일을 보내고 받는 도구 (커밋 639522a의 코드를 꺼내 씀)
```

## 무엇이 남아 있나

2026-12-15에 실험에만 쓰던 도구를 걷어냈습니다. 남은 것은 세 묶음입니다.

| 묶음 | 모듈 |
|---|---|
| 측정과 집계 | `evaluation.run_matrix`, `analysis.select_flow_report`, `analysis.unsolved_tasks`, `analysis.blocked_reasons`, `analysis.time_breakdown`, `analysis.temperature_compare`, `analysis.compare_repeats` |
| LoRA 학습 | `data.*`(학습 자료 만들기, 누출 검사), `training.*`(학습, 조합 실행), `inference.generate_batch`, `inference.serve_hf` |
| LoRA 평가 | `inference.serve_replay`(만들어 둔 답을 모델 서버처럼 돌려줌), `evaluation.judge_sweep`(그 답을 실행기로 판정), `analysis.compare_lora`, `analysis.compare_pair`, `analysis.collect_report` |

지운 것: 응답 추적(`trace_outputs`, `trace_variance`), 저장된 답 다시 채점(`rejudge`, `answer_scan`, `survey_answers`), 수정 단계만 비교(`run_fix_pairs`), 일회성 집계(`cut_requests`, `select_by_public`). 이 도구들이 만든 보고서는 `docs/experiments/`에, 코드는 커밋 `02c9e16`에 있습니다. `analysis.compare_pair`는 `run_fix_pairs`가 남긴 기록을 읽는 도구라 남겼고, 그 기록을 새로 만들 수는 없습니다.

## 실행

```bash
python3 ml/run.py --list
python3 ml/run.py evaluation.run_matrix --summarize-only --out experiments/baseline-2026-12-11 --summary-out /tmp/summary
python3 -m unittest discover -s ml/tests -p "test_*.py"
```

저장소 루트에서 실행합니다. 결과 폴더(`experiments/…`)의 위치와 형식은 그대로입니다.

## 계층화 진행 상황

| 단계 | 내용 | 상태 |
|---|---|---|
| 1 | 파일을 계층 폴더로 옮기고 서로를 정식 import로 부름 | 끝남 (`6a32522`) |
| 2a | 상태 이름을 `domain/status.py` 한 곳으로 모음 (11개 파일에 복사돼 있었음) | 끝남 |
| 2b | 기록 읽기(`runs.jsonl`, `conditions.json`)를 `io` 계층으로 모음 | 안 함 |
| 3 | 파일마다 계산과 글 만들기(Markdown)를 나누고, 인자 처리를 `cli`로 뺌 | 안 함 |

2a에서 달라진 것: 통과로 세는 상태에 `PASS_SELECTED`(후보 선택 흐름)가 모든 집계에 들어갑니다. 전에는 9개 파일이 이 상태를 몰라, 후보 선택 흐름의 폴더를 넣으면 통과를 실패로 셌을 것입니다. 그 상태가 없는 기존 기록의 집계는 그대로입니다(출력 대조로 확인). 학습 자료를 고르는 `data` 계층은 일부러 넣지 않았습니다(`PASS_STATUSES_FOR_TRAINING_DATA`).

## 기억 검색 기록을 분석할 때

`analysis.select_flow_report`, `analysis.unsolved_tasks`, `analysis.blocked_reasons`, `analysis.time_breakdown`, `analysis.temperature_compare`의 CLI는 기본적으로 `--memory both`를 사용한다. `--memory off` 또는 `--memory on`으로 한 조건만 고를 수 있다. 이 구분은 검색을 요청했는지에 따른다. 검색 결과가 비어도 켠 조건에 남는다.

- 한 조건만 있으면 JSON 최상위 `memory`가 `off` 또는 `on`이다. 두 조건이 있으면 기존 필드에는 끔 집계를 유지하고, 켬 집계는 `memoryOn` 아래 같은 형식으로 둔다. Markdown은 조건별로 표를 나눈다. 흐름과 검색 설정에 맞는 기록이 전혀 없으면 종료 코드 2다.
- 학습용 첫 요청은 `result.json`, `memory.json`, `runs.jsonl`의 검색 정보를 대조한다. 실제로 기억이 붙은 요청과 손상된 검색 기록은 후보에서 뺀다. 이 규칙은 프롬프트 선별에 적용한다. 통과한 답안과 수정 쌍의 선별 기준은 별도다.
- 기존 자료 재집계는 `evaluation.run_matrix --summarize-only --out <원본 폴더> --summary-out <별도 폴더>`를 사용한다. 새 실행은 시드를 요청 순서로 보존한다. 이전 기록에 정렬된 고유값만 남은 경우에는 원래 요청 순서나 중복을 복원하지 않는다.

## 옛 경로와 새 경로

2026-12-13 이전의 보고서와 Codex 프롬프트에 적힌 경로는 아래와 같이 바뀌었습니다. 과거 보고서는 고치지 않았습니다.

| 옛 경로 | 새 경로 | 실행 |
|---|---|---|
| `scripts/experiments/answer_scan.py` | 지움 (커밋 `02c9e16`에 있음) | - |
| `scripts/finetune/collect-report.py` | `ml/src/olca_ml/analysis/collect_report.py` | `python3 ml/run.py analysis.collect_report` |
| `scripts/finetune/compare.py` | `ml/src/olca_ml/analysis/compare_lora.py` | `python3 ml/run.py analysis.compare_lora` |
| `scripts/finetune/compare-pair.py` | `ml/src/olca_ml/analysis/compare_pair.py` | `python3 ml/run.py analysis.compare_pair` |
| `scripts/experiments/compare-repeats.py` | `ml/src/olca_ml/analysis/compare_repeats.py` | `python3 ml/run.py analysis.compare_repeats` |
| `scripts/experiments/cut-requests.py` | 지움 (커밋 `02c9e16`에 있음) | - |
| `scripts/experiments/select-by-public.py` | 지움 (커밋 `02c9e16`에 있음) | - |
| `scripts/experiments/select-flow-report.py` | `ml/src/olca_ml/analysis/select_flow_report.py` | `python3 ml/run.py analysis.select_flow_report` |
| `scripts/experiments/survey-answers.py` | 지움 (커밋 `02c9e16`에 있음) | - |
| `scripts/experiments/temperature-compare.py` | `ml/src/olca_ml/analysis/temperature_compare.py` | `python3 ml/run.py analysis.temperature_compare` |
| `scripts/finetune/build-dataset.py` | `ml/src/olca_ml/data/build_dataset.py` | `python3 ml/run.py data.build_dataset` |
| `scripts/finetune/build-repair-dataset.py` | `ml/src/olca_ml/data/build_repair_dataset.py` | `python3 ml/run.py data.build_repair_dataset` |
| `scripts/finetune/leak-check.py` | `ml/src/olca_ml/data/leak_check.py` | `python3 ml/run.py data.leak_check` |
| `scripts/finetune/judge-sweep.py` | `ml/src/olca_ml/evaluation/judge_sweep.py` | `python3 ml/run.py evaluation.judge_sweep` |
| `scripts/experiments/rejudge.py` | 지움 (커밋 `02c9e16`에 있음) | - |
| `scripts/experiments/run-fix-pairs.py` | 지움 (커밋 `02c9e16`에 있음) | - |
| `scripts/experiments/run-matrix.py` | `ml/src/olca_ml/evaluation/run_matrix.py` | `python3 ml/run.py evaluation.run_matrix` |
| `scripts/experiments/trace-outputs.py` | 지움 (커밋 `02c9e16`에 있음) | - |
| `scripts/experiments/trace-variance.py` | 지움 (커밋 `02c9e16`에 있음) | - |
| `scripts/finetune/generate-batch.py` | `ml/src/olca_ml/inference/generate_batch.py` | `python3 ml/run.py inference.generate_batch` |
| `scripts/finetune/serve-hf.py` | `ml/src/olca_ml/inference/serve_hf.py` | `python3 ml/run.py inference.serve_hf` |
| `scripts/finetune/serve-replay.py` | `ml/src/olca_ml/inference/serve_replay.py` | `python3 ml/run.py inference.serve_replay` |
| `scripts/finetune/sweep.py` | `ml/src/olca_ml/training/sweep.py` | `python3 ml/run.py training.sweep` |
| `scripts/finetune/train-lora.py` | `ml/src/olca_ml/training/train_lora.py` | `python3 ml/run.py training.train_lora` |
| `scripts/finetune/train-pair.py` | `ml/src/olca_ml/training/train_pair.py` | `python3 ml/run.py training.train_pair` |
| `scripts/finetune/test_*.py`, `scripts/experiments/test_*.py` | `ml/tests/test_*.py` | `python3 -m unittest discover -s ml/tests -p "test_*.py"` |
| `scripts/finetune/requirements.txt` | `ml/requirements.txt` | |
| `tools/runpod-sweep/` | `ml/runpod/` | |
