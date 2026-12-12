#!/usr/bin/env bash
set -euo pipefail
cd /root/olca
state=/root/olca-control
exec >> "$state/setup.log" 2>&1
phase() { printf '%s %s\n' "$(date -Is)" "$1" | tee "$state/phase"; }
trap 'rc=$?; if ((rc)); then phase "failed-$rc"; fi' EXIT
phase verify
tar xzf "$state/payload.tar.gz"
sha256sum --check "$state/files.sha256"
nvidia-smi
df -h /
python3 --version
phase install
if python3 -m venv --system-site-packages /root/venv; then
  py=/root/venv/bin/python
  flags=()
else
  py=python3
  flags=(--break-system-packages)
fi
"$py" -c 'import torch;print(torch.__version__,torch.cuda.is_available());assert torch.cuda.is_available()'
torch_version=$("$py" -c 'import torch;print(torch.__version__)')
printf 'torch==%s\n' "$torch_version" > "$state/torch.constraint"
packages=(transformers==4.57.6 peft==0.21.2 bitsandbytes==0.50.2 accelerate==1.15.0 'safetensors>=0.4.5,<1')
while true; do
  if "$py" -m pip install "${flags[@]}" --dry-run --report "$state/pip-plan.json" -c "$state/torch.constraint" "${packages[@]}" >"$state/pip-plan.log" 2>&1; then
    if "$py" -c 'import json,sys;sys.exit(any(x["metadata"]["name"].lower()=="torch" for x in json.load(open(sys.argv[1]))["install"]))' "$state/pip-plan.json"; then
      "$py" -m pip install "${flags[@]}" -c "$state/torch.constraint" "${packages[@]}"
      break
    fi
  else
    cat "$state/pip-plan.log"
    missing=$(sed -n 's/.*No matching distribution found for \([a-zA-Z0-9_-]*\)==.*/\1/p' "$state/pip-plan.log" | tail -1)
    changed=0
    if [[ -n "$missing" ]]; then
      for i in "${!packages[@]}"; do
        if [[ "${packages[i]}" == "$missing=="* ]]; then packages[i]="$missing"; changed=1; fi
      done
    fi
    if ((changed)); then continue; fi
    if ! grep -Eq '(depends on torch|user requested \(constraint\) torch)' "$state/pip-plan.log"; then exit 1; fi
  fi
  "$py" -m pip install "${flags[@]}" --no-deps "${packages[@]}"
  "$py" -m pip install "${flags[@]}" -c "$state/torch.constraint" huggingface_hub tokenizers regex tqdm pyyaml packaging numpy psutil
  break
done
phase import
"$py" -c 'import torch,transformers,peft,bitsandbytes,accelerate;print(torch.__version__,transformers.__version__,peft.__version__,bitsandbytes.__version__,accelerate.__version__,torch.cuda.is_available());assert torch.cuda.is_available()'
phase tests
"$py" -m unittest discover -s scripts/finetune -p 'test_*.py'
phase snapshot
"$py" -c "from huggingface_hub import snapshot_download; print(snapshot_download('Qwen/Qwen2.5-3B-Instruct'))"
phase ready
printf '%s\n' "$py" > "$state/python.tmp"
mv "$state/python.tmp" "$state/python"
