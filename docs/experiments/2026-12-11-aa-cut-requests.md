# A/A 길이 제한 응답 집계

커밋 `8a7401121b8591f93565f6b2b46366ef52e3b2d4`. 노트북 작업 폴더 `/home/mycom/work/olca-rerun-h3WWDymx/code`. 실행 시각 2026-12-11T03:20:40+09:00 ~ 2026-12-11T03:20:50+09:00.

이전 준비 단계에서 origin 번들에 작업 브랜치 참조가 없어 중단했다. Windows 작업 사본에서 새 bundle을 전달한 뒤 fast-forward했다. 단위 시험 19개 통과. 각 집계 명령은 한 번 실행했다.

## 실행 명령

Windows에서 `git fetch origin claude/pensive-mendel-wqjv1v`, `git merge --ff-only FETCH_HEAD`를 실행했다. 번들 생성 및 전달 명령과 노트북 명령은 아래와 같다.

```sh
git -c safe.directory=D:/Code/OLCA bundle create 'C:\Users\grim6\AppData\Local\Temp\tmp33dkrnnq\cut.bundle' HEAD '^30709b0'
scp -i C:/Users/grim6/.ssh/id_ed25519_olca -o BatchMode=yes -o StrictHostKeyChecking=yes 'C:\Users\grim6\AppData\Local\Temp\tmp33dkrnnq\cut.bundle' mycom@192.168.0.109:/tmp/olca-cut-tuPLfMBa/cut.bundle
cd /home/mycom/work/olca-rerun-h3WWDymx/code
date -Is
git status --porcelain --untracked-files=no
mktemp -d /tmp/olca-cut-XXXXXXXX
git fetch /tmp/olca-cut-tuPLfMBa/cut.bundle HEAD
for f in $(git diff --name-only --diff-filter=A HEAD FETCH_HEAD); do if test -e "$f"; then test "$(git hash-object "$f")" = "$(git rev-parse "FETCH_HEAD:$f")" || { echo "$f differs"; exit 1; }; fi; done
git merge --ff-only FETCH_HEAD
git rev-parse HEAD
git status --porcelain --untracked-files=no
test -d experiments/aa-2026-12-10/run1/coding-runs && find experiments/aa-2026-12-10/run1/coding-runs -mindepth 1 -maxdepth 1 -type d | wc -l
test -d experiments/aa-2026-12-10/run2/coding-runs && find experiments/aa-2026-12-10/run2/coding-runs -mindepth 1 -maxdepth 1 -type d | wc -l
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3.12 -m unittest discover -s scripts/experiments -p "test_*.py"
test ! -e experiments/aa-2026-12-10/cut/run1
/usr/bin/python3.12 scripts/experiments/cut-requests.py --records experiments/aa-2026-12-10/run1 --out experiments/aa-2026-12-10/cut/run1
cat experiments/aa-2026-12-10/cut/run1/cut-requests.md
cat experiments/aa-2026-12-10/cut/run1/cut-requests.json
test ! -e experiments/aa-2026-12-10/cut/run2
/usr/bin/python3.12 scripts/experiments/cut-requests.py --records experiments/aa-2026-12-10/run2 --out experiments/aa-2026-12-10/cut/run2
cat experiments/aa-2026-12-10/cut/run2/cut-requests.md
cat experiments/aa-2026-12-10/cut/run2/cut-requests.json
date -Is
```

| 반복 | 실행 폴더 | model-requests.json 없는 실행 |
|---|---:|---:|
| run1 | 800 | 0 |
| run2 | 800 | 0 |

## 잘린 요청 목록 대조

모델·흐름·과제·purpose·생성 토큰 기준으로 중복 횟수를 포함해 같음.

## run1 집계 전문

# 길이 제한으로 끝난 응답의 요청별 집계

대상: `/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/aa-2026-12-10/run1` · 실행 800회 · 요청 1609개 · model-requests.json이 없는 실행 0회

## 요청 종류별

종류는 요청의 purpose에서 시도 번호를 뗀 것입니다(answer: 답안, analysis: 원인 분석).

