# OLCA 11차 A/B 실험 재실행 보고

앞선 커밋 `b874f02`는 0단계 테스트 1개 실패로 중단됐습니다.

이번 시험 커밋은 `622aba16e4689603b5cb200ee7faabc8e48a1f88`입니다. 작업 브랜치 `claude/pensive-mendel-wqjv1v`에서 0단계부터 실행했고, 단위 테스트의 종료 코드 1을 확인한 시점에 중단했습니다.

## 환경

Windows 11 빌드 26300, AMD64. character-redraw-app의 기존 Python 3.12.10. 설치 버전은 torch 2.9.1+cu128, transformers 4.57.6, peft 0.21.2, bitsandbytes 0.50.2, accelerate 1.15.0, safetensors 0.9.0rc1입니다. 직전 시험에서 지정했던 PYTHONUTF8=1과 PYTHONDONTWRITEBYTECODE=1은 이번 호출에 설정되지 않았습니다. 이 차이가 실패 원인인지는 미확인입니다.

## 0. 사전 검사

```powershell
& 'D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe' -m unittest discover -s scripts/finetune -p "test_*.py"
```

22개 중 21개 통과, 1개 실패. 명령 종료 코드 1, 명령 경과 1.667초, unittest 기록 시간 1.352초. 명령 출력 전문은 다음과 같습니다.

```text
.F....................
======================================================================
FAIL: test_command_exits_5_when_a_check_fails (test_eleventh.ComparePairTest.test_command_exits_5_when_a_check_fails)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "C:\Users\user\.codex\visualizations\2026\12\06\01a24b07-61f6-7901-bab4-a00dc66b1bcf\OLCA-622aba1-eleventh\scripts\finetune\test_eleventh.py", line 262, in test_command_exits_5_when_a_check_fails
    self.assertEqual(done.returncode, 5)
AssertionError: 1 != 5

----------------------------------------------------------------------
Ran 22 tests in 1.352s

FAILED (failures=1)
```

지난번에 실패한 judgeResultFile 경로 검사는 이번에 통과했습니다. 이번 실패는 비교 스크립트가 검증 조건 위반 시 종료 코드 5를 반환하는지 확인하는 별도 검사입니다. 테스트용 하위 프로세스의 실제 종료 코드는 1이었습니다. 테스트는 하위 프로세스의 표준 출력과 표준 오류를 캡처하며 위 단언이 실패했을 때 그 내용을 출력하지 않았습니다. 하위 프로세스의 종료 원인은 확인되지 않았습니다.

## 1~7. 실행 상태

0단계에서 중단해 자료 생성, 묶음별 계획 확인, A/B 학습, 서버 시작, Docker 측정, 비교, 원본 3건 대조는 모두 미실행입니다. 해당 단계의 종료 코드·경과 시간·학습 수치·판정 이미지 ID 및 이번 실행의 summary.md·compare.md는 없습니다. 옵션 변경이나 재실행 횟수는 0회입니다.
