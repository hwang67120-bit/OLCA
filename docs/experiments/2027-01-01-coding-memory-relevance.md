# 코드 생성용 기억 검색 1단계 · 50개 과제의 요구사항 대조

2027-01-01 · [본 측정](2027-01-01-coding-memory-qwen.md) · [50행 검토표 CSV](2027-01-01-coding-memory-relevance.csv) · [실제 기억 목록](../../memory/coding.tsv)

**Qwen에 전달한 기억 82건 중 20건은 과제의 구체적인 오류를 막는 데 직접 관련됐고, 28건은 보조 정보, 34건은 불필요한 정보로 분류했다.** 여기서 한 건은 한 과제에서 선택된 기억 하나다. 이 수치는 요구사항을 읽고 검토한 결과다. 모델의 점수가 실제로 바뀐 원인을 뜻하지 않는다.

핵심은 **같은 단어가 과제에서 어떤 역할을 하는지**다. ‘개수’는 값별 출현 빈도일 수도, 목록 길이일 수도 있다. ‘빈 목록’도 입력 조건일 때와 결과가 없다는 뜻일 때가 다르다. 두 경우를 구분하지 않으면 사실인 설명도 잘못된 위치에 들어간다.

## 1. 어떤 자료를 대조했나

- 실행 기준은 `110b1a9`, 결과 기록 기준은 `0b48e8b`다. [조건 파일](../../experiments/coding-memory-2027-01-01/full-qwen/conditions.json)의 과제 50개와 [실행별 대조 기록](../../experiments/coding-memory-2027-01-01/checked-full-qwen.json)의 검색 켬 50건을 과제 ID로 연결했다. 같은 문제의 Java판과 Python판은 요구사항 문구가 같아도 허용 연산과 기억 내용이 다르므로 따로 검토했다.
- 노트북의 기존 실행 폴더에 있던 `memory.json`에서 선택 순서와 점수를 읽었다. 실행 ID와 기억 ID 순서가 50건 모두 대조 기록과 일치했다. 두 사본의 [요구사항](../../coding-tasks-v2)은 줄바꿈을 통일한 뒤 50개 파일의 SHA-256이 일치했다. 기억 파일은 50건 모두 `58f7e0a8a6d29672fae86bb62eb5e4f3bd80d9b14f5f69f3040e71bb82252049`였다.
- **관측값**은 전달된 ID, 점수, 순서, 문자 수와 기존 판정이다. **검토자의 판단**은 적합성, 더 필요했던 기존 항목, 자료에 없는 개념이다. 노트북 기록에는 탈락한 후보와 일치 단어가 없다. CSV의 일치 표현과 탈락 사유는 당시 [검색기](../../src/main/java/com/example/olca/coding/core/CodingMemory.java)의 조사 제거·구문 일치·정렬 규칙과 과제 문장을 정적으로 대조한 추정이다.
- [Java 정책](../../scripts/coding/AnswerPolicy.java)과 [Python 정책](../../scripts/coding/answer-policy.py)은 허용 연산 확인에만 썼다. 생성된 코드, 숨긴 사례, 정답은 분류 근거로 쓰지 않았다. 새 모델 호출, Docker 판정, 테스트, 검색기 변경은 없었다.

## 2. 적합성을 판단하는 기준

먼저 요구사항에서 **입력 보장, 실제로 판단할 관계, 반환 형태, 경계 조건, 금지 사항**을 분리한다. 다음으로 기억의 제목 대신 전달된 문장 전체를 읽는다. 각 항목이 막아 줄 수 있는 구체적인 실수를 한 문장으로 적는다. 통과·실패 여부나 검색 점수는 이 단계의 기준에 넣지 않는다.

| 분류 | 판단 질문 | 예 |
|---|---|---|
| 충돌 | 기억을 따르면 명시된 요구사항이나 현재 언어의 정책을 어기는가? 충돌이 있으면 이 분류를 먼저 쓴다. | 현재 금지된 연산을 허용한다고 안내하는 경우. 이번 검토에서는 0건이다. |
| 적합 | 특정 실수를 가려내는 조건, 자료구조의 성질, 적용 가능한 정책을 바로 제시하는가? | 길이로 회전량을 줄일 때 길이 0을 제수로 쓸 수 없다는 안내. |
| 보조 | 실제 제약과 관련은 있지만 결정적인 구분이 빠졌거나 특정 구현에서만 필요한가? 다른 기억과 실질적으로 겹치는가? | 회문에서 목록의 순서는 중요하나 순서 보존만으로 대칭 위치를 판단할 수 없다. |
| 불필요 | 같은 단어가 다른 뜻이거나, 이 과제에서 필요 없는 연산으로 유도하거나, 이미 있는 조건을 새 점검 사항 없이 반복하는가? | 값이 여러 번 등장할 수 있어도 존재 여부만 묻는 과제에 빈도표 갱신을 안내하는 경우. |

