"""저장소 안의 위치. 스크립트마다 따로 계산하지 않고 여기서만 정한다."""
import sys
from pathlib import Path

# ml/src/olca_ml/paths.py → 저장소 루트
REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TASKS_DIR = REPO_ROOT / "coding-tasks-v2"
SRC_ROOT = Path(__file__).resolve().parents[1]


def module_command(module):
    """내장 Python은 PYTHONPATH를 무시하므로 자식도 저장소 진입점으로 띄운다."""
    launcher = SRC_ROOT.parent / "run.py"
    if sys.flags.ignore_environment and launcher.is_file():
        return [sys.executable, "-X", "utf8", "-B", str(launcher), module]
    return [sys.executable, "-m", "olca_ml." + module]
