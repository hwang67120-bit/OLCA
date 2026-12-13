# 사례를 돌지 못한 답의 사유 집계

기준 커밋은 `0b8f064aeccc21987745f131975dd69df794e322`입니다. Windows와 노트북 모두 이 커밋으로 빨리 감기했습니다. 노트북 실험 폴더는 detached HEAD를 유지했습니다.

## 실행 명령과 종료 코드

아래 Git, 전송, 시험, 집계 및 확인 명령의 종료 코드는 모두 0입니다. PowerShell 파일 작업은 오류 없이 완료했습니다.

### Windows 준비

~~~powershell
$g=@('-c','safe.directory=D:/Code/OLCA')
git @g status -sb
git @g fetch origin claude/pensive-mendel-wqjv1v
git @g rev-parse FETCH_HEAD
git @g diff --name-only HEAD 0b8f064
git @g merge --ff-only 0b8f064
git @g rev-parse HEAD
$bundle='olca-0b8f064-2b5ab0ebcec942c1a2191ef176adc9ed.bundle'
$src=Join-Path $env:TEMP $bundle
git @g bundle create $src HEAD ^954a98d
scp -i $key -o BatchMode=yes $src "${target}:/tmp/$bundle"
~~~

### 노트북 준비와 시험

새로 추적되는 기존 unsolved 및 unsolved-retry2의 JSON과 Markdown 네 파일은 모두 FETCH_HEAD와 해시가 일치했습니다.

~~~sh
cd /home/mycom/work/olca-rerun-h3WWDymx/code
git status -sb -uno
git rev-parse HEAD
git fetch /tmp/olca-0b8f064-2b5ab0ebcec942c1a2191ef176adc9ed.bundle HEAD
git rev-parse FETCH_HEAD
set -e
git diff --name-only --diff-filter=A HEAD FETCH_HEAD | while read -r f; do if [ -e "$f" ] || [ -L "$f" ]; then test ! -L "$f"; test "$(git hash-object --no-filters "$f")" = "$(git rev-parse "FETCH_HEAD:$f")"; fi; done
git merge --ff-only FETCH_HEAD
git rev-parse HEAD
git status -sb -uno
test ! -e experiments/select-flow/blocked
test ! -e experiments/select-flow/blocked-retry2
export PYTHONDONTWRITEBYTECODE=1
set -o pipefail
/usr/bin/python3.12 -m unittest discover -s ml/tests -p "test_*.py" 2>&1 | tail -7
~~~

~~~text
Ran 78 tests in 7.760s

OK
~~~

### 노트북 집계

~~~sh
set -eo pipefail
export PYTHONDONTWRITEBYTECODE=1
for m in qwen2.5-3b gemma2-2b llama3.2-3b; do test -d experiments/select-flow/$m/coding-runs; echo "$m"; ls experiments/select-flow/$m/coding-runs | wc -l; find experiments/select-flow/$m/coding-runs -mindepth 1 -maxdepth 1 -type d | wc -l; done
/usr/bin/python3.12 ml/run.py analysis.blocked_reasons --runs experiments/select-flow/qwen2.5-3b experiments/select-flow/gemma2-2b experiments/select-flow/llama3.2-3b --flow select3 --out experiments/select-flow/blocked | sed -n '1,3p'
/usr/bin/python3.12 ml/run.py analysis.blocked_reasons --runs experiments/select-flow/qwen2.5-3b experiments/select-flow/gemma2-2b experiments/select-flow/llama3.2-3b --flow retry2 --out experiments/select-flow/blocked-retry2 | sed -n '1,3p'
sha256sum experiments/select-flow/blocked*/blocked.*
find experiments/select-flow/{qwen2.5-3b,gemma2-2b,llama3.2-3b}/coding-runs -mindepth 1 -maxdepth 1 ! -type d -print
~~~

### Windows 결과 전송 및 확인

