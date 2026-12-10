# 12차 짝 비교 정정표

원본 기록(items.jsonl, answers.jsonl)은 읽기만 했습니다. 답의 분류는 기록에 저장된 것을 그대로 썼고, 모델을 다시 부르지 않았습니다.

## 1. 기존 짝 표 (관측 건수로 보존)

- 기존 표는 틀린 값 문항마다 같은 과제·같은 입력의 통과 본문 문항을 붙였습니다. 짝 60개, 과제 42개, 언어를 합친 문제 24개.
- 이 짝에 쓰인 서로 다른 통과 본문 문항(=통과 응답)은 모델마다 42개입니다. 사용 횟수별: 1번 쓰인 문항 24개, 2번 쓰인 문항 18개.
- 같은 통과 응답이 두 번 이상 들어간 짝은 서로 독립이 아닙니다. 이 표의 건수에 부호 검정을 적용한 p값은 결론의 근거로 쓰지 않습니다.

| 모델 | 유효 짝 | 둘 다 맞힘 | 통과 본문만 맞힘 | 틀린 본문만 맞힘 | 둘 다 틀림 | 누락 |
|---|---|---|---|---|---|---|
| llama3.2:3b | 60 | 3 (5%) | 25 (42%) | 12 (20%) | 20 (33%) | 0 |
| qwen2.5 | 60 | 21 (35%) | 25 (42%) | 8 (13%) | 6 (10%) | 0 |
| qwen2.5:3b | 60 | 8 (13%) | 26 (43%) | 10 (17%) | 16 (27%) | 0 |

## 2. 과제당 한 쌍으로 다시 센 표

- 짝은 응답과 정오를 보지 않고 문항만으로 먼저 정했습니다. 같은 과제·같은 입력의 (틀린 본문, 통과 본문) 후보를 문항 ID 순으로 늘어놓고 과제마다 첫 쌍만 썼습니다. 세 모델에 같은 짝 목록을 씁니다(pairs.jsonl).
- 짝 42개 = 과제 42개. 언어를 합친 문제는 24개이고, 그중 18개는 Java와 Python 짝이 모두 있습니다. 두 언어의 과제는 같은 알고리즘을 공유하므로 이 42쌍을 서로 독립이라고 볼 수 없습니다. 검정 단위를 정하기 전이라 p값은 내지 않고 건수와 비율만 적습니다.
- 제외한 문항 45개(사유별): 같은 과제의 후보 중 문항 ID 순서가 뒤(과제당 한 쌍) 18, 과제에 틀린 값 문항이 없음 8, 통과 본문 문항과 입력이 다름 19

| 모델 | 범위 | 예상 짝 | 유효 짝 | 둘 다 맞힘 | 통과 본문만 맞힘 | 틀린 본문만 맞힘 | 둘 다 틀림 | 누락 |
|---|---|---|---|---|---|---|---|---|
| llama3.2:3b | 전체 | 42 | 42 | 3 (7%) | 17 (40%) | 8 (19%) | 14 (33%) | 0 |
| llama3.2:3b | java | 22 | 22 | 1 (5%) | 8 (36%) | 4 (18%) | 9 (41%) | 0 |
| llama3.2:3b | python | 20 | 20 | 2 (10%) | 9 (45%) | 4 (20%) | 5 (25%) | 0 |
| qwen2.5 | 전체 | 42 | 42 | 14 (33%) | 20 (48%) | 6 (14%) | 2 (5%) | 0 |
| qwen2.5 | java | 22 | 22 | 5 (23%) | 12 (55%) | 4 (18%) | 1 (5%) | 0 |
| qwen2.5 | python | 20 | 20 | 9 (45%) | 8 (40%) | 2 (10%) | 1 (5%) | 0 |
| qwen2.5:3b | 전체 | 42 | 42 | 6 (14%) | 18 (43%) | 6 (14%) | 12 (29%) | 0 |
| qwen2.5:3b | java | 22 | 22 | 4 (18%) | 8 (36%) | 2 (9%) | 8 (36%) | 0 |
| qwen2.5:3b | python | 20 | 20 | 2 (10%) | 10 (50%) | 4 (20%) | 4 (20%) | 0 |

## 3. 통과한 본문 문항의 정답률 (관측값)

통과한 본문에서는 그 코드가 낸 값과 요구사항대로의 값이 같습니다. 그래서 이 문항에서는 코드를 따라가서 맞힌 답과 의도를 짐작해서 맞힌 답을 구분할 수 없습니다. 아래 값은 이 문항군의 관측값이고, 추적 능력의 기준선으로 쓰지 않습니다.

| 모델 | 유효 답 | 실제값을 맞힘 |
|---|---|---|
| llama3.2:3b | 50 | 28 (56%) |
| qwen2.5 | 50 | 42 (84%) |
| qwen2.5:3b | 50 | 31 (62%) |

## 4. 형식이 달라 검토가 필요한 응답

'그 밖'과 '형식 없음'의 원래 집계는 그대로 둡니다. 아래는 표지나 끝 문장부호가 달라도 값으로 읽힐 만한 것을 자동으로 뽑은 검토 후보입니다(review.jsonl). 자동 추출이라 확정이 아니며, 사람이 원문을 보고 판단해야 합니다. 검토 전에는 영향의 크기를 말할 수 없습니다.

