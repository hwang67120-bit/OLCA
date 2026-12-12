pod가 아직 켜져 있음 — 콘솔에서 직접 정지 필요 (pod l22fgj6fvnaxwy)

# RunPod 학습 조합 실행 기록

측정 커밋 639522a7cee4b15eb24f3f7996972c97d4142846. 시각은 KST.

## 환경과 시각

첫 시도는 16:25:39에 로그인해 RTX A6000 (49140 MiB), NVIDIA 드라이버 595.112.07, CUDA 13.2, Python 3.12.3, torch 2.8.0+cu129와 CUDA 사용 가능 상태를 확인했다. 루트 파일시스템 50G, 가용 50G. 16:27:00에 데이터 8개 해시 일치. pip가 externally-managed-environment로 종료됐고 16:28쯤 중단했다. runpodctl은 API 키 없음으로 종료됐고 16:28:08에 SSH가 응답했다.

후속 요청으로 가상 환경을 사용했다. 새 T0는 2026-12-12 16:29:51 KST. 기존 파일과 데이터 SHA-256 일치를 확인했다. venv 생성 성공. 가상 환경에서 torch 2.8.0+cu129, CUDA True. pip의 설치 완료 출력은 다음과 같다.

~~~text
Successfully installed accelerate-1.15.0 bitsandbytes-0.50.2 hf-xet-1.8.2 huggingface-hub-0.36.2 peft-0.21.2 regex-2026.12.10 safetensors-0.8.0 tokenizers-0.22.2 tqdm-4.70.1 transformers-4.57.6
~~~

## 중단 지점

설치 후 버전 및 CUDA 확인 명령의 SSH 종료 코드 255. Python의 종료 상태와 import 결과는 확인할 수 없었다.

~~~text
Connection closed by 38.147.83.29 port 44125
~~~

프로세스 확인 시각 2026-12-12T16:31:00+09:00. SSH 종료 코드 255.

~~~text
banner exchange: Connection to UNKNOWN port -1: Connection refused
~~~

새 T0부터 마지막 접속 확인까지 1.1분. 실제 과금 종료 시각은 미확인.

## 실행 및 결과

단위 시험, 모델 다운로드, sweep 실행 전 중단. 시작한 조합 0/12, 학습·생성 명령 0회. base와 첫 벌 fold-0 소요 시간, 상태 JSON, 생성 조건, 응답 수, digest 대조, 10분 간격 GPU 표본 및 결과 압축 파일은 확보되지 않았다. 이전 시도에서 결과 경로가 없음을 확인했으나 마지막 SSH 접속 거부로 원격 재조회와 실행 프로세스 확인은 완료하지 못했다. 종료 코드 255는 SSH 연결 종료 기록이다. pod의 최종 전원 상태는 콘솔 확인이 필요하다.

## 실행 명령

Windows에서 키 존재·읽기 권한, Git HEAD·상태, 결과 경로 부재 및 Get-FileHash로 데이터 해시를 확인했다. 최초 접속 두 번의 명령과 환경 조회, 전송·설치·진단 명령은 아래와 같다.