| 모델 | 흐름 | 종류 | 요청 | 응답 기록 | 길이 제한으로 끝남 | 생성 토큰이 한도와 같음 |
|---|---|---|---:|---:|---:|---:|
| gemma2:2b | basic | answer | 122 | 122 | 0 | 0 |
| gemma2:2b | diagnose | analysis | 66 | 66 | 1 | 1 |
| gemma2:2b | diagnose | answer | 122 | 122 | 0 | 0 |
| gemma2:2b | off | answer | 73 | 73 | 0 | 0 |
| gemma2:2b | retry3 | answer | 119 | 119 | 0 | 0 |
| llama3.2:3b | basic | answer | 106 | 106 | 0 | 0 |
| llama3.2:3b | diagnose | analysis | 42 | 42 | 19 | 20 |
| llama3.2:3b | diagnose | answer | 112 | 112 | 0 | 0 |
| llama3.2:3b | off | answer | 70 | 70 | 0 | 0 |
| llama3.2:3b | retry3 | answer | 88 | 88 | 0 | 0 |
| qwen2.5 | basic | answer | 71 | 71 | 0 | 0 |
| qwen2.5 | diagnose | analysis | 9 | 9 | 0 | 0 |
| qwen2.5 | diagnose | answer | 66 | 66 | 0 | 0 |
| qwen2.5 | off | answer | 58 | 58 | 0 | 0 |
| qwen2.5 | retry3 | answer | 66 | 66 | 0 | 0 |
| qwen2.5:3b | basic | answer | 108 | 108 | 0 | 0 |
| qwen2.5:3b | diagnose | analysis | 34 | 34 | 3 | 3 |
| qwen2.5:3b | diagnose | answer | 109 | 109 | 0 | 0 |
| qwen2.5:3b | off | answer | 68 | 68 | 0 | 0 |
| qwen2.5:3b | retry3 | answer | 100 | 100 | 0 | 0 |

## 잘린 응답이 있던 실행과 없던 실행

| 모델 | 흐름 | 잘린 응답 | 실행 | 최종 통과 |
|---|---|---|---:|---:|
| gemma2:2b | basic | 없음 | 50 | 26 |
| gemma2:2b | diagnose | 없음 | 49 | 26 |
| gemma2:2b | diagnose | 있음 | 1 | 0 |
| gemma2:2b | off | 없음 | 50 | 26 |
| gemma2:2b | retry3 | 없음 | 50 | 26 |
| llama3.2:3b | basic | 없음 | 50 | 32 |
| llama3.2:3b | diagnose | 없음 | 38 | 29 |
| llama3.2:3b | diagnose | 있음 | 12 | 1 |
| llama3.2:3b | off | 없음 | 50 | 34 |
| llama3.2:3b | retry3 | 없음 | 50 | 35 |
| qwen2.5 | basic | 없음 | 50 | 44 |
| qwen2.5 | diagnose | 없음 | 50 | 47 |
| qwen2.5 | off | 없음 | 50 | 45 |
| qwen2.5 | retry3 | 없음 | 50 | 45 |
| qwen2.5:3b | basic | 없음 | 50 | 33 |
| qwen2.5:3b | diagnose | 없음 | 48 | 32 |
| qwen2.5:3b | diagnose | 있음 | 2 | 0 |
| qwen2.5:3b | off | 없음 | 50 | 30 |
| qwen2.5:3b | retry3 | 없음 | 50 | 30 |

## 잘린 요청 목록