복합 문장에 직접 쓸 부분과 일반론이 함께 있으면 구체적인 관련 부분을 기준으로 한 번만 센다. 예를 들어 `python-pairs`는 모듈 제한과 이웃의 경계를 한 항목에 담는다. 이웃 접근이 핵심이면 경계 안내를 기준으로 적합으로 본다. 반면 직접 관련된 문장이 있어도 정책과 충돌하면 충돌이 우선이다. **검색 결과 없음**은 별도 상태다. 추가 안내 없이 요구사항이 충분하면 누락으로 세지 않는다.

### 실제로 전달한 항목의 분류

| 언어 | 과제 | 전달 건수 | 적합 | 보조 | 불필요 | 충돌 |
|---|---:|---:|---:|---:|---:|---:|
| Java | 25 | 41 | 6 | 18 | 17 | 0 |
| Python | 25 | 41 | 14 | 10 | 17 | 0 |
| 합계 | 50 | 82 | 20 | 28 | 34 | 0 |

과제 단위로는 적합이 하나 이상인 과제 17개, 적합 없이 보조가 있는 과제 17개, 불필요한 항목만 있는 과제 14개, 검색 결과가 없는 과제 2개다. 불필요한 항목이 하나라도 섞인 과제는 26개다. 이 26개는 앞의 분류와 겹친다.

| 기억 ID | 전달 | 적합 | 보조 | 불필요 | 적합성을 가른 조건 |
|---|---:|---:|---:|---:|---|
| `empty-range` | 29 | 1 | 9 | 19 | 길이를 제수로 쓰는 경우와 단순히 반환값이 빈 목록인 경우를 구별했다. |
| `java-order` | 11 | 0 | 11 | 0 | List의 일반 성질은 맞지만 정렬 경계, 동률, 위치 선택까지 정해 주지는 않는다. |
| `python-order` | 11 | 5 | 6 | 0 | 집합 변환으로 실제로 필요한 중복 정보나 첫 등장 순서를 잃는지 봤다. |
| `java-count` | 10 | 3 | 0 | 7 | 같은 키의 값을 갱신해야 하는 값별 빈도와 단순 개수를 구분했다. |
| `python-count` | 10 | 3 | 0 | 7 | 값별 빈도 집계라면 Counter 금지와 대안이 관련된다. |
| `python-pairs` | 4 | 4 | 0 | 0 | 실제 이웃을 읽는 문제에서 범위를 점검하게 한다. |
| `bounds` | 3 | 0 | 2 | 1 | 비교 경계인지, 이미 주어진 입력 보장인지 구분했다. |
| `positions` | 2 | 2 | 0 | 0 | 같은 값과 같은 위치를 구별해야 한다. |
| `java-distinct` | 1 | 1 | 0 | 0 | 중복 제거 후의 순위에서 유일성과 순회 순서가 중요하다. |
| `java-rotate` | 1 | 1 | 0 | 0 | 회전 연산의 정책과 원본 변경 위험을 직접 다룬다. |

## 3. 어떤 기억이 빠졌나

**기존 목록에 더 직접적인 항목이 있는데 전달되지 않은 과제 15개**를 표시했다. 과제마다 가장 중요한 기존 누락 후보를 최대 하나만 골랐다. 단지 관련 단어를 포함한다는 이유로 모든 미전달 항목을 누락으로 세지 않았다.

