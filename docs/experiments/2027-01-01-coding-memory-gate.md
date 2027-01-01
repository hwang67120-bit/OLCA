# Qwen 2.5 3B · 코드 생성용 RAG 관문

2027-01-01 18:28:29~18:33:16 KST · 시작과 종료는 Windows LIVE 이벤트 수신 시각 기준

**최종 통과는 검색을 끄면 3/6, 켜면 4/6이었다.** 첫 후보는 양쪽 모두 3/6이었다. 결과가 달라진 과제는 `python-rotate-left` 하나다. 검색을 켰을 때 두 번째 후보가 공개·비공개 사례를 모두 통과했다. 처음부터 통과하던 세 과제는 모두 통과를 유지했다.

## 같은 과제의 후보별 판정

왼쪽에서 오른쪽으로 시도한 순서다. '사례 실패'는 실행 후 테스트 실패, '형식 오류'는 답안 추출 실패, '연산 위반'은 정책 검사에서 중단된 경우다.

| 과제 | RAG 끔 | RAG 켬 | 요청에 넣은 기억 ID |
|---|---|---|---|
| python-smallest-missing-positive | 형식 오류 3회 | 형식 오류 3회 | python-count, empty-range |
| java-rotate-left | 연산 위반 | 연산 위반 | java-order, java-rotate |
| python-rotate-left | 사례 실패 3회 | 사례 실패 → 통과 | python-order, empty-range |
| java-is-palindrome | 첫 후보 통과 | 첫 후보 통과 | java-order, empty-range |
| python-chunk-sums | 첫 후보 통과 | 첫 후보 통과 | empty-range |
| java-count-distinct | 첫 후보 통과 | 첫 후보 통과 | java-count, empty-range |

| 항목 | RAG 끔 | RAG 켬 |
|---|---:|---:|
| Java 최종 통과 | 2/3 | 2/3 |
| Python 최종 통과 | 1/3 | 2/3 |
| 모델 요청 / 응답 | 10 / 10 | 9 / 9 |
| 형식 오류 후보 | 3 | 3 |
| 허용 연산 위반 후보 | 1 | 1 |
| 사례 실패 후보 | 3 | 1 |
| 컴파일 오류 후보 | 0 | 0 |
| 길이 제한 / 빈 응답 | 0 / 0 | 0 / 0 |
| ENV_UNVERIFIABLE / RUN_ERROR | 0 / 0 | 0 / 0 |

예상 12회, 완료 12회, 제외·누락·계획 밖·중복 각 0회. 관문의 단위는 과제와 검색 조건의 조합이다. 후보를 최대 세 번 생성하므로 실제 생성 요청은 19개였다. 재실행, 별도 A/A, 다른 모델, 본 측정은 진행하지 않았다.

## 전달 확인과 트러블슈팅