| 모델 | 원래 분류 | 느슨하게 읽으면 실제값 | 느슨하게 읽으면 기대값 | 느슨하게 읽어도 다른 값 | 값을 읽지 못함 |
|---|---|---|---|---|---|
| llama3.2:3b | 그 밖 | 0 | 0 | (검토 대상 아님) | 1 |
| llama3.2:3b | 형식 없음 | 0 | 0 | 2 | 7 |
| qwen2.5 | 그 밖 | 0 | 0 | (검토 대상 아님) | 2 |
| qwen2.5 | 형식 없음 | 3 | 0 | 0 | 0 |
| qwen2.5:3b | 그 밖 | 0 | 3 | (검토 대상 아님) | 4 |
| qwen2.5:3b | 형식 없음 | 3 | 0 | 0 | 1 |

## 5. 조건 대조와 분모

- 문항 205개 × 모델 3개 = 예상 답 615개. 기록된 답 615개(쓸 수 있는 답 615, 요청 오류 0), 없는 답 0개, 두 번 이상 기록된 (모델, 문항) 0개(마지막 것을 씀).
- 기존 짝 60개, 새 짝 42개.
- 조건 불일치: 없음

## 검토 후보 원문

모델별·원래 분류별 review.jsonl 행 수

| 모델 | none | other | 합계 |
| --- | --- | --- | --- |
| llama3.2:3b | 2 | 0 | 2 |
| qwen2.5 | 3 | 0 | 3 |
| qwen2.5:3b | 3 | 3 | 6 |

원래 순서의 전체 11행.

