# Qwen 2.5 3B의 코드 생성에 기억 검색을 적용한 결과

2027-01-01 · Java 25개와 Python 25개 · 과제별 RAG 끔·켬 1쌍 · 100회

**이 조건에서는 RAG를 켰을 때 최종 통과가 41/50(82%)에서 37/50(74%)으로 4개 줄었다.** 첫 후보 통과도 30개에서 26개로 줄었다. RAG를 켰을 때 새로 통과한 3개는 모두 Python 과제였고, 반대로 통과에서 실패로 바뀐 과제는 Java 3개와 Python 4개였다.

[12회 관문](2027-01-01-coding-memory-gate.md)의 6개 과제도 처음부터 다시 실행했다. 이 12회는 관문과 최종 상태 및 후보별 판정 순서가 모두 같았다. 관문에서 보인 통과 1개 증가는 전체 50개 과제에서 이어지지 않았다. 과거 관문 기록을 이번 분모에 더하지 않았다.

## 같은 과제끼리 비교

각 행의 분모는 과제 쌍 수다. '기억 있음'은 켠 조건에서 검색 결과를 실제로 넣은 쌍이다. 마지막 두 행은 전체를 기억 전달 여부로 다시 나눈 것이다.

| 범위 | 과제 쌍 | 첫 통과 끔 | 첫 통과 켬 | 최종 끔 | 최종 켬 | 둘 다 통과 | 켬만 통과 | 끔만 통과 | 둘 다 실패 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 전체 | 50 | 30 | 26 | 41 | 37 | 34 | 3 | 7 | 6 |
| Java | 25 | 19 | 12 | 22 | 19 | 19 | 0 | 3 | 3 |
| Python | 25 | 11 | 14 | 19 | 18 | 15 | 3 | 4 | 3 |
| 기억 있음 | 48 | 29 | 25 | 40 | 36 | 33 | 3 | 7 | 5 |
| 기억 없음 | 2 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 1 |

첫 후보만 비교하면 양쪽 통과 17개, 켬만 통과 9개, 끔만 통과 13개, 양쪽 실패 11개였다. 둘째 또는 셋째 후보에서 통과한 과제는 각 조건에서 11개였다.

### 최종 결과가 바뀐 10개 과제

각 칸은 시도한 순서대로 읽는다. ‘공개 실패’와 ‘비공개 실패’는 해당 쪽만 실패했고, ‘공개·비공개 실패’는 양쪽 모두 실패했다. 동일한 요청으로 최대 세 후보를 받는다. 공개 사례를 모두 맞히면 그 후보를 선택하고 비공개 사례가 틀려도 다음 후보를 요청하지 않는다.

**RAG 켬만 통과**

| 과제 | RAG 끔 | RAG 켬 | 전달한 기억 ID |
| --- | --- | --- | --- |
| python-rotate-left | 공개 실패 → 공개 실패 → 공개 실패 | 공개·비공개 실패 → 통과 | python-order, empty-range |
| python-running-sum | 형식 오류 → 형식 오류 → 형식 오류 | 통과 | empty-range |
| python-second-largest | 공개·비공개 실패 → 형식 오류 → 공개·비공개 실패 | 통과 | python-count, bounds |

**RAG 끔만 통과**

| 과제 | RAG 끔 | RAG 켬 | 전달한 기억 ID |
| --- | --- | --- | --- |
| java-majority-value | 통과 | 비공개 실패 | java-count, empty-range |
| java-most-frequent | 공개·비공개 실패 → 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 형식 오류 | java-count |
| java-smallest-missing-positive | 통과 | 비공개 실패 | java-count, empty-range |
| python-evens-first | 시간 초과 → 공개·비공개 실패 → 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 공개 실패 | python-order |
| python-insert-position | 공개·비공개 실패 → 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 공개·비공개 실패 | python-count, python-order |
| python-is-palindrome | 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 공개·비공개 실패 | python-order, empty-range |
| python-swap-pairs | 공개 실패 → 통과 | 공개 실패 → 공개 실패 → 공개·비공개 실패 | python-pairs, python-count |

