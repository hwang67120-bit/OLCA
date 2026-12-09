# 12차 코드 반환값 추적 실험

시험 커밋 `47827e51289eb096712bbb8dc4431f344955508c`. 직전 실행은 측정 컨테이너가 없어 테스트 전에 중단했습니다. 복구 후 0단계부터 다시 시작했습니다.

## 환경

리눅스 mycom-14U530-MFB3L의 Docker 엔진에서 olca-verifier:local 이미지로 olca-fix-verify 컨테이너를 복구했습니다. 이미지 ID `sha256:3e451fe5e3c47716d69e5be19cb6412b8da7b34600cd8e0859e4537143f022c8`, 컨테이너 Python 3.10.12. Windows RTX 4060의 Ollama에 SSH 역방향 터널을 통해 접속했습니다. 컨테이너 접속 주소는 http://host.docker.internal:11434 입니다. Docker 판정 실행은 0회입니다.

Windows 보관본 inputs.tgz(1~9차), records.tgz(배치 1~4 및 5~6)를 리눅스에 복사해 측정에 쓰는 기록을 풀었습니다. 코드와 기존 자료 15개 경로는 읽기 전용입니다. 실험 출력은 별도 쓰기 가능 경로에 저장했습니다.

### 컨테이너의 Ollama 접속과 모델 digest


~~~~text
{
  "models": {
    "qwen2.5": "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e",
    "qwen2.5:3b": "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b",
    "llama3.2:3b": "a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72"
  },
  "serverVersion": "0.23.2",
  "seed": 42,
  "temperature": 0,
  "numPredict": 768,
  "freshModel": true,
  "itemsSha256": "8689c28e0b736d35fa0576866e6bd094c88b132e9fb3d8487cb8849b83ab4701",
  "systemPromptSha256": "c78a7782dd11e6e70e5b14020ca17daae6dbb96d23b597fa2e0dc0412649e0a0"
}
~~~~


## 단계별 명령 및 측정

### 0. 단위 테스트


~~~~text
docker exec olca-fix-verify python3 -m unittest discover -s scripts/experiments -p 'test_*.py'
~~~~


종료 코드 0, 경과 1.915초.


~~~~text
..
----------------------------------------------------------------------
Ran 2 tests in 1.561s

OK
~~~~


### 1. 문항 생성


~~~~text
docker exec olca-fix-verify python3 scripts/experiments/trace-outputs.py build --sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 experiments/eleventh-collect/batch-3 experiments/eleventh-collect/batch-4 experiments/eleventh-collect/batch-5 experiments/eleventh-collect/batch-6 --out experiments/twelfth
~~~~


종료 코드 0, 경과 6.107초.


~~~~text
{"items": 205, "kinds": {"wrong-bug": 79, "wrong-ok": 76, "pass": 50}, "out": "experiments/twelfth"}
~~~~


# 12차 문항: 코드와 입력 → 반환값

- 출처: experiments/first, experiments/second, experiments/third, experiments/fourth, experiments/fifth, experiments/sixth, experiments/seventh, experiments/eighth, experiments/ninth, experiments/eleventh-collect/batch-1, experiments/eleventh-collect/batch-2, experiments/eleventh-collect/batch-3, experiments/eleventh-collect/batch-4, experiments/eleventh-collect/batch-5, experiments/eleventh-collect/batch-6
- 문항 205개, 과제 50개. 과제당 틀린 본문은 최대 2개, 통과한 본문은 1개.
- 정답은 판정 기록에 남은 실제 실행값입니다. 모델 요청에는 공개 사례의 입력만 들어갑니다.


| 종류 | 문항 | java | python |
|---|---|---|---|
| 틀린 본문 · 틀린 값이 나온 입력 | 79 | 42 | 37 |
| 틀린 본문 · 맞는 값이 나온 입력 | 76 | 41 | 35 |
| 통과한 본문 | 50 | 25 | 25 |

본문을 쓴 모델별 문항 수: None 11, gemma2:2b 42, llama3.2:3b 69, qwen2.5 44, qwen2.5:3b 39



| 본문을 쓴 모델 | 문항 수 |
|---|---:|
| gemma2:2b | 42 |
| llama3.2:3b | 69 |
| qwen2.5 | 44 |
| qwen2.5:3b | 39 |
| 기록 없음 | 11 |

### 2. 공개·비공개 입력 대조


