"""Run isolated memory unit tests and stream Gradle events to the local viewer."""
import argparse
from pathlib import Path
import shlex
import subprocess
import sys

# Embedded Windows Python may omit the script directory from sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from live_job import live_job


INIT = """allprojects {
    tasks.withType(Test).configureEach {
        beforeTest { d -> println "olca-start " + d.className + " " + d.name }
        afterTest { d,r -> println "olca-result " + r.resultType + " " + d.className + " " + d.name }
    }
}"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ssh",required=True)
    parser.add_argument("--identity",required=True)
    parser.add_argument("--repo",required=True)
    parser.add_argument("--expected",required=True,type=int)
    parser.add_argument("--log",required=True,type=Path)
    parser.add_argument("--policy-stage", type=int, choices=(9, 10))
    args=parser.parse_args()
    if args.ssh.startswith("-"):
        parser.error("invalid destination")
    args.log.parent.mkdir(exist_ok=True,parents=True)
    extra = " --tests '*RequirementAnalyzerTest'" if args.policy_stage else ""
    if args.policy_stage == 10:
        extra += " --tests '*MemoryDecisionEngineTest'"
    job = f"""set -eu
cd {shlex.quote(args.repo)}
export JAVA_HOME="$HOME/.sdkman/candidates/java/current"
export PATH="$JAVA_HOME/bin:$PATH"
init=$(mktemp --suffix=.gradle)
trap 'rm -f "$init"' EXIT
cat > "$init" <<'EOF'
{INIT}
EOF
./gradlew --offline --console plain --init-script "$init" test --tests '*CodingMemoryTest' --tests '*RequestContextTest'{extra} --rerun-tasks
"""
    command = ["ssh","-T","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes","-i",args.identity,
               args.ssh, job]
    with live_job("OLCA · 기억 검색 및 요청 구성 단위 시험","Gradle 시험 실행 중 · 모델 호출 없음",
                  args.expected,args.log) as ui:
        ui.phase("Gradle 오프라인 빌드 및 시험 준비")
        with subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                              encoding="utf8",errors="replace",text=True) as proc:
            for line in proc.stdout:
                if line.startswith("olca-start "):
                    ui.phase("시험 시작 · " + line.split()[-1])
                elif line.startswith("olca-result "):
                    _,state,group,name=line.strip().split(" ",3)
                    ui.checked(name,group.split(".")[-1]+" / "+state,state=="SUCCESS")
                    print(state,name,flush=True)
                elif "FAILED" in line or "BUILD " in line or "error:" in line:
                    print(line.strip()[:240],flush=True)
        if proc.returncode or ui.done!=args.expected or ui.errors:
            raise SystemExit("unit test results inconsistent or failed")


if __name__=="__main__":
    main()
