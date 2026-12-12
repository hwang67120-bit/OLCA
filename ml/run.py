#!/usr/bin/env python3
"""설치 없이 olca_ml의 모듈을 실행한다.

  python3 ml/run.py evaluation.run_matrix --out experiments/first ...
  python3 ml/run.py training.train_lora --data ... --fold 0 --out ...
  python3 ml/run.py --list

`pip install -e ml` 로 설치했다면 `python -m olca_ml.evaluation.run_matrix` 와 같다.
이 스크립트가 띄운 프로세스가 다시 olca_ml 모듈을 실행할 수 있도록 PYTHONPATH에 ml/src를 넣는다.
"""
import os
import runpy
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"


def modules():
    return sorted("%s.%s" % (path.parent.name, path.stem) for path in (SRC / "olca_ml").glob("*/*.py")
                  if path.stem != "__init__")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "--list"):
        print(__doc__.strip() + "\n\n실행할 수 있는 모듈:\n  " + "\n  ".join(modules()))
        return 0 if len(sys.argv) >= 2 else 2
    name = sys.argv[1]
    if name not in modules():
        print("없는 모듈입니다: %s (python3 ml/run.py --list)" % name, file=sys.stderr)
        return 2
    sys.path.insert(0, str(SRC))
    known = os.environ.get("PYTHONPATH", "")
    if str(SRC) not in known.split(os.pathsep):
        os.environ["PYTHONPATH"] = str(SRC) + (os.pathsep + known if known else "")
    sys.argv = ["olca_ml." + name] + sys.argv[2:]
    runpy.run_module("olca_ml." + name, run_name="__main__", alter_sys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