~~~text
ssh -o BatchMode=yes -o ConnectTimeout=8 -o StrictHostKeyChecking=accept-new -i C:/Users/grim6/.ssh/id_ed25519 -p 44125 root@38.147.83.29 "echo ok"
ssh -i C:/Users/grim6/.ssh/id_ed25519 -p 44125 root@38.147.83.29 'nvidia-smi; python3 --version; df -h / | cat; echo "$RUNPOD_POD_ID"; which runpodctl tmux; python3 -c "import torch;print(torch.__version__, torch.cuda.is_available())"; hostname'
2026-12-12T16:26:41+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "mkdir -p /root/olca/experiments/lora-aa/data"
2026-12-12T16:26:43+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -P 44125 C:\Users\grim6\AppData\Local\Temp\olca-runpod-3553b029-3603-41d9-89f9-c4196610e9ab\olca-639522a.tar.gz root@38.147.83.29:/root/olca/
2026-12-12T16:26:47+09:00 scp -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -P 44125 experiments\lora-aa\data\examples.jsonl experiments\lora-aa\data\fold-0-tasks.txt experiments\lora-aa\data\fold-1-tasks.txt experiments\lora-aa\data\fold-2-tasks.txt experiments\lora-aa\data\fold-3-tasks.txt experiments\lora-aa\data\fold-4-tasks.txt experiments\lora-aa\data\folds.json experiments\lora-aa\data\summary.md root@38.147.83.29:/root/olca/experiments/lora-aa/data/
2026-12-12T16:26:58+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "cd /root/olca && tar xzf olca-639522a.tar.gz && cd experiments/lora-aa/data && sha256sum *"
2026-12-12T16:27:00+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "pip install transformers==4.57.6 peft==0.21.2 bitsandbytes==0.50.2 accelerate==1.15.0 'safetensors>=0.4.5,<1'"
2026-12-12T16:27:02+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "pip install transformers peft bitsandbytes accelerate safetensors"
2026-12-12T16:27:31+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "cd /root/olca && for f in experiments/sweep sweep-stdout.txt; do if test -e \"$f\"; then echo \"$f present\"; else echo \"$f absent\"; fi; done"
2026-12-12T16:27:34+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "if [ -z \"$RUNPOD_POD_ID\" ]; then export RUNPOD_POD_ID=$(tr \"\0\" \"\n\" < /proc/1/environ | sed -n \"s/^RUNPOD_POD_ID=//p\"); fi; echo \"pod_id=$RUNPOD_POD_ID\"; runpodctl stop pod $RUNPOD_POD_ID"
2026-12-12T16:28:06+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "echo ok"
ssh -o BatchMode=yes -o ConnectTimeout=8 -o StrictHostKeyChecking=accept-new -i C:/Users/grim6/.ssh/id_ed25519 -p 44125 root@38.147.83.29 "echo ok"
2026-12-12T16:30:16+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "cd /root/olca && test -d scripts/finetune && test -d experiments/lora-aa/data"
2026-12-12T16:30:18+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "cd /root/olca && cd experiments/lora-aa/data && sha256sum *"
2026-12-12T16:30:20+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "python3 -m venv --system-site-packages /root/venv"
2026-12-12T16:30:25+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "/root/venv/bin/python -c \"import torch;print(torch.__version__,torch.cuda.is_available())\""
2026-12-12T16:30:30+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "python3 -c 'import os,sys,signal,subprocess,re
p=subprocess.Popen(sys.argv[1:],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,start_new_session=True)
for line in p.stdout:
 print(line,end='\"'\"''\"'\"',flush=True)
 if re.search(r'\"'\"'(Collecting torch(?:[=<> (]|$)|Downloading .*?torch[-_][0-9])'\"'\"',line,re.I):
  os.killpg(p.pid,signal.SIGTERM);p.wait();sys.exit(87)
sys.exit(p.wait())' /root/venv/bin/pip install  transformers==4.57.6 peft==0.21.2 bitsandbytes==0.50.2 accelerate==1.15.0 'safetensors>=0.4.5,<1'"
2026-12-12T16:30:45+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "/root/venv/bin/python -c \"import torch,transformers,peft,bitsandbytes,accelerate;print(torch.__version__,transformers.__version__,peft.__version__,bitsandbytes.__version__,accelerate.__version__,torch.cuda.is_available())\""
2026-12-12T16:30:57+09:00 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i C:\Users\grim6\.ssh\id_ed25519 -p 44125 root@38.147.83.29 "ps -eo pid=,comm=,args= | awk '$2 ~ /^python/ && $0 ~ /scripts\/finetune\/(sweep|train-lora|generate-batch)\.py/ {print $1}'"
~~~
