# ml — 학습·추론·평가·분석 (Python)

자바 서비스(`src/`)와 분리한 파이썬 코드입니다. 2026-12-13에 `scripts/finetune`, `scripts/experiments`, `tools/runpod-sweep`에서 옮겼습니다. 옮기면서 동작은 바꾸지 않았습니다.

## 구조

```text
ml/
├── run.py                 설치 없이 모듈을 실행하는 진입점
├── pyproject.toml         패키지 정의 (pip install -e ml)
├── requirements.txt       학습·생성에 쓰는 버전 고정
├── src/olca_ml/
│   ├── paths.py           저장소 안의 위치
│   ├── data/              학습 자료를 만들고 검사
│   ├── training/          LoRA 학습, 조합 실행
│   ├── inference/         답안 생성, 모델 서버(HF·재생)
│   ├── evaluation/        OLCA 실행기를 돌려 판정 기록을 만듦
│   └── analysis/          기록을 읽어 비교·집계 (새로 실행하지 않음)
├── tests/                 GPU 없이 도는 시험 76개
└── runpod/                빌린 GPU로 파일을 보내고 받는 도구 (커밋 639522a의 코드를 꺼내 씀)
```

## 실행

```bash
python3 ml/run.py --list
python3 ml/run.py evaluation.run_matrix --summarize-only --out experiments/baseline-2026-12-11 --summary-out /tmp/summary
python3 -m unittest discover -s ml/tests -p "test_*.py"
```

저장소 루트에서 실행합니다. 결과 폴더(`experiments/…`)의 위치와 형식은 그대로입니다.

## 아직 하지 않은 것

지금은 파일을 계층 폴더로 옮기고 서로를 정식 import로 부르게 한 단계입니다. 파일 하나가 인자 처리, 계산, 파일 쓰기, 보고서 글을 함께 하는 것은 그대로입니다. 다음 단계에서 공통 코드(상태 이름, `runs.jsonl` 읽기)를 한 곳으로 모으고, 계산과 글 만들기를 나눕니다.

## 옛 경로와 새 경로

2026-12-13 이전의 보고서와 Codex 프롬프트에 적힌 경로는 아래와 같이 바뀌었습니다. 과거 보고서는 고치지 않았습니다.

| 옛 경로 | 새 경로 | 실행 |
|---|---|---|
| `scripts/experiments/answer_scan.py` | `ml/src/olca_ml/analysis/answer_scan.py` | `python3 ml/run.py analysis.answer_scan` |
| `scripts/finetune/collect-report.py` | `ml/src/olca_ml/analysis/collect_report.py` | `python3 ml/run.py analysis.collect_report` |
| `scripts/finetune/compare.py` | `ml/src/olca_ml/analysis/compare_lora.py` | `python3 ml/run.py analysis.compare_lora` |
| `scripts/finetune/compare-pair.py` | `ml/src/olca_ml/analysis/compare_pair.py` | `python3 ml/run.py analysis.compare_pair` |
| `scripts/experiments/compare-repeats.py` | `ml/src/olca_ml/analysis/compare_repeats.py` | `python3 ml/run.py analysis.compare_repeats` |
| `scripts/experiments/cut-requests.py` | `ml/src/olca_ml/analysis/cut_requests.py` | `python3 ml/run.py analysis.cut_requests` |
| `scripts/experiments/select-by-public.py` | `ml/src/olca_ml/analysis/select_by_public.py` | `python3 ml/run.py analysis.select_by_public` |
| `scripts/experiments/select-flow-report.py` | `ml/src/olca_ml/analysis/select_flow_report.py` | `python3 ml/run.py analysis.select_flow_report` |
| `scripts/experiments/survey-answers.py` | `ml/src/olca_ml/analysis/survey_answers.py` | `python3 ml/run.py analysis.survey_answers` |
| `scripts/experiments/temperature-compare.py` | `ml/src/olca_ml/analysis/temperature_compare.py` | `python3 ml/run.py analysis.temperature_compare` |
| `scripts/finetune/build-dataset.py` | `ml/src/olca_ml/data/build_dataset.py` | `python3 ml/run.py data.build_dataset` |
| `scripts/finetune/build-repair-dataset.py` | `ml/src/olca_ml/data/build_repair_dataset.py` | `python3 ml/run.py data.build_repair_dataset` |
| `scripts/finetune/leak-check.py` | `ml/src/olca_ml/data/leak_check.py` | `python3 ml/run.py data.leak_check` |
| `scripts/finetune/judge-sweep.py` | `ml/src/olca_ml/evaluation/judge_sweep.py` | `python3 ml/run.py evaluation.judge_sweep` |
| `scripts/experiments/rejudge.py` | `ml/src/olca_ml/evaluation/rejudge.py` | `python3 ml/run.py evaluation.rejudge` |
| `scripts/experiments/run-fix-pairs.py` | `ml/src/olca_ml/evaluation/run_fix_pairs.py` | `python3 ml/run.py evaluation.run_fix_pairs` |
| `scripts/experiments/run-matrix.py` | `ml/src/olca_ml/evaluation/run_matrix.py` | `python3 ml/run.py evaluation.run_matrix` |
| `scripts/experiments/trace-outputs.py` | `ml/src/olca_ml/evaluation/trace_outputs.py` | `python3 ml/run.py evaluation.trace_outputs` |
| `scripts/experiments/trace-variance.py` | `ml/src/olca_ml/evaluation/trace_variance.py` | `python3 ml/run.py evaluation.trace_variance` |
| `scripts/finetune/generate-batch.py` | `ml/src/olca_ml/inference/generate_batch.py` | `python3 ml/run.py inference.generate_batch` |
| `scripts/finetune/serve-hf.py` | `ml/src/olca_ml/inference/serve_hf.py` | `python3 ml/run.py inference.serve_hf` |
| `scripts/finetune/serve-replay.py` | `ml/src/olca_ml/inference/serve_replay.py` | `python3 ml/run.py inference.serve_replay` |
| `scripts/finetune/sweep.py` | `ml/src/olca_ml/training/sweep.py` | `python3 ml/run.py training.sweep` |
| `scripts/finetune/train-lora.py` | `ml/src/olca_ml/training/train_lora.py` | `python3 ml/run.py training.train_lora` |
| `scripts/finetune/train-pair.py` | `ml/src/olca_ml/training/train_pair.py` | `python3 ml/run.py training.train_pair` |
| `scripts/finetune/test_*.py`, `scripts/experiments/test_*.py` | `ml/tests/test_*.py` | `python3 -m unittest discover -s ml/tests -p "test_*.py"` |
| `scripts/finetune/requirements.txt` | `ml/requirements.txt` | |
| `tools/runpod-sweep/` | `ml/runpod/` | |
