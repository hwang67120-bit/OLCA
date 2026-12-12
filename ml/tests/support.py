"""시험이 olca_ml을 찾을 수 있게 경로를 잡는다. 시험 파일마다 맨 위에서 import 한다.

시험이 띄우는 프로세스(python -m olca_ml.…)도 찾을 수 있도록 PYTHONPATH에도 넣는다.
"""
import os
import sys
from pathlib import Path

SRC = str(Path(__file__).resolve().parents[1] / "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
_known = os.environ.get("PYTHONPATH", "")
if SRC not in _known.split(os.pathsep):
    os.environ["PYTHONPATH"] = SRC + (os.pathsep + _known if _known else "")