- **LIVE 연결** — 기존 모니터의 이벤트 전달 경로를 현 실행기에 연결했다. 양쪽에 `--dev-events`를 적용했다. Windows에서 LIVE 화면이 열리고 세션 응답과 화면 표시가 확인된 뒤에만 실행했다. 12회 모두 시작과 진행 이벤트를 받았다. 브라우저가 생성 중인 텍스트의 표시를 확인한 후보는 19/19개다. 5초를 넘는 폴링 중단은 0회였다. 이 기록은 각 후보의 표시 여부를 확인하며 매 순간 사용자가 화면을 봤는지는 알 수 없다.
- **검색과 요청** — 켠 6회 모두 검색 결과가 있었다. 저장된 항목 ID, 글자 수, 기억 파일 해시를 대조했다. 6쌍 모두 첫 요청의 저장된 프롬프트 차이는 해당 기억 문구뿐이었다. 실행별 후보 간 프롬프트도 일치했다. 끈 6회에는 기억 추적 파일이 없었다. 검색 결과가 비어 있는 조건은 실제 모델로 확인하지 않았다.
- **형식 오류** — `python-smallest-missing-positive`의 후보 6개 모두 본문 시작 표시 위와 끝 표시 아래에서 줄 누락 또는 순서 차이가 기록됐다. 사례 판정에 도달하지 않았다. 검색된 두 항목은 횟수와 빈 입력에 관한 내용이었다.
- **정책 위반** — `java-rotate-left`에서 `java-rotate`의 금지 안내가 전달됐지만 양쪽 모두 `java/util/Collections.rotate`가 차단됐다. 이 연산은 현재 정책상 금지된 호출이다. 이 기록을 존재하지 않는 API를 만든 사례로 세지 않았다.
- **사례 실패** — `python-rotate-left`에서 검색을 끈 후보 3개는 각각 공개 1건에서 실패했다. 켠 첫 후보는 공개 6건과 비공개 4건에서 실패했고 두 번째는 모두 통과했다. 두 기억 항목을 개별적으로 대조하지 않았으므로 어느 항목이 영향을 줬는지는 확인되지 않았다.
- **시드 경고** — 자동 요약에서 설정 시드와 실제 전송 시드가 다르다고 표시한 실행은 4회다. 모두 둘 이상의 후보를 요청했다. [실행기](../../src/main/java/com/example/olca/coding/cli/OllamaHttpModel.java)의 후보별 시드 규칙에 따라 전송 기록은 첫 후보 201, 둘째 202, 셋째 203 순서였다.

이 관문은 한 모델, 한 시작 시드, 기존 과제 6쌍에 한정한다. 응답 본문 전체의 API 존재 여부를 검토하지 않았다. 환각 빈도 변화, 새 문제에서의 성능, 개별 기억의 효과는 확인되지 않았다.

## 입력량과 GPU 사용량

| 과제 | 첫 입력 토큰 끔 / 켬 | 추가 문자 | GPU 최고 MiB 끔 / 켬 | 실행 초 끔 / 켬 |
|---|---:|---:|---:|---:|
| python-smallest-missing-positive | 496 / 572 | 119 | 4,149 / 3,949 | 37.4 / 14.5 |
| java-rotate-left | 529 / 595 | 125 | 4,204 / 4,176 | 87.0 / 16.5 |
| python-rotate-left | 530 / 604 | 112 | 4,044 / 4,110 | 24.1 / 14.6 |
| java-is-palindrome | 467 / 540 | 115 | 3,969 / 3,900 | 16.3 / 19.7 |
| python-chunk-sums | 515 / 565 | 71 | 3,863 / 3,903 | 15.4 / 9.6 |
| java-count-distinct | 469 / 554 | 131 | 3,905 / 3,853 | 16.1 / 16.3 |

| 합계 또는 최고 표본 | RAG 끔 | RAG 켬 |
|---|---:|---:|
| 첫 요청 6개 입력 토큰 합 | 3,006 | 3,430 |
| 모든 후보 입력 토큰 합 | 5,058 | 5,178 |
| 모든 후보 출력 토큰 합 | 549 | 568 |
| 모델 요청 시간 합, ms | 60,815 | 26,959 |
| 모델 내리기 시간 합, ms | 10,146 | 10,143 |
| 판정 이미지 단계 합, ms | 89,832 | 19,331 |
| 판정 준비 단계 합, ms | 3,821 | 5,768 |
| 컴파일·실행 단계 합, ms | 18,234 | 15,791 |
| 사례 대조 단계 합, ms | 2,647 | 2,214 |
| 장치 전체 GPU 메모리 최고 표본, MiB | 4,204 | 4,176 |

Windows RTX 4060의 NVML 장치 전체 메모리를 약 0.1초 간격으로 읽었다. 시작 전 1,714 MiB, 표본 2,719개, 최대 간격 116ms였다. 조건 번호와 LIVE 시작·종료 시각 안에 있는 표본만 과제별 최고값에 사용했다. 다른 프로세스가 포함되며 표본 사이의 순간 최대치는 알 수 없다. 모델 전용 메모리나 RAG의 메모리 절감량으로 볼 수 없다.

