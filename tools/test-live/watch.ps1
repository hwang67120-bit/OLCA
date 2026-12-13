# Windows entry point. Without arguments only the offline preview opens.
$ErrorActionPreference = 'Stop'
if (!$args.Count) {
    Start-Process -FilePath (Join-Path $PSScriptRoot 'index.html')
    return
}
$python = 'D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe'
$monitor = Join-Path $PSScriptRoot 'monitor.py'
& $python -X utf8 -B $monitor --ssh mycom@192.168.0.109 --identity "$HOME\.ssh\id_ed25519_olca" --repo /home/mycom/work/olca-test-live -- --ollama-url http://192.168.0.6:11434 --runtime docker @args
exit $LASTEXITCODE