~~~powershell
$dirs=@('experiments/select-flow/blocked','experiments/select-flow/blocked-retry2')
foreach ($dir in $dirs) {
    New-Item -ItemType Directory -Path $dir | Out-Null
    scp -i $key -o BatchMode=yes "${target}:$wd/$dir/blocked.md" "${target}:$wd/$dir/blocked.json" $dir
    Get-FileHash "$dir/blocked.*" | Select-Object -ExpandProperty Hash
    $j=Get-Content "$dir/blocked.json" -Raw -Encoding utf8 | ConvertFrom-Json
    $j.flow
    $j.runs
    $j.runsWithoutAttemptRecords.Count
    $j.operationNamesNotShown
    $j.operations | ConvertTo-Json -Depth 5 -Compress
    $j.byModelLanguage.reasons | ForEach-Object {$_.psobject.Properties.Name} | Sort-Object -Unique
}
~~~

## 실행 폴더와 집계 확인

| 모델 폴더 | coding-runs | ls 항목 수 | 실행 폴더 수 | 폴더 외 항목 |
|---|---|---:|---:|---|
| qwen2.5-3b | 있음 | 301 | 300 | latest-run.txt |
| gemma2-2b | 있음 | 301 | 300 | latest-run.txt |
| llama3.2-3b | 있음 | 301 | 300 | latest-run.txt |

| 흐름 | 판정된 실행 | 시도 기록을 찾지 못한 실행 | 기타 (…) | (이름을 적지 않음) | Markdown·JSON 답안 코드 줄 |
|---|---:|---:|---:|---:|---:|
| select3 | 450 | 0 | 0 | 0 | 0 |
| retry2 | 450 | 0 | 0 | 0 | 0 |

네 결과 파일 모두 전송 전후 SHA-256이 일치했습니다. 두 JSON의 runsWithoutAttemptRecords는 빈 목록입니다. 답안 파일은 열지 않았습니다. 새 실험, Ollama 호출 및 Docker 판정은 하지 않았습니다.

## 예상과 다른 점 및 미실행 항목

세 폴더에서 ls 항목 수가 실행 폴더 수보다 각각 1개 많았습니다. 각 폴더에 latest-run.txt가 있습니다. 시험 및 집계에서 실행하지 못한 항목은 없습니다.


# select3

## 모델·언어별

| 모델 | 언어 | 받은 답 | 사례를 돌지 못한 답 | 사유별 수 |
|---|---|---:|---:|---|
| gemma2:2b | java | 149 | 18 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 2, 규칙: 허용되지 않은 연산 2, 컴파일 오류 5, 형식: 본문 구간 밖을 다르게 보냄 3, 형식: 선언에서 지정자가 빠짐 5 |
| gemma2:2b | python | 133 | 1 | 컴파일 오류 1 |
| llama3.2:3b | java | 143 | 56 | 규칙: 고정 선언을 바꿈 2, 규칙: 메서드 범위를 닫고 코드를 추가 3, 규칙: 허용되지 않은 연산 1, 컴파일 오류 31, 형식: 선언에서 지정자가 빠짐 18, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python | 151 | 28 | 규칙: 고정 선언을 바꿈 5, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 규칙: 허용되지 않은 연산 13, 컴파일 오류 3, 형식: 본문 구간 밖을 다르게 보냄 5, 형식: 코드 블록이 닫히지 않음 1 |
| qwen2.5:3b | java | 119 | 27 | 규칙: 고정 선언을 바꿈 3, 규칙: 허용되지 않은 연산 4, 컴파일 오류 5, 형식: 본문 구간 밖을 다르게 보냄 8, 형식: 선언에서 지정자가 빠짐 7 |
| qwen2.5:3b | python | 147 | 37 | 모델 서버가 생성을 중단 1, 형식: 본문 구간 밖을 다르게 보냄 36 |

## 막힌 연산의 이름

| 모델 | 언어 | 이름별 답 수 |
|---|---|---|
| gemma2:2b | java | `java/util/Comparator.naturalOrder` 1, `java/util/Map.values` 1 |
| llama3.2:3b | java | `java/util/Map.values` 1 |
| llama3.2:3b | python | `ImportFrom` 7, `indirect or unsupported call` 3, `_` 1, `next` 1, `pairwise` 1 |
| qwen2.5:3b | java | `java/util/Collections.rotate` 3, `java/lang/IllegalStateException` 1 |

## 규칙 위반으로 끝난 실행

