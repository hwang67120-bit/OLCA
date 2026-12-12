# OLCA RunPod 실행 준비

측정 입력은 커밋 `639522a`의 `scripts/finetune` 파일 15개와 A/A 보고서에서 SHA-256을 확인한 데이터 파일 8개다. `payload.tar.gz`에는 학습 예시가 포함된다. 실험용 pod에 전송하는 로컬 파일이다.

## Windows에서 확인한 결과

이 준비는 유료 pod를 정지한 뒤 Windows에서 진행했다. 이전 pod에서는 지정 패키지 설치까지 성공했고, 설치 후 import를 확인하던 SSH 연결이 끊겼다. 이후 사용자가 콘솔에서 정지했다고 확인했다. [이전 실행 기록](../../docs/experiments/2026-12-12-sweep-runpod.md)

전송 전 이 폴더에서 아래 명령으로 묶음을 만든다. Windows 작업 사본의 원본 A/A 데이터 8개가 필요하다. 생성 시 파일별 해시를 대조한다.

```powershell
& 'D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe' -B build_payload.py
```

- 전송 묶음을 새 폴더에 풀어 23개 파일의 해시를 확인했다.
- 묶음 안의 finetune 단위 시험 38개가 통과했다.
- sweep의 dry-run에서 학습 명령 60개와 생성 명령 61개를 확인했다. 생성은 기반 모델 1회와 조합·묶음별 60회다.
- 준비용 셸 스크립트가 Git Bash 문법 검사를 통과했다. 합성 결과 묶음으로 Windows 회수 시 SHA-256, 응답 행 수, 최종 경로를 확인했다.

## 다음 유료 세션

Windows에서 이 폴더를 열고 RunPod 콘솔의 현재 직접 TCP IPv4 주소와 포트를 사용한다. 아래 각 명령은 직전 단계 결과를 확인한 뒤 실행한다.

```powershell
$python = 'D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe'
$podAddress = Read-Host 'RunPod 직접 TCP IPv4'
$podPort = Read-Host 'RunPod 직접 TCP 포트'
& $python -B pod.py connect $podAddress $podPort
& $python -B pod.py prepare $podAddress $podPort
& $python -B pod.py status $podAddress $podPort
```

같은 연결 주소의 세션 기록은 재접속 시 T0를 유지한다. 새로운 유료 세션에 동일한 주소와 포트가 재배정되면 이전 세션 상태 파일을 먼저 보관하고 새 세션으로 구분한다. 준비는 pod에서 백그라운드로 실행된다. 상태와 설치 기록은 각각 `/root/olca-control/phase`와 `/root/olca-control/setup.log`에 남는다. SSH가 끊기면 상태를 먼저 조회한다.

`ready`와 새 T0 기준 20분 이내를 확인하면 다음 명령을 실행한다.

```powershell
& $python -B pod.py start $podAddress $podPort
& $python -B pod.py status $podAddress $podPort
```

Codex가 2분마다 상태를 조회해 원 지시문의 실패 중단 조건과 10분 간격 GPU 기록을 확인한다. 90분 경과 시 새 단계를 시작하지 않으며, pod 측 timeout은 T0+120분까지 실행을 제한한다. 조기 종료가 필요하면 `halt` 후 잔여 프로세스를 확인한다. 종료 후 원 지시문의 pod 집계를 먼저 수행하고 `download`로 결과를 회수한다. T0+135분 제한과 콘솔 수동 Stop은 원 지시문을 따른다. 최종 과금 상태는 콘솔에서 확인한다.

```powershell
& $python -B pod.py download $podAddress $podPort
```

이번 준비에서는 실제 pod의 CUDA import, 모델 다운로드와 학습 소요 시간을 측정하지 않았다.