| 기존 기억 | 검색어 미일치 추정 | 후순위 추정 | 빠진 이유와 근거 |
|---|---:|---:|---|
| `bounds` | 6 | 4 | 두 언어의 count-greater, local-peaks, majority-value는 '보다 큰', '보다 많이' 등으로 쓰였다. insert-position과 is-sorted는 '정렬된' 또는 '이웃한'이 맞지만 1점에 그쳤다. |
| `java-distinct` | 2 | 0 | count-distinct의 '서로 다른 값의'와 dedupe-first-occurrence의 '처음 등장한'은 등록 표현과 끝부분이 다르다. 조사 목록에 '의'가 없고 '등장한'을 '등장'으로 줄이지 않는다. |
| `positions` | 0 | 2 | 두 언어의 two-sum-indices에서 '두 위치'가 2점이다. '빈 목록'도 2점이라 ID 순서로 `empty-range`가 앞선다. 언어별 순서 항목은 3점이다. |
| `empty-range` | 0 | 1 | java-rotate-left는 빈 입력이 2점이다. 3점씩 받은 `java-order`, `java-rotate`가 두 자리를 채운다. |
| 합계 | 8 | 7 | 미일치는 검색어가 맞지 않은 경우, 후순위는 검색어가 맞아도 상위 두 자리에 들어가지 못한 경우다. |

### 판단이 갈리는 사례

- **점수가 높아도 불필요할 수 있다.** `java-count-distinct`에서 빈도표 기억은 ‘한 번만’, ‘여러 번’, ‘개수’와 언어 가점으로 7점을 받았다. 요구사항은 각 값이 몇 번 나왔는지와 관계없이 서로 다른 값을 세는 것이다. 7점은 표현이 얼마나 겹쳤는지를 나타낸다.
- **같은 문구라도 대상이 다르다.** `local-peaks`와 `two-sum-indices`는 결과가 없으면 빈 목록을 반환한다. 이 문구를 빈 입력으로 읽어서 전달된 `empty-range`는 불필요로 봤다. 반대로 `python-rotate-left`는 입력 길이가 0이면 나머지 계산을 할 수 없어 같은 기억을 적합으로 봤다.
- **필요한 기억을 전달해도 실패할 수 있다.** `java-rotate-left`는 정책 안내가 맞았지만 두 조건 모두 해당 연산에서 차단됐다. 반대로 `python-running-sum`은 불필요로 본 기억만 받고도 켠 쪽만 통과했다. 단일 결과를 이용해 검토 등급을 뒤집지 않았다.

### 기억 목록에 없는 구분

아래는 새 기억을 만들기 전에 검토할 개념이다. 원래 요구사항에 이미 있는 문장을 빠뜨렸다는 뜻은 아니다. 현재 10개 기억으로 직접 설명하기 어려운 관계를 모았다.

| 구분 | 필요한 이유 | 대표 과제 |
|---|---|---|
| 전체와 연속 구간 | 같은 값이 떨어져 있어도 합칠지, 구간마다 따로 볼지 갈린다. | collapse-runs, longest-run |
| 빈도·유일성·존재 | 한 번만 등장, 첫 등장만 유지, 등장 여부, 중복을 뺀 순위는 서로 다른 질문이다. | unique-only, smallest-missing-positive, second-largest |
| 과반과 최빈 | 가장 자주 나온 값이 있어도 절반을 넘는 값이 없을 수 있다. | majority-value |
| 동률과 우선순위 | 가장 먼저 등장한 값과 먼저 최대 빈도에 도달한 값은 다르다. 위치 쌍은 앞 위치와 뒤 위치의 우선순위도 있다. | most-frequent, two-sum-indices |
| 위치 관계 | 같은 값 구간의 앞 경계, 반대편 대칭 위치, 양쪽 이웃의 존재 여부가 다르다. | insert-position, is-palindrome, local-peaks |
| 묶음·안정성·누적 범위 | 이웃 쌍의 겹침 여부, 남은 꼬리, 그룹 내부 순서, 현재 위치까지의 범위를 가른다. | swap-pairs, chunk-sums, evens-first, prefix-max |

### 적합성 등급과 실제 통과가 일치했나

등급을 정한 뒤 기존 결과와 대조했다. 과제마다 전달된 항목 중 가장 직접적인 등급을 기준으로 한 번씩 셌다.

| 과제 분류 | 과제 수 | 둘 다 통과 | 켬만 통과 | 끔만 통과 | 둘 다 실패 |
|---|---:|---:|---:|---:|---:|
| 적합 항목 포함 | 17 | 11 | 1 | 3 | 2 |
| 적합 없이 보조 포함 | 17 | 12 | 0 | 3 | 2 |
| 불필요한 항목만 전달 | 14 | 10 | 2 | 1 | 1 |
| 검색 결과 없음 | 2 | 1 | 0 | 0 | 1 |
| 합계 | 50 | 34 | 3 | 7 | 6 |

