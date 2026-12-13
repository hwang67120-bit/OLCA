# OLCA 개발자 테스트 모니터

Windows에서 index.html을 직접 열면 가상의 응답 두 개로 화면을 시연한다. 실제 모델을 호출하지 않는다.

이 PC에서는 PowerShell로 `./tools/test-live/watch.ps1`을 실행해도 시연 화면이 열린다. 실제 테스트는 같은 명령 뒤에 기존 run_matrix 인자를 넣는다. Windows Ollama 주소와 Docker 런타임, 노트북 접속 정보는 watch.ps1에 지정되어 있다.

실시간 실행은 Windows에서 monitor.py를 시작한다. 아래 PowerShell 예시는 노트북의 동일 버전 실행기에서 실제로 1개 조건을 실행한다. 새 출력 폴더를 사용한다.

~~~powershell
$py = 'D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe'
& $py -X utf8 -B tools/test-live/monitor.py --ssh mycom@192.168.0.109 --identity "$HOME\.ssh\id_ed25519_olca" --repo /home/mycom/work/olca-test-live -- --models qwen2.5:3b --ollama-url http://192.168.0.6:11434 --tasks-dir coding-tasks-v2 --tasks java-is-sorted --policy-version 2 --evidence off --self-check retry2 --temperature 0.8 --seeds 201 --runtime docker --out experiments/live-check
~~~

- `--` 뒤에는 기존 evaluation.run_matrix 인자를 넣는다. 노트북은 Java 21, 오프라인 Gradle, olca-rerun-verifier:local을 사용한다. --ssh 없이 실행하면 현재 컴퓨터에서 실행한다.
- 브라우저가 자동으로 열린다. 열리지 않으면 같은 PC의 터미널에 표시된 임시 주소를 사용한다. URL에는 세션 키가 포함된다. URL과 터미널 로그를 공유하지 않는다.
- 왼쪽은 Ollama /api/chat의 message.content를 도착 순서대로 표시한다. Markdown 표시와 선언부가 포함될 수 있다. 추출한 최종 파일과 다를 수 있다. 키워드와 진단 요청은 스트리밍하지 않는다.
- 오른쪽은 CodingRunner 진행 이벤트다. 실행이 끝나면 result.json과 같은 시도별 판정 값, 답안 파일 이름, 공개·비공개 실패 건수와 판정 상세가 표시된다. 코드 가리기는 원문과 상세 메시지를 함께 가린다.
- 시도 탭이나 최근 실행을 고르면 해당 기록에 머문다. 최신 따라가기를 누르면 마지막 실행으로 돌아온다. 진행 수는 이번에 실행할 조건 기준이다. 과거 실행을 건너뛴 수는 터미널에서 확인한다.
- 화면은 127.0.0.1에서만 열리며 변경 API는 없다. 화면 서버는 최근 이벤트 30,000개를 메모리에 두고 브라우저는 최근 실행 50개를 표시한다. 종료 후 5분간 조회할 수 있다. 브라우저를 닫아도 실행은 계속된다.
- 개발자 모드에서는 답안 요청에 stream=true를 사용한다. 일반 측정 명령의 동작은 유지된다. 개발자 모드와 일반 측정 결과를 같은 출력 폴더에 섞지 않는다. --dev-events가 출력하는 원문 이벤트는 파일이나 공유 로그로 보내지 않는다.
- 일반 단위 시험, Spring 웹 요청, 이미 실행 중인 별도 프로세스는 이 화면에 연결되지 않는다.