## 트러블슈팅 기록

### 검색 결과가 실제로 들어갔는가

기억을 켠 50회 중 34회에 2개, 14회에 1개가 들어갔다. 나머지 2회는 Java와 Python의 `sum-evens`로, 끔·켬 프롬프트가 각각 같았다. Java는 양쪽 모두 첫 후보 통과, Python은 양쪽 모두 최종 실패였다.

50쌍 모두 기억 ID와 파일 해시, 글자 수를 대조했다. 저장된 첫 프롬프트는 검색된 문구만큼만 달랐다. 한 실행 안에서 후보별 프롬프트는 같았고, 이전 후보의 실패 내용을 담은 피드백 파일은 없었다. 검색을 끈 50회에는 기억 추적 파일이 없었다. 적중 여부만으로 기억이 과제에 적합했다고 판정하지 않았다.

### 어느 단계에서 실패했는가

| 관찰 | 대조 결과와 확인 범위 |
|---|---|
| 공개 사례에서 선택됐지만 최종 실패 | `java-majority-value`와 `java-smallest-missing-positive`는 RAG를 켜면 첫 후보가 공개 사례를 통과하고 비공개 사례 1건씩 틀렸다. 두 실행에서 하드코딩 의심 표시가 기록됐다. 표시만으로 하드코딩을 확정하지 않았다. |
| 동일한 기억을 받은 뒤 서로 다른 결과 | `java-count`가 들어간 10쌍은 양쪽 통과 7개, 끔만 통과 3개였다. 두 기억을 함께 넣은 경우도 있어 이 항목만의 영향은 확인되지 않았다. |
| 금지 연산 안내를 받고도 위반 | `java-rotate-left`에서 `java-rotate`가 들어갔지만 끔·켬 모두 `java/util/Collections.rotate`가 차단됐다. 존재하는 연산의 정책 위반이다. |
| 답안 추출 실패 | 형식 오류는 모두 본문 구간 밖이 고정 양식과 다른 경우였다. `python-running-sum`은 끔에서 형식 오류 3회, 켬에서 첫 후보 통과였다. `python-smallest-missing-positive`는 양쪽에서 3회씩 같은 유형의 형식 오류가 났다. |
| 모델 생성 중단 | `python-sum-evens`는 양쪽 모두 둘째 후보에서 `ANSWER_ABORTED`가 기록됐다. 세 번째 요청까지 진행했고 최종 실패했다. 두 번째 요청에는 완료 응답의 토큰 수가 없다. |
| 시간 초과 | `python-evens-first`의 끔 첫 후보가 `TIMEOUT`으로 끝났다. 다음 후보는 사례 실패, 세 번째 후보는 통과였다. 시간 초과의 세부 원인은 미확인이다. |
| 시드 차이 | 60회는 201만, 16회는 201·202, 24회는 201·202·203을 전송했다. 100회 모두 후보 순서별 시드 규칙과 일치했다. |

이번 측정 중 검색어, 모델, 프롬프트 구성, 채점 기준은 바꾸지 않았다. 발견한 실패는 대조 기록으로 남겼다. 존재하지 않는 API 호출 여부는 전수 검토하지 않아 환각 빈도 변화는 미확인이다.

### 실행과 후보를 분리한 집계

실행 단위에서는 과제 한 개를 한 번 센다.

| 항목 | RAG 끔 | RAG 켬 |
| --- | --- | --- |
| 판정된 실행 | 50 | 50 |
| 첫 후보 통과 | 30 | 26 |
| 후속 후보 통과 | 11 | 11 |
| 후보 선택 실패 | 7 | 12 |
| 규칙 위반 종료 | 2 | 1 |
| 공개 통과 후 비공개 실패 | 0 | 2 |
| 하드코딩 의심 표시 | 0 | 2 |
| 사례 검사를 거친 실행 | 46 | 47 |
| 판정 환경 오류 | 0 | 0 |
| 실행 오류 | 0 | 0 |