`python-running-sum`과 `python-second-largest`는 불필요한 항목만 전달됐다고 분류했지만 켠 쪽만 통과했다. 반대로 적합 항목이 들어간 과제 중 3개는 끈 쪽만 통과했다. 따라서 이번 등급만으로 기억을 자동 차단했을 때 개선된다고 말할 근거는 없다. 개별 기억을 뺀 실험도 하지 않았다.

## 4. 다음 검토자가 같은 기준으로 판단하는 방법

1. 과제 ID와 실험 점수를 가리고 요구사항만 읽는다. 무엇을 출력하며, 어떤 두 상황에서 결과가 갈리는지 한 줄로 적는다.
2. 기억 속 개념의 대상이 입력·출력·중간 상태 중 어디인지 확인한다. 언어와 정책이 맞는지도 본다.
3. ‘이 문장이 없으면 놓칠 수 있는 구체적 제약’을 적는다. 직접 막는 오류가 있으면 적합, 일부만 설명하면 보조, 무관하거나 추가 정보가 없으면 불필요로 분류한다. 충돌은 우선 제외한다.
4. 미전달 기억 중 더 직접적인 항목이 있는지 본다. 있으면 기존 누락으로 표시한다. 없으면 재사용 가능한 개념이 부족한지, 추가 기억이 없어도 되는지 구분한다.
5. 등급과 근거를 고정한 뒤 통과 결과를 대조한다. 판단이 갈리면 두 근거를 보존한다. 아직 이 분류를 모델 요청에 자동 적용하지 않는다.

이번 작업은 본 측정 결과를 이미 확인한 상태에서 한 번 검토한 기록이다. 독립적인 복수 평가나 블라인드 검토를 거치지 않았다. 어떤 항목이 점수를 올리거나 내렸는지, 새로운 과제에서 같은 기준이 맞는지는 확인하지 않았다.

## 5. 과제별 대조표

과제 링크는 해당 요구사항을 연다. 실제 기억은 **전달 순서대로** 표시했다. 괄호 안 숫자는 검색 점수다. 마지막 열은 기존 목록에서 빠진 우선 항목이다. ‘—’는 추가로 지목한 기존 기억이 없다는 뜻이다. 각 판정의 구체적 근거는 [CSV](2027-01-01-coding-memory-relevance.csv)에도 담았다.

### Java 25개