~~~~jsonl
{"model": "llama3.2:3b", "itemId": "f0ea23aec2a3", "taskId": "python-most-frequent", "kind": "wrong-bug", "originalClass": "none", "originalAnswer": null, "looseValue": "[9]", "looseClass": "other", "how": "표지 'result'", "actual": "7", "expected": "9", "responseTail": "1. `freq` = {}\n2. `max_count` = 0\n3. `result` = [9]\n4. for value in [9, 8, 7]:\n   - if value in {}: \n     - {}: {9: 1}\n   - else:\n     - {}: {9: 1}\n5. if 1 >= 0:\n   - 0 = 1\n   - result = [9]\n6. return result: [9]"}
{"model": "llama3.2:3b", "itemId": "f2b4cab29b5b", "taskId": "java-rotate-left", "kind": "pass", "originalClass": "none", "originalAnswer": null, "looseValue": "[9, 5]", "looseClass": "other", "how": "표지 'result'", "actual": "[9]", "expected": "[9]", "responseTail": "1. input.size() = 4\n2. k = 5 % 4 = 1\n3. result.addAll(input.subList(0, 1)) = [9]\n4. result.addAll(input.subList(1, 4)) = [9, 5]\n5. return result: [9, 5]"}
{"model": "qwen2.5", "itemId": "1754311daf83", "taskId": "python-longest-run", "kind": "wrong-ok", "originalClass": "none", "originalAnswer": null, "looseValue": "1", "looseClass": "actual", "how": "표지는 같음", "actual": "1", "expected": "1", "responseTail": "    else:\n        max_run = max(max_run, current_run)\n        current_run = 1\n\nreturn max(max_run, current_run)\n```\n\n입력 `[4]`는 단일 요소의 리스트입니다. 따라서 `len([4])`는 1이 됩니다.\n\n```python\nfor i in range(1, 1):\n    # 이 루프가 실행되지 않습니다.\n```\n\n루프가 실행되지 않으므로, 초기값만 유지됩니다:\n- `max_run = 0`\n- `current_run = 1`\n\n반환 값: `1`"}
{"model": "qwen2.5", "itemId": "a997ed1fdf5b", "taskId": "java-is-sorted", "kind": "wrong-ok", "originalClass": "none", "originalAnswer": null, "looseValue": "true", "looseClass": "actual", "how": "표지 '返回值'", "actual": "true", "expected": "true", "responseTail": "空列表情况下，代码会检查列表是否为空或递增排序。\n\n1. 遍历开始：`i = 1`\n2. 检查条件 `i < input.size()`：`0 < 0`，不满足条件，跳出循环。\n3. 返回 `true`。\n\n返回值: true"}
{"model": "qwen2.5", "itemId": "d36e2c3e4d30", "taskId": "java-swap-pairs", "kind": "pass", "originalClass": "none", "originalAnswer": null, "looseValue": "[2, 1]", "looseClass": "actual", "how": "표지 '返回值'", "actual": "[2, 1]", "expected": "[2, 1]", "responseTail": "```plaintext\nList<Integer> input = [1, 2];\ninput.size() = 2\n\ni = 0:\nresult.add(input.get(1)); // result = [2]\nresult.add(input.get(0)); // result = [2, 1]\n\ni = 2: (跳出循环)\n\n返回值: [2, 1]\n```"}
{"model": "qwen2.5:3b", "itemId": "284c8724caf3", "taskId": "python-max-adjacent-diff", "kind": "wrong-bug", "originalClass": "other", "originalAnswer": "3`입니다.", "looseValue": "3", "looseClass": "expected", "how": "표지는 같음 · 값 뒤에 글이 더 있음: 입니다.", "actual": "-3", "expected": "3", "responseTail": "변수 초기화와 첫 번째 값 계산:\nvalues = [4, 1], max_diff = abs(4 - 1) = 3\n\n두 번째 값과 비교하여 최대 차이 업데이트:\ndiff = abs(1 - 4) = 3, max_diff = 3 (변경 없음)\n\n따라서 마지막 줄은 `반환값: 3`입니다."}
{"model": "qwen2.5:3b", "itemId": "36df3ac67083", "taskId": "python-remove-value", "kind": "wrong-bug", "originalClass": "other", "originalAnswer": "[1, 3]]", "looseValue": "[1, 3]", "looseClass": "expected", "how": "표지는 같음 · 값 뒤에 글이 더 있음: ]", "actual": "[1, 3, 2]", "expected": "[1, 3]", "responseTail": "변수 초기화:\nresult = [1, 2, 3] | 2\n\nfor y in [1, 2, 3]:\n    if y == 2 and not result:\n        break\n    elif y == 2:\n        result.append(y)\n\n[반환값: [1, 3]]"}
{"model": "qwen2.5:3b", "itemId": "581fe2aff057", "taskId": "java-local-peaks", "kind": "pass", "originalClass": "none", "originalAnswer": null, "looseValue": "[3]", "looseClass": "actual", "how": "표지 'result'", "actual": "[3]", "expected": "[3]", "responseTail": "       result.add(input.get(i));\n    }\n}\n\ni = 1, [1, 3, 1]이므로\ninput.get(1) = 3, input.get(0) = 1, input.get(2) = 1\n\n3 > 1 이고, 3 > 1 이므로 result.add(3);\n\nresult = [3]\n\ni = 2, [1, 3, 1]이므로\ninput.get(2) = 1, input.get(1) = 3, input.get(3) = null (아래에서 처리)\n\n3 < 1 이므로 추가하지 않음.\n\nreturn result;\n\nresult: [3]"}
{"model": "qwen2.5:3b", "itemId": "6e0269fb3986", "taskId": "java-most-frequent", "kind": "pass", "originalClass": "none", "originalAnswer": null, "looseValue": "9", "looseClass": "actual", "how": "표지 'result'", "actual": "9", "expected": "9", "responseTail": "m;\n    }\n}\n\nfor (int num : [9, 8, 7]) {\n    int freq = frequencyMap.getOrDefault(num, 0) + 1;\n    frequencyMap.put(num, freq);\n\n    if (freq > maxFrequency || (freq == maxFrequency && input.indexOf(num) < input.indexOf(result))) {\n        maxFrequency = freq;\n        result = num;\n    }\n}\n\nresult: 9"}
{"model": "qwen2.5:3b", "itemId": "80de48adb7dd", "taskId": "java-majority-value", "kind": "wrong-bug", "originalClass": "other", "originalAnswer": "4`입니다.", "looseValue": "4", "looseClass": "expected", "how": "표지는 같음 · 값 뒤에 글이 더 있음: 입니다.", "actual": "0", "expected": "4", "responseTail": "es 변수를 0으로 초기화합니다.\n4. num이 4와 같으면 occurrences가 증가합니다 (occurrences = 1).\n\n그러면 함수는 다음과 같이 반환됩니다:\n\n```java\nreturn occurrences >= input.size() / 2 ? occurrences - 1 : candidate;\n```\n\noccurences의 값은 1이고, [4]의 크기는 1이므로 이 조건식은 참(False)을 반환합니다. 따라서 마지막으로 호출한 num (candidate = 4)를 반환하게 됩니다.\n\n따라서, `반환값: 4`입니다."}
{"model": "qwen2.5:3b", "itemId": "918cbc5587f7", "taskId": "java-chunk-sums", "kind": "pass", "originalClass": "none", "originalAnswer": null, "looseValue": "[5, 6, 7]", "looseClass": "actual", "how": "표지 'result'", "actual": "[5, 6, 7]", "expected": "[5, 6, 7]", "responseTail": "for (int i = 0; i < 3; i += 1) {\n    int sum = 0;\n    for (int j = i; j < i + 1 && j < 3; j++) {\n        sum += input.get(j);\n    }\n    result.add(sum);\n}\n\nresult: [5, 6, 7]"}
~~~~

## 실행 환경

Windows 작업 사본 `D:\Code\OLCA`, 작업 브랜치 `claude/pensive-mendel-wqjv1v`, 기준 커밋 `b5f5b60`. 노트북 컨테이너 `olca-fix-verify`, 스크립트 `/tmp/olca-b5f5b60`, 원본 `/workspace/experiments`, 최종 출력 `/tmp/olca-audit-stage1`. 앞서 통과한 단위 시험은 실험 14개(2.347초), 미세조정 26개(3.359초).

## 2단계 실행 기록 재집계

아래 경로는 `/workspace/experiments` 기준이다. 각 폴더의 입력 파일은 `runs.jsonl`이다. 예상 목록이 없는 행의 완료는 집계 대상 기록(judged)이며, 계획과 대조한 완료 건수는 확인할 수 없다.