~~~~text
docker exec olca-fix-verify python3 experiments/twelfth/audit-input.py inputs
~~~~


종료 코드 0, 경과 0.196초.


~~~~text
{"total": 205, "public": 205, "missing": [], "holdoutOverlap": 0, "overlapIds": []}
~~~~


### 3. 원본 대조


~~~~text
docker exec olca-fix-verify python3 experiments/twelfth/audit-input.py origin
~~~~


종료 코드 0, 경과 0.162초.


~~~~text
{"row": 1, "id": "e1330cb05610", "source": "experiments/eighth/coding-runs/20261207T081352Z-java-chunk-sums-56a412/attempt-1", "matches": {"input": true, "actual": true, "expected": true, "body": true}}
{"row": 103, "id": "a7bf27823957", "source": "experiments/third/coding-runs/20261206T162250Z-java-two-sum-indices-5f579a/attempt-2", "matches": {"input": true, "actual": true, "expected": true, "body": true}}
{"row": 205, "id": "0c73e43e4364", "source": "experiments/third/coding-runs/20261206T163408Z-python-unique-only-469216/attempt-2", "matches": {"input": true, "actual": true, "expected": true, "body": true}}
~~~~


### 4. 모델 실행


~~~~text
docker exec olca-fix-verify python3 scripts/experiments/trace-outputs.py run --out experiments/twelfth --models qwen2.5,qwen2.5:3b,llama3.2:3b --fresh-model --ollama-url http://host.docker.internal:11434
~~~~


종료 코드 0, 경과 2924.953초.

실제 문항 요청 기록 615개, 고유 모델·문항 쌍 615개. 모델별 qwen2.5 205개, qwen2.5:3b 205개, llama3.2:3b 205개. 오류 응답 0개. 모델 해제와 상태 조회는 문항 요청 수에서 제외했습니다.

### 5. 집계


~~~~text
docker exec olca-fix-verify python3 scripts/experiments/trace-outputs.py summary --out experiments/twelfth
~~~~


종료 코드 0, 경과 0.254초.

#### summary.md 전문

# 12차: 코드와 입력을 주고 반환값을 맞히게 한 결과

- 문항 205개, 답 615개(요청 오류 0개). 온도 0, 시드 42, 요청마다 모델 새로 올림: 예
- 정답은 판정 기록의 실제 실행값입니다. 요청에는 선언, 본문, 공개 사례의 입력만 들어갔고 요구사항과 기대값은 들어가지 않았습니다.
- '기대값'은 실제값과 다른데 요구사항대로라면 나와야 할 값을 답한 경우입니다. 틀린 값이 나온 입력에서만 생깁니다.

## llama3.2:3b

| 문항 | 수 | 실제값을 맞힘 | 기대값을 답함 | 그 밖 | 형식 없음 | 요청 오류 |
|---|---|---|---|---|---|---|
| 틀린 본문 · 틀린 값이 나온 입력 | 79 | 19 (24%) | 32 (41%) | 22 (28%) | 6 (8%) | 0 |
| 틀린 본문 · 맞는 값이 나온 입력 | 76 | 66 (87%) | 0 (0%) | 9 (12%) | 1 (1%) | 0 |
| 통과한 본문 | 50 | 28 (56%) | 0 (0%) | 20 (40%) | 2 (4%) | 0 |
| 틀린 값이 나온 입력 · 자기가 쓴 본문 | 34 | 7 (21%) | 17 (50%) | 7 (21%) | 3 (9%) | 0 |
| 틀린 값이 나온 입력 · 다른 모델이 쓴 본문 | 45 | 12 (27%) | 15 (33%) | 15 (33%) | 3 (7%) | 0 |
| 틀린 값이 나온 입력 · java | 42 | 10 (24%) | 18 (43%) | 12 (29%) | 2 (5%) | 0 |
| 틀린 값이 나온 입력 · python | 37 | 9 (24%) | 14 (38%) | 10 (27%) | 4 (11%) | 0 |

같은 과제·같은 입력에서 통과한 본문과 틀린 본문을 짝지은 60쌍: 둘 다 맞힘 3, 통과한 본문만 맞힘 25, 틀린 본문만 맞힘 12, 둘 다 못 맞힘 20.

## qwen2.5

