"""Run scoring fixtures and verify a development-only laptop snapshot under LIVE."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from live_job import live_job
from reasoning_score import score, AXES


def fixtures(ui):
    manifest, rows = [], []
    for axis in AXES:
        for i in range(25):
            family = axis + str(i)
            for j in range(1, 3 if axis in ("change","wording") else 2):
                task = family+"-"+str(j)
                manifest.append(dict(id=family,axis=axis,part="final",task=task,variant=j))
                for lang in ("java","python"):
                    rows.append(dict(taskId=lang+"-"+task,attempts=1,evidence=False,selfCheck="first",
                        temperature=0,status="FAIL_AFTER_RETRY",firstOutcome="TESTS_FAILED",
                        firstPublicFailed=0,firstHoldoutFailed=1))
    def verify(title, expected):
        try:
            actual = score(manifest, rows, "final")["total"]
        except ValueError:
            actual = None
        ui.checked(title, str(actual) if actual is not None else "집계 보류", actual==expected)
        if actual != expected:
            raise RuntimeError(title)
    verify("전부 비공개 실패",0)
    for r in rows:
        if r["taskId"].startswith("java-change0-"):
            r.update(status="PASS_FIRST_TRY",firstOutcome="PASSED",firstHoldoutFailed=0)
    verify("한 언어만 변형 쌍 통과",.5)
    for r in rows:
        r.update(status="PASS_FIRST_TRY",firstOutcome="PASSED",firstHoldoutFailed=0)
    verify("전부 통과",100)
    rows.pop()
    verify("첫 답 누락",None)
    rows.append(rows[0])
    verify("중복 기록",None)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--remote",required=True)
    p.add_argument("--log",type=Path,required=True)
    args=p.parse_args()
    root=shlex.quote(args.remote)
    with live_job("13단계 · 개발 평가 준비","채점 규칙 · 파일 해시 · 첫 답과 판정 환경",10,args.log) as ui:
        fixtures(ui)
        digest=hashlib.sha256((args.source/"sha256.json").read_bytes()).hexdigest()
        ssh=["ssh","-T","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes","-i",
             str(Path.home()/".ssh/id_ed25519_olca"),"mycom@192.168.0.109"]
        def remote(title,cmd):
            ui.phase(title)
            r=subprocess.run(ssh+[f"set -eu; cd {root}/code; "+cmd],capture_output=True,encoding="utf8",errors="replace")
            ui.checked(title,"완료" if not r.returncode else "중단",not r.returncode)
            if r.returncode:
                print(r.stderr[-500:])
                raise SystemExit(r.returncode)
        audit="""import json,hashlib,pathlib
p=pathlib.Path('../input/dev')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(p/'sha256.json')==%r
assert len(list((p/'tasks').glob('*/task.properties')))==60
assert all(sha(p/f)==v for f,v in json.loads((p/'sha256.json').read_text()).items())
"""%digest
        remote("노트북 개발 자료 60개", "/usr/bin/python3.12 -B -c "+shlex.quote(audit))
        remote("판정 이미지와 실행기", """test "$(git rev-parse HEAD)" = be9b24e9b48c6096e58fc4bf6ea3890acac12065; test "$(docker image inspect --format '{{.Id}}' olca-rerun-verifier:local)" = sha256:62dd85dacb0e33ae9572c4638b967bc51afd8cc2031a269f48a7b2554d236f62; bash -n scripts/coding/judge-attempt.sh""")
        remote("첫 답 실패 후 추가 요청과 피드백이 없는지 확인", """export JAVA_HOME=$HOME/.sdkman/candidates/java/current; export PATH="$JAVA_HOME/bin:$PATH"; ./gradlew --offline -q test --tests '*CodingRunnerTest.firstOnlyStopsOnFirstFailureWithoutFeedback' --tests '*CodingRunnerTest.baseFlowCanRetryMoreThanOnceWhenAsked'""")
        remote("Python 측정기와 첫 답 흐름", """export PYTHONDONTWRITEBYTECODE=1; /usr/bin/python3.12 -m unittest discover -s ml/tests -p 'test_run_matrix.py'; PYTHONPATH=ml/src /usr/bin/python3.12 -c 'from olca_ml.evaluation.run_matrix import runnable_flows, options_of, variant; assert runnable_flows("first,off")==["first", None]; assert options_of("off","first")==([False],["first"]); assert variant("base","first") != "base"'""")
        remote("오프라인 클래스패스 구성", """export JAVA_HOME=$HOME/.sdkman/candidates/java/current; export PATH="$JAVA_HOME/bin:$PATH"; ./gradlew --offline -q codingClasspath > ../classpath.txt; grep -q '^CODING_CLASSPATH=.' ../classpath.txt""")


if __name__=="__main__":
    main()
