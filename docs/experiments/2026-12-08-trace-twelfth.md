# 12차 출력 추적 실험 중단 기록

0단계에서 리눅스 Docker 엔진이 지정 컨테이너를 찾지 못해 중단했습니다. 단위 테스트는 시작되지 않았습니다.

## 환경

- 브랜치 `claude/pensive-mendel-wqjv1v`. 받은 커밋 `47827e51289eb096712bbb8dc4431f344955508c`에서 `docs/trace-outputs-twelfth.md`를 확인했습니다.
- Windows에서 SSH로 리눅스 호스트 `mycom-14U530-MFB3L`에 접속했습니다. `docker ps -a`에 `olca-fix-verify`가 없었습니다.
- Ollama 모델 digest는 미측정입니다. 모델 요청은 0회입니다.

## 0단계 명령과 출력 전문

```powershell
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes mycom@192.168.0.109 "docker exec olca-fix-verify python3 -m unittest discover -s scripts/experiments -p 'test_*.py'"
```

```text
Error response from daemon: No such container: olca-fix-verify
```

SSH 명령 종료 코드 1, 경과 0.5494575초. 컨테이너 안의 Python은 실행되지 않아 단위 테스트의 결과와 종료 코드는 없습니다. 추가 경고 출력은 없었습니다.

## 1~6단계

문항 생성, 공개·비공개 입력 대조, 원본 대조, 모델 실행, 집계, 분류 표본 확인은 미실행입니다. 해당 단계의 종료 코드와 소요 시간, build.md 및 summary.md는 없습니다. 이전 실험 기록은 변경하지 않았습니다.