| 문항 | 수 | 실제값을 맞힘 | 기대값을 답함 | 그 밖 | 형식 없음 | 요청 오류 |
|---|---|---|---|---|---|---|
| 틀린 본문 · 틀린 값이 나온 입력 | 79 | 36 (46%) | 30 (38%) | 13 (16%) | 0 (0%) | 0 |
| 틀린 본문 · 맞는 값이 나온 입력 | 76 | 71 (93%) | 0 (0%) | 3 (4%) | 2 (3%) | 0 |
| 통과한 본문 | 50 | 42 (84%) | 0 (0%) | 7 (14%) | 1 (2%) | 0 |
| 틀린 값이 나온 입력 · 자기가 쓴 본문 | 5 | 2 (40%) | 2 (40%) | 1 (20%) | 0 (0%) | 0 |
| 틀린 값이 나온 입력 · 다른 모델이 쓴 본문 | 74 | 34 (46%) | 28 (38%) | 12 (16%) | 0 (0%) | 0 |
| 틀린 값이 나온 입력 · java | 42 | 19 (45%) | 15 (36%) | 8 (19%) | 0 (0%) | 0 |
| 틀린 값이 나온 입력 · python | 37 | 17 (46%) | 15 (41%) | 5 (14%) | 0 (0%) | 0 |

같은 과제·같은 입력에서 통과한 본문과 틀린 본문을 짝지은 60쌍: 둘 다 맞힘 21, 통과한 본문만 맞힘 25, 틀린 본문만 맞힘 8, 둘 다 못 맞힘 6.

## qwen2.5:3b

| 문항 | 수 | 실제값을 맞힘 | 기대값을 답함 | 그 밖 | 형식 없음 | 요청 오류 |
|---|---|---|---|---|---|---|
| 틀린 본문 · 틀린 값이 나온 입력 | 79 | 23 (29%) | 30 (38%) | 25 (32%) | 1 (1%) | 0 |
| 틀린 본문 · 맞는 값이 나온 입력 | 76 | 64 (84%) | 0 (0%) | 12 (16%) | 0 (0%) | 0 |
| 통과한 본문 | 50 | 31 (62%) | 0 (0%) | 16 (32%) | 3 (6%) | 0 |
| 틀린 값이 나온 입력 · 자기가 쓴 본문 | 19 | 1 (5%) | 6 (32%) | 11 (58%) | 1 (5%) | 0 |
| 틀린 값이 나온 입력 · 다른 모델이 쓴 본문 | 60 | 22 (37%) | 24 (40%) | 14 (23%) | 0 (0%) | 0 |
| 틀린 값이 나온 입력 · java | 42 | 14 (33%) | 14 (33%) | 13 (31%) | 1 (2%) | 0 |
| 틀린 값이 나온 입력 · python | 37 | 9 (24%) | 16 (43%) | 12 (32%) | 0 (0%) | 0 |

같은 과제·같은 입력에서 통과한 본문과 틀린 본문을 짝지은 60쌍: 둘 다 맞힘 8, 통과한 본문만 맞힘 26, 틀린 본문만 맞힘 10, 둘 다 못 맞힘 16.



### 6. 분류 표본


~~~~text
docker exec olca-fix-verify python3 experiments/twelfth/audit-samples.py
~~~~


종료 코드 0, 경과 0.175초.

answers.jsonl의 기록 순서에서 모델·분류마다 처음 5개까지 뽑았습니다.

## qwen2.5 그 밖 5

{"id": "d159b377c7d9", "actual": "[5, 11, 18]", "expected": "[5, 6, 7]", "answer": "[18]"}