후보 단위에서는 실제 생성 요청마다 하나씩 센다. 요청 수에는 생성이 도중에 중단된 후보도 포함한다.

| 항목 | RAG 끔 | RAG 켬 |
| --- | --- | --- |
| 생성 요청 | 81 | 83 |
| 완료 응답 기록 | 80 | 82 |
| 통과 | 41 | 37 |
| 사례 실패 | 23 | 35 |
| 형식 오류 | 12 | 8 |
| 규칙 위반 | 2 | 1 |
| 컴파일 오류 | 1 | 1 |
| 시간 초과 | 1 | 0 |
| 생성 중단 | 1 | 1 |
| 길이 제한 종료 | 0 | 0 |
| 빈 응답 | 0 | 0 |

규칙 위반은 끔에서 허용 연산 위반 1회와 고정 선언 변경 1회, 켬에서 허용 연산 위반 1회다. 사례 실패 후보 23개와 35개 중 공개 사례를 하나라도 틀린 후보는 각각 23개와 33개다.

## 입력량·VRAM·시간

50개 중 기억을 넣은 48개 과제에서 첫 요청 입력 토큰이 모두 늘었다. 기억이 비었던 2개 과제는 같았다. 첫 요청 합계는 3,177토큰 늘었다. 모든 요청의 합계는 후보 수 차이까지 포함한다.

| 항목 | RAG 끔 | RAG 켬 |
| --- | --- | --- |
| 첫 요청 50개의 입력 토큰 합 | 24891 | 28068 |
| 완료 응답에 기록된 입력 토큰 합 | 40001 | 46265 |
| 완료 응답에 기록된 출력 토큰 합 | 6861 | 7811 |
| 장치 전체 VRAM 최고 표본, MiB | 4503 | 4306 |
| 실행별 최고 표본의 중앙값, MiB | 3996.0 | 4016.5 |
| 실행별 경과 시간 합, 초 | 857.4 | 894.6 |
| 판정 단계 시간 기록 수 | 67 | 74 |
| 이미지 단계 합, ms | 172432 | 180798 |
| 판정 준비 합, ms | 35487 | 39007 |
| 컴파일·실행 합, ms | 179984 | 190044 |
| 사례 대조 합, ms | 35954 | 32984 |

- Windows RTX 4060의 NVML 장치 전체 사용량을 약 0.1초 간격으로 수집했다. 시작 전 1,665 MiB, 표본 16,427개, 가장 긴 간격 121ms였다. 실행 번호와 시작·끝 시각이 모두 맞는 표본을 사용했다. 모델 외의 메모리도 포함되고 표본 사이의 순간 사용량은 알 수 없다. 최고 표본만으로 모델의 VRAM 절감을 확인할 수 없다.
- 기억 조회 시간 합은 1,613.2ms였다. 기억 파일 읽기와 색인 생성 시간은 빠져 있다. 모델 요청 시간 필드가 남은 건의 합은 끔 248,456ms, 켬 261,722ms였다. 중단된 요청의 누락 시간은 보정하지 않았다.
- 검색을 끄고 켜는 순서가 고정됐고 두 조건의 후보 수도 달랐다. 실행 시간 차이 전체를 검색 시간으로 해석할 수 없다. 실행기 시간은 건마다 0.1초로 반올림되므로 합계와 화면 시계의 경과 시간은 다를 수 있다.

## LIVE 모니터와 기록 확인

Windows 모니터를 열고 세션 연결과 화면 표시를 먼저 확인했다. 100회 모두 진행 이벤트를 받았고, 164개 후보의 스트림 조각 14,835개를 수신했다. 폴링 간격이 5초를 넘은 기록은 0회였다. **브라우저에서 생성 중 텍스트 표시를 확인한 후보는 149/164개**다. 표시는 후보당 한 번 이상 화면에 그려졌다는 확인 신호로 집계했다. 모든 조각의 표시를 검증한 것은 아니다.