| 모델 | 흐름 | 과제 | purpose | 한도 | 생성 토큰 | 실행의 최종 상태 | 실행 id |
|---|---|---|---|---:|---:|---|---|
| qwen2.5:3b | diagnose | java-smallest-missing-positive | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T082722Z-java-smallest-missing-positive-3a4b14 |
| qwen2.5:3b | diagnose | java-smallest-missing-positive | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T082722Z-java-smallest-missing-positive-3a4b14 |
| qwen2.5:3b | diagnose | python-most-frequent | analysis-2 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T085338Z-python-most-frequent-c85b6c |
| llama3.2:3b | diagnose | java-most-frequent | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T092906Z-java-most-frequent-1f5dad |
| llama3.2:3b | diagnose | java-smallest-missing-positive | analysis-2 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T094407Z-java-smallest-missing-positive-009ff3 |
| llama3.2:3b | diagnose | java-smallest-missing-positive | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T094407Z-java-smallest-missing-positive-009ff3 |
| llama3.2:3b | diagnose | java-unique-only | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T095217Z-java-unique-only-c4418b |
| llama3.2:3b | diagnose | python-chunk-sums | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T095438Z-python-chunk-sums-82b129 |
| llama3.2:3b | diagnose | python-count-distinct | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T095739Z-python-count-distinct-c050c8 |
| llama3.2:3b | diagnose | python-count-distinct | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T095739Z-python-count-distinct-c050c8 |
| llama3.2:3b | diagnose | python-dedupe-first-occurrence | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T100022Z-python-dedupe-first-occurrence-7b62ac |
| llama3.2:3b | diagnose | python-has-pair-sum | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T100253Z-python-has-pair-sum-899804 |
| llama3.2:3b | diagnose | python-has-pair-sum | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T100253Z-python-has-pair-sum-899804 |
| llama3.2:3b | diagnose | python-is-sorted | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T100542Z-python-is-sorted-99a3b6 |
| llama3.2:3b | diagnose | python-is-sorted | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T100542Z-python-is-sorted-99a3b6 |
| llama3.2:3b | diagnose | python-running-sum | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T101444Z-python-running-sum-4d657a |
| llama3.2:3b | diagnose | python-running-sum | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T101444Z-python-running-sum-4d657a |
| llama3.2:3b | diagnose | python-smallest-missing-positive | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T101736Z-python-smallest-missing-positive-16d528 |
| llama3.2:3b | diagnose | python-sum-evens | analysis-2 | 400 | 400 | PASS_AFTER_FIX | 20261210T101902Z-python-sum-evens-afa2ac |
| llama3.2:3b | diagnose | python-sum-evens | analysis-3 | 400 | 400 | PASS_AFTER_FIX | 20261210T101902Z-python-sum-evens-afa2ac |
| llama3.2:3b | diagnose | python-swap-pairs | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T102100Z-python-swap-pairs-7920ca |
| llama3.2:3b | diagnose | python-swap-pairs | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T102100Z-python-swap-pairs-7920ca |
| gemma2:2b | diagnose | python-swap-pairs | analysis-2 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T120556Z-python-swap-pairs-ea44d0 |


## run2 집계 전문

# 길이 제한으로 끝난 응답의 요청별 집계

대상: `/home/mycom/work/olca-rerun-h3WWDymx/code/experiments/aa-2026-12-10/run2` · 실행 800회 · 요청 1609개 · model-requests.json이 없는 실행 0회

## 요청 종류별

종류는 요청의 purpose에서 시도 번호를 뗀 것입니다(answer: 답안, analysis: 원인 분석).

| 모델 | 흐름 | 종류 | 요청 | 응답 기록 | 길이 제한으로 끝남 | 생성 토큰이 한도와 같음 |
|---|---|---|---:|---:|---:|---:|
| gemma2:2b | basic | answer | 122 | 122 | 0 | 0 |
| gemma2:2b | diagnose | analysis | 66 | 66 | 1 | 1 |
| gemma2:2b | diagnose | answer | 122 | 122 | 0 | 0 |
| gemma2:2b | off | answer | 73 | 73 | 0 | 0 |
| gemma2:2b | retry3 | answer | 119 | 119 | 0 | 0 |
| llama3.2:3b | basic | answer | 106 | 106 | 0 | 0 |
| llama3.2:3b | diagnose | analysis | 42 | 42 | 19 | 20 |
| llama3.2:3b | diagnose | answer | 112 | 112 | 0 | 0 |
| llama3.2:3b | off | answer | 70 | 70 | 0 | 0 |
| llama3.2:3b | retry3 | answer | 88 | 88 | 0 | 0 |
| qwen2.5 | basic | answer | 71 | 71 | 0 | 0 |
| qwen2.5 | diagnose | analysis | 9 | 9 | 0 | 0 |
| qwen2.5 | diagnose | answer | 66 | 66 | 0 | 0 |
| qwen2.5 | off | answer | 58 | 58 | 0 | 0 |
| qwen2.5 | retry3 | answer | 66 | 66 | 0 | 0 |
| qwen2.5:3b | basic | answer | 108 | 108 | 0 | 0 |
| qwen2.5:3b | diagnose | analysis | 34 | 34 | 3 | 3 |
| qwen2.5:3b | diagnose | answer | 109 | 109 | 0 | 0 |
| qwen2.5:3b | off | answer | 68 | 68 | 0 | 0 |
| qwen2.5:3b | retry3 | answer | 100 | 100 | 0 | 0 |