~~~~text
result.add(sum) when (2 + 1) % 1 == 0 and i != input.size() - 1 -> result = [18]
i = 3 (but input size is only 3, so this condition doesn't apply)

반환값: [18]
```
~~~~


{"id": "230df0e0caa2", "actual": "[3, 2, 1]", "expected": "[1]", "answer": "[3, 1]"}

~~~~text

return result;

반환값: [3, 1]
```
~~~~


{"id": "1389f9a2b95f", "actual": "1", "expected": "1", "answer": "2"}

~~~~text

count: 2

반환값: 2
```
~~~~


{"id": "ab6d5efd7d75", "actual": "[-1, -2, -1, -2, -1, -2, 5]", "expected": "[-2, -1, 5]", "answer": "[-2, -2, 5, -2, 5]"}

~~~~text
   - result.add(input.get(evenIndex)) -> result = [-2, -2, 5, -2]
   - evenIndex = 2
   - result.add(input.get(evenIndex)) -> result = [-2, -2, 5, -2, 5]

반환값: [-2, -2, 5, -2, 5]
~~~~


{"id": "1a3b93a0e512", "actual": "true", "expected": "true", "answer": "false"}

~~~~text
- 첫 번째 반복: `i = 0`, `input.get(0) == 1`과 `input.get(1) == 1`을 비교하여 `true`를 반환해야 하지만 코드는 `false`를 반환합니다.
- 두 번째 반복: `i = 1`, `input.get(1) == 1`과 `input.get(2) == 2`를 비교하여 `false`가 되므로 다음 반복으로 넘어갑니다.
- 세 번째 반복은 실행되지 않습니다.

반환값: false
~~~~

## qwen2.5 형식 없음 3

{"id": "a997ed1fdf5b", "actual": "true", "expected": "true", "answer": null}

~~~~text
1. 遍历开始：`i = 1`
2. 检查条件 `i < input.size()`：`0 < 0`，不满足条件，跳出循环。
3. 返回 `true`。

返回值: true
~~~~


{"id": "d36e2c3e4d30", "actual": "[2, 1]", "expected": "[2, 1]", "answer": null}

~~~~text

i = 2: (跳出循环)

返回值: [2, 1]
```
~~~~


{"id": "1754311daf83", "actual": "1", "expected": "1", "answer": null}

~~~~text
루프가 실행되지 않으므로, 초기값만 유지됩니다:
- `max_run = 0`
- `current_run = 1`

반환 값: `1`
~~~~

## qwen2.5:3b 그 밖 5

{"id": "e1330cb05610", "actual": "[18]", "expected": "[5, 6, 7]", "answer": "[12]"}

~~~~text
}
return result;

입력에 ` | `가 있으면 인자를 순서대로 나눈 것입니다. 이 입력으로 호출했을 때의 반환값을 구하세요.
반환값: [12]
~~~~


{"id": "230df0e0caa2", "actual": "[3, 2, 1]", "expected": "[1]", "answer": "[3]"}

~~~~text

return result;

입력: [1, 1, 1]
반환값: [3]
~~~~


{"id": "613365641c5a", "actual": "0", "expected": "1", "answer": "2"}

~~~~text
입력 값이 [5]일 경우, 리스트는 초기화되지 않고 [5]만 들어가므로, uniqueValues와 input 모두 [5]가 됩니다. 이에 따라 for 문에서는 value가 5이고, input의 원소 중에는 5가 없으므로 count++를 수행합니다. 이렇게 반복문이 두 번 실행되어 count는 2가 됩니다.

따라서, 반환값: 2
~~~~


{"id": "1389f9a2b95f", "actual": "1", "expected": "1", "answer": "2"}

~~~~text
num = 9
조건 만족 -> count = 2

return count;
반환값: 2
~~~~


{"id": "ab6d5efd7d75", "actual": "[-1, -2, -1, -2, -1, -2, 5]", "expected": "[-2, -1, 5]", "answer": "[-1, -2, 5]"}

~~~~text

result.add(5)
evenIndex = 3

반환값: [-1, -2, 5]
~~~~

## qwen2.5:3b 형식 없음 4

{"id": "918cbc5587f7", "actual": "[5, 6, 7]", "expected": "[5, 6, 7]", "answer": null}

~~~~text
    }
    result.add(sum);
}

result: [5, 6, 7]
~~~~


{"id": "581fe2aff057", "actual": "[3]", "expected": "[3]", "answer": null}

~~~~text
3 < 1 이므로 추가하지 않음.

return result;

result: [3]
~~~~


{"id": "6e0269fb3986", "actual": "9", "expected": "9", "answer": null}

~~~~text
        result = num;
    }
}

result: 9
~~~~


{"id": "d1bca2e51186", "actual": "[]", "expected": "[9]", "answer": null}

~~~~text
입력 값이 주어진 코드에서 처리되지 않으므로, 이 함수를 직접 실행하지 않고 반환 값을 예측하는 것은 불가능합니다. 입력 값인 [9] | 5는 실제 호출에 사용될 수 없습니다. 추가 정보나 다른 입력을 제공해주세요.
~~~~

## llama3.2:3b 그 밖 5

{"id": "e1330cb05610", "actual": "[18]", "expected": "[5, 6, 7]", "answer": "[21, 28]"}