| 실행 | 화면 표시 확인을 받지 못한 후보 | 관측과 조치 |
|---|---|---|
| 63 | 둘째 후보 1개 | 완료 뒤 후보별 대조에서 확인했다. 첫째와 셋째는 표시 확인이 있다. |
| 65~69 | 10개 전부 | 스트림 수신은 계속됐다. 모니터 창 활성화 후 70번째에서 다시 확인됐다. |
| 71~74 | 4개 전부 | 확인 당시 창은 최소화되지 않았고 전면에 없었다. 창을 앞으로 가져온 뒤 75~100번째는 모두 표시 확인이 있다. |

표시 확인이 빠진 15개 후보의 실제 화면 상태는 확정할 수 없다. 측정은 멈추거나 다시 시작하지 않았다. 100회 모두 개별 결과 파일과 실행 목록의 최종 상태 및 시도별 판정이 일치한다. 세션 키, 프롬프트와 답안 원문, 사례 값은 이 문서에 포함하지 않았다.

## 실행 환경과 재현 범위

| 항목 | 기록 |
|---|---|
| 시각 | 2027-01-01 18:40:03~19:09:14 KST, Windows LIVE 수신 시각 |
| 노트북 실행기 | `110b1a967d8504432441e965db08321077ea9cee` · 추적 파일 변경 없음 · 별도 사본 |
| Windows | 같은 커밋에서 [모니터](../../tools/test-live/monitor.py)에 `--full` 선택 옵션을 추가했다. 과제 제한을 풀고 출력 경로·예상 수를 구분했다. |
| 모델 | Ollama 0.40.26 · qwen2.5:3b · `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` |
| 조건 | coding-tasks-v2 · 정책 2판 · select3 · 시작 시드 201 · 온도 0.8 · 매 요청마다 모델 새로 올림 · 양쪽 모두 스트리밍 |
| [기억 목록](../../memory/coding.tsv) | SHA-256 `58f7e0a8a6d29672fae86bb62eb5e4f3bd80d9b14f5f69f3040e71bb82252049` |
| Docker | `olca-rerun-verifier:local` · 이미지 ID 95개 · 정책 기록 141개 모두 2판 · 도구 버전 파일은 각 언어 안에서 해시 일치 |
| 완료 대조 | 예상 100, 완료 100, 제외 0, 누락 0, 계획 밖 0, 중복 0 · 원본 실행 폴더 100개 |
| 종료 코드 | 클래스패스 준비 0 · 본 측정 0 |

판정기는 실행마다 이미지를 빌드하고 그 실행에서 사용할 ID를 고정한다. 5회는 형식 오류나 생성 중단으로 이미지 사용 전 종료했다. 이미지 태그와 도구 버전 기록을 대조했으나 모든 이미지의 층이 같은지는 확인하지 않았다. 한 모델과 한 시작 시드를 사용했고 Java·Python에 같은 문제가 있으므로 50개를 독립적인 새 문제로 간주하지 않는다.

### 실행한 조건

노트북에서 `JAVA_HOME=$HOME/.sdkman/candidates/java/current`와 해당 Java의 PATH를 적용하고 `./gradlew --offline -q codingClasspath > ../classpath.txt`로 클래스패스를 준비했다. Windows에서 LIVE 모니터를 통해 아래 조건을 실행했다. 명령의 스트림은 개발자 모니터 입력으로만 사용한다.

~~~sh
export VERIFY_IMAGE_NAME=olca-rerun-verifier:local
cp=$(sed -n 's/^CODING_CLASSPATH=//p' ../classpath.txt)
/usr/bin/python3.12 -B -u ml/run.py evaluation.run_matrix --dev-events \
  --models qwen2.5:3b --memory both --flow select3 --fresh-model \
  --temperature 0.8 --seeds 201 --tasks-dir coding-tasks-v2 \
  --policy-version 2 --runtime docker --ollama-url http://192.168.0.6:11434 \
  --out experiments/coding-memory-2027-01-01/full-qwen --classpath "$cp"