| 모델 | 실행 | 받지 못한 후보 |
|---|---:|---:|
| gemma2:2b | 5 | 6 |
| llama3.2:3b | 25 | 33 |
| qwen2.5:3b | 7 | 8 |

## 과제별 (사례를 돌지 못한 답이 있는 칸)

| 모델 | 과제 | 통과 / 실행 | 사유별 수 |
|---|---|---:|---|
| gemma2:2b | java-count-distinct | 3/3 | 컴파일 오류 1 |
| gemma2:2b | java-count-greater | 2/3 | 규칙: 허용되지 않은 연산 1 |
| gemma2:2b | java-dedupe-first-occurrence | 1/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 3 |
| gemma2:2b | java-evens-first | 0/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 형식: 본문 구간 밖을 다르게 보냄 2 |
| gemma2:2b | java-insert-position | 0/3 | 컴파일 오류 1 |
| gemma2:2b | java-most-frequent | 0/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-prefix-max | 2/3 | 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-running-sum | 1/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| gemma2:2b | java-two-sum-indices | 1/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 규칙: 허용되지 않은 연산 1, 형식: 본문 구간 밖을 다르게 보냄 1 |
| gemma2:2b | java-unique-only | 2/3 | 컴파일 오류 1 |
| gemma2:2b | python-swap-pairs | 0/3 | 컴파일 오류 1 |
| llama3.2:3b | java-chunk-sums | 1/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 컴파일 오류 2 |
| llama3.2:3b | java-collapse-runs | 1/3 | 규칙: 고정 선언을 바꿈 1, 컴파일 오류 4, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-count-distinct | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-count-greater | 2/3 | 컴파일 오류 1 |
| llama3.2:3b | java-dedupe-first-occurrence | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| llama3.2:3b | java-evens-first | 3/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 1, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | java-has-pair-sum | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| llama3.2:3b | java-insert-position | 2/3 | 컴파일 오류 3, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-is-sorted | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-local-peaks | 2/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-majority-value | 0/3 | 컴파일 오류 2 |
| llama3.2:3b | java-most-frequent | 0/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 4, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-prefix-max | 1/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 3 |
| llama3.2:3b | java-remove-value | 3/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-rotate-left | 2/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-running-sum | 2/3 | 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-second-largest | 3/3 | 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-sum-evens | 2/3 | 컴파일 오류 5 |
| llama3.2:3b | java-swap-pairs | 3/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-two-sum-indices | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-unique-only | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | python-chunk-sums | 0/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-collapse-runs | 1/3 | 규칙: 허용되지 않은 연산 2 |
| llama3.2:3b | python-count-greater | 1/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 1, 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-dedupe-first-occurrence | 0/3 | 규칙: 허용되지 않은 연산 2, 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-evens-first | 2/3 | 규칙: 고정 선언을 바꿈 1 |
| llama3.2:3b | python-has-pair-sum | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | python-is-palindrome | 3/3 | 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-longest-run | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-majority-value | 0/3 | 규칙: 고정 선언을 바꿈 1, 컴파일 오류 1 |
| llama3.2:3b | python-most-frequent | 1/3 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 1 |
| llama3.2:3b | python-second-largest | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-smallest-missing-positive | 1/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| llama3.2:3b | python-swap-pairs | 0/3 | 규칙: 고정 선언을 바꿈 2, 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-two-sum-indices | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 본문 구간 밖을 다르게 보냄 2 |
| llama3.2:3b | python-unique-only | 0/3 | 규칙: 허용되지 않은 연산 2 |
| qwen2.5:3b | java-chunk-sums | 3/3 | 컴파일 오류 2 |
| qwen2.5:3b | java-collapse-runs | 1/3 | 형식: 선언에서 지정자가 빠짐 2 |
| qwen2.5:3b | java-count-greater | 2/3 | 규칙: 고정 선언을 바꿈 1, 컴파일 오류 1 |
| qwen2.5:3b | java-dedupe-first-occurrence | 3/3 | 형식: 선언에서 지정자가 빠짐 1 |
| qwen2.5:3b | java-is-palindrome | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | java-longest-run | 2/3 | 규칙: 고정 선언을 바꿈 1, 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | java-majority-value | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | java-most-frequent | 2/3 | 컴파일 오류 1 |
| qwen2.5:3b | java-rotate-left | 0/3 | 규칙: 허용되지 않은 연산 3, 형식: 선언에서 지정자가 빠짐 2 |
| qwen2.5:3b | java-second-largest | 2/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 1 |
| qwen2.5:3b | java-smallest-missing-positive | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | java-swap-pairs | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | java-two-sum-indices | 2/3 | 규칙: 고정 선언을 바꿈 1, 형식: 선언에서 지정자가 빠짐 2 |
| qwen2.5:3b | python-count-distinct | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | python-insert-position | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | python-longest-run | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 4 |
| qwen2.5:3b | python-majority-value | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | python-max-adjacent-diff | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 4 |
| qwen2.5:3b | python-most-frequent | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | python-prefix-max | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 4 |
| qwen2.5:3b | python-running-sum | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | python-second-largest | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 5 |
| qwen2.5:3b | python-smallest-missing-positive | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 9 |
| qwen2.5:3b | python-sum-evens | 2/3 | 모델 서버가 생성을 중단 1, 형식: 본문 구간 밖을 다르게 보냄 2 |