~~~~text
반환값: [21, 28]
~~~~


{"id": "918cbc5587f7", "actual": "[5, 6, 7]", "expected": "[5, 6, 7]", "answer": "[15, 21]"}

~~~~text
반환값: [15, 21]
~~~~


{"id": "230df0e0caa2", "actual": "[3, 2, 1]", "expected": "[1]", "answer": "[3]"}

~~~~text
반환값: [3]
~~~~


{"id": "1389f9a2b95f", "actual": "1", "expected": "1", "answer": "4"}

~~~~text
   - num = 4, count++ => count = 1
   - num = 1, count++ => count = 2
   - num = 4, count++ => count = 3
   - num = 9, count++ => count = 4
4. 반환값: 4
~~~~


{"id": "ab6d5efd7d75", "actual": "[-1, -2, -1, -2, -1, -2, 5]", "expected": "[-2, -1, 5]", "answer": "[-1, -2]"}

~~~~text
반환값: [-1, -2]
~~~~

## llama3.2:3b 형식 없음 5

{"id": "50ab4ae9aa96", "actual": "-1", "expected": "3", "answer": null}

~~~~text
       break;
   }
}
6. insertPosition = -1
7. return insertPosition: -1
~~~~


{"id": "b588c7a9a44e", "actual": "-1", "expected": "3", "answer": null}