~~~

노트북 원본은 `/home/mycom/work/olca-rag-qwen-20270101/code/experiments/coding-memory-2027-01-01/full-qwen/`에 있다. `runs.jsonl`의 SHA-256은 `7b2e133eb58cd2b23ca16030a5259d088b2616e9826f342b8239d024dde346ef`다.

## 본 측정 자료

- [실행 조건](../../experiments/coding-memory-2027-01-01/full-qwen/conditions.json), [실행기 요약표](../../experiments/coding-memory-2027-01-01/full-qwen/summary.md), [요약 JSON](../../experiments/coding-memory-2027-01-01/full-qwen/summary.json) 세 파일은 노트북에서 Windows로 복사한 뒤 SHA-256 일치를 확인했다.
- [실행별 대조 기록](../../experiments/coding-memory-2027-01-01/checked-full-qwen.json)에는 본문을 제외한 판정·검색 대조 및 시간 기록이 있다.
- [LIVE 기록](../../experiments/coding-memory-2027-01-01/live-full-qwen/live.json)에는 표시 확인 기록이, [GPU 측정 CSV](../../experiments/coding-memory-2027-01-01/live-full-qwen/gpu.csv)에는 장치 사용량 표본이 있다.

## 부록 · 과제 50개의 전체 판정

표의 번호는 끔과 켬의 실행 순서다. ‘실패’는 해당 후보가 통과하지 못한 단계로 표시했다. 요청 순서는 후보 시드 201 → 202 → 203이다.

### Java

| 실행 | 과제 | RAG 끔 | RAG 켬 | 기억 ID |
| --- | --- | --- | --- | --- |
| 1·2 | java-chunk-sums | 공개·비공개 실패 → 컴파일 오류 → 통과 | 통과 | empty-range |
| 3·4 | java-collapse-runs | 공개·비공개 실패 → 공개·비공개 실패 → 공개·비공개 실패 | 공개·비공개 실패 → 공개·비공개 실패 → 형식 오류 | java-order, bounds |
| 5·6 | java-count-distinct | 통과 | 통과 | java-count, empty-range |
| 7·8 | java-count-greater | 통과 | 공개·비공개 실패 → 통과 | java-count, empty-range |
| 9·10 | java-dedupe-first-occurrence | 통과 | 컴파일 오류 → 통과 | java-count, java-order |
| 11·12 | java-evens-first | 공개·비공개 실패 → 통과 | 통과 | java-order |
| 13·14 | java-has-pair-sum | 통과 | 통과 | java-order, positions |
| 15·16 | java-insert-position | 통과 | 공개·비공개 실패 → 통과 | java-count, java-order |
| 17·18 | java-is-palindrome | 통과 | 통과 | java-order, empty-range |
| 19·20 | java-is-sorted | 통과 | 공개·비공개 실패 → 통과 | java-order, empty-range |
| 21·22 | java-local-peaks | 통과 | 통과 | empty-range |
| 23·24 | java-longest-run | 통과 | 통과 | empty-range |
| 25·26 | java-majority-value | 통과 | 비공개 실패 | java-count, empty-range |
| 27·28 | java-max-adjacent-diff | 통과 | 통과 | empty-range, bounds |
| 29·30 | java-most-frequent | 공개·비공개 실패 → 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 형식 오류 | java-count |
| 31·32 | java-prefix-max | 통과 | 통과 | empty-range |
| 33·34 | java-remove-value | 통과 | 통과 | java-order, empty-range |
| 35·36 | java-rotate-left | 정책 위반 | 정책 위반 | java-order, java-rotate |
| 37·38 | java-running-sum | 통과 | 통과 | empty-range |
| 39·40 | java-second-largest | 통과 | 공개·비공개 실패 → 통과 | java-count, java-distinct |
| 41·42 | java-smallest-missing-positive | 통과 | 비공개 실패 | java-count, empty-range |
| 43·44 | java-sum-evens | 통과 | 통과 | 없음 |
| 45·46 | java-swap-pairs | 통과 | 공개·비공개 실패 → 통과 | java-count, empty-range |
| 47·48 | java-two-sum-indices | 공개 실패 → 공개 실패 → 정책 위반 | 공개 실패 → 공개 실패 → 형식 오류 | java-order, empty-range |
| 49·50 | java-unique-only | 통과 | 공개·비공개 실패 → 통과 | java-count, java-order |