# retry2

## 모델·언어별

| 모델 | 언어 | 받은 답 | 사례를 돌지 못한 답 | 사유별 수 |
|---|---|---:|---:|---|
| gemma2:2b | java | 167 | 19 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 7, 형식: 본문 구간 밖을 다르게 보냄 7, 형식: 선언에서 지정자가 빠짐 3 |
| gemma2:2b | python | 144 | 4 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 1, 형식: 본문 구간 밖을 다르게 보냄 1 |
| llama3.2:3b | java | 159 | 83 | 규칙: 고정 선언을 바꿈 1, 규칙: 메서드 범위를 닫고 코드를 추가 3, 규칙: 허용되지 않은 연산 4, 컴파일 오류 57, 형식: 선언에서 지정자가 빠짐 17, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python | 156 | 22 | 규칙: 고정 선언을 바꿈 5, 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 규칙: 허용되지 않은 연산 8, 컴파일 오류 2, 형식: 본문 구간 밖을 다르게 보냄 3, 형식: 코드 블록이 닫히지 않음 3 |
| qwen2.5:3b | java | 136 | 62 | 규칙: 고정 선언을 바꿈 2, 규칙: 허용되지 않은 연산 2, 컴파일 오류 10, 형식: 본문 구간 밖을 다르게 보냄 23, 형식: 선언에서 지정자가 빠짐 24, 형식: 코드 블록이 여러 개 1 |
| qwen2.5:3b | python | 153 | 42 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1, 형식: 본문 구간 밖을 다르게 보냄 41 |

## 막힌 연산의 이름

| 모델 | 언어 | 이름별 답 수 |
|---|---|---|
| gemma2:2b | java | `java/util/Comparator.naturalOrder` 1, `java/util/Map.values` 1 |
| gemma2:2b | python | `Try` 2 |
| llama3.2:3b | java | `java/lang/IndexOutOfBoundsException` 1, `java/lang/UnsupportedOperationException` 1, `java/util/Collections.frequency` 1, `java/util/Map.values` 1 |
| llama3.2:3b | python | `ImportFrom` 4, `_` 2, `indirect or unsupported call` 2 |
| qwen2.5:3b | java | `java/util/Collections.rotate` 1, `java/util/stream/Stream.count` 1 |

## 규칙 위반으로 끝난 실행

| 모델 | 실행 | 받지 못한 후보 |
|---|---:|---:|
| gemma2:2b | 4 | - |
| llama3.2:3b | 22 | - |
| qwen2.5:3b | 5 | - |

## 과제별 (사례를 돌지 못한 답이 있는 칸)

