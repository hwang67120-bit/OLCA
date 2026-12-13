# 못 푼 과제 집계

기준 커밋은 954a98d0f583fae6a6b92c6c3db600cf28a24089입니다. 노트북 실험 사본은 /home/mycom/work/olca-rerun-h3WWDymx/code에서 detached HEAD를 유지했습니다.

## 준비와 파일 정리

아래 명령의 종료 코드는 별도 표시가 없는 경우 0입니다. PowerShell 파일 작업은 오류 없이 완료했습니다.

~~~powershell
git -c safe.directory=D:/Code/OLCA fetch origin claude/pensive-mendel-wqjv1v
git -c safe.directory=D:/Code/OLCA merge --ff-only --no-overwrite-ignore 954a98d
git -c safe.directory=D:/Code/OLCA bundle create $src HEAD ^6a32522
scp -i $key -o BatchMode=yes $src "${target}:/tmp/$bundle"
~~~

전송한 번들 이름은 olca-954a98d-5ac2973db421477bb60fdd6acac6e08c.bundle입니다.

~~~sh
git fetch /tmp/olca-954a98d-5ac2973db421477bb60fdd6acac6e08c.bundle HEAD
git merge --ff-only --no-overwrite-ignore FETCH_HEAD
~~~

첫 병합 명령의 SSH 종료 코드는 1입니다. experiments/select-flow/layout-check 아래 conditions.json, summary.json, summary.md가 미추적 파일이어서 중단했습니다. 사용자 승인 후 세 파일에 대해 아래 두 해시가 같은지 다시 확인하고 병합했습니다.

~~~sh
git hash-object --no-filters "$f"
git rev-parse "FETCH_HEAD:$f"
git merge --ff-only --overwrite-ignore FETCH_HEAD
git rev-parse HEAD
git status -sb -uno
~~~

### Windows 삭제 내역