### Python

| 실행 | 과제 | RAG 끔 | RAG 켬 | 기억 ID |
| --- | --- | --- | --- | --- |
| 51·52 | python-chunk-sums | 통과 | 통과 | empty-range |
| 53·54 | python-collapse-runs | 공개·비공개 실패 → 공개·비공개 실패 → 통과 | 통과 | python-order, python-pairs |
| 55·56 | python-count-distinct | 형식 오류 → 통과 | 통과 | python-count, empty-range |
| 57·58 | python-count-greater | 공개·비공개 실패 → 통과 | 통과 | python-count, empty-range |
| 59·60 | python-dedupe-first-occurrence | 통과 | 통과 | python-count, python-order |
| 61·62 | python-evens-first | 시간 초과 → 공개·비공개 실패 → 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 공개 실패 | python-order |
| 63·64 | python-has-pair-sum | 공개 실패 → 공개·비공개 실패 → 통과 | 통과 | python-order, positions |
| 65·66 | python-insert-position | 공개·비공개 실패 → 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 공개·비공개 실패 | python-count, python-order |
| 67·68 | python-is-palindrome | 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 공개·비공개 실패 | python-order, empty-range |
| 69·70 | python-is-sorted | 통과 | 통과 | python-order, python-pairs |
| 71·72 | python-local-peaks | 통과 | 통과 | empty-range |
| 73·74 | python-longest-run | 통과 | 통과 | empty-range |
| 75·76 | python-majority-value | 형식 오류 → 통과 | 통과 | python-count, empty-range |
| 77·78 | python-max-adjacent-diff | 통과 | 공개·비공개 실패 → 통과 | python-pairs, empty-range |
| 79·80 | python-most-frequent | 공개·비공개 실패 → 공개·비공개 실패 → 형식 오류 | 공개·비공개 실패 → 공개·비공개 실패 → 공개·비공개 실패 | python-count |
| 81·82 | python-prefix-max | 통과 | 통과 | empty-range |
| 83·84 | python-remove-value | 통과 | 통과 | python-order, empty-range |
| 85·86 | python-rotate-left | 공개 실패 → 공개 실패 → 공개 실패 | 공개·비공개 실패 → 통과 | python-order, empty-range |
| 87·88 | python-running-sum | 형식 오류 → 형식 오류 → 형식 오류 | 통과 | empty-range |
| 89·90 | python-second-largest | 공개·비공개 실패 → 형식 오류 → 공개·비공개 실패 | 통과 | python-count, bounds |
| 91·92 | python-smallest-missing-positive | 형식 오류 → 형식 오류 → 형식 오류 | 형식 오류 → 형식 오류 → 형식 오류 | python-count, empty-range |
| 93·94 | python-sum-evens | 형식 오류 → 생성 중단 → 형식 오류 | 형식 오류 → 생성 중단 → 형식 오류 | 없음 |
| 95·96 | python-swap-pairs | 공개 실패 → 통과 | 공개 실패 → 공개 실패 → 공개·비공개 실패 | python-pairs, python-count |
| 97·98 | python-two-sum-indices | 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 통과 | python-order, empty-range |
| 99·100 | python-unique-only | 통과 | 공개·비공개 실패 → 공개·비공개 실패 → 통과 | python-count, python-order |