검색을 끈 조건을 매번 먼저 실행했다. 첫 Java 판정의 이미지 단계만 76,069ms였고, 두 조건의 총 요청 수도 다르다. 전체 시간 차이를 검색의 속도 효과로 분리할 수 없다.

## 환경과 실행 기록

- 기준 커밋 `64bf99fddfe563988baa361a4a01d83247b69cb5`에 LIVE 연결 작업을 적용한 상태다. `conditions.json`에 `uncommittedChanges=true`, `liveStream=true`로 기록됐다.
- Windows Ollama 0.40.26 · `qwen2.5:3b` · digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- [기억 목록](../../memory/coding.tsv) SHA-256 `58f7e0a8a6d29672fae86bb62eb5e4f3bd80d9b14f5f69f3040e71bb82252049`
- 노트북의 별도 사본 `/home/mycom/work/olca-rag-gate-65588235/code`에서 Python 3.12, Java, Docker, `olca-rerun-verifier:local`, 과제 2판과 정책 2판을 썼다. 원래 실험 폴더와 IntelliJ 사본에는 결과를 쓰지 않았다.
- 이미지 태그는 같았으나 [판정기](../../scripts/coding/judge-attempt.sh)가 실행별로 빌드한 이미지 ID가 총 10개였다. 나머지 두 실행은 형식 오류로 판정 전 종료했다. 도구 버전 파일 해시는 각 언어 안에서 일치했다. 종료 후 10개 중 1개만 층 목록을 확인할 수 있어 이미지 전체의 동일성은 확인하지 못했다.
- Windows와 노트북에서 대조한 실행 파일의 SHA-256은 아래와 같다.

| 파일 | SHA-256 |
|---|---|
| run_matrix.py | ff44fe248c936e776d65a8f9a5b42bbed76a07532ad9ea1eb52a8727e3f48586 |
| CodingRunCli.java | 4d75211163847306600618d9097ccfff337b641863a754da0aea8ccf86fac9f4 |
| OllamaHttpModel.java | bf6dfb386294117dcc16a13aaee1541ef71c9d451a9ed4b04d14c4b450513ff6 |

클래스패스 생성과 관문 명령은 각각 종료 코드 0이었다. Gradle에서 이미 감시 중인 경로라는 메시지가 있었다. 아래는 [Windows LIVE 실행 도구](../../tools/test-live/monitor.py)가 사용한 노트북의 실행 조건이다. 저장된 결과 폴더는 재사용하지 않는다.

```sh
export JAVA_HOME="$HOME/.sdkman/candidates/java/current"
export PATH="$JAVA_HOME/bin:$PATH"
export VERIFY_IMAGE_NAME=olca-rerun-verifier:local
./gradlew --offline -q codingClasspath > ../classpath.txt
cp=$(sed -n 's/^CODING_CLASSPATH=//p' ../classpath.txt)
/usr/bin/python3.12 -B -u ml/run.py evaluation.run_matrix --dev-events \
  --models qwen2.5:3b --memory both --flow select3 --fresh-model \
  --temperature 0.8 --seeds 201 \
  --tasks python-smallest-missing-positive,java-rotate-left,python-rotate-left,java-is-palindrome,python-chunk-sums,java-count-distinct \
  --tasks-dir coding-tasks-v2 --policy-version 2 --runtime docker \
  --ollama-url http://192.168.0.6:11434 --out experiments/coding-memory-2027-01-01/smoke-qwen --classpath "$cp"
```

## 자료 위치

- Windows `experiments/coding-memory-2027-01-01/` 아래에 `smoke-qwen/{conditions.json,summary.md,summary.json}`, 판정과 전달 대조를 담은 `checked.json`, `live-qwen/{live.json,gpu.csv}`가 있다. 이 로컬 경로는 Git 무시 대상이다.
- 실행별 메타데이터와 원본은 노트북 별도 사본의 `experiments/coding-memory-2027-01-01/smoke-qwen/`에 있다. 이 문서에는 답안과 프롬프트 원문, 개별 사례 값, 세션 키를 넣지 않았다.