~~~powershell
git -c safe.directory=D:/Code/OLCA status --short --ignored tools/runpod-sweep
if (git -c safe.directory=D:/Code/OLCA ls-files tools/runpod-sweep) {throw 'tracked'}
$d='D:\Code\OLCA\tools\runpod-sweep'
foreach ($path in @('D:\Code\OLCA\tools',$d)) {if ((Get-Item -LiteralPath $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'link'}}
$files=Get-ChildItem -LiteralPath $d -Force
$names=@('payload.tar.gz','results.tar.gz','session-38.147.83.12-47489.json')
if (Compare-Object $names $files.Name -CaseSensitive) {$files.Name; throw 'different files'}
foreach ($f in $files) {if ($f.PSIsContainer -or ($f.Attributes -band [IO.FileAttributes]::ReparsePoint)) {throw 'unexpected'}; "$($f.Name) $($f.Length) $($f.LastWriteTime.ToString('o'))"}
foreach ($f in $files) {Remove-Item -LiteralPath $f.FullName}
if (!(Get-ChildItem -LiteralPath $d -Force)) { [IO.Directory]::Delete($d,$false) }
git -c safe.directory=D:/Code/OLCA status --short
~~~

삭제 전 상태는 `!! tools/runpod-sweep/`였고 ls-files 출력은 없었습니다. 파일 내용은 열지 않았습니다. 세 파일 삭제 후 빈 폴더를 삭제했습니다.

| 파일 | 크기(바이트) | 수정 시각(KST) |
|---|---:|---|
| payload.tar.gz | 74799 | 2026-12-12 16:45:55.2507099 |
| results.tar.gz | 121738 | 2026-12-12 18:23:16.1875374 |
| session-38.147.83.12-47489.json | 70 | 2026-12-12 16:46:30.1074410 |

삭제 후 git status --short 출력

~~~text
?? .codex-attachments/
?? ollama-install.sh
~~~

## 노트북 시험과 집계

세 모델 폴더의 runs.jsonl은 각각 300줄이었습니다.

~~~sh
for m in qwen2.5-3b gemma2-2b llama3.2-3b; do wc -l experiments/select-flow/$m/runs.jsonl; done
export PYTHONDONTWRITEBYTECODE=1
/usr/bin/python3.12 -m unittest discover -s ml/tests -p "test_*.py" 2>&1 | tail -10; exit ${PIPESTATUS[0]}
~~~

~~~text
Ran 77 tests in 6.813s

OK
~~~

별도 SSH 세션에서 두 집계 명령을 실행했습니다.

~~~sh
export PYTHONDONTWRITEBYTECODE=1
/usr/bin/python3.12 ml/run.py analysis.unsolved_tasks --runs experiments/select-flow/qwen2.5-3b experiments/select-flow/gemma2-2b experiments/select-flow/llama3.2-3b --flow select3 --out experiments/select-flow/unsolved > /dev/null
/usr/bin/python3.12 ml/run.py analysis.unsolved_tasks --runs experiments/select-flow/qwen2.5-3b experiments/select-flow/gemma2-2b experiments/select-flow/llama3.2-3b --flow retry2 --out experiments/select-flow/unsolved-retry2 > /dev/null
for d in experiments/select-flow/unsolved experiments/select-flow/unsolved-retry2; do grep -E "^#|판정된 실행" "$d/unsolved.md"; sha256sum "$d"/unsolved.*; done
~~~

~~~powershell
foreach ($dir in @('experiments/select-flow/unsolved','experiments/select-flow/unsolved-retry2')) {
    New-Item -ItemType Directory -Path $dir
    scp -i $key -o BatchMode=yes "${target}:$wd/$dir/unsolved.md" "${target}:$wd/$dir/unsolved.json" $dir
    Get-FileHash "$dir/unsolved.*"
}
~~~

네 파일의 SHA-256이 노트북과 Windows에서 일치했습니다. 두 흐름 모두 Markdown과 JSON에서 판정된 실행 450회를 확인했습니다. 네 파일에 답안 코드 줄은 없었습니다. 기존 기록만 집계했고 새 모델 호출과 Docker 판정은 하지 않았습니다.

## 중단 및 미실행 항목

처음에는 detached HEAD에 대한 자동 승인 검토에서 명령 실행 전에 중단했습니다. 사용자 승인 후 병합 단계에서 위 세 파일로 한 번 더 중단했습니다. 이후 승인된 병합과 시험 및 집계를 완료했습니다. 미실행 항목은 없습니다.


# select3 · 판정된 실행 450회

## 모델별 못 푼 칸

| 모델 | 못 푼 칸 | 값이 틀림 | 실행 전에 막힘 | 섞임 |
|---|---:|---:|---:|---:|
| gemma2:2b | 10 | 9 | 0 | 1 |
| llama3.2:3b | 9 | 1 | 1 | 7 |
| qwen2.5:3b | 3 | 1 | 2 | 0 |

모든 모델이 못 푼 과제: 없음

- "못 푼 칸"은 한 모델이 한 과제를 모든 시드에서 통과하지 못한 경우입니다.
- "값이 틀림"은 그 칸의 모든 실행에서 답이 사례를 돌았고 기대값과 달랐다는 뜻입니다. 이유(풀이를 모름, 문제를 잘못 읽음)는 이 표로 알 수 없습니다.
- "실행 전에 막힘"은 그 칸의 모든 실행이 형식·컴파일·연산 제한에서 끝나 답의 값이 맞는지 확인되지 않았다는 뜻입니다.

## 못 푼 칸마다

| 모델 | 과제 | 분류 | 실행이 끝난 모양 | 후보별 판정 (후보 수) | 1번째 답의 틀린 공개 사례 수 | 마지막 답의 틀린 공개 사례 수 | 같은 답을 다시 낸 실행 |
|---|---|---|---|---|---|---|---:|
| gemma2:2b | java-evens-first | 섞임 | 사례 실패 2, 형식 위반 1 | FORMAT_ERROR 2, RULE_VIOLATION 1, TESTS_FAILED 6 (9) | 3, 1, 5 | 0, 2, 0 | 0 |
| gemma2:2b | java-insert-position | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 3, 3, 3 | 0, 3, 2 | 0 |
| gemma2:2b | java-is-palindrome | 값이 틀림 | 공개만 통과 3 | TESTS_FAILED 3 (3) | 0, 0, 0 | 0, 0, 0 | 0 |
| gemma2:2b | java-most-frequent | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, FORMAT_ERROR 1, TESTS_FAILED 7 (9) | 0, 3, 3 | 3, 0, 3 | 0 |
| gemma2:2b | java-second-largest | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 4, 5, 3 | 0 |
| gemma2:2b | java-swap-pairs | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 5, 5 | 5, 3, 4 | 1 |
| gemma2:2b | python-local-peaks | 값이 틀림 | 공개만 통과 3 | TESTS_FAILED 3 (3) | 0, 0, 0 | 0, 0, 0 | 0 |
| gemma2:2b | python-max-adjacent-diff | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 1, 1, 1 | 3 |
| gemma2:2b | python-smallest-missing-positive | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 4, 4 | 3, 3, 3 | 1 |
| gemma2:2b | python-swap-pairs | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 5, 5, 0 | 4, 5, 5 | 0 |
| llama3.2:3b | java-majority-value | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 2, TESTS_FAILED 7 (9) | 3, 2, 4 | 2, 3, 0 | 0 |
| llama3.2:3b | java-most-frequent | 섞임 | 사례 실패 2, 연산 제한 위반 1 | COMPILE_ERROR 4, FORMAT_ERROR 1, RULE_VIOLATION 1, TESTS_FAILED 2 (8) | 1, 0 | 0, 0 | 0 |
| llama3.2:3b | java-unique-only | 섞임 | 사례 실패 2, 형식 위반 1 | FORMAT_ERROR 1, RULE_VIOLATION 1, TESTS_FAILED 5 (7) | 3, 0 | 4, 3 | 0 |
| llama3.2:3b | python-chunk-sums | 섞임 | 공개만 통과 1, 사례 실패 1, 연산 제한 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 8 (9) | 4, 6, 6 | 0, 5, 0 | 0 |
| llama3.2:3b | python-dedupe-first-occurrence | 섞임 | 사례 실패 1, 연산 제한 위반 2 | FORMAT_ERROR 1, RULE_VIOLATION 2, TESTS_FAILED 3 (6) | 6, 6 | 0, 0 | 0 |
| llama3.2:3b | python-majority-value | 섞임 | 사례 실패 2, 형식 위반 1 | COMPILE_ERROR 1, RULE_VIOLATION 1, TESTS_FAILED 5 (7) | 3, 3 | 4, 3 | 0 |
| llama3.2:3b | python-swap-pairs | 실행 전에 막힘 | 연산 제한 위반 1, 형식 위반 2 | RULE_VIOLATION 3, TESTS_FAILED 2 (5) | 3 | 0 | 0 |
| llama3.2:3b | python-two-sum-indices | 섞임 | 공개만 통과 1, 사례 실패 1, 형식 위반 1 | FORMAT_ERROR 2, RULE_VIOLATION 1, TESTS_FAILED 3 (6) | 0, 3 | 0, 0 | 0 |
| llama3.2:3b | python-unique-only | 섞임 | 사례 실패 1, 연산 제한 위반 2 | RULE_VIOLATION 2, TESTS_FAILED 5 (7) | 3, 3 | 0, 6 | 0 |
| qwen2.5:3b | java-rotate-left | 실행 전에 막힘 | 연산 제한 위반 3 | FORMAT_ERROR 2, RULE_VIOLATION 3 (5) | - | - | 0 |
| qwen2.5:3b | python-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 6 | 1, 3, 3 | 1 |
| qwen2.5:3b | python-smallest-missing-positive | 실행 전에 막힘 | 한 번도 실행 안 됨 3 | FORMAT_ERROR 9 (9) | - | - | 0 |

- 틀린 공개 사례 수는 답이 한 번이라도 실행된 실행만 적습니다. 기록에는 1번째와 마지막 답의 수만 있습니다.


# retry2 · 판정된 실행 450회

## 모델별 못 푼 칸

| 모델 | 못 푼 칸 | 값이 틀림 | 실행 전에 막힘 | 섞임 |
|---|---:|---:|---:|---:|
| gemma2:2b | 16 | 14 | 0 | 2 |
| llama3.2:3b | 10 | 3 | 0 | 7 |
| qwen2.5:3b | 9 | 3 | 3 | 3 |

모든 모델이 못 푼 과제: java-most-frequent, java-rotate-left, python-swap-pairs

- "못 푼 칸"은 한 모델이 한 과제를 모든 시드에서 통과하지 못한 경우입니다.
- "값이 틀림"은 그 칸의 모든 실행에서 답이 사례를 돌았고 기대값과 달랐다는 뜻입니다. 이유(풀이를 모름, 문제를 잘못 읽음)는 이 표로 알 수 없습니다.
- "실행 전에 막힘"은 그 칸의 모든 실행이 형식·컴파일·연산 제한에서 끝나 답의 값이 맞는지 확인되지 않았다는 뜻입니다.

## 못 푼 칸마다

| 모델 | 과제 | 분류 | 실행이 끝난 모양 | 후보별 판정 (후보 수) | 1번째 답의 틀린 공개 사례 수 | 마지막 답의 틀린 공개 사례 수 | 같은 답을 다시 낸 실행 |
|---|---|---|---|---|---|---|---:|
| gemma2:2b | java-dedupe-first-occurrence | 섞임 | 사례 실패 2, 한 번도 실행 안 됨 1 | COMPILE_ERROR 3, TESTS_FAILED 6 (9) | 3, 3 | 3, 3 | 3 |
| gemma2:2b | java-evens-first | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 2, TESTS_FAILED 7 (9) | 3, 1, 5 | 3, 0, 5 | 2 |
| gemma2:2b | java-has-pair-sum | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 2, TESTS_FAILED 7 (9) | 2, 2, 1 | 2, 2, 0 | 2 |
| gemma2:2b | java-insert-position | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 3, 3, 3 | 3 |
| gemma2:2b | java-is-palindrome | 값이 틀림 | 공개만 통과 2, 사례 실패 1 | TESTS_FAILED 9 (9) | 0, 0, 0 | 2, 0, 0 | 3 |
| gemma2:2b | java-max-adjacent-diff | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 1, 1, 1 | 3 |
| gemma2:2b | java-most-frequent | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 1, TESTS_FAILED 8 (9) | 0, 3, 3 | 3, 3, 3 | 3 |
| gemma2:2b | java-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 2, 3 | 2, 2, 3 | 3 |
| gemma2:2b | java-second-largest | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 3, 3 | 3, 3, 3 | 3 |
| gemma2:2b | java-swap-pairs | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 5, 5 | 3, 5, 5 | 3 |
| gemma2:2b | java-two-sum-indices | 섞임 | 사례 실패 1, 연산 제한 위반 1, 한 번도 실행 안 됨 1 | FORMAT_ERROR 4, RULE_VIOLATION 1, TESTS_FAILED 2 (7) | 1 | 1 | 0 |
| gemma2:2b | python-local-peaks | 값이 틀림 | 공개만 통과 3 | TESTS_FAILED 9 (9) | 0, 0, 0 | 0, 0, 0 | 3 |
| gemma2:2b | python-max-adjacent-diff | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 1, 1, 1 | 3 |
| gemma2:2b | python-prefix-max | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 4, 5, 3 | 4, 5, 3 | 3 |
| gemma2:2b | python-smallest-missing-positive | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 1, TESTS_FAILED 8 (9) | 2, 4, 4 | 2, 5, 4 | 2 |
| gemma2:2b | python-swap-pairs | 값이 틀림 | 사례 실패 3 | COMPILE_ERROR 1, TESTS_FAILED 8 (9) | 5, 5, 0 | 5, 5, 4 | 3 |
| llama3.2:3b | java-majority-value | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 3, 2, 4 | 3, 3, 4 | 1 |
| llama3.2:3b | java-most-frequent | 섞임 | 사례 실패 1, 연산 제한 위반 2 | COMPILE_ERROR 3, FORMAT_ERROR 1, RULE_VIOLATION 2, TESTS_FAILED 3 (9) | 1 | 1 | 0 |
| llama3.2:3b | java-rotate-left | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 2 | COMPILE_ERROR 2, FORMAT_ERROR 4, TESTS_FAILED 3 (9) | 2 | 2 | 1 |
| llama3.2:3b | java-unique-only | 섞임 | 사례 실패 2, 형식 위반 1 | FORMAT_ERROR 1, RULE_VIOLATION 1, TESTS_FAILED 5 (7) | 3, 0 | 3, 4 | 0 |
| llama3.2:3b | python-chunk-sums | 섞임 | 사례 실패 2, 연산 제한 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 7 (8) | 4, 6, 6 | 4, 6, 0 | 0 |
| llama3.2:3b | python-dedupe-first-occurrence | 섞임 | 사례 실패 2, 연산 제한 위반 1 | RULE_VIOLATION 1, TESTS_FAILED 6 (7) | 6, 6 | 6, 6 | 0 |
| llama3.2:3b | python-has-pair-sum | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 6, 4, 4 | 6, 4, 4 | 1 |
| llama3.2:3b | python-insert-position | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 2, 4, 6 | 2, 5, 6 | 1 |
| llama3.2:3b | python-swap-pairs | 섞임 | 사례 실패 1, 형식 위반 2 | RULE_VIOLATION 2, TESTS_FAILED 3 (5) | 3 | 3 | 0 |
| llama3.2:3b | python-two-sum-indices | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 1, 형식 위반 1 | FORMAT_ERROR 4, RULE_VIOLATION 1, TESTS_FAILED 2 (7) | 3 | 0 | 0 |
| qwen2.5:3b | java-collapse-runs | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 2 | FORMAT_ERROR 6, TESTS_FAILED 3 (9) | 3 | 3 | 1 |
| qwen2.5:3b | java-most-frequent | 섞임 | 사례 실패 2, 한 번도 실행 안 됨 1 | COMPILE_ERROR 4, TESTS_FAILED 5 (9) | 3, 3 | 0, 3 | 1 |
| qwen2.5:3b | java-rotate-left | 실행 전에 막힘 | 연산 제한 위반 1, 한 번도 실행 안 됨 2 | FORMAT_ERROR 6, RULE_VIOLATION 1 (7) | - | - | 0 |
| qwen2.5:3b | java-two-sum-indices | 실행 전에 막힘 | 한 번도 실행 안 됨 2, 형식 위반 1 | FORMAT_ERROR 7, RULE_VIOLATION 1, TESTS_FAILED 1 (9) | 3 | 0 | 0 |
| qwen2.5:3b | python-has-pair-sum | 값이 틀림 | 사례 실패 3 | FORMAT_ERROR 1, TESTS_FAILED 8 (9) | 1, 6, 6 | 1, 1, 6 | 2 |
| qwen2.5:3b | python-rotate-left | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 6 | 1, 1, 6 | 3 |
| qwen2.5:3b | python-second-largest | 섞임 | 사례 실패 1, 한 번도 실행 안 됨 2 | FORMAT_ERROR 6, TESTS_FAILED 3 (9) | 6 | 6 | 0 |
| qwen2.5:3b | python-smallest-missing-positive | 실행 전에 막힘 | 한 번도 실행 안 됨 3 | FORMAT_ERROR 9 (9) | - | - | 0 |
| qwen2.5:3b | python-swap-pairs | 값이 틀림 | 사례 실패 3 | TESTS_FAILED 9 (9) | 1, 1, 1 | 4, 4, 3 | 3 |

- 틀린 공개 사례 수는 답이 한 번이라도 실행된 실행만 적습니다. 기록에는 1번째와 마지막 답의 수만 있습니다.

## Claude의 해석

출처는 `experiments/select-flow/unsolved/unsolved.json`(후보 3개)과 `experiments/select-flow/unsolved-retry2/unsolved.json`(재시도 2회)입니다. 실행 기록(`runs.jsonl`)과 답안은 보지 못했습니다.

### 집계 도구의 결함 두 가지 (이 보고서의 표를 읽을 때 주의)

위 표는 `954a98d`의 도구로 만든 것이고, 그 도구에 아래 결함이 있었습니다. 다음 커밋에서 고쳤고, 위 표와 커밋된 결과 파일은 그대로 두었습니다.

1. **"실행 전에 막힘"이라는 이름이 틀린 칸이 있습니다.** 실행이 규칙 위반으로 끝났어도 그 전 후보가 사례를 돌고 틀린 경우가 있는데, 이 칸까지 "답의 값이 확인되지 않았다"로 분류했습니다. 후보 3개의 `llama3.2:3b · python-swap-pairs`(TESTS_FAILED 2), 재시도 2회의 `qwen2.5:3b · java-two-sum-indices`(TESTS_FAILED 1)가 그렇습니다. 고친 기준에서는 둘 다 "섞임"입니다.
2. **"마지막 답의 틀린 공개 사례 수"의 0은 믿을 수 없습니다.** 마지막 후보가 컴파일 오류나 규칙 위반이면 기록에 0이 남는데, 이것을 "틀린 사례 0개"와 구분하지 않고 적었습니다. 예: `gemma2:2b · java-insert-position`의 `0, 3, 2`. 이 열로 "나아졌다"를 읽으면 안 됩니다. "공개만 통과" 분류에는 영향이 없습니다(비공개 실패 수가 0보다 커야 그 분류가 됩니다).

고친 기준으로 다시 센 못 푼 칸 (커밋된 JSON의 `endings`, `candidateOutcomes`에서 계산):

| 흐름 | 모델 | 못 푼 칸 | 값이 틀림 | 실행된 답 없음 | 섞임 |
|---|---|---:|---:|---:|---:|
| 후보 3개 | qwen2.5:3b | 3 | 1 | 2 | 0 |
| 후보 3개 | gemma2:2b | 10 | 9 | 0 | 1 |
| 후보 3개 | llama3.2:3b | 9 | 1 | 0 | 8 |
| 재시도 2회 | qwen2.5:3b | 9 | 3 | 2 | 4 |
| 재시도 2회 | gemma2:2b | 16 | 14 | 0 | 2 |
| 재시도 2회 | llama3.2:3b | 10 | 3 | 0 | 7 |

### 읽은 것

- **세 모델이 모두 못 푼 과제는 후보 3개 흐름에서 없습니다.** 재시도 2회에서는 3개(`java-most-frequent`, `java-rotate-left`, `python-swap-pairs`)였습니다. 과제 자체가 이 크기의 모델에게 불가능한 것은 아닙니다.
- **모델마다 막힌 곳이 다릅니다** (후보 3개, 못 푼 칸의 실행 9·30·27회).

| 모델 | 사례 실패 | 공개만 통과 | 규칙 위반 (연산 제한 + 형식) | 한 번도 실행 안 됨 |
|---|---:|---:|---:|---:|
| qwen2.5:3b | 3 | 0 | 3 (3 + 0) | 3 |
| gemma2:2b | 23 | 6 | 1 (0 + 1) | 0 |
| llama3.2:3b | 13 | 2 | 12 (7 + 5) | 0 |

- **qwen2.5:3b**: 못 푼 3개 중 2개는 답이 한 번도 실행되지 않았습니다. `python-smallest-missing-positive`는 후보 9개가 전부 형식 오류이고 재시도 2회에서도 9개 전부 형식 오류입니다(18/18). `java-rotate-left`는 세 실행 모두 연산 제한 위반입니다. 값이 틀려서 못 푼 것은 `python-rotate-left` 하나입니다.
- **gemma2:2b**: 10개 중 9개가 값이 틀린 경우이고, 후보 87개 중 71개가 사례 실패입니다. 그중 `java-is-palindrome`, `python-local-peaks`는 세 시드 모두 1번째 답이 공개 사례를 통과하고 비공개에서 떨어졌습니다. 공개 사례가 그 오답을 걸러 내지 못한다는 뜻입니다.
- **llama3.2:3b**: 9개 중 8개가 섞임입니다. 27회 실행 중 12회가 규칙 위반으로 끝났습니다. 규칙 위반은 그 실행을 즉시 멈추므로 남은 후보를 받지 못합니다.
- **같은 답 반복**: 온도 0.8에서 새로 받는 후보 3개 흐름에서도 `gemma2:2b · python-max-adjacent-diff`는 세 실행 모두 같은 답이 다시 나왔고 늘 공개 사례 1개가 틀렸습니다. 재시도 2회에서는 gemma2:2b의 못 푼 실행 48회 중 42회가 같은 답을 다시 냈습니다.

### "학습 부족인가, 검사·프롬프트 부족인가"에 대해

이 집계만으로 확정할 수 있는 것과 없는 것을 나눕니다.

| 경우 | 해당 | 판단 |
|---|---|---|
| 답이 한 번도 실행되지 않음 | qwen2.5:3b 2칸 | 풀이를 아는지 모르는지조차 측정되지 않았습니다. 학습 부족이라고 할 근거가 없습니다. 형식 오류와 연산 제한의 사유를 먼저 봐야 합니다. |
| 공개만 통과 | gemma2:2b 2칸 (6회), llama3.2:3b 2회 | 고르는 기준(공개 사례)이 오답을 못 거릅니다. 검사 쪽 문제입니다. |
| 규칙 위반으로 실행이 끊김 | llama3.2:3b 12회 | 남은 후보를 못 받았습니다. 흐름의 규칙이 만든 손실이지만, 즉시 중단은 정해진 규칙입니다. |
| 사례 실패가 반복됨 | gemma2:2b 7칸, 나머지 모델 각 1칸 | 풀이를 모르는 것인지 문제를 잘못 읽은 것인지 이 기록으로는 알 수 없습니다. 학습 부족 후보이지만 확정은 아닙니다. |

이 표는 "한 번도 통과 못 한 칸"만 다룹니다. 3번 중 1~2번 통과한 칸은 들어 있지 않고, 표본에 적게 나왔다고 전체 영향이 작다고 볼 수 없습니다.

### 확인하지 못한 것

- 형식 오류와 연산 제한 위반의 구체적 사유. 기록의 `detail`은 일부러 결과에 쓰지 않았습니다.
- 중간 후보의 틀린 공개 사례 수. 기록에는 1번째와 마지막만 있습니다.
- Windows 파일 삭제와 노트북 집계는 Codex 보고에 의존합니다. 결과 파일 네 개의 해시 일치도 Codex가 확인한 것입니다.
