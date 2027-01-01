# 코드 생성용 기억 검색 2단계

2027-01-01 · [50개 과제별 개선 전후 대조표 CSV](2027-01-01-coding-memory-retrieval-v2.csv) · [1단계 검토표 CSV](2027-01-01-coding-memory-relevance.csv)

**같은 50개 과제에서 기존 적합 20건을 모두 유지하고 불필요 34건을 모두 제외했다.** 1단계에서 과제별로 지목한 누락 후보 15건도 모두 선택했다. 새로 선택한 조합 중 6건은 기존 등급이 없다. 모델을 호출하지 않았으므로 코드 통과율과 환각 빈도의 변화는 측정하지 않았다.

## 개선 전후 결과

한 건은 과제 ID와 기억 ID의 조합 하나다. 순위가 달라져도 같은 조합이면 유지로 센다. 분류는 검색 점수와 무관하게 1단계 검토표에서 가져왔다.

| 1단계 분류 | 개선 전 선택 | 개선 후 선택 | 달라진 점 |
|---|---:|---:|---|
| 적합 | 20 | 20 | 제외 0 |
| 보조 | 28 | 14 | 제외 14 |
| 불필요 | 34 | 0 | 제외 34 |
| 기존 누락 후보 | 0 | 15 | 미회수 0 |
| 그 밖의 신규 조합 | 0 | 6 | 미분류로 유지 |
| **전체** | **82** | **55** | 기존 34건 유지, 48건 제외, 21건 추가 |

| 언어 | 과제 수 | 선택 전 → 후 | 적합 유지 | 보조 유지 | 불필요 제외 | 누락 후보 회수 | 신규 미분류 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Java | 25 | 41 → 27 | 6/6 | 10/18 | 17/17 | 9/9 | 2 |
| Python | 25 | 41 → 28 | 14/14 | 4/10 | 17/17 | 6/6 | 4 |

| 과제 단위 지표 | 개선 전 | 개선 후 |
|---|---:|---:|
| 기억 0개 / 1개 / 2개를 선택한 과제 수 | 2 / 14 / 34 | 13 / 19 / 18 |
| 기존 불필요 항목이 하나 이상 섞인 과제 수 | 26 | 0 |
| 기존 적합 또는 누락 후보가 하나 이상 선택된 과제 수 | 17 | 28 |
| 50개 과제의 추가 문구 합계, 머리글 포함 | 5,066자 | 3,440자 |
| 과제당 추가 문구 최댓값 | 134자 | 130자 |

추가 문구 길이는 과제마다 한 번씩 Java 문자열 길이로 측정했다. 모델의 입력 토큰 수나 VRAM 사용량은 측정하지 않았다.

## 어떤 기억이 달라졌나

| 과제 | 개선 전 선택 순서 | 개선 후 선택 순서 | 판단을 가른 조건 |
|---|---|---|---|
| `java-count-distinct` | java-count, empty-range | java-distinct | 값별 등장 횟수 대신 서로 다른 값의 수를 요구한다. |
| `python-count-greater` | python-count, empty-range | bounds | 중복 원소도 매번 세고 기준과 같은 값은 제외한다. |
| `python-two-sum-indices` | python-order, empty-range | positions, python-order | 값이 같아도 두 위치는 달라야 한다. |
| `java-rotate-left` | java-order, java-rotate | java-rotate, empty-range | 길이로 나눌 때 빈 입력이 문제가 된다. 기존 순서 안내는 두 항목 제한으로 빠졌다. |
| `python-count-distinct` | python-count, empty-range | 없음 | 빈도와 빈 입력 안내가 모두 제외됐다. `java-distinct`는 Java 전용이다. |

- 기존 불필요 34건 중 `empty-range` 19건은 빈 입력에서 위험한 접근을 확인하지 못한 15건과 빈 **출력**을 설명한 4건이다. 값별 빈도 조건이 없던 `java-count`와 `python-count`는 각각 7건, 비교 조건이 없던 `bounds`는 1건 제외됐다.
- 보조 14건도 제외됐다. `empty-range` 9건과 `bounds` 2건은 문맥 규칙으로, 순서 안내 3건은 두 항목 제한으로 제외됐다. 이 14건은 불필요로 재분류하지 않았다.
- 누락 후보 15건은 `bounds` 10건, `java-distinct` 2건, `positions` 2건, `empty-range` 1건이다. 1단계에서 과제마다 최대 하나만 지정한 목록이다.

### 신규 미분류 6건

| 과제 | 새로 선택된 기억 | 일치한 검색어 |
|---|---|---|
| `java-chunk-sums` | java-order | 순서 |
| `python-chunk-sums` | python-order | 순서 |
| `java-local-peaks` | java-order | 순서 |
| `python-local-peaks` | python-pairs | 이웃 |
| `python-longest-run` | python-pairs | 이어진 |
| `python-rotate-left` | bounds | 보다 |