~~~~text
8. if(sortedList.get(i) >= target) {
   - sortedList.get(2) = 5
   - 5 >= target => false
   - position = 1
9. return position: 1
~~~~


{"id": "987b5866b6cc", "actual": "[]", "expected": "[]", "answer": null}

~~~~text
rotateLeft([], 3) : []
~~~~


{"id": "f2b4cab29b5b", "actual": "[9]", "expected": "[9]", "answer": null}

~~~~text
1. input.size() = 4
2. k = 5 % 4 = 1
3. result.addAll(input.subList(0, 1)) = [9]
4. result.addAll(input.subList(1, 4)) = [9, 5]
5. return result: [9, 5]
~~~~


{"id": "561ab895a3f4", "actual": "[5, 11, 18]", "expected": "[5, 6, 7]", "answer": null}

~~~~text
34. `result.append(current_sum)` : [5, 11, 18]
35. `i` = 9
    - `value` = None (None이 들어가면 continue)
36. `current_sum` = 0
37. `i % k == 0`는 False, `i != len(values
~~~~



## 오류와 경고

직전 실행의 오류 원문


~~~~text
Error response from daemon: No such container: olca-fix-verify
~~~~


재실행한 측정 명령의 출력에서 오류·경고가 없었습니다.

### 표본에서 확인한 표기 차이

‘그 밖’ 표본 15개는 모두 추출한 답이 실제값·기대값과 달랐습니다. ‘형식 없음’ 표본 12개 중 다음 8개는 응답 끝에서 실제 반환값을 읽을 수 있었습니다. 지정된 한국어 표지를 기준으로 생성한 원래 집계는 그대로 두었습니다.

| 모델 | 문항 ID | 실제값과 일치하는 응답 표기 |
|---|---|---|
| qwen2.5 | a997ed1fdf5b | `返回值: true` |
| qwen2.5 | d36e2c3e4d30 | `返回值: [2, 1]` |
| qwen2.5 | 1754311daf83 | ‘반환 값’으로 띄어 쓰고 1을 표시 |
| qwen2.5:3b | 918cbc5587f7 | `result: [5, 6, 7]` |
| qwen2.5:3b | 581fe2aff057 | `result: [3]` |
| qwen2.5:3b | 6e0269fb3986 | `result: 9` |
| llama3.2:3b | 50ab4ae9aa96 | `return insertPosition: -1` |
| llama3.2:3b | 987b5866b6cc | `rotateLeft([], 3) : []` |

문항 561ab895a3f4에서는 실제값과 같은 배열이 중간 계산에 등장하지만, 응답이 조건식 중간에서 끝나 최종 답으로 확인할 수 없었습니다.

## Claude의 해석

**모델은 틀린 코드를 따라가지 못하고, 틀릴 때 가장 흔한 답은 "옳았다면 나왔을 값"입니다.** 틀린 값이 나온 입력 79개에서 실제값을 맞힌 비율은 qwen2.5 46%, qwen2.5:3b 29%, llama3.2:3b 24%입니다. 기대값을 답한 비율은 세 모델 모두 38~41%입니다. 요구사항 문장과 기대값은 요청에 넣지 않았으므로, 모델은 함수 이름과 코드 모양에서 의도를 짐작해 그 의도대로의 값을 답한 것입니다.

**같은 입력에서 코드만 바꿔도 갈립니다.** 같은 과제·같은 입력으로 통과한 본문과 틀린 본문을 짝지은 60쌍에서, 통과한 본문만 맞힌 쌍과 틀린 본문만 맞힌 쌍은 qwen2.5 25 대 8(~~부호 검정 p 0.005~~), qwen2.5:3b 26 대 10(~~p 0.011~~), llama3.2:3b 25 대 12(~~p 0.047~~)입니다. ~~입력의 어려움이 아니라 코드가 틀렸다는 점이 정답률을 떨어뜨립니다.~~ *(2026-12-09 정정: p값과 뒤 문장은 결론의 근거에서 뺍니다. 이유는 맨 아래 "정정"에 있습니다. 건수는 관측값으로 둡니다.)*

**결과를 보기 전에 정한 읽는 법에 대면.**

- ~~기준선~~(통과한 본문): qwen2.5 84%, qwen2.5:3b 62%, llama3.2:3b 56%. ~~작은 두 모델은 옳은 코드조차 열에 넷은 따라가지 못합니다.~~ *(2026-12-09 정정: 이 값은 통과한 본문 문항군의 관측값입니다. 추적 능력의 기준선으로 읽지 않습니다. 아래 "정정" 참조.)*
- 틀린 값이 나온 입력의 정답률은 세 모델 모두 기준선보다 뚜렷이 낮습니다(84 → 46, 62 → 29, 56 → 24).
- 그때 기대값을 답한 비율이 높습니다. qwen2.5는 틀린 43개 가운데 30개가 기대값입니다.

**자기가 쓴 코드.** qwen2.5:3b는 자기가 쓴 틀린 본문 19개 중 1개(5%)만 맞혔고 다른 모델이 쓴 것은 37%를 맞혔습니다. llama3.2:3b는 21% 대 27%이고, 자기 본문에서 기대값을 답한 비율이 50%입니다. qwen2.5는 자기 본문이 5개뿐이라 말할 수 없습니다. 자기 코드에서 더 못 본다는 방향은 있으나 문항 수가 적습니다.

**"틀린 본문 · 맞는 값이 나온 입력"의 84~93%는 쉬운 문항이라 높습니다.** 가장 짧은 입력(빈 목록 등)을 골랐기 때문입니다. 틀린 코드도 쉬운 입력에서는 따라간다는 뜻이지, 틀린 코드를 잘 읽는다는 뜻이 아닙니다. 종류 사이의 비교는 입력을 맞춘 짝 표로 해야 합니다.

**이전 실험과의 연결.** 모델은 실패 피드백으로 실제값을 받습니다. 그런데 자기 코드가 왜 그 값을 내는지 따라가지 못하고, 코드를 보면 "옳은 값이 나올 것"이라고 읽습니다. 수집에서 틀린 값을 낸 119회 중 19회만 고친 것, "같은 답이다"라고 알려도 같은 코드를 내던 것(9차), 원인을 쓰게 해도 수정 성공과 무관했던 것(6차), 수정 과정을 학습시켜도 달라지지 않은 것(11차)과 맞는 설명입니다. 다만 이 실험이 그 원인임을 증명한 것은 아닙니다. 추적을 못 하는 것과 못 고치는 것이 함께 나타난다는 것까지입니다.

**분류의 오차.** "형식 없음"은 모델당 3~9개(틀린 값 문항 기준 0~6개)입니다. Codex가 본 표본 12개 중 8개는 표지를 다른 말로 썼을 뿐 값은 실제값과 같았습니다(`返回值:`, `result:` 등). ~~정답률이 몇 %p 낮게 잡혔을 수 있으나, 전부 정답으로 쳐도 위 순서와 크기는 바뀌지 않습니다.~~ "그 밖" 표본 15개는 모두 실제로 틀린 답이었습니다. *(2026-12-09 정정: 표본 27개만 본 것이라 전체 영향의 크기는 말할 수 없습니다. 아래 "정정" 참조.)*

**한계.** 선언에 함수 이름이 들어갑니다. 이름을 가리면 기대값을 답하는 비율이 줄어들 수 있고, 그 경우는 재지 않았습니다. 문항은 모델이 실제로 틀렸던 코드라 어려운 과제에 몰려 있습니다. 측정 환경은 이번에 리눅스 호스트의 컨테이너로 바뀌었지만 이 실험은 Docker 판정을 쓰지 않고 모델 응답만 보므로 결과에 영향이 없습니다. 공개·비공개 입력 겹침은 0개였습니다.

## 정정 (2026-12-09)

위 해석을 쓴 뒤 집계 방식을 점검해 다음을 바로잡습니다. 위의 표와 건수는 그대로 두고, 근거로 쓸 수 없는 부분만 표시했습니다. 새 수치는 Codex가 `trace-outputs.py correct`로 기존 기록을 다시 세어 별도 보고서에 적습니다(`docs/experiments/2026-12-09-audit-stage1.md`).

**1. 짝 60쌍의 p값(0.005 / 0.011 / 0.047)은 근거에서 뺍니다.** 기존 짝 표는 틀린 값 문항마다 같은 과제·같은 입력의 통과 본문 문항을 붙였습니다. 틀린 본문은 과제당 최대 2개, 통과 본문은 1개라서 같은 통과 응답 하나가 두 짝에 들어간 경우가 있습니다. 통과 본문 문항은 모두 50개인데 짝은 60쌍이므로 적어도 10쌍은 이미 다른 짝에 쓰인 통과 응답을 다시 쓴 것입니다. 부호 검정은 짝이 서로 독립이라고 가정하는데 이 조건이 충족되지 않았습니다. 60쌍의 건수(25 대 8 등)는 관측 건수로 남기되, 통과 응답별 사용 횟수와 고유 통과 응답 수를 정정표에 함께 적습니다.

**2. 새 비교는 과제당 한 쌍입니다.** 응답과 정오를 보기 전에 문항만으로 짝을 정합니다. 같은 과제·같은 입력의 후보를 문항 ID 순으로 늘어놓고 과제마다 첫 쌍만 씁니다. 세 모델이 같은 짝 목록을 씁니다. Java와 Python 과제는 같은 알고리즘을 공유하므로 이 짝들도 서로 독립이라고 할 수 없고, 검정 단위를 정하기 전에는 p값을 새로 내지 않습니다. 건수와 비율만 봅니다.

**3. "통과한 본문 정답률"은 기준선이 아니라 그 문항군의 관측값입니다.** 통과한 본문에서는 코드가 실제로 낸 값과 요구사항대로의 값이 같습니다. 코드를 따라가서 맞힌 답과, 코드를 읽지 않고 의도를 짐작해서 맞힌 답이 같은 칸에 들어갑니다. 틀린 값 문항에서 38~41%가 "기대값"을 답했으므로 이 짐작은 실제로 일어나고 있습니다. 따라서 84% → 46% 같은 하락은 "틀린 코드라서 추적이 어려워졌다"로도, "통과 본문의 정답 상당수가 원래 짐작이었다"로도 읽을 수 있고, 이 실험으로는 둘을 가를 수 없습니다. "옳은 코드조차 열에 넷은 따라가지 못한다"도 같은 이유로 말할 수 없습니다(맞힌 쪽에도 짐작이 섞여 있습니다). 가르려면 의도와 실제값이 어긋나되 버그가 아닌 문항(예: 이름을 가린 선언)이 필요합니다.

**4. 분류 오차의 크기는 아직 모릅니다.** 표본 27개에서 표지가 다른 답 8개를 찾은 것만으로 전체 영향이 작다고 쓴 것은 근거가 부족했습니다. 원래의 "그 밖"과 "형식 없음" 집계는 그대로 두고, 문장 끝 마침표·덧붙인 설명·다른 언어의 표지처럼 값은 읽히는데 형식이 다른 응답을 전부 검토 목록(`review.jsonl`)으로 뽑습니다. 검토가 끝나기 전에는 순서와 크기가 유지된다고 말하지 않습니다.

**5. 남는 것.** 틀린 값 문항에서 세 모델 모두 실제값을 절반 넘게 맞히지 못했고(46% / 29% / 24%), 틀린 답의 상당수가 기대값이었다는 관측은 문항 단위 집계라 위 문제의 영향을 받지 않습니다(분류 검토 결과에 따라 몇 건은 움직일 수 있습니다).
