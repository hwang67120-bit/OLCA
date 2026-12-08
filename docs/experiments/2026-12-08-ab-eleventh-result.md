# 11차 A/B 학습·평가 실행 기록

커밋 `e4e0a0436c4b45222216357149153968adc65735`의 단위 테스트 24개가 통과했습니다. 1단계의 자료를 구성하기 전, 시험 커밋을 기존 검증 컨테이너로 복사하는 명령이 종료 코드 1을 반환해 중단했습니다.

## 환경

Windows 11 빌드 26300 AMD64, character-redraw-app Python 3.12.10. torch 2.9.1+cu128, transformers 4.57.6, peft 0.21.2, bitsandbytes 0.50.2, accelerate 1.15.0, safetensors 0.9.0rc1. 검증 대상 컨테이너 olca-fix-verify. 이번 실행에서 판정 Docker 이미지 ID는 생성되지 않았습니다.

## 0. 단위 테스트

```powershell
$env:PYTHONUTF8='1'
& 'D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe' -m unittest discover -s scripts/finetune -p "test_*.py"
```

종료 코드 0. 명령 경과 2.952초, unittest 기록 시간 2.277초.

```text
........................
----------------------------------------------------------------------
Ran 24 tests in 2.277s

OK
```

## 1단계 준비 과정에서 중단

```powershell
git bundle create experiments/eleventh-2/logs/source.bundle HEAD refs/heads/claude/pensive-mendel-wqjv1v
docker cp experiments/eleventh-2/logs/source.bundle olca-fix-verify:/tmp/e4e0a04.bundle
```

git bundle 종료 코드 0, 출력 없음. docker cp 종료 코드 1. Windows에서 Docker Desktop Linux 엔진의 명명된 파이프를 열지 못했습니다. 두 준비 명령의 개별 경과 시간은 미측정입니다. 테스트와 준비 명령을 포함한 셸 프로세스의 경과 시간은 5.077초였습니다.

### 오류 출력 전문

```text
time="2026-12-08T18:07:55+09:00" level=error msg="Can't add file \\\\?\\C:\\Users\\user\\.codex\\visualizations\\2026\\12\\06\\01a24b07-61f6-7901-bab4-a00dc66b1bcf\\OLCA-e4e0a04-eleventh\\experiments\\eleventh-2\\logs\\source.bundle to tar: io: read/write on closed pipe"
time="2026-12-08T18:07:55+09:00" level=error msg="Can't close tar writer: io: read/write on closed pipe"
failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; check if the path is correct and if the daemon is running: open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
```

## 1~7단계 결과

자료 생성 스크립트 미실행. 이번 실행의 사례 수, cases.jsonl SHA-256 일치 여부 및 summary.md는 확인할 수 없습니다. 묶음별 계획 확인, 학습, 서버 기동, 평가, 비교, 사례 출처 대조도 미실행입니다. train.json 수치, compare.md, 관련 명령의 종료 코드·경과 시간은 없습니다. 오류 후 실험 재시도 0회.