## 잘린 응답이 있던 실행과 없던 실행

| 모델 | 흐름 | 잘린 응답 | 실행 | 최종 통과 |
|---|---|---|---:|---:|
| gemma2:2b | basic | 없음 | 50 | 26 |
| gemma2:2b | diagnose | 없음 | 49 | 26 |
| gemma2:2b | diagnose | 있음 | 1 | 0 |
| gemma2:2b | off | 없음 | 50 | 26 |
| gemma2:2b | retry3 | 없음 | 50 | 26 |
| llama3.2:3b | basic | 없음 | 50 | 32 |
| llama3.2:3b | diagnose | 없음 | 38 | 29 |
| llama3.2:3b | diagnose | 있음 | 12 | 1 |
| llama3.2:3b | off | 없음 | 50 | 34 |
| llama3.2:3b | retry3 | 없음 | 50 | 35 |
| qwen2.5 | basic | 없음 | 50 | 44 |
| qwen2.5 | diagnose | 없음 | 50 | 47 |
| qwen2.5 | off | 없음 | 50 | 45 |
| qwen2.5 | retry3 | 없음 | 50 | 45 |
| qwen2.5:3b | basic | 없음 | 50 | 33 |
| qwen2.5:3b | diagnose | 없음 | 48 | 32 |
| qwen2.5:3b | diagnose | 있음 | 2 | 0 |
| qwen2.5:3b | off | 없음 | 50 | 30 |
| qwen2.5:3b | retry3 | 없음 | 50 | 30 |

## 잘린 요청 목록

| 모델 | 흐름 | 과제 | purpose | 한도 | 생성 토큰 | 실행의 최종 상태 | 실행 id |
|---|---|---|---|---:|---:|---|---|
| qwen2.5:3b | diagnose | java-smallest-missing-positive | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T140114Z-java-smallest-missing-positive-b4dcda |
| qwen2.5:3b | diagnose | java-smallest-missing-positive | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T140114Z-java-smallest-missing-positive-b4dcda |
| qwen2.5:3b | diagnose | python-most-frequent | analysis-2 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T142812Z-python-most-frequent-cd8e8d |
| llama3.2:3b | diagnose | java-most-frequent | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T150423Z-java-most-frequent-977f72 |
| llama3.2:3b | diagnose | java-smallest-missing-positive | analysis-2 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T151956Z-java-smallest-missing-positive-d620c9 |
| llama3.2:3b | diagnose | java-smallest-missing-positive | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T151956Z-java-smallest-missing-positive-d620c9 |
| llama3.2:3b | diagnose | java-unique-only | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T152822Z-java-unique-only-a70364 |
| llama3.2:3b | diagnose | python-chunk-sums | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T153049Z-python-chunk-sums-6391fc |
| llama3.2:3b | diagnose | python-count-distinct | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T153401Z-python-count-distinct-74b236 |
| llama3.2:3b | diagnose | python-count-distinct | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T153401Z-python-count-distinct-74b236 |
| llama3.2:3b | diagnose | python-dedupe-first-occurrence | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T153650Z-python-dedupe-first-occurrence-c1bd64 |
| llama3.2:3b | diagnose | python-has-pair-sum | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T153928Z-python-has-pair-sum-269c70 |
| llama3.2:3b | diagnose | python-has-pair-sum | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T153928Z-python-has-pair-sum-269c70 |
| llama3.2:3b | diagnose | python-is-sorted | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T154231Z-python-is-sorted-50c6ef |
| llama3.2:3b | diagnose | python-is-sorted | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T154231Z-python-is-sorted-50c6ef |
| llama3.2:3b | diagnose | python-running-sum | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T155158Z-python-running-sum-5876d6 |
| llama3.2:3b | diagnose | python-running-sum | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T155158Z-python-running-sum-5876d6 |
| llama3.2:3b | diagnose | python-smallest-missing-positive | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T155459Z-python-smallest-missing-positive-aafb03 |
| llama3.2:3b | diagnose | python-sum-evens | analysis-2 | 400 | 400 | PASS_AFTER_FIX | 20261210T155629Z-python-sum-evens-45a40c |
| llama3.2:3b | diagnose | python-sum-evens | analysis-3 | 400 | 400 | PASS_AFTER_FIX | 20261210T155629Z-python-sum-evens-45a40c |
| llama3.2:3b | diagnose | python-swap-pairs | analysis-3 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T155835Z-python-swap-pairs-d096b8 |
| llama3.2:3b | diagnose | python-swap-pairs | analysis-4 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T155835Z-python-swap-pairs-d096b8 |
| gemma2:2b | diagnose | python-swap-pairs | analysis-2 | 400 | 400 | FAIL_AFTER_RETRY | 20261210T174643Z-python-swap-pairs-eb9488 |