예를 들어 `python-rotate-left`에서는 ‘보다’가 비교 단서로 잡혀 `bounds`가 기존 보조 항목 `python-order`를 밀어냈다. 이 교체가 유익했는지는 기존 검토표로 판정할 수 없다. **기존 불필요 항목이 0건 남았다는 결과만으로 새 검색 결과 전체의 불필요 항목이 0건이라고 볼 수 없다.**

### 기억을 선택하지 않은 과제 13개

기존에도 선택하지 않았던 과제 2개와 새로 선택을 생략한 과제 11개다. 표는 1단계의 지식 검토 주제를 따른다. 검색 결과가 비었다는 이유만으로 누락으로 판정하지 않았다.

| 검토 주제 | 과제 |
|---|---|
| 추가 생략 | Java·Python의 `sum-evens`, `running-sum` |
| 중복의 의미 | `python-count-distinct`, `python-second-largest` |
| 누적 상태 | `java-prefix-max`, `python-prefix-max` |
| 존재 여부 | `java-smallest-missing-positive`, `python-smallest-missing-positive` |
| 연속성 | `java-longest-run` |
| 이웃의 수 | `java-max-adjacent-diff` |
| 부분 묶음 | `java-swap-pairs` |

## 검색 규칙을 바꾼 이유

[1단계 분석](2027-01-01-coding-memory-relevance.md)에서 확인한 문제는 요구사항과 기억에 같은 단어가 있어도 그 단어가 가리키는 대상이 서로 다르다는 점이다. 예를 들어 ‘값의 개수’가 등장하더라도 서로 다른 값의 수, 조건을 만족하는 원소 수, 값별 등장 횟수는 서로 다르다.

## 변경 범위

- [기억 목록](../../memory/coding.tsv)의 검색어를 보완했다. 10개 기억의 ID, 언어, 주제, 출처, 전달 본문은 그대로다.
- [검색기](../../src/main/java/com/example/olca/coding/core/CodingMemory.java)는 과제 언어와 요구사항만 받는다. 과제 ID, 검토표, 정답, 숨긴 사례, 이전 점수는 검색에 사용하지 않는다. 추가 모델 호출이나 GPU 연산은 없다.
- [주제별 규칙](../../src/main/java/com/example/olca/coding/core/MemoryRelevance.java)은 한국어 표현에 기반한다. 문장 안에서 단어가 맡는 역할이 불분명한 경우에는 주제에 따라 후보를 제외한다. 등록하지 않은 동의어나 여러 조건이 섞인 문장은 잘못 읽을 수 있다.

## 왜 이 기억을 고르는가

| 주제 | 우선할 단서 | 구별할 단서 |
|---|---|---|
| 값별 빈도 | 등장 횟수, 최빈·과반, 한 번만 나오는 값 | 전체 개수, 중복을 한 번만 세기, 조건에 맞을 때마다 세기 |
| 유일성 | 서로 다른 값, 첫 등장만 남기기 | 다른 위치를 찾는다는 표현만으로 중복 제거를 지시하지 않는다. |
| 비교 경계 | 기준보다 큰 값, 같은 값 허용 여부, 정렬을 유지하는 삽입 | 입력이 일정 범위로 주어진다는 보장, 예시 속의 비교 |
| 위치 | 다른 두 위치, 같은 위치의 재사용 | 단순히 각 위치를 순회한다는 설명 |
| 빈 입력 | 회전·길이로 나누기, 끝 원소 접근, 명시적 빈 입력 처리 | 결과가 없을 때 빈 목록을 반환하는 경우 |
| 순서 | 순서 및 중복을 유지해야 하는 맥락 | 위치라는 한 단어만 등장하는 경우 |

문장 경계를 넘어 검색어를 만들지 않는다. ‘값의’와 ‘순서대로’ 같은 표현에서 조사를 분리하고 ‘기준보다’처럼 붙여 쓴 비교 표현을 찾는다. 언어가 맞지 않거나 철회된 기억은 후보에 넣지 않는다.

후보가 조건을 충족하면 직접 단서 20점 또는 보조 단서 10점에 가장 긴 일치 구문의 단어 수 1~3점을 더한다. 언어 전용 항목은 2점을 추가한다. 여러 약한 단어의 점수를 합산하지 않는다. 동점은 ID 순으로 정하고 같은 주제는 한 번만 선택한다. 최대 두 항목, 머리글 포함 240자다. 선택한 기억이 없으면 추가 문구도 없다. 점수는 정답 확률이 아니다.

## 확인할 수 있는 기록

`memory.json`의 `retrievalVersion`은 `context-v2`다. `hits`에는 실제 선택만 들어간다. `decisions`에는 일치한 후보의 ID, 등록 검색어 `cues`, 판단 규칙 `signal`, 점수, 최종 처리 `outcome`을 남긴다.