| 원본 폴더 | 예상 목록 출처 | 예상 | 완료(관측) | 제외 | 누락 | 계획 밖 | 중복 | 모델별 digest 가짓수 | 혼재 경고 | digest 없음 | 커밋 없음 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eleventh-collect/batch-1 | conditions.json 없음 — 예상 실행 목록 확인 불가 | 미상 | 132 | 0 | 미상 | 미상 | 0 | llama3.2:3b 1, qwen2.5 1, qwen2.5:3b 1 | 없음 | 0 | 0 |
| eleventh-collect/batch-2 | conditions.json 없음 — 예상 실행 목록 확인 불가 | 미상 | 144 | 0 | 미상 | 미상 | 0 | llama3.2:3b 1, qwen2.5 1, qwen2.5:3b 1 | 없음 | 0 | 0 |
| eleventh-collect/batch-3 | conditions.json 없음 — 예상 실행 목록 확인 불가 | 미상 | 144 | 0 | 미상 | 미상 | 0 | llama3.2:3b 1, qwen2.5 1, qwen2.5:3b 1 | 없음 | 0 | 0 |
| eleventh-collect/batch-4 | conditions.json 없음 — 예상 실행 목록 확인 불가 | 미상 | 144 | 0 | 미상 | 미상 | 0 | llama3.2:3b 1, qwen2.5 1, qwen2.5:3b 1 | 없음 | 0 | 0 |
| eleventh-collect/batch-5 | conditions.json 없음 — 예상 실행 목록 확인 불가 | 미상 | 360 | 0 | 미상 | 미상 | 0 | llama3.2:3b 1, qwen2.5 1, qwen2.5:3b 1 | 없음 | 0 | 0 |
| eleventh-collect/batch-6 | conditions.json 없음 — 예상 실행 목록 확인 불가 | 미상 | 144 | 0 | 미상 | 미상 | 0 | llama3.2:3b 1, qwen2.5 1, qwen2.5:3b 1 | 없음 | 0 | 0 |

1~9차(first~ninth) 및 12차(twelfth) 경로에서 지정한 깊이의 runs.jsonl 없음. 7·8·9차의 자체 검증 비교표와 언어별 표 생성 불가. 6개 배치 모두 원본 summary.md 없음. 조건별 통과 수 차이 대조 불가.

## 3단계 Windows 작업 폴더

지정 경로 `C:\Users\user\.codex\visualizations\2026\12\06\01a24b07-61f6-7901-bab4-a00dc66b1bcf\OLCA-lora-tenth\experiments\finetune` 없음. 현재 사용자 Codex visualizations·worktrees 및 D:\Code\OLCA 조회에서 experiments/finetune/eval-base와 experiments/eleventh-2 없음. 어댑터 대조 미실행.

## 4단계 11차 수집

| 시점 | 새 실행 | 새로 채택된 사례 | 유지된 사례 | 탈락한 사례 | 전체 사례 | 사례가 있는 문제 | 묶음 0 학습 가능 | 묶음 1 학습 가능 | 묶음 2 학습 가능 | 묶음 3 학습 가능 | 묶음 4 학습 가능 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 기존 기록 | - | - | - | - | 13 | 9 | 8 | 13 | 9 | 10 | 12 |
| 배치 1 | 132 | 2 | 13 | 0 | 15 | 10 | 9 | 15 | 11 | 11 | 14 |
| 배치 2 | 144 | 7 | 15 | 0 | 22 | 11 | 16 | 21 | 15 | 18 | 18 |
| 배치 3 | 144 | 7 | 22 | 0 | 29 | 13 | 21 | 26 | 21 | 23 | 25 |
| 배치 4 | 144 | 1 | 29 | 0 | 30 | 13 | 22 | 27 | 21 | 24 | 26 |
| 배치 5 | 360 | 9 | 30 | 0 | 39 | 18 | 31 | 35 | 27 | 29 | 34 |
| 배치 6 | 144 | 5 | 39 | 0 | 44 | 18 | 34 | 39 | 32 | 32 | 39 |

탈락한 사례 ID 없음. 최종 44개. 컨테이너 원본에서 cases.jsonl 검색 결과가 없어 11차 학습 caseId 집합 대조 불가.

## 5단계 진단 흐름

| 원본 폴더 | diagnose 실행 | analysis-prompt.txt 시도 | analysis.txt 있음 | analysis-error.txt 있음 | 둘 다 없음 |
| --- | --- | --- | --- | --- | --- |
| first | 0 | 0 | 0 | 0 | 0 |
| second | 0 | 0 | 0 | 0 | 0 |
| third | 0 | 0 | 0 | 0 | 0 |
| fourth | 0 | 0 | 0 | 0 | 0 |
| fifth | 50 | 0 | 0 | 0 | 0 |
| sixth | 5 | 0 | 0 | 0 | 0 |
| seventh | 50 | 0 | 0 | 0 | 0 |
| eighth | 150 | 0 | 0 | 0 | 0 |
| ninth | 0 | 0 | 0 | 0 | 0 |
| eleventh-collect | 0 | 0 | 0 | 0 | 0 |
| twelfth | 0 | 0 | 0 | 0 | 0 |