| 모델 | 과제 | 통과 / 실행 | 사유별 수 |
|---|---|---:|---|
| gemma2:2b | java-count-distinct | 3/3 | 컴파일 오류 1 |
| gemma2:2b | java-count-greater | 2/3 | 규칙: 허용되지 않은 연산 1 |
| gemma2:2b | java-dedupe-first-occurrence | 0/3 | 컴파일 오류 3 |
| gemma2:2b | java-evens-first | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 1, 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-has-pair-sum | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| gemma2:2b | java-most-frequent | 0/3 | 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-prefix-max | 2/3 | 형식: 선언에서 지정자가 빠짐 1 |
| gemma2:2b | java-two-sum-indices | 0/3 | 규칙: 허용되지 않은 연산 1, 형식: 본문 구간 밖을 다르게 보냄 4 |
| gemma2:2b | java-unique-only | 1/3 | 컴파일 오류 3 |
| gemma2:2b | python-remove-value | 1/3 | 규칙: 허용되지 않은 연산 2 |
| gemma2:2b | python-smallest-missing-positive | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| gemma2:2b | python-swap-pairs | 0/3 | 컴파일 오류 1 |
| llama3.2:3b | java-chunk-sums | 1/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 컴파일 오류 2 |
| llama3.2:3b | java-collapse-runs | 1/3 | 컴파일 오류 8 |
| llama3.2:3b | java-count-distinct | 2/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-count-greater | 3/3 | 컴파일 오류 1 |
| llama3.2:3b | java-dedupe-first-occurrence | 1/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1, 컴파일 오류 1 |
| llama3.2:3b | java-evens-first | 1/3 | 컴파일 오류 4, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | java-has-pair-sum | 2/3 | 규칙: 메서드 범위를 닫고 코드를 추가 1 |
| llama3.2:3b | java-insert-position | 1/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 4, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-is-sorted | 2/3 | 컴파일 오류 3 |
| llama3.2:3b | java-local-peaks | 1/3 | 컴파일 오류 4 |
| llama3.2:3b | java-max-adjacent-diff | 2/3 | 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-most-frequent | 0/3 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 3, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | java-prefix-max | 2/3 | 컴파일 오류 3 |
| llama3.2:3b | java-remove-value | 3/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-rotate-left | 0/3 | 컴파일 오류 2, 형식: 선언에서 지정자가 빠짐 4 |
| llama3.2:3b | java-running-sum | 1/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 3 |
| llama3.2:3b | java-second-largest | 1/3 | 컴파일 오류 1, 형식: 선언에서 지정자가 빠짐 2 |
| llama3.2:3b | java-smallest-missing-positive | 2/3 | 컴파일 오류 1 |
| llama3.2:3b | java-sum-evens | 1/3 | 컴파일 오류 7 |
| llama3.2:3b | java-swap-pairs | 1/3 | 컴파일 오류 5 |
| llama3.2:3b | java-two-sum-indices | 1/3 | 규칙: 허용되지 않은 연산 1, 컴파일 오류 4 |
| llama3.2:3b | java-unique-only | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 선언에서 지정자가 빠짐 1 |
| llama3.2:3b | python-chunk-sums | 0/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-collapse-runs | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-count-distinct | 1/3 | 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-dedupe-first-occurrence | 0/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-evens-first | 1/3 | 규칙: 고정 선언을 바꿈 1 |
| llama3.2:3b | python-longest-run | 2/3 | 규칙: 허용되지 않은 연산 1 |
| llama3.2:3b | python-majority-value | 1/3 | 규칙: 고정 선언을 바꿈 1 |
| llama3.2:3b | python-max-adjacent-diff | 1/3 | 규칙: 허용되지 않은 연산 1, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-most-frequent | 1/3 | 규칙: 허용되지 않은 연산 2, 컴파일 오류 2 |
| llama3.2:3b | python-smallest-missing-positive | 1/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |
| llama3.2:3b | python-swap-pairs | 0/3 | 규칙: 고정 선언을 바꿈 2 |
| llama3.2:3b | python-two-sum-indices | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 본문 구간 밖을 다르게 보냄 3, 형식: 코드 블록이 닫히지 않음 1 |
| llama3.2:3b | python-unique-only | 1/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-collapse-runs | 0/3 | 형식: 선언에서 지정자가 빠짐 6 |
| qwen2.5:3b | java-count-greater | 1/3 | 규칙: 고정 선언을 바꿈 1, 컴파일 오류 3 |
| qwen2.5:3b | java-dedupe-first-occurrence | 2/3 | 형식: 선언에서 지정자가 빠짐 3 |
| qwen2.5:3b | java-evens-first | 1/3 | 형식: 선언에서 지정자가 빠짐 2 |
| qwen2.5:3b | java-is-palindrome | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 2, 형식: 코드 블록이 여러 개 1 |
| qwen2.5:3b | java-longest-run | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | java-majority-value | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | java-most-frequent | 0/3 | 컴파일 오류 4 |
| qwen2.5:3b | java-remove-value | 1/3 | 규칙: 허용되지 않은 연산 1 |
| qwen2.5:3b | java-rotate-left | 0/3 | 규칙: 허용되지 않은 연산 1, 형식: 선언에서 지정자가 빠짐 6 |
| qwen2.5:3b | java-second-largest | 2/3 | 컴파일 오류 3 |
| qwen2.5:3b | java-smallest-missing-positive | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | java-swap-pairs | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | java-two-sum-indices | 0/3 | 규칙: 고정 선언을 바꿈 1, 형식: 선언에서 지정자가 빠짐 7 |
| qwen2.5:3b | python-count-distinct | 3/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | python-has-pair-sum | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 1 |
| qwen2.5:3b | python-longest-run | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | python-majority-value | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | python-max-adjacent-diff | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | python-prefix-max | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 2 |
| qwen2.5:3b | python-running-sum | 1/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | python-second-largest | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 6 |
| qwen2.5:3b | python-smallest-missing-positive | 0/3 | 형식: 본문 구간 밖을 다르게 보냄 9 |
| qwen2.5:3b | python-sum-evens | 2/3 | 형식: 본문 구간 밖을 다르게 보냄 3 |
| qwen2.5:3b | python-unique-only | 2/3 | 규칙: 본문 경계 표시를 지우거나 여러 번 씀 1 |