| 처리 | 의미 |
|---|---|
| `selected` | 요청에 전달되는 기억 |
| `filtered` | 표면적으로 일치했지만 주제에 맞는 조건이 확인되지 않음 |
| `same-topic` | 이미 선택한 주제와 중복 |
| `limit` | 더 높은 순위의 두 항목을 먼저 선택함 |

검색어 자체가 일치하지 않은 기억은 후보 기록에 없다. 후보의 탈락 이유나 검토표를 모델에 전달하지 않는다.

## 50과제 검증 기준

[검색기 시험](../../src/test/java/com/example/olca/coding/CodingMemoryTest.java)의 `reviewPublicRequirementsWithoutRunningAnswers`는 과제별 `task.properties`의 언어와 `task.md`만 읽는다. 실행 시 `build/reports/coding-memory/retrieval.json`에 과제별 검색 추적을 저장한다. [기존 검토표](2027-01-01-coding-memory-relevance.csv)와 비교할 때는 과제 ID와 기억 ID의 조합을 기준으로 다음을 각각 센다.

| 점검 대상 | 1단계 기준 | 확인 항목 |
|---|---:|---|
| 직접 적합 | 20건 | 다시 선택한 건수와 빠진 항목 |
| 보조 | 28건 | 유지 및 제외 건수 |
| 불필요 | 34건 | 다시 선택한 건수와 제외한 건수 |
| 기존 누락 후보 | 15건 | 새로 선택한 건수와 여전히 빠진 항목 |
| 그 밖의 새 항목 | 미분류 | 별도 검토 전에는 적합으로 집계하지 않음 |

이번 변경은 같은 50개 과제에서 얻은 판단을 활용했다. 기존 판단과의 일치 여부와 새로운 과제에서의 정확도, 모델의 코드 통과율은 구분한다. 1단계에 기록한 지식 공백은 검색 규칙만으로 채워지지 않는다.

## 시험과 대조 방법

- 기준 코드 `020550cd7146c6f81e7e9e6b7ecf383c29052bbc`와 같은 기준에서 수정한 `context-v2`를 비교했다. 기존 기억 10개의 검색어 외 필드가 모두 일치했다.
- 노트북의 별도 임시 폴더에서 OpenJDK 21.0.2로 2027-01-01 19:49:12~19:49:19 KST에 검색기 단위 시험을 실행했다. **11개 통과, 실패 0, 오류 0, 건너뜀 0**이었다. 사용자 승인에 따라 이번 단위 시험과 검색 대조는 LIVE 모니터 없이 진행했다. 모델 호출, 답안 생성, Docker 판정은 없었다.
- 두 버전에 같은 공개 요구사항과 언어를 입력했다. 임시 대조용 `CheckSelection`은 과제마다 `CodingMemory.select`를 호출해 선택 순서, ID, 점수, 추가 문구 길이만 출력했다. 아래 명령은 모두 종료 코드 0이었다. `before`에는 기준 코드의 검색기와 기억 목록을 두었다.

```sh
java -classpath gradle/wrapper/gradle-wrapper.jar org.gradle.wrapper.GradleWrapperMain --offline --no-watch-fs -q test --tests '*CodingMemoryTest'
javac -encoding UTF-8 -d before before/CodingMemory.java CheckSelection.java
java -cp before CheckSelection before
java -cp build/classes/java/main:before CheckSelection .
```

개선 전 50개 모두 [기존 실행 기록](../../experiments/coding-memory-2027-01-01/checked-full-qwen.json)의 기억 ID 순서와 문자 수, 1단계 검토표의 ID 순서와 점수가 일치했다. 개선 후 50개 모두 단위 시험이 저장한 검색 기록과 별도 호출의 ID 순서, 점수, 문자 수가 일치했다. 점수 산식이 바뀌었으므로 버전 간 점수 크기로 적합성을 비교하지 않았다.

[과제별 CSV](2027-01-01-coding-memory-retrieval-v2.csv)는 선택 순서, 기존 분류별 유지·제외, 누락 후보 회수, 미분류, 문자 수, 새 검색기의 후보별 단서와 처리 결과를 담는다. 빈 칸은 해당 항목이 없음을 뜻한다. 원시 대조 기록은 Windows의 `experiments/coding-memory-retrieval-v2-2027-01-01/` 아래 `before.json`과 `retrieval.json`에 저장했다.

| 파일 | SHA-256 (LF 기준) |
|---|---|
| 개선 전 `memory/coding.tsv` | `58f7e0a8a6d29672fae86bb62eb5e4f3bd80d9b14f5f69f3040e71bb82252049` |
| 개선 후 `memory/coding.tsv` | `49bf850a650688721537d3e929e09e55adf072be34ea82bcf857d372261dc519` |
| 개선 후 `CodingMemory.java` | `30694503601ce2158b01e5f78947ad0cdc2d257d3f83967e9e06159c04ecbcea` |
| 개선 후 `MemoryRelevance.java` | `2f3dfcf9bbfddd4fc4151508c3ffeb6431678b275f724cfed6444c9c23c0d44f` |