## Claude의 해석

2026-12-11에 덧붙였습니다. 위 본문은 Codex가 쓴 그대로입니다.

### 확인된 것

- 길이 제한으로 끝난 응답 23개는 **전부 원인 분석 요청**이고, 모두 한도 400토큰을 다 쓰고 끊겼습니다. 답안 요청(한도 1,024토큰) 1,458개 중에는 한 건도 없습니다.
- 따라서 기존 흐름, 재시도 3회, 자체 검증(basic)의 수치는 응답 잘림의 영향을 받지 않았습니다. 영향 범위는 진단 흐름뿐입니다.
- 모델별 분석 요청 중 잘린 비율: llama3.2:3b 19/42, qwen2.5:3b 3/34, gemma2:2b 1/66, qwen2.5 0/9.
- 23개 중 20개가 세 번째·네 번째 시도의 분석입니다. 수정이 거듭될수록 분석 글이 길어져 한도에 닿습니다.

### 잘림이 llama3.2:3b의 진단 점수를 얼마나 낮췄는가

llama3.2:3b에서 분석이 잘린 12개 과제의 흐름별 결과:

| | 기존 흐름 | 재시도 3회 | 자체 검증 | 진단 |
|---|---:|---:|---:|---:|
| 12개 중 통과 | 4 | 5 | 2 | 1 |

진단 흐름이 기존 흐름보다 잃은 과제는 4개입니다(34 → 30).

| 과제 | 분석 잘림 | 분석이 없는 자체 검증(basic)의 결과 | 읽는 법 |
|---|---|---|---|
| python-count-distinct | 있음 | 실패 | 분석 없이도 실패. 잘림 탓으로 볼 수 없음 |
| python-smallest-missing-positive | 있음 | 실패 | 위와 같음 |
| python-is-sorted | 있음 | 통과 | 진단에서만 실패. 잘림이 원인일 수 있음 |
| python-max-adjacent-diff | 없음 | 통과 | 잘림과 무관하게 진단에서만 실패 |

- 잃은 4개 중 잘림으로 설명될 **수 있는** 것은 많아야 1개입니다. 2개는 분석을 쓰지 않는 자체 검증에서도 똑같이 실패했고, 1개는 잘림 없이 실패했습니다.
- 그러므로 "llama3.2:3b가 진단 흐름에서 나빠진 것은 분석 글이 잘려서"라고는 말할 수 없습니다. 자체 검증 계열 흐름 자체가 이 모델에서 기존 흐름보다 낮고(32), 진단은 거기서 2개를 더 잃었습니다.
- 다만 잘림이 있던 실행은 이미 두세 번 실패한 어려운 과제들이라, 잘림이 없었다면 통과했을지는 이 자료로 알 수 없습니다. 확인하려면 한도만 올려 진단 흐름을 다시 돌려야 합니다(새 실행).

### 진단 흐름 결론에 붙일 단서

- qwen2.5의 진단 47(기존 흐름 45)은 잘림이 0건이라 이 문제와 무관합니다.
- llama3.2:3b와 qwen2.5:3b의 진단 수치는 "분석 한도 400토큰에서의 결과"로 한정해 읽습니다.
