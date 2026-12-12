"""Windows controller. Each command is explicit. No command starts a paid pod."""
import argparse, hashlib, json, os, shlex, subprocess, sys, tarfile, time
from pathlib import Path
from datetime import datetime
K = Path(__file__).resolve().parent
REPO = Path(r'D:\Code\OLCA')
REMOTE = '/root/olca-control'
SETS = 'r16-lr2e-4-pt3 r4-lr2e-4-pt3 r16-lr2e-4-pt1 r16-lr5e-5-pt3 r64-lr2e-4-pt3 r4-lr2e-4-pt1 r4-lr5e-5-pt3 r16-lr5e-5-pt1 r64-lr2e-4-pt1 r64-lr5e-5-pt3 r4-lr5e-5-pt1 r64-lr5e-5-pt1'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action', choices=['connect','prepare','status','start','halt','download'])
    parser.add_argument('host')
    parser.add_argument('port',type=int)
    args=parser.parse_args()
    import ipaddress
    ipaddress.IPv4Address(args.host)
    if not 1 <= args.port <= 65535: parser.error('Invalid port')
    target='root@'+args.host
    opts=['-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=2','-o','StrictHostKeyChecking=accept-new','-i',str(Path.home()/'.ssh/id_ed25519')]
    def ssh(command):
        return subprocess.check_output(['ssh',*opts,'-p',str(args.port),target,command],text=True,encoding='utf-8',errors='replace').strip()
    def scp(src,dst):
        subprocess.run(['scp',*opts,'-P',str(args.port),str(src),str(dst)],check=True)
    statefile=K/f'session-{args.host}-{args.port}.json'
    if args.action=='connect':
        if ssh('echo ok')!='ok': raise RuntimeError('SSH login')
        if not statefile.exists():
            statefile.write_text(json.dumps({'t0':time.time(),'local':datetime.now().astimezone().isoformat()}))
        print(statefile.read_text());return
    t0=json.loads(statefile.read_text())['t0']
    def remaining(minutes):
        return int(t0+minutes*60-time.time())
    if args.action=='prepare':
        if remaining(20)<=0: raise RuntimeError('20-minute limit')
        ssh('mkdir -p /root/olca '+REMOTE+' && test ! -e '+REMOTE+'/setup.started && test ! -e /root/olca/experiments/sweep')
        for name in ('payload.tar.gz','files.sha256','prepare.sh'):
            scp(K/name,target+':'+REMOTE+'/'+name)
        if ssh('sha256sum '+REMOTE+'/payload.tar.gz').split()[0]!=digest(K/'payload.tar.gz'): raise RuntimeError('Archive checksum')
        sec=remaining(20)
        if sec<=0: raise RuntimeError('20-minute limit')
        print(ssh(f'cd {REMOTE} && mkdir setup.started && (nohup timeout -k 5 {sec} bash prepare.sh </dev/null >bootstrap.log 2>&1 & echo $!)'))
    elif args.action=='status':
        print(ssh('date -Is; cat /root/olca-control/phase 2>/dev/null; cat /root/olca/experiments/sweep/sweep-status.json 2>/dev/null; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; df -h /'))
    elif args.action=='start':
        if remaining(20)<=0: raise RuntimeError('20-minute limit')
        q=f'cd /root/olca && test -s {REMOTE}/python && test ! -e experiments/sweep && mkdir {REMOTE}/sweep.started && (nohup setsid timeout -k 5 {remaining(120)-5} "$(cat {REMOTE}/python)" scripts/finetune/sweep.py --data experiments/lora-aa/data --base-model Qwen/Qwen2.5-3B-Instruct --root experiments/sweep --sets {SETS} --parallel 4 --deadline-minutes 90 </dev/null >sweep-stdout.txt 2>&1 & echo $! > {REMOTE}/sweep.pid)'
        print(ssh(q))
    elif args.action=='halt':
        print(ssh('if test -s /root/olca-control/sweep.pid; then p=$(cat /root/olca-control/sweep.pid); if ps -p "$p" -o args= | grep -q "scripts/finetune/sweep.py"; then kill -TERM -- "-$p"; fi; fi; sleep 2; ps -eo comm,args | grep -E "^python[^ ]* +.*scripts/finetune/(sweep|train-lora|generate-batch)\\.py" || true'))
    elif args.action=='download':
        meta=ssh("cd /root/olca && tar czf /root/olca-control/results.tar.gz --exclude='adapter*' experiments/sweep sweep-stdout.txt && sha256sum /root/olca-control/results.tar.gz && find experiments/sweep -name responses.jsonl -exec cat {} + | wc -l").splitlines()
        archive=K/'results.tar.gz'
        scp(target+':'+REMOTE+'/results.tar.gz',archive)
        if digest(archive)!=meta[0].split()[0]: raise RuntimeError('Archive checksum')
        dest=REPO/'experiments/sweep'
        if dest.exists(): raise FileExistsError(dest)
        import tempfile
        with tempfile.TemporaryDirectory(dir=dest.parent) as temporary:
            stage=Path(temporary)
            with tarfile.open(archive) as tf:
                for member in tf:
                    if not (member.isfile() or member.isdir()): raise ValueError(member.name)
                    if member.name!='sweep-stdout.txt' and not (member.name=='experiments/sweep' or member.name.startswith('experiments/sweep/')): raise ValueError(member.name)
                    tf.extract(member,stage,filter='data')
            sweep=stage/'experiments/sweep'
            count=sum(len(p.read_bytes().splitlines()) for p in sweep.rglob('responses.jsonl'))
            if count!=int(meta[-1]): raise ValueError('Response count')
            (stage/'sweep-stdout.txt').rename(sweep/'sweep-stdout.txt')
            sweep.rename(dest)
        print('SHA-256',digest(archive),'responses',count)
if __name__=='__main__':main()