## Claude의 해석

출처는 `experiments/select-flow/blocked/blocked.json`(후보 3개)과 `experiments/select-flow/blocked-retry2/blocked.json`(재시도 2회)입니다. 시도 기록과 답안은 보지 못했습니다. 아래 합계는 두 JSON의 `byModelLanguage`를 모델별로 더한 것입니다.

### 사례를 돌지 못한 답의 크기 (후보 3개)

| 모델 | 받은 답 | 사례를 돌지 못한 답 | 형식 | 컴파일 오류 | 규칙 | 생성 중단 |
|---|---:|---:|---:|---:|---:|---:|
| qwen2.5:3b | 266 | 64 | 51 | 5 | 7 | 1 |
| gemma2:2b | 282 | 19 | 8 | 6 | 5 | 0 |
| llama3.2:3b | 294 | 84 | 25 | 34 | 25 | 0 |

재시도 2회에서는 qwen2.5:3b 289개 중 104개(형식 89), gemma2:2b 311개 중 23개, llama3.2:3b 315개 중 105개(컴파일 오류 59)입니다.

### qwen2.5:3b: 막힌 답의 대부분은 답을 담는 모양 때문입니다

- 형식 51개는 두 종류뿐입니다. "본문 구간 밖을 다르게 보냄" 44개(Python 36, Java 8)와 "선언에서 지정자가 빠짐" 7개(Java)입니다.
- Python에서 막힌 답 37개 중 36개가 "본문 구간 밖을 다르게 보냄"입니다. 컴파일 오류와 연산 제한은 0개입니다.
- 지난 집계의 못 푼 칸 `python-smallest-missing-positive`는 후보 9개가 전부 이 사유이고, 재시도 2회에서도 9개 전부입니다.
- 이 사유는 모델이 본문만 보내지 않고 답안 파일을 표시 줄과 함께 되돌려 보냈는데, 표시 밖의 줄이 답안 파일과 달랐다는 뜻입니다(`AnswerExtractor.extract`). Python 답안 파일은 표시 밖에 선언 한 줄만 있으므로, 선언 위나 표시 사이 밖에 무언가를 더 적었거나 선언을 빼고 다른 줄을 적은 경우입니다. 어느 쪽인지는 이번 집계에 없습니다.
- 프롬프트는 이미 "파일 전체나 선언을 다시 쓰지 말고, 두 표시 줄도 답에 넣지 마세요"라고 두 번 말합니다(`PromptFactory.firstPrompt`). 지시가 없어서 생긴 일은 아닙니다.
- 재시도 2회에서는 이 사유를 알려 주고 다시 받는데도 Python 41개, Java 23개가 나왔습니다. 알려 줘도 같은 모양을 반복한다는 뜻입니다.

