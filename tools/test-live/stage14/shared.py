import hashlib, json, os, sys, subprocess, urllib.request, shlex, random
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/'experiments/reasoning-v1'
TRAIN=BASE/'draft-03/train'
LAB=BASE/'stage14'
sys.path[:0]=[str(HERE.parent),str(ROOT/'ml/src'),str(BASE/'private')]
from live_job import live_job
from hf_view import isolated_view
MODEL='qwen2.5:latest'
MODEL_SHA='845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e'
IMAGE='sha256:62dd85dacb0e33ae9572c4638b967bc51afd8cc2031a269f48a7b2554d236f62'
REPO='/home/mycom/work/olca-reason13-OSO9SlCR/code'
SSH=['ssh','-T','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=10',
     '-i',str(Path.home()/'.ssh/id_ed25519_olca'),'mycom@192.168.0.109']
ENV='set -eu; cd '+REPO+'; export JAVA_HOME=$HOME/.sdkman/candidates/java/current; export PATH="$JAVA_HOME/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 VERIFY_IMAGE_NAME=olca-rerun-verifier:local OLCA_JUDGE_IMAGE_ID='+IMAGE+'; '
URL='http://192.168.0.6:11434/api/'
REV='aa8e72537993ba99e69dfaafa59ed015b17504d1'
CACHE=Path.home()/'.cache/huggingface/hub/models--Qwen--Qwen2.5-3B-Instruct/snapshots'/REV

def read(p):
    return json.loads(p.read_text(encoding='utf8'))
def write(p,data):
    with p.open('x',encoding='utf8',newline='\n') as f:
        json.dump(data,f,ensure_ascii=False,indent=1)
def sha(b):
    if isinstance(b,Path):b=b.read_bytes()
    if isinstance(b,str):b=b.encode()
    return hashlib.sha256(b).hexdigest()
def api():
    def get(s):
        with urllib.request.urlopen(URL+s,timeout=10) as f:return json.load(f)
    tag=next(m for m in get('tags')['models'] if m['name']==MODEL)
    assert tag['digest']==MODEL_SHA and tag['details']['parameter_size'].startswith('7')
    return dict(model=MODEL,digest=tag['digest'],quant=tag['details']['quantization_level'],version=get('version')['version'])
def remote(s,data=None):
    return subprocess.check_output(SSH+[ENV+s],input=data,timeout=240).decode().strip()
def check_source():
    assert sha(TRAIN/'sha256.json')=='150f1ae7e1b33b1c85262870f4cb117c4bf65f960d83592da07963e203cff127'
    assert all(sha(TRAIN/p)==v for p,v in read(TRAIN/'sha256.json').items())
    hashes=read(BASE/'draft-03/draft.json')['source']
    for f in ('train.py','more.py'):
        assert sha(BASE/'private'/f)==hashes[f]
    import train,more
    return {k:(s,a,b) for k,s,a,b in train.T}

def ref(pair,x):
    left,right=x.copy(),x.copy()
    a,b=pair[1](left),pair[2](right)
    assert left==right==x and a==b and type(a)==type(b)
    assert all(type(z)==int and abs(z)<2**31 for z in (a if type(a)==list else [] if type(a)==bool else [a]))
    return str(a).lower()