| 과제와 핵심 조건 | 실제 기억과 판정 근거 | 기존 누락 |
|---|---|---|
| [java-chunk-sums](../../coding-tasks-v2/java-chunk-sums/task.md)<br>k개씩 순서대로 묶고 마지막 짧은 묶음도 포함 | `empty-range` (2) **불필요** · 빈 입력의 반환은 명시돼 있다. 나누는 기준은 양수 k이며 남은 묶음의 크기와 무관하다. | — |
| [java-collapse-runs](../../coding-tasks-v2/java-collapse-runs/task.md)<br>붙은 중복만 줄이고 떨어진 동일 값은 유지 | `java-order` (3) **보조** · 목록의 순서·중복 보존은 맞지만 붙은 중복을 가르지 않는다.<br>`bounds` (2) **보조** · 구간 끝 점검은 관련되지만 같은 값의 새 구간 여부는 설명하지 않는다. | — |
| [java-count-distinct](../../coding-tasks-v2/java-count-distinct/task.md)<br>중복 횟수와 무관한 서로 다른 값의 수 | `java-count` (7) **불필요** · 값별 등장 횟수 갱신이 요구되지 않는다.<br>`empty-range` (2) **불필요** · 빈 입력의 결과는 명시됐고 양 끝 접근이 필요 없다. | `java-distinct`<br>미일치 |
| [java-count-greater](../../coding-tasks-v2/java-count-greater/task.md)<br>기준 초과만 세고 중복은 매번 포함 | `java-count` (5) **불필요** · 값별 빈도표를 갱신하는 문제가 아니다.<br>`empty-range` (2) **불필요** · 빈 입력의 반환은 이미 정해져 있다. | `bounds`<br>미일치 |
| [java-dedupe-first-occurrence](../../coding-tasks-v2/java-dedupe-first-occurrence/task.md)<br>첫 등장만 남기되 입력 순서를 보존 | `java-count` (4) **불필요** · 여러 번 등장해도 필요한 구분은 이미 봤는지 여부다.<br>`java-order` (3) **보조** · 목록 순서 보존은 관련되지만 중복 제거 시 순회 순서 위험은 빠진다. | `java-distinct`<br>미일치 |
| [java-evens-first](../../coding-tasks-v2/java-evens-first/task.md)<br>짝수와 홀수 각 그룹 안에서 원래 순서 유지 | `java-order` (3) **보조** · 목록이 순서를 유지해도 재배치 도중 그룹 내부 순서가 보장되지는 않는다. | — |
| [java-has-pair-sum](../../coding-tasks-v2/java-has-pair-sum/task.md)<br>위치가 다르면 같은 값도 한 쌍에 허용 | `java-order` (3) **보조** · 동일 값의 복수 위치는 뒤의 위치 지식과 겹친다.<br>`positions` (1) **적합** · 값 일치와 위치 일치가 다르다는 핵심 구분이다. | — |
| [java-insert-position](../../coding-tasks-v2/java-insert-position/task.md)<br>정렬을 유지하는 가장 앞의 삽입 위치 | `java-count` (5) **불필요** · 작은 원소 개수라는 표현은 값별 빈도와 다르다.<br>`java-order` (3) **보조** · 중복 위치를 설명하지만 같은 값 구간의 앞 경계를 정하지 못한다. | `bounds`<br>후순위 |
| [java-is-palindrome](../../coding-tasks-v2/java-is-palindrome/task.md)<br>양 끝에서 대칭인 위치의 값이 같은지 검사 | `java-order` (3) **보조** · 순서가 중요하나 대칭인 두 위치의 대응을 다루지 않는다.<br>`empty-range` (2) **보조** · 빈 입력에서 양 끝 접근 위험만 다룬다. | — |
| [java-is-sorted](../../coding-tasks-v2/java-is-sorted/task.md)<br>이웃 값이 같아도 오름차순으로 인정 | `java-order` (3) **보조** · 입력 순서 보존은 관련되나 같은 값 허용 여부가 없다.<br>`empty-range` (2) **보조** · 첫 원소가 없는 경우만 다루고 이웃 비교에는 부족하다. | `bounds`<br>후순위 |
| [java-local-peaks](../../coding-tasks-v2/java-local-peaks/task.md)<br>양 끝 제외, 양쪽 이웃보다 엄격히 큰 값만 선택 | `empty-range` (2) **불필요** · 빈 목록은 결과가 없을 때의 반환값이다. 입력의 양 끝 제외를 설명하지 않는다. | `bounds`<br>미일치 |
| [java-longest-run](../../coding-tasks-v2/java-longest-run/task.md)<br>같은 값이 연속한 가장 긴 구간의 길이 | `empty-range` (2) **보조** · 첫 원소를 기준으로 삼을 때 빈 입력 위험만 짚는다. | — |
| [java-majority-value](../../coding-tasks-v2/java-majority-value/task.md)<br>정확히 절반은 제외하고 과반 여부를 판단 | `java-count` (3) **적합** · 값별로 세는 과정에서 키의 이전 값을 덮는 위험을 짚는다.<br>`empty-range` (2) **불필요** · 빈 입력의 반환은 명시됐다. 과반 비교에 양 끝 접근은 필요 없다. | `bounds`<br>미일치 |
| [java-max-adjacent-diff](../../coding-tasks-v2/java-max-adjacent-diff/task.md)<br>이웃한 두 값 사이의 음수가 아닌 차이 중 최댓값 | `empty-range` (2) **보조** · 빈 입력에서 첫 원소가 없다는 점만 짚는다.<br>`bounds` (1) **보조** · 구간 끝 점검은 유효하나 이웃한 쌍의 범위·차이 방향은 없다. | — |
| [java-most-frequent](../../coding-tasks-v2/java-most-frequent/task.md)<br>최빈값이 여럿이면 최초 등장 순서로 결정 | `java-count` (3) **적합** · 빈도 집계 중 같은 키의 값이 교체되는 위험을 짚는다. | — |
| [java-prefix-max](../../coding-tasks-v2/java-prefix-max/task.md)<br>각 위치까지의 최댓값을 같은 길이로 반환 | `empty-range` (2) **보조** · 첫 원소로 초기화할 때 빈 입력만 경고한다. | — |
| [java-remove-value](../../coding-tasks-v2/java-remove-value/task.md)<br>대상만 전부 빼고 나머지의 순서와 중복 보존 | `java-order` (3) **보조** · 목록의 순서와 중복 보존은 관련되나 삭제 대상을 고르는 설명은 아니다.<br>`empty-range` (2) **불필요** · 빈 입력의 반환은 명시됐고 양 끝 접근이 필요 없다. | — |
| [java-rotate-left](../../coding-tasks-v2/java-rotate-left/task.md)<br>원본을 유지하고 길이보다 큰 회전량과 빈 입력 처리 | `java-order` (3) **보조** · 목록의 순서·중복은 관련되지만 회전량과 빈 입력을 다루지 않는다.<br>`java-rotate` (3) **적합** · 금지된 회전 API와 원본 변경 금지를 직접 다룬다. | `empty-range`<br>후순위 |
| [java-running-sum](../../coding-tasks-v2/java-running-sum/task.md)<br>각 위치까지의 누적 합을 같은 길이로 반환 | `empty-range` (2) **불필요** · 빈 입력의 반환은 이미 명확하고 합산에 첫 원소 접근이나 길이로 나누기가 필요 없다. | — |
| [java-second-largest](../../coding-tasks-v2/java-second-largest/task.md)<br>중복을 한 번만 세고 서로 다른 값 기준 두 번째 최댓값 | `java-count` (4) **불필요** · 등장 횟수가 아니라 값의 유일성이 필요하다.<br>`java-distinct` (4) **적합** · 집합에서 중복이 사라지고 순회 순서가 일정하지 않다는 점을 짚는다. | — |
| [java-smallest-missing-positive](../../coding-tasks-v2/java-smallest-missing-positive/task.md)<br>양수 범위에서 가장 작은 미등장 값, 중복 허용 | `java-count` (4) **불필요** · ‘여러 번’은 중복 허용이다. 값별 횟수 갱신은 필요하지 않다.<br>`empty-range` (2) **불필요** · 빈 입력의 반환은 명시됐다. 길이 나눗셈이나 양 끝 접근이 핵심이 아니다. | — |
| [java-sum-evens](../../coding-tasks-v2/java-sum-evens/task.md)<br>음수도 포함해 짝수만 합산 | 검색 없음 · 짝수의 범위와 항목이 없을 때의 반환은 이미 명확하다. 검색 결과가 비었다는 사실만으로 누락으로 보지 않는다. | — |
| [java-swap-pairs](../../coding-tasks-v2/java-swap-pairs/task.md)<br>겹치지 않는 두 칸씩 교환하고 홀수 길이의 끝은 보존 | `java-count` (3) **불필요** · ‘개수’는 길이의 홀짝이다. 값별 빈도와 무관하다.<br>`empty-range` (2) **불필요** · 길이 0의 경고는 홀수 길이에 남는 한 칸을 다루지 않는다. | — |
| [java-two-sum-indices](../../coding-tasks-v2/java-two-sum-indices/task.md)<br>서로 다른 두 위치를 앞·뒤 위치 순으로 비교해 반환 | `java-order` (3) **보조** · 같은 값도 여러 위치에 있을 수 있으나 반환할 위치와 순위를 구분하지 않는다.<br>`empty-range` (2) **불필요** · 빈 목록은 쌍이 없을 때의 반환값이다. 입력의 길이 경고와 다르다. | `positions`<br>후순위 |
| [java-unique-only](../../coding-tasks-v2/java-unique-only/task.md)<br>전체에서 정확히 한 번 등장한 값만 입력 순으로 유지 | `java-count` (4) **적합** · 같은 키의 값 갱신이 정확한 빈도 계산과 연결된다.<br>`java-order` (3) **보조** · 입력 순서 유지에 관련되지만 한 번만 등장한다는 판단은 없다. | — |