이 답들의 본문이 맞는지는 실행되지 않아 모릅니다. 그래서 "학습 부족"으로도 "풀 수 있었다"로도 말할 수 없습니다. 확실한 것은 qwen2.5:3b의 답 넷 중 하나가 논리와 무관한 이유로 판정을 받지 못했다는 것입니다.

### `java-rotate-left`의 연산 제한

qwen2.5:3b의 막힌 연산은 `java/util/Collections.rotate` 3개입니다(이 과제의 세 실행). 문제를 한 번에 푸는 라이브러리 호출을 쓴 것이고, 정책은 이를 허용하지 않습니다. 프롬프트의 관련 문장은 "기본 자료구조와 반복문을 사용하세요"뿐이고, 어떤 호출이 막히는지는 알려 주지 않습니다. 규칙이 의도대로 동작한 경우입니다.

### llama3.2:3b와 gemma2:2b

- llama3.2:3b는 Java 컴파일 오류가 31개(재시도 2회 57개)로 가장 많고, "선언에서 지정자가 빠짐" 18개, Python에서 `ImportFrom`(import 문) 7개가 뒤따릅니다. 형식·규칙·컴파일이 고르게 섞여 있습니다.
- gemma2:2b는 막힌 답이 282개 중 19개로 적습니다. 이 모델의 실패는 지난 집계대로 대부분 값이 틀린 경우입니다.
- 규칙 위반으로 끝난 실행은 qwen2.5:3b 7회, gemma2:2b 5회, llama3.2:3b 25회이고, 그 뒤에 받지 못한 후보는 각각 8, 6, 33개입니다.

### "학습 부족인가, 검사·프롬프트 부족인가"에 대해

| 사유 | 크기 (후보 3개) | 판단 |
|---|---|---|
| 본문 구간 밖을 다르게 보냄 | qwen2.5:3b 44, llama3.2:3b 5, gemma2:2b 3 | 답을 담는 모양의 문제입니다. 논리는 측정되지 않았습니다. 프롬프트·받는 방식 쪽입니다. |
| 선언에서 지정자가 빠짐 | llama3.2:3b 18, qwen2.5:3b 7, gemma2:2b 5 | 같습니다. 반환형·이름·매개변수는 그대로이고 지정자만 빠진 경우입니다. |
| 컴파일 오류 | llama3.2:3b 34, gemma2:2b 6, qwen2.5:3b 5 | 모델이 문법에 맞는 코드를 쓰지 못한 것입니다. 능력 쪽입니다. |
| 허용되지 않은 연산 | llama3.2:3b 14, qwen2.5:3b 4, gemma2:2b 2 | 규칙이 의도대로 막은 것입니다. 무엇이 막히는지 프롬프트가 알려 주지 않는 점은 프롬프트 쪽입니다. |

표본은 과제 50개(문제 25개), 시드 3개입니다. Java와 Python은 같은 문제를 공유하므로 독립 표본이 아닙니다.

### 집계 도구에 더한 것

"본문 구간 밖을 다르게 보냄"을 자리(시작 표시 위쪽, 끝 표시 아래쪽)와 모양(답안 파일에 없는 줄이 있음, 줄이 빠졌거나 순서가 다름)으로 나누는 표를 다음 커밋에서 더했습니다. 처음부터 나눴어야 했는데 빠뜨렸습니다. 위 결과 파일에는 이 표가 없습니다.

### 확인하지 못한 것

- 막힌 답의 본문이 맞는 풀이인지.
- 본문 구간 밖의 어느 자리가 어떻게 달랐는지.
- 노트북 집계와 결과 파일의 해시 일치는 Codex 보고에 의존합니다.