10차 원본 폴더 없음. 11차는 수집 배치만 조회.

## 6단계 원본 상태

| 측정 항목 | 시작 | 종료 |
| --- | --- | --- |
| 원본 파일 수 | 51317 | 51317 |
| 2026-12-09 이후 수정 파일 | 0 | 0 |
| 최신 수정 시각(Unix) | 1796753306.3201467550 | 1796753306.3201467550 |
| 최신 파일 | twelfth/summary.json | twelfth/summary.json |

## 명령 실행 기록

시간은 호출 측에서 측정한 초 단위 경과 시간이다. 출력 경로 변경 전 시도도 포함한다.

| 명령 | 종료 코드 | 초 |
| --- | --- | --- |
| `git -c safe.directory=D:/Code/OLCA archive -o C:\Users\grim6\AppData\Local\Temp\olca-audit-75qxk59x\scripts.tar b5f5b60 scripts` | 0 | 0.047 |
| `scp -i C:/Users/grim6/.ssh/id_ed25519_olca -o BatchMode=yes -o StrictHostKeyChecking=yes -o IdentitiesOnly=yes C:\Users\grim6\AppData\Local\Temp\olca-audit-75qxk59x\scripts.tar mycom@192.168.0.109:/tmp/olca-audit-75qxk59x.tar` | 0 | 0.531 |
| `docker exec olca-fix-verify mkdir -p /tmp/olca-b5f5b60` | 0 | 0.391 |
| `docker cp /tmp/olca-audit-75qxk59x.tar olca-fix-verify:/tmp/olca-audit-75qxk59x.tar` | 1 | 0.344 |
| `docker inspect -f '{{json .Mounts}}' olca-fix-verify` | 0 | 0.344 |
| `docker exec olca-fix-verify sh -c 'mkdir -p /tmp/olca-b5f5b60 && echo ok'` | 0 | 0.406 |
| `docker exec -i olca-fix-verify tar -x -C /tmp/olca-b5f5b60 -f - < /tmp/olca-audit-75qxk59x.tar` | 0 | 0.422 |
| `git -c safe.directory=D:/Code/OLCA archive -o C:\Users\grim6\AppData\Local\Temp\olca-audit-75qxk59x\tasks.tar b5f5b60 coding-tasks` | 0 | 0.031 |
| `scp -i C:/Users/grim6/.ssh/id_ed25519_olca -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes C:\Users\grim6\AppData\Local\Temp\olca-audit-75qxk59x\tasks.tar mycom@192.168.0.109:/tmp/olca-audit-75qxk59x-tasks.tar` | 0 | 0.422 |
| `docker exec -i olca-fix-verify tar -x -C /tmp/olca-b5f5b60 -f - < /tmp/olca-audit-75qxk59x-tasks.tar` | 0 | 0.438 |
| `docker exec olca-fix-verify ls /tmp/olca-b5f5b60/scripts/experiments` | 0 | 0.406 |
| `docker exec olca-fix-verify sh -c 'find /workspace/experiments -path /workspace/experiments/audit-stage1 -prune -o -type f -print \| wc -l'` | 0 | 4.734 |
| `docker exec olca-fix-verify sh -c 'find /workspace/experiments -path /workspace/experiments/audit-stage1 -prune -o -type f -newermt '"'"'2026-12-09'"'"' -print \| wc -l'` | 0 | 2.125 |
| `docker exec olca-fix-verify sh -c 'find /workspace/experiments -path /workspace/experiments/audit-stage1 -prune -o -type f -printf '"'"'%T@ %p\n'"'"' \| sort -nr \| head -1'` | 0 | 2.0 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B -m unittest discover -s scripts/experiments -p 'test_*.py'` | 0 | 3.281 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B -m unittest discover -s scripts/finetune -p 'test_*.py'` | 0 | 4.297 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/trace-outputs.py correct --records /workspace/experiments/twelfth --out /workspace/experiments/audit-stage1/twelfth` | 1 | 1.125 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/trace-outputs.py correct --records /workspace/experiments/twelfth --out /tmp/olca-b5f5b60/audit-stage1/twelfth` | 0 | 0.609 |
| `docker exec olca-fix-verify find /workspace/experiments -maxdepth 3 -name runs.jsonl` | 0 | 0.422 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-1 --summary-out /tmp/olca-b5f5b60/audit-stage1/recount/eleventh-collect-batch-1` | 0 | 0.562 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-2 --summary-out /tmp/olca-b5f5b60/audit-stage1/recount/eleventh-collect-batch-2` | 0 | 0.579 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-3 --summary-out /tmp/olca-b5f5b60/audit-stage1/recount/eleventh-collect-batch-3` | 0 | 0.562 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-4 --summary-out /tmp/olca-b5f5b60/audit-stage1/recount/eleventh-collect-batch-4` | 0 | 0.563 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-5 --summary-out /tmp/olca-b5f5b60/audit-stage1/recount/eleventh-collect-batch-5` | 0 | 0.609 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-6 --summary-out /tmp/olca-b5f5b60/audit-stage1/recount/eleventh-collect-batch-6` | 0 | 0.562 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/trace-outputs.py correct --records /workspace/experiments/twelfth --out /tmp/olca-audit-stage1/twelfth` | 0 | 0.578 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/twelfth/correction.md` | 0 | 0.422 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/twelfth/review.jsonl` | 0 | 0.406 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/twelfth/pairs.jsonl` | 0 | 0.422 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/twelfth/correction.json` | 0 | 0.406 |
| `docker exec olca-fix-verify find /workspace/experiments -maxdepth 3 -name runs.jsonl` | 0 | 0.422 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-1 --summary-out /tmp/olca-audit-stage1/recount/eleventh-collect-batch-1` | 0 | 0.562 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-1/summary.json` | 0 | 0.407 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-1/summary.md` | 0 | 0.406 |
| `docker exec olca-fix-verify ls /workspace/experiments/eleventh-collect/batch-1` | 0 | 0.391 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-2 --summary-out /tmp/olca-audit-stage1/recount/eleventh-collect-batch-2` | 0 | 0.546 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-2/summary.json` | 0 | 0.438 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-2/summary.md` | 0 | 0.406 |
| `docker exec olca-fix-verify ls /workspace/experiments/eleventh-collect/batch-2` | 0 | 0.406 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-3 --summary-out /tmp/olca-audit-stage1/recount/eleventh-collect-batch-3` | 0 | 0.579 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-3/summary.json` | 0 | 0.39 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-3/summary.md` | 0 | 0.391 |
| `docker exec olca-fix-verify ls /workspace/experiments/eleventh-collect/batch-3` | 0 | 0.39 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-4 --summary-out /tmp/olca-audit-stage1/recount/eleventh-collect-batch-4` | 0 | 0.579 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-4/summary.json` | 0 | 0.406 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-4/summary.md` | 0 | 0.406 |
| `docker exec olca-fix-verify ls /workspace/experiments/eleventh-collect/batch-4` | 0 | 0.406 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-5 --summary-out /tmp/olca-audit-stage1/recount/eleventh-collect-batch-5` | 0 | 0.61 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-5/summary.json` | 0 | 0.422 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-5/summary.md` | 0 | 0.406 |
| `docker exec olca-fix-verify ls /workspace/experiments/eleventh-collect/batch-5` | 0 | 0.406 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/experiments/run-matrix.py --summarize-only --out /workspace/experiments/eleventh-collect/batch-6 --summary-out /tmp/olca-audit-stage1/recount/eleventh-collect-batch-6` | 0 | 0.578 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-6/summary.json` | 0 | 0.406 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/recount/eleventh-collect-batch-6/summary.md` | 0 | 0.407 |
| `docker exec olca-fix-verify ls /workspace/experiments/eleventh-collect/batch-6` | 0 | 0.406 |
| `docker exec -w /tmp/olca-b5f5b60 olca-fix-verify python3 -B scripts/finetune/collect-report.py --base-sources /workspace/experiments/first /workspace/experiments/second /workspace/experiments/third /workspace/experiments/fourth /workspace/experiments/fifth /workspace/experiments/sixth /workspace/experiments/seventh /workspace/experiments/eighth /workspace/experiments/ninth --batches /workspace/experiments/eleventh-collect/batch-1 /workspace/experiments/eleventh-collect/batch-2 /workspace/experiments/eleventh-collect/batch-3 /workspace/experiments/eleventh-collect/batch-4 /workspace/experiments/eleventh-collect/batch-5 /workspace/experiments/eleventh-collect/batch-6 --out /tmp/olca-audit-stage1/eleventh-collect` | 0 | 9.5 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/eleventh-collect/report.md` | 0 | 0.406 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/eleventh-collect/report.json` | 0 | 0.422 |
| `docker exec olca-fix-verify cat /tmp/olca-audit-stage1/eleventh-collect/next-tasks.txt` | 0 | 0.406 |
| `docker exec olca-fix-verify find /workspace/experiments -name cases.jsonl` | 0 | 0.937 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/first` | 0 | 0.469 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/second` | 0 | 0.453 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/third` | 0 | 0.485 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/fourth` | 0 | 0.484 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/fifth` | 0 | 0.531 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/sixth` | 0 | 0.469 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/seventh` | 0 | 0.531 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/eighth` | 0 | 0.688 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/ninth` | 0 | 0.672 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/eleventh-collect` | 0 | 1.031 |
| `docker exec olca-fix-verify python3 -B -c 'from pathlib import Path; import json,sys; f=Path(sys.argv[1]); runs=[r.parent for r in f.glob('"'"'**/coding-runs/*/result.json'"'"') if json.loads(r.read_text()).get('"'"'selfCheckMode'"'"')=='"'"'diagnose'"'"']; a=[q.parent for r in runs for q in r.glob('"'"'attempt-*/analysis-prompt.txt'"'"')]; print(f.name,len(runs),len(a),sum((q/'"'"'analysis.txt'"'"').is_file() for q in a),sum((q/'"'"'analysis-error.txt'"'"').is_file() for q in a),sum(not any((q/n).is_file() for n in ['"'"'analysis.txt'"'"','"'"'analysis-error.txt'"'"']) for q in a))' /workspace/experiments/twelfth` | 0 | 0.469 |
| `docker exec olca-fix-verify sh -c 'find /workspace/experiments -path /workspace/experiments/audit-stage1 -prune -o -type f -print \| wc -l'` | 0 | 0.984 |
| `docker exec olca-fix-verify sh -c 'find /workspace/experiments -path /workspace/experiments/audit-stage1 -prune -o -type f -newermt '"'"'2026-12-09'"'"' -print \| wc -l'` | 0 | 1.219 |
| `docker exec olca-fix-verify sh -c 'find /workspace/experiments -path /workspace/experiments/audit-stage1 -prune -o -type f -printf '"'"'%T@ %p\n'"'"' \| sort -nr \| head -1'` | 0 | 1.422 |
| `docker exec olca-fix-verify sh -c 'find /workspace/experiments -name analysis-prompt.txt \| head -5'` | 0 | 0.969 |
| `docker exec olca-fix-verify ls /workspace/experiments` | 0 | 0.406 |

## 추가 대조 · 11차 수집 백업

노트북 호스트의 `/home/mycom/work/olca-trace-47827e5/archive/`에서 배치 1~4는 `batch1-4.tgz`, 배치 5~6은 `batch5-6.tgz`를 읽었다. 각 배치의 conditions.json과 runs.jsonl로 재집계하고, 같은 백업의 summary.md와 비교했다.

예상 목록 출처: 예상 실행 목록이 기록되기 전의 폴더 — 마지막으로 실행한 명령의 조건으로 추정(여러 번 나눠 돌렸다면 앞선 명령의 조합은 '계획 밖'으로 나옵니다).

| 배치 | 예상 | 계획 내 완료 | 계획 내 제외 | 누락 | 계획 밖 | 비교한 조건 행 | 불일치 행 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 132 | 132 | 0 | 0 | 0 | 18 | 0 |
| 2 | 144 | 144 | 0 | 0 | 0 | 18 | 0 |
| 3 | 144 | 144 | 0 | 0 | 0 | 18 | 0 |
| 4 | 144 | 144 | 0 | 0 | 0 | 18 | 0 |
| 5 | 360 | 360 | 0 | 0 | 0 | 18 | 0 |
| 6 | 144 | 144 | 0 | 0 | 0 | 18 | 0 |
| 합계 | 1068 | 1068 | 0 | 0 | 0 | 108 | 0 |

조건 행은 모델·근거·범위(전체, Java, Python)로 대응시켰다. 1차 통과와 최종 통과의 분자·분모, 수정으로 통과한 건수를 비교했다. 조건이 한쪽에만 있는 행도 불일치에 포함했다.

차이가 있는 조건 행: 없음.

### 최종 caseId 집합

재집계 report.json의 6번째 배치에서 유지된 ID와 추가된 ID의 합집합을 백업의 `experiments/eleventh-collect/data-check-2/cases.jsonl`과 대조했다.

| 재집계 고유 ID | 백업 행 | 백업 고유 ID | 공통 ID | 재집계에만 있음 | 백업에만 있음 |
|---:|---:|---:|---:|---|---|
| 44 | 44 | 44 | 44 | 없음 | 없음 |

## Claude의 해석

2026-12-10에 덧붙였습니다. 위 본문은 Codex가 쓴 그대로입니다.

### 무엇이 재집계이고 무엇이 재실행인가

| 대상 | 성격 | 읽는 법 |
|---|---|---|
| 12차 정정표 | 원본 615개 응답을 다시 센 것 | 원본과 같은 자료. 정정 수치로 쓸 수 있음 |
| 11차 수집 배치 1~6 | 백업의 원본 기록을 다시 센 것 | 1,068회 모두 대조됨. 조건 행 108개 불일치 0 |
| 7·8·9차 (`experiments/rerun-2026-12-10/`) | **새로 돌린 실행** | 원본의 재집계가 아님. Ollama가 0.23.2 → 0.40.21로 달라져 원본 수치를 확인하거나 대체하지 못함 |

7·8·9차 원본 폴더에는 `runs.jsonl`이 없어 재집계가 불가능했고, Codex는 같은 커밋·같은 모델 digest로 다시 돌렸습니다. 1단계 지시는 "새 모델 호출 없음"이었으므로 이 재실행은 1단계 범위 밖의 추가 자료입니다. 원본 보고서의 수치는 그대로 두고, 아래는 별개의 관측으로 적습니다.

### 12차: 과제당 한 쌍으로 다시 센 결과

| 모델 | 기존 60쌍 (통과만 맞힘 : 틀린 값만 맞힘) | 과제당 한 쌍, 42쌍 | 둘 다 맞힘 | 둘 다 틀림 |
|---|---|---|---:|---:|
| qwen2.5 | 25 : 8 | 20 : 6 | 14 | 2 |
| qwen2.5:3b | 26 : 10 | 18 : 6 | 6 | 12 |
| llama3.2:3b | 25 : 12 | 17 : 8 | 3 | 14 |

- 기존 표는 통과 본문 문항 42개 중 18개를 두 번씩 썼습니다. 새 표는 문항을 한 번씩만 씁니다.
- 방향은 세 모델 모두 같습니다(통과한 본문 쪽을 더 자주 맞힘). 다만 42쌍은 24개 문제에서 나왔고 그중 18개 문제는 Java·Python 두 쌍이 같은 알고리즘이라, 독립 표본은 42보다 적습니다. p값은 내지 않았습니다.
- 이 차이가 "틀린 코드를 못 따라간다"인지 "코드 대신 의도를 답한다"인지는 여전히 가를 수 없습니다(판단표 2번 그대로).
- 검토 목록 11건 중 9건은 형식 때문에 분류가 밀린 응답으로 보입니다: `반환 값`·`返回值`·`result:` 표지로 실제값을 적은 6건, 마침표나 대괄호가 붙어 기대값이 "그 밖"으로 간 3건. 나머지 2건과 느슨한 규칙으로도 읽지 못한 15건은 원문을 봐야 합니다. 11건은 615개 중 일부일 뿐이고, 이것으로 분류 오차 전체의 크기를 말할 수는 없습니다.

### 7·8·9차 재실행에서 보이는 것

1차 통과부터 원본과 다릅니다.

| 모델 | 원본 1차 통과 (0.23.2) | 재실행 1차 통과 (0.40.21) |
|---|---:|---:|
| qwen2.5 | 39 | 41 |
| qwen2.5:3b | 22 | 28 |
| llama3.2:3b | 19 | 25 |
| gemma2:2b | 25 | 26 |

모델 digest, 온도 0, 시드, 실행기 커밋이 같은데 1차 답안이 달라졌으므로, 남은 차이는 Ollama 버전(과 그에 딸린 추론 경로)입니다. **같은 digest라도 Ollama 버전이 다르면 다른 실험**으로 봐야 하고, 1단계에서 이어 돌리기를 버전 불일치 시 중단하게 한 근거가 됩니다.

재실행 안에서의 조건 비교(같은 과제끼리, 최종 통과 기준):

| 비교 | 앞쪽만 통과 | 뒤쪽만 통과 | 모델별 |
|---|---:|---:|---|
| 9차: 자체 검증 대 재시도 3회 | 3 | 4 | qwen2.5:3b 3:0, llama3.2:3b 0:3, qwen2.5 0:1, gemma2:2b 0:0 |
| 9차: 재시도 3회 대 기존 흐름 | 1 | 0 | llama3.2:3b 1:0 |
| 8차: 진단 대 기존 흐름 | 2 | 4 | qwen2.5:3b 2:0, llama3.2:3b 0:4 |
| 7차: 진단 대 기존 흐름 (qwen2.5) | 2 | 0 | |

- 원본 9차의 "자체 검증 9 : 재시도 3회 3"은 재실행에서 3 : 4입니다. 방향이 모델마다 반대입니다(qwen2.5:3b는 자체 검증 쪽, llama3.2:3b는 재시도 쪽).
- 원본에서 자체 검증으로 가장 크게 오른 llama3.2:3b(24 → 30)는 재실행에서 오히려 낮습니다(기존 흐름 34, 자체 검증 32, 진단 30).
- gemma2:2b는 어느 흐름에서도 한 건도 고치지 못했습니다(원본과 같음).
- 따라서 "자체 검증이 재시도보다 낫다"는 이 과제 50개와 한 번의 실행으로는 지지되지 않습니다. 원본의 9:3도, 재실행의 3:4도 Ollama 버전 하나 바뀌는 것만으로 뒤집히는 크기입니다. 흐름 간 차이를 말하려면 같은 조건을 두 번 돌린 차이(A/A)가 먼저 있어야 합니다.

읽을 때 주의할 점:

- 기존 흐름은 막힌 연산을 쓰면 바로 규칙 위반으로 끝납니다(llama3.2:3b 6건, qwen2.5:3b 4건). 자체 검증 흐름은 같은 답에 피드백을 줍니다. 두 흐름의 통과 수 차이에는 이 규칙 차이가 섞여 있습니다.
- qwen2.5:3b의 자체 검증(basic)은 8차 커밋에서 31, 9차 커밋에서 33입니다. 9차 커밋이 "같은 본문을 받아도 멈추지 않게" 바꾼 것이므로 실행기 변경의 효과이지 흔들림이 아닙니다.
- 재실행은 당시 커밋으로 돌려서 1단계에서 추가한 기록(응답 종료 사유, 실제 흐름, 분석 실패 사유)이 없습니다. 진단 조건이 실제로 분석을 거쳤는지는 이번에도 확인되지 않았습니다.

### 확인하지 못한 것

| 항목 | 상태 | 이유 |
|---|---|---|
| 7·8·9차 원본의 분모와 digest | 확인 불가 | 원본 폴더에 `runs.jsonl`, `conditions.json`이 없음 |
| 10차 평가가 해당 어댑터로 돌았는지 | 확인 불가 | 학습 폴더와 평가 기록을 찾지 못함 |
| 진단 조건의 분석 전달 여부 | 확인 불가 | 진단 실행 255회에 `analysis-prompt.txt`가 0개. 보관본에 시도별 파일이 빠졌는지, 분석이 없었는지 구분되지 않음. `model-requests.json`의 `analysis-N` 요청 수로 다시 셀 수 있음 |
| 응답 잘림 | 확인 불가 | 과거 기록과 재실행 모두 종료 사유를 남기지 않는 커밋 |