### Python 25개

| 과제와 핵심 조건 | 실제 기억과 판정 근거 | 기존 누락 |
|---|---|---|
| [python-chunk-sums](../../coding-tasks-v2/python-chunk-sums/task.md)<br>k개씩 순서대로 묶고 마지막 짧은 묶음도 포함 | `empty-range` (2) **불필요** · 빈 입력의 반환은 명시돼 있다. 나누는 기준은 양수 k이며 남은 묶음의 크기와 무관하다. | — |
| [python-collapse-runs](../../coding-tasks-v2/python-collapse-runs/task.md)<br>붙은 중복만 줄이고 떨어진 동일 값은 유지 | `python-order` (3) **적합** · 집합으로 바꾸면 떨어진 중복까지 잃는 위험을 짚는다.<br>`python-pairs` (3) **적합** · 연속 구간을 비교할 때 이웃과 양 끝의 접근 범위를 짚는다. | — |
| [python-count-distinct](../../coding-tasks-v2/python-count-distinct/task.md)<br>중복 횟수와 무관한 서로 다른 값의 수 | `python-count` (7) **불필요** · 빈도표와 Counter의 허용 여부보다 값의 구별이 핵심이다.<br>`empty-range` (2) **불필요** · 빈 입력의 결과는 명시됐고 양 끝 접근이 필요 없다. | — |
| [python-count-greater](../../coding-tasks-v2/python-count-greater/task.md)<br>기준 초과만 세고 중복은 매번 포함 | `python-count` (5) **불필요** · 전체 조건 충족 수와 값별 빈도표 사용을 혼동하기 쉽다.<br>`empty-range` (2) **불필요** · 빈 입력의 반환은 이미 정해져 있다. | `bounds`<br>미일치 |
| [python-dedupe-first-occurrence](../../coding-tasks-v2/python-dedupe-first-occurrence/task.md)<br>첫 등장만 남기되 입력 순서를 보존 | `python-count` (4) **불필요** · 중복 확인에 값별 빈도가 필요하지 않다.<br>`python-order` (3) **적합** · 집합 변환으로 첫 등장 순서를 잃는 위험을 짚는다. | — |
| [python-evens-first](../../coding-tasks-v2/python-evens-first/task.md)<br>짝수와 홀수 각 그룹 안에서 원래 순서 유지 | `python-order` (3) **보조** · 집합의 정보 손실은 관련되지만 두 그룹 내부 순서를 다루지 않는다. | — |
| [python-has-pair-sum](../../coding-tasks-v2/python-has-pair-sum/task.md)<br>위치가 다르면 같은 값도 한 쌍에 허용 | `python-order` (3) **적합** · 집합 변환으로 같은 값의 두 번째 출현을 잃을 수 있다.<br>`positions` (1) **적합** · 같은 원소의 재사용과 같은 값의 다른 원소를 가른다. | — |
| [python-insert-position](../../coding-tasks-v2/python-insert-position/task.md)<br>정렬을 유지하는 가장 앞의 삽입 위치 | `python-count` (5) **불필요** · 작은 원소 개수는 Counter가 필요한 빈도가 아니다.<br>`python-order` (3) **보조** · 중복을 잃으면 위치가 변하지만 같은 값 구간의 시작을 정하지 못한다. | `bounds`<br>후순위 |
| [python-is-palindrome](../../coding-tasks-v2/python-is-palindrome/task.md)<br>양 끝에서 대칭인 위치의 값이 같은지 검사 | `python-order` (3) **보조** · 집합이 순서를 잃는다는 점만 다루고 대칭 관계는 없다.<br>`empty-range` (2) **보조** · 빈 입력에서 양 끝 접근 위험만 다룬다. | — |
| [python-is-sorted](../../coding-tasks-v2/python-is-sorted/task.md)<br>이웃 값이 같아도 오름차순으로 인정 | `python-order` (3) **보조** · 순서 손실의 위험만 다룬다.<br>`python-pairs` (3) **적합** · 이웃한 값의 범위와 양쪽 끝을 점검하게 한다. | `bounds`<br>후순위 |
| [python-local-peaks](../../coding-tasks-v2/python-local-peaks/task.md)<br>양 끝 제외, 양쪽 이웃보다 엄격히 큰 값만 선택 | `empty-range` (2) **불필요** · 빈 목록은 결과가 없을 때의 반환값이다. 입력의 양 끝 제외를 설명하지 않는다. | `bounds`<br>미일치 |
| [python-longest-run](../../coding-tasks-v2/python-longest-run/task.md)<br>같은 값이 연속한 가장 긴 구간의 길이 | `empty-range` (2) **보조** · 첫 원소를 기준으로 삼을 때 빈 입력 위험만 짚는다. | — |
| [python-majority-value](../../coding-tasks-v2/python-majority-value/task.md)<br>정확히 절반은 제외하고 과반 여부를 판단 | `python-count` (3) **적합** · 빈도 집계에서 금지된 Counter와 허용된 연산을 구분한다.<br>`empty-range` (2) **불필요** · 빈 입력의 반환은 명시됐다. 과반 비교에 양 끝 접근은 필요 없다. | `bounds`<br>미일치 |
| [python-max-adjacent-diff](../../coding-tasks-v2/python-max-adjacent-diff/task.md)<br>이웃한 두 값 사이의 음수가 아닌 차이 중 최댓값 | `python-pairs` (3) **적합** · 이웃한 위치를 읽을 때 양 끝 범위를 확인하게 한다.<br>`empty-range` (2) **보조** · 빈 입력은 다루지만 원소 하나일 때도 쌍이 없다. | — |
| [python-most-frequent](../../coding-tasks-v2/python-most-frequent/task.md)<br>최빈값이 여럿이면 최초 등장 순서로 결정 | `python-count` (3) **적합** · 빈도 집계의 금지 모듈과 허용된 대안을 구분한다. | — |
| [python-prefix-max](../../coding-tasks-v2/python-prefix-max/task.md)<br>각 위치까지의 최댓값을 같은 길이로 반환 | `empty-range` (2) **보조** · 첫 원소로 초기화할 때 빈 입력만 경고한다. | — |
| [python-remove-value](../../coding-tasks-v2/python-remove-value/task.md)<br>대상만 전부 빼고 나머지의 순서와 중복 보존 | `python-order` (3) **적합** · 집합 변환 시 남겨야 하는 값의 순서나 중복까지 잃을 수 있다.<br>`empty-range` (2) **불필요** · 빈 입력의 반환은 명시됐고 양 끝 접근이 필요 없다. | — |
| [python-rotate-left](../../coding-tasks-v2/python-rotate-left/task.md)<br>원본을 유지하고 길이보다 큰 회전량과 빈 입력 처리 | `python-order` (3) **보조** · 순서 보존은 관련되지만 방향과 회전량은 다루지 않는다.<br>`empty-range` (2) **적합** · 빈 입력이면 길이를 제수로 쓸 수 없다는 설명이 회전량 처리와 직접 연결된다. | — |
| [python-running-sum](../../coding-tasks-v2/python-running-sum/task.md)<br>각 위치까지의 누적 합을 같은 길이로 반환 | `empty-range` (2) **불필요** · 빈 입력의 반환은 이미 명확하고 합산에 첫 원소 접근이나 길이로 나누기가 필요 없다. | — |
| [python-second-largest](../../coding-tasks-v2/python-second-largest/task.md)<br>중복을 한 번만 세고 서로 다른 값 기준 두 번째 최댓값 | `python-count` (4) **불필요** · 등장 횟수가 아니라 값의 유일성이 필요하다.<br>`bounds` (1) **불필요** · ‘이상’은 서로 다른 값이 충분하다는 입력 보장이다. 비교할 임계값이 아니다. | — |
| [python-smallest-missing-positive](../../coding-tasks-v2/python-smallest-missing-positive/task.md)<br>양수 범위에서 가장 작은 미등장 값, 중복 허용 | `python-count` (4) **불필요** · 중복이 허용돼도 등장 여부만 중요하다. Counter 경고는 비핵심이다.<br>`empty-range` (2) **불필요** · 빈 입력의 반환은 명시됐다. 길이 나눗셈이나 양 끝 접근이 핵심이 아니다. | — |
| [python-sum-evens](../../coding-tasks-v2/python-sum-evens/task.md)<br>음수도 포함해 짝수만 합산 | 검색 없음 · 짝수의 범위와 항목이 없을 때의 반환은 이미 명확하다. 검색 결과가 비었다는 사실만으로 누락으로 보지 않는다. | — |
| [python-swap-pairs](../../coding-tasks-v2/python-swap-pairs/task.md)<br>겹치지 않는 두 칸씩 교환하고 홀수 길이의 끝은 보존 | `python-pairs` (4) **적합** · 이웃한 두 위치를 읽을 때 끝을 벗어나는 위험을 짚는다.<br>`python-count` (3) **불필요** · ‘개수’는 길이의 홀짝이다. Counter와 무관하다. | — |
| [python-two-sum-indices](../../coding-tasks-v2/python-two-sum-indices/task.md)<br>서로 다른 두 위치를 앞·뒤 위치 순으로 비교해 반환 | `python-order` (3) **보조** · 집합 변환 시 위치가 사라질 수 있으나 위치 쌍의 우선순위는 다루지 않는다.<br>`empty-range` (2) **불필요** · 빈 목록은 쌍이 없을 때의 반환값이다. 입력의 길이 경고와 다르다. | `positions`<br>후순위 |
| [python-unique-only](../../coding-tasks-v2/python-unique-only/task.md)<br>전체에서 정확히 한 번 등장한 값만 입력 순으로 유지 | `python-count` (4) **적합** · 값별 빈도에 필요한 허용 연산과 금지 모듈을 구분한다.<br>`python-order` (3) **적합** · 집합으로 바꾸면 전체 빈도와 원래 순서가 사라진다. | — |
