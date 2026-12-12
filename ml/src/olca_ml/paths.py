"""저장소 안의 위치. 스크립트마다 따로 계산하지 않고 여기서만 정한다."""
from pathlib import Path

# ml/src/olca_ml/paths.py → 저장소 루트
REPO_ROOT = Path(__file__).resolve().parents[3]
SRC_ROOT = Path(__file__).resolve().parents[1]
