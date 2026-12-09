# OLCA 10차 LoRA 측정·비교·재현 확인

시험 커밋 `f2b2dd33e9b46b5a25d48191bbbe73fdd1f30baf`에서 150회 측정을 마쳤습니다. 학습 전 최종 통과 35/50, 학습 후 34/50. 기반 모델 재측정 상태 일치 50/50.

## 0. 이전 측정 셸과 현장 확인

Windows PowerShell에서 Docker Desktop의 Linux 컨테이너 `olca-fix-verify`로 진입해 Ubuntu 22.04.5 LTS의 Bash에서 실행했습니다. 8·9차는 실행 명령, 1차는 당시 보고서의 Linux 컨테이너 기록을 확인했습니다. 1~7차 각각의 셸 호출 원문까지 모두 확인한 것은 아닙니다. 6차 실험 도구는 run-fix-pairs.py였습니다.

`bash -c "echo ok"`

~~~text
ok
~~~

`docker version`

~~~text
Client: Docker Engine - Community
 Version:           29.10.1
 API version:       1.54 (downgraded from 1.57)
 Go version:        go1.27.4
 Git commit:        c48360f
 Built:             Tue Nov 24 19:47:54 2026
 OS/Arch:           linux/amd64
 Context:           default

Server: Docker Desktop 4.74.0 (227015)
 Engine:
  Version:          29.4.3
  API version:      1.54 (minimum version 1.40)
  Go version:       go1.26.2
  Git commit:       56be731
  Built:            Wed May  6 17:07:37 2026
  OS/Arch:          linux/amd64
  Experimental:     false
 containerd:
  Version:          v2.2.3
  GitCommit:        77c84241c7cbdd9b4eca2591793e3d4f4317c590
 runc:
  Version:          1.3.5
  GitCommit:        v1.3.5-0-g488fc13e
 docker-init:
  Version:          0.19.0
  GitCommit:        de40ad0
~~~

`java -version`

~~~text
openjdk version "21.0.13.1" 2026-11-17 LTS
OpenJDK Runtime Environment Temurin-21.0.13.1+2 (build 21.0.13.1+2-LTS)
OpenJDK 64-Bit Server VM Temurin-21.0.13.1+2 (build 21.0.13.1+2-LTS, mixed mode, sharing)
~~~

Windows의 `wsl -l -v`

~~~text
  NAME              STATE           VERSION
* docker-desktop    Running         2
~~~

## 1. 기존 LoRA로 Windows 서버 시작

기존 학습의 어댑터 경로를 직접 지정했습니다. data와 종전 eval-base 기록은 측정 컨테이너에 복사했습니다. 아래는 PowerShell 명령입니다.

~~~text
& "D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe" -B -X utf8 -u scripts/finetune/serve-hf.py --base-model Qwen/Qwen2.5-3B-Instruct --host 0.0.0.0 --port 11500 "--adapter" "lora-fold0=C:\Users\user\.codex\visualizations\2026\12\06\01a24b07-61f6-7901-bab4-a00dc66b1bcf\OLCA-lora-tenth\experiments\finetune\fold-0\adapter" "--adapter" "lora-fold1=C:\Users\user\.codex\visualizations\2026\12\06\01a24b07-61f6-7901-bab4-a00dc66b1bcf\OLCA-lora-tenth\experiments\finetune\fold-1\adapter" "--adapter" "lora-fold2=C:\Users\user\.codex\visualizations\2026\12\06\01a24b07-61f6-7901-bab4-a00dc66b1bcf\OLCA-lora-tenth\experiments\finetune\fold-2\adapter" "--adapter" "lora-fold3=C:\Users\user\.codex\visualizations\2026\12\06\01a24b07-61f6-7901-bab4-a00dc66b1bcf\OLCA-lora-tenth\experiments\finetune\fold-3\adapter" "--adapter" "lora-fold4=C:\Users\user\.codex\visualizations\2026\12\06\01a24b07-61f6-7901-bab4-a00dc66b1bcf\OLCA-lora-tenth\experiments\finetune\fold-4\adapter"
~~~

~~~text
{"url": "http://0.0.0.0:11500", "models": ["base", "lora-fold0", "lora-fold1", "lora-fold2", "lora-fold3", "lora-fold4"]}
~~~

## 2. 컨테이너에서 서버 연결 확인

~~~text
curl -sS --fail --max-time 15 http://host.docker.internal:11500/api/tags
~~~

~~~text
{"models": [{"name": "base", "model": "base", "digest": "465086700efe638a6e76ad6c66fb431b8a8d06369f3a92c52f320ed8b2696e9a"}, {"name": "lora-fold0", "model": "lora-fold0", "digest": "4dadfac9361c5e70728f599d31e12194f3bea451155a4922ec794f14164bd256"}, {"name": "lora-fold1", "model": "lora-fold1", "digest": "fbf7e887d4f275f12302a473679ab64a84c90c5a27d298f0737e06680a4cdee6"}, {"name": "lora-fold2", "model": "lora-fold2", "digest": "9ca77e2a7f2877edcfaaa68bda2fc5a11ce0b8870a97b4ac954f7940c180798a"}, {"name": "lora-fold3", "model": "lora-fold3", "digest": "a1c17d84d84a7dd8f198d5b8fb93d1735da671b426a083443a057fd4c75aba19"}, {"name": "lora-fold4", "model": "lora-fold4", "digest": "88b5236d170afde36248c990395ea9529b1d0eaa7c808a8f1ce38ebec1f5f8dc"}]}
~~~

## 3~6. 측정·비교 명령과 경과 시간

시드 42, 온도 0, 근거 off, 자체 검증 off, Docker 판정. 기존 eval-base는 커밋이 달라 거절되어 eval-base-2에서 측정했습니다.

### eval-base

~~~text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models base --evidence off --out experiments/finetune/eval-base
~~~

종료 코드 1, 0.10초.

~~~text
이 폴더의 이전 실행과 조건이 다릅니다(commit). 짝 비교가 섞이지 않게 다른 --out 폴더를 쓰세요.
~~~

### eval-base-2

~~~text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models base --evidence off --out experiments/finetune/eval-base-2
~~~

종료 코드 0, 860.19초.

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 근거 없음 | 전체 | 34/50 (68%) | 35/50 (70%) | 35/49 (71%) | 1 | 10 | 5 | 1 | 4 | 0 | 0 | 0 |
| base | 근거 없음 | java | 19/25 (76%) | 19/25 (76%) | 19/25 (76%) | 0 | 4 | 2 | 0 | 2 | 0 | 0 | 0 |
| base | 근거 없음 | python | 15/25 (60%) | 16/25 (64%) | 16/24 (67%) | 1 | 6 | 3 | 1 | 2 | 0 | 0 | 0 |

### eval-fold-0

~~~text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models lora-fold0 --tasks java-count-greater,java-evens-first,java-has-pair-sum,java-local-peaks,java-longest-run,python-count-greater,python-evens-first,python-has-pair-sum,python-local-peaks,python-longest-run --evidence off --out experiments/finetune/eval-fold-0
~~~

종료 코드 0, 234.84초.

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lora-fold0 | 근거 없음 | 전체 | 7/10 (70%) | 7/10 (70%) | 7/10 (70%) | 0 | 3 | 2 | 0 | 0 | 1 | 0 | 0 |
| lora-fold0 | 근거 없음 | java | 3/5 (60%) | 3/5 (60%) | 3/5 (60%) | 0 | 2 | 1 | 0 | 0 | 1 | 0 | 0 |
| lora-fold0 | 근거 없음 | python | 4/5 (80%) | 4/5 (80%) | 4/5 (80%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |

### eval-fold-1

~~~text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models lora-fold1 --tasks java-is-palindrome,java-majority-value,java-rotate-left,java-smallest-missing-positive,java-swap-pairs,python-is-palindrome,python-majority-value,python-rotate-left,python-smallest-missing-positive,python-swap-pairs --evidence off --out experiments/finetune/eval-fold-1
~~~

종료 코드 0, 247.04초.

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lora-fold1 | 근거 없음 | 전체 | 4/10 (40%) | 5/10 (50%) | 5/10 (50%) | 1 | 5 | 1 | 0 | 0 | 1 | 0 | 0 |
| lora-fold1 | 근거 없음 | java | 3/5 (60%) | 3/5 (60%) | 3/5 (60%) | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| lora-fold1 | 근거 없음 | python | 1/5 (20%) | 2/5 (40%) | 2/5 (40%) | 1 | 3 | 1 | 0 | 0 | 1 | 0 | 0 |

### eval-fold-2

~~~text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models lora-fold2 --tasks java-chunk-sums,java-count-distinct,java-max-adjacent-diff,java-second-largest,java-unique-only,python-chunk-sums,python-count-distinct,python-max-adjacent-diff,python-second-largest,python-unique-only --evidence off --out experiments/finetune/eval-fold-2
~~~

종료 코드 0, 225.75초.

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lora-fold2 | 근거 없음 | 전체 | 4/10 (40%) | 6/10 (60%) | 6/10 (60%) | 2 | 3 | 2 | 0 | 1 | 0 | 0 | 0 |
| lora-fold2 | 근거 없음 | java | 1/5 (20%) | 3/5 (60%) | 3/5 (60%) | 2 | 2 | 1 | 0 | 0 | 0 | 0 | 0 |
| lora-fold2 | 근거 없음 | python | 3/5 (60%) | 3/5 (60%) | 3/5 (60%) | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |

### eval-fold-3

~~~text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models lora-fold3 --tasks java-insert-position,java-most-frequent,java-remove-value,java-running-sum,java-sum-evens,python-insert-position,python-most-frequent,python-remove-value,python-running-sum,python-sum-evens --evidence off --out experiments/finetune/eval-fold-3
~~~

종료 코드 0, 230.36초.

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lora-fold3 | 근거 없음 | 전체 | 6/10 (60%) | 7/10 (70%) | 7/10 (70%) | 1 | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| lora-fold3 | 근거 없음 | java | 3/5 (60%) | 4/5 (80%) | 4/5 (80%) | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| lora-fold3 | 근거 없음 | python | 3/5 (60%) | 3/5 (60%) | 3/5 (60%) | 0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 |

### eval-fold-4

~~~text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models lora-fold4 --tasks java-collapse-runs,java-dedupe-first-occurrence,java-is-sorted,java-prefix-max,java-two-sum-indices,python-collapse-runs,python-dedupe-first-occurrence,python-is-sorted,python-prefix-max,python-two-sum-indices --evidence off --out experiments/finetune/eval-fold-4
~~~

종료 코드 0, 188.82초.

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lora-fold4 | 근거 없음 | 전체 | 8/10 (80%) | 9/10 (90%) | 9/10 (90%) | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| lora-fold4 | 근거 없음 | java | 4/5 (80%) | 4/5 (80%) | 4/5 (80%) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| lora-fold4 | 근거 없음 | python | 4/5 (80%) | 5/5 (100%) | 5/5 (100%) | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### compare

~~~text
python3 scripts/finetune/compare.py --folds experiments/finetune/data/folds.json --base experiments/finetune/eval-base-2 --tuned experiments/finetune/eval-fold-0 experiments/finetune/eval-fold-1 experiments/finetune/eval-fold-2 experiments/finetune/eval-fold-3 experiments/finetune/eval-fold-4 --out experiments/finetune/compare.md
~~~

종료 코드 0, 0.03초.

### eval-base-again

~~~text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models base --evidence off --out experiments/finetune/eval-base-again
~~~

종료 코드 0, 830.49초.

| 모델 | 근거 | 범위 | 1차 통과 | 최종 통과 | 실행된 답안 중 통과 | 수정으로 통과 | 재시도 후 실패 | 재시도에서 같은 답 | 형식 위반 | 연산 제한 위반 | 하드코딩 의심 | 근거가 들어간 실행 | 제외 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 근거 없음 | 전체 | 34/50 (68%) | 35/50 (70%) | 35/49 (71%) | 1 | 10 | 5 | 1 | 4 | 0 | 0 | 0 |
| base | 근거 없음 | java | 19/25 (76%) | 19/25 (76%) | 19/25 (76%) | 0 | 4 | 2 | 0 | 2 | 0 | 0 | 0 |
| base | 근거 없음 | python | 15/25 (60%) | 16/25 (64%) | 16/24 (67%) | 1 | 6 | 3 | 1 | 2 | 0 | 0 | 0 |

## compare.md 전문

# LoRA 학습 전후 비교

- 같은 과제·근거 조건·흐름·시드끼리 짝지었습니다. 짝 50개.
- 학습 전: `base`. 학습 후: `lora-fold<묶음>` 가운데 그 과제의 문제를 학습에서 뺀 묶음.

| 기준 | 학습 전 | 학습 후 | 학습 후에만 통과 | 학습 전에만 통과 | 부호 검정 p |
|---|---|---|---|---|---|
| 최종 통과 | 35/50 | 34/50 | 6 | 7 | 1.000 |
| 1차 통과 | 34/50 | 29/50 | 5 | 10 | 0.302 |
| 최종 통과 · java | 19/25 | 17/25 | 2 | 4 | |
| 최종 통과 · python | 16/25 | 17/25 | 4 | 3 | |

## 결과가 달라진 짝 (19개)

| 과제 | 근거 | 흐름 | 시드 | 학습 전 | 학습 후 | 학습 후 모델 |
|---|---|---|---|---|---|---|
| java-chunk-sums | 없음 | 기존 | 42 | 1차 통과 | 수정 후 통과 | lora-fold2 |
| java-count-greater | 없음 | 기존 | 42 | 실패 | 1차 통과 | lora-fold0 |
| java-evens-first | 없음 | 기존 | 42 | 1차 통과 | 실패 | lora-fold0 |
| java-longest-run | 없음 | 기존 | 42 | 1차 통과 | 실패 | lora-fold0 |
| java-most-frequent | 없음 | 기존 | 42 | 규칙 위반 | 수정 후 통과 | lora-fold3 |
| java-rotate-left | 없음 | 기존 | 42 | 규칙 위반 | 실패 | lora-fold1 |
| java-second-largest | 없음 | 기존 | 42 | 1차 통과 | 수정 후 통과 | lora-fold2 |
| java-smallest-missing-positive | 없음 | 기존 | 42 | 1차 통과 | 실패 | lora-fold1 |
| java-unique-only | 없음 | 기존 | 42 | 1차 통과 | 실패 | lora-fold2 |
| python-collapse-runs | 없음 | 기존 | 42 | 실패 | 1차 통과 | lora-fold4 |
| python-has-pair-sum | 없음 | 기존 | 42 | 규칙 위반 | 1차 통과 | lora-fold0 |
| python-insert-position | 없음 | 기존 | 42 | 1차 통과 | 실패 | lora-fold3 |
| python-local-peaks | 없음 | 기존 | 42 | 수정 후 통과 | 1차 통과 | lora-fold0 |
| python-majority-value | 없음 | 기존 | 42 | 1차 통과 | 실패 | lora-fold1 |
| python-most-frequent | 없음 | 기존 | 42 | 규칙 위반 | 실패 | lora-fold3 |
| python-prefix-max | 없음 | 기존 | 42 | 1차 통과 | 수정 후 통과 | lora-fold4 |
| python-smallest-missing-positive | 없음 | 기존 | 42 | 1차 통과 | 실패 | lora-fold1 |
| python-swap-pairs | 없음 | 기존 | 42 | 실패 | 수정 후 통과 | lora-fold1 |
| python-two-sum-indices | 없음 | 기존 | 42 | 실패 | 1차 통과 | lora-fold4 |

## 과제별 재현 확인

과제 ID로 매칭해 eval-base-2와 eval-base-again의 최종 status를 대조했습니다. 일치 50/50. 다른 과제 없음.

## 판정 Docker 이미지 ID

각 폴더의 runs.jsonl에서 judgeImages를 추출한 전체 목록입니다.

### eval-base-2 (48개)

~~~text
sha256:08d049e5b213af6e787e096f7e66ad6f4abdd5645c460233a6c6a4cb0120e702
sha256:09f485237a9ab6d6610ee06e34d36073fbe83f9c1ffb687326cc05ba3dc29469
sha256:0f2c966c6b827027526bd3b721277b82e68d5b125252c376d1b5898375dc9610
sha256:226e73419224bf4eec5c0b8983916f35187bf68fc5d25d7a9bc335f5423c3978
sha256:3074abfb67dd4419c690b1032c09135fcb4267d3d8e2e14050c2c12a850873a9
sha256:4b8c87a1757f3f2915276ac4912096c665a4a26c59773ec9237c687a66305e07
sha256:4d4ad1e6cf857de2a37319a2b077f6bac7a5db386876ee23fec07ca3de972857
sha256:52a72e2b6f85546308adf6f70534ef4ebbb071203d6ecf1d0d0ec164799ef38e
sha256:52c85396bb1dd1156bfa1046eeb1bd40f80a73f75ac8ce32cf49710bb45e8de2
sha256:58b9fc35c07eea6690f72f4e3a99b3b134c1ed574ec72a2c037189238f346cb0
sha256:59806ed749d3da2766ad785a677edb609d9e328ba8462f7d002952a1131e13c5
sha256:5a411e764188b719d28814151303bbc33e61e5fa6dce3eff6d73e45ef3d005c5
sha256:6254a787d36457198c58e38676d08f61ef7107ab335d8f5c1a76731541edd418
sha256:6290b346daff40a94fa61c6a5c1b88fed528ee08d9ea38d1439240df24623bff
sha256:675ebcd1a9183914b0bd60b826022ba4bbcf5ac237aef2753cd4390afa7acdd4
sha256:6c73cc00d073ca3aa7e28b1c847c9e5828e97137cf6f27ce4c4bd4e0118cb1bd
sha256:726d5c676502a076b0cdfc03243501ccb6914eb64bec38bef50a64b00357d585
sha256:748d53bf8e225cec5c8346bcbe7b9af7994d251a197afa82fb0e85296d3eafa2
sha256:790158bbe06848cfc7684550a7dc312711a39d21b2e4415435118a50b15c545b
sha256:7954031c852bec906a0890a73b7c69ef4ac9e4860dac8e2598206120e250e4bb
sha256:7cda461f6b7745a7799ea9a469158aebb1f3797728a588d99467a822310891a0
sha256:7de20c38f0e674f79ad928d93681b9488cd3887319ffe07127c1a38ea0cd89e0
sha256:808704c029b6068d01de00687ae54428f38de9776a91e7f9d12f7ac774ec5912
sha256:8377c287ef73a1e153f0ab495dc54795bd783d4f76b5addd8b9cb8b691cdbbdc
sha256:8a715dcb8ee26cd2320bba44aba09e48a0f2549452fc96315fd4d39ea4e4ae65
sha256:8ab3233666294f8353109b3758eb59314d4326ba76be733c9a33da4d13045f33
sha256:8c42a8256e05f0c172369d8dd2c4d37dd826cd4be9067a4569de4e1ffc5d1076
sha256:919e8229c7fe1b6d7c218294af918ff654fcfa30c6b0d8ed6a6f3a21a96e189b
sha256:984388fe3a22fdd1d3914d0ea5bfa5e0d915c5ae448b4579dabd450a58d587e9
sha256:9cc215544093a33f83687de0d8f51b36c078b997415b3125d5bcfc286671c07b
sha256:a0d85a59e9d3155ec808d81c29d9e94813c7c5c485619bd4dba6769615b38e15
sha256:aa3ee9436e0c04114c9f853b4cc11def24dae30fb50d5e0f23d18f1c6f983d60
sha256:ae425cd8c82522375a3770496501406986d3660fb10f9691a20633e9ce2b88ab
sha256:b1381a5776206c65b915163819037d29a25fc6b38d53b07a7109dc226c1d98c0
sha256:b1510c67b02d2c628684667f3f4598ba0d14ce07722f12ed10b1fa15cb372915
sha256:b8d1832873cfe267d4921ce83419547776a6db788a51307d600f8b3882dd2b05
sha256:bba9cedc440e3f79dc6168ee7fd9274c9f446c5a2a45fe4266f9684989b41ad2
sha256:bceb83220a267102ec67e34d2bd94df44d6f44f5d3ad3e9c24f6eb066a692dc0
sha256:bec6c4d9040026d323595efff1a46fe55245d66755fcba7d11d66c631a84a28f
sha256:c31ad121f08ad70ef51cfb6adeb6780edeebe6d29258538981d2223e590cc64f
sha256:c39d629ea7635a24639d5a5f590f5c3a4ebcc0c07fcc60d85cfc78a7cc05613c
sha256:c9c904b56071dc2718df32ce91105fb462a856f7271812b9b1266fe9c2f72380
sha256:d1609b8de37181b15c981a9c01e2fda7a79f6d64f10ef41ca9f43a061bef1e03
sha256:d560aaee33db44ea10f8bba9ca811dc6166170906350286fe12cd0a85cfa05a5
sha256:e60c70d1f84dd57fbbe2ee26e23383a5a5ba51d0c109939a0724f8ed6066e1d5
sha256:ec1c5b1af609cbcd13101124b8ed78a4e2da55640602d66994d393318b23d692
sha256:f976c333dfd499d4fc673425b2daf58b0ac8fb1bfd905fd7053eca9bdf3723b3
sha256:fe62f268604b9005a5f504f1094c462a44990defa2ba45385c4005a10e4b98e0
~~~

### eval-fold-0 (10개)

~~~text
sha256:08cc3c45e40c465e65ad1234f72fe29159ec5ac836d090c449b5bfa573a7ac52
sha256:1d31ad50809e097a4d38efc9a64d103fa7472fc5cfc511c4bf8902991d14351a
sha256:382b6c5b9853193ba54cc5459933f82d6ff7207512ebcc212f42f8deaa3519a0
sha256:3a136bbb5cc56ad1ed9e42275ad198d677277baf5e87cd39cb1618d810cefc84
sha256:5888e19c36e24a7ba06686bf80340db65b178fe7e02b7452a825969b46544cb6
sha256:6c7e7d9b2a2b8df9265dde97fb120c1b9a60a0d19b5372478e5e2bd1f08215a4
sha256:ceb9dca510456272b7e92b38d212a6a4803aadbbf275977b54672412d0f51f9f
sha256:d6fa0d10329f5a2163cef41ed892af422e90dd8d92869d55d663f06a446d6e24
sha256:f00d3c30812e0f924e3509544abb4af32f440b27020d50a9b885f20ef04109a3
sha256:f95fb00628b50f9ebffd641b0bac27b89b966b01f0567e6fc701cda7ff669f40
~~~

### eval-fold-1 (10개)

~~~text
sha256:363deb32c22322562db999d3f8567ebe31a2a87772406a8790b140cd16819c88
sha256:3e32213b2219f357a4299c98a32110fc7b1f753315281e7eee4705cf5e149133
sha256:5730f5b0957e7f4bb856c22aefbe545caf7d65bcbdc1b4e7a47367868abf2c0f
sha256:5acad62e950e321de0017b991ec8542317d3ad2b79d9be952f26b34fd5863a1f
sha256:7a055b455010fe3bd63b9022ddef55922100eec1773c3c76b8ddbc761ffe2ee5
sha256:7b311dfdba1242501cca8ccf2cfadfe95ab6e7c5c16ada3000e82442aef53bf1
sha256:aa7ef7ab80486bf4f96a7217d5ec010b623ceb4835d8c99bf030a5799022beaa
sha256:c8e00bd3b2001a1f33f94b808452402f2dbbc5fbf7f00b6d9c5f5b6f24094b2a
sha256:d9c6e3a80f9a7b7b4a3c572887db5e819035e6475caed551b2f577f05caa0479
sha256:eb62fd5c0c2b5779762fa7defd969756c188a003fc6a5ed43b652ed3abac0b94
~~~

### eval-fold-2 (10개)

~~~text
sha256:376c0fd3f92b1fb0f2e29afb11175f286be1b1ccd5a28bb296bdd8e3b35817af
sha256:8d3f18193ff9d9ec5455afa2511fbc8a3d28c7d0af0ce36aff8f16afef6593c7
sha256:8f89c82a1663a325b12b1a93af0b9667789dc73014ab612aeebe7a24758c643d
sha256:a00d1d57468edf72b6176b9e6c7a8927346a5093f4883e6f71569c09b160cffb
sha256:c5de2a770b89dbda1082874f8f2aa38b081c022f1799b198d9966162a8582709
sha256:dbe04bb03bc779bc35e08765c0943fe684c1c67ca2f471e6b00bda318be12aa6
sha256:dd9f6f90a7692ec62fe879b44333a4c7b698891c8a7cfc482748d6aff6288f3f
sha256:de096b5023f2c2d5bb298df2be353a3e18310b89c4a113b2960cea4d51ab9315
sha256:efcc0dd4f517903b5bf9803515b8b6a4ee066c5effdb4a293ac3ed288efd885e
sha256:f48539cab1a01552ea1fca98805f0c0853aa38efe4809599f5e536c04e9b7d50
~~~

### eval-fold-3 (10개)

~~~text
sha256:14b283ea40b425295fa4522e15a8ba455a21c1528eb14df4a860310279fa9c86
sha256:30ef7ebf46e4b4fce3edb6ff746e20882957d6848e3fa63133c610a245ece720
sha256:45146b8adbeba052f805d68c1aaba711cce4a5f25022861a13c84abc50562fdd
sha256:4a3d37678667e4f5d3c8ba67fe6a19e359794273f71984fd033eed74de825eb4
sha256:684e435595feddd2a29e788ca0c00632e8f2e702e79440daee136e68e730dbf5
sha256:928a46eb3e61b86d377cf585aa8624fcfc76d0e345250351f67b462f8b368433
sha256:b21e1ce775dcc94ee722d25b4a8544bd1c7249794a909f3782717fadf721f648
sha256:bc09d00687ac31a83357eb216630351c1a2e965c1e78cc450fb2e12f592dfc62
sha256:c1dd60df018363f0da10d5d8f57ac741fdfccdcd018598b5278c8eedcce47f73
sha256:fd2eb11471d3d6f093a3671eee9700072068c6f09e36fd8aa2ddfe51d3da05e2
~~~

### eval-fold-4 (10개)

~~~text
sha256:1ae5d5a5a90584ec2e5b1c425dd9b569fc8a8bf0a673b6641dc8b4b97a9e9290
sha256:1dd9e00598d34896fa5d1c326494b2e714ddbbceac3a0f39d35ee927864473aa
sha256:23f732915dbf87e66746b1f2e3577035b9352747c2a05b65c3f2cccf26cd4ebb
sha256:317ca33f8c33b4f9d89e293c869517ce4cde7db23379ac88ce2e387beefb76eb
sha256:580331ba0c9c1f09f027add2a4ef1a93b30b21b6503984ce1c64efd141fc48cf
sha256:65e6c3b96424d493c77b95d2bb47f308e89d02a0622991f88327e96f58b3f27f
sha256:8c8d2bfae8ab1f5c5746f66b2563d80a3f54b79a649f66ff10663f91c41e76fc
sha256:b196880ed33cc56b8dcacdd5bea766d8794d0c95b7daad882463de161951e7cf
sha256:e57b04d20a59e8af1dc8b85312da08583e35a42ff2e7c027de5e421d91e8451a
sha256:f44a7f9dc999ec11b8231aedcb095d091b08a9492b6671c71c667095a00b7a51
~~~

### eval-base-again (48개)

~~~text
sha256:09b33a7c6af0fb881da6c9574481c7313857382504a89672e33cff472b6a02e5
sha256:0bb3d268d5a933a157592a405812a99c7856c5e099c1cdc3745702ed4132a596
sha256:0bf4d87d711643dd282acf9ddd36721fcb226f0f20eea962d006753a7903c229
sha256:10864d049b617b4eddbdda227c77c7c65ecc62c7375acfe20fb0dd3826d650f3
sha256:1a80286784bd32cb211d9f1010bf7a9bbbf9d8d5e44b54384987a3f0214fe016
sha256:1cd0494efc441474bb9e1530cfd4ce01819212447bd367d5cc34bb48d06e89c9
sha256:20eb154ba7cfc50c207312dadb6777ba836c537a3ad4e3305b5a3a35f4d9138b
sha256:241bbd72c97cd5265c64b817564c89df68edf96be57cf94e903aa572d8c17520
sha256:273a3932ecc127f7b9bf51905c1db4910bf2b97deb987d64b853a4020603462d
sha256:2e0a078e215fdbba7fd65d3ab4e86298ccfc0efc1de21872c63fa0348c0b40ca
sha256:32733e39702965322d2cc302ce6ec6d0014357b0429b0835835851dfb74d466d
sha256:369784709f3bcbe89eb5d4ddaced82e7c91d1db7715e11f5f84a45a8266de0b1
sha256:39bee829cba7e6db781c0740187a930fed64ecb08f7316bdeee0da6161470420
sha256:418e7e4d2cddf064c0b0efa5d17652ad1fe6f358729d5555377ba08071407473
sha256:42fcd45457f18d314266335aaa76c01319d894c652c9e07aef14277f03ea6e0b
sha256:48274d86c1195eaaadc057fe839c9d56b84c9881547d0a38d30f324dc8e1b93f
sha256:4ef28b350d98ff45ee90560ac7703f975bc0274de0e20d5bb35e0b0f2244ae10
sha256:4f8e9e75af5de53e3f1758c2b6a1dd1da00ba16882bc7758098059ee0cb68736
sha256:69698f38c87fd97f0f283d4a86cae6a9240d4a8f3a44b0cdb445255b2035d031
sha256:6a9924cc499a2c82793be301beadd3f56430d826dfda5452b2db785c6f2305e4
sha256:7136c5785401e501f7a053dd03c9a07240b61617b5db71a241ae2a62950bb903
sha256:787ebd9d3e9559e373fa839320076a10be885990c1ddfd2bf3ee37e593193b0b
sha256:7feca8a26acf90d143853764c3bd7b987e91f2e876bd940d82b7a2657a30baee
sha256:81ab1a5a4f15ad07003b84e256227221e5e31f947b2c8c2931482ac32a9cce1f
sha256:8886329cc84c30ab37076273ae6664fc8b1f5b1a4eea99dbeb0d65370417bcd3
sha256:889b8165aafda324b5add8af19e83602eec345445fb53f07d206bfe99800972d
sha256:8a625d86ba65718621655c707dc27cac17b5bd0892fa928469c4a870fd686c2c
sha256:8fbd88c717b078571dd7cf4210299989bb7c1a586f70b694c705cadddedaf5b0
sha256:9542014f4d7b9febead5f63f85d60208d7a28367ff9b556313957be8b890c78f
sha256:969645a06a7c29d54f91c9b49e027343514e9b23a1e6abd73c054cabf76e711a
sha256:97140abd04e976e88dd38b1f07284b8eb5c67d9a44dca77339981ae44975ac6a
sha256:9fed9fbcc7f03b3d79c04618407c57c856f6383542d686471e6ab7e14aafa60a
sha256:a32b20c2784a0aa9e7e3bce7bd3735cca13df4dc208d7d8a36e0dd19c859b862
sha256:aa0e9394f713d8a340aadae76cd601e5b39ab8ece580161cd029b2f927dadd85
sha256:bfaf6b5c68e7d621d106fab92a205cd0c14935eafa130c111f459b0d4a0a174b
sha256:c5fafbbcc475a0e50016b888fc545a233e53e4650a3d00ffd83edd0ba313d023
sha256:c703fcc338abb648cb1f15214c33ee5a8e4d7b10636b85b07d436402c4173f73
sha256:c9f446d9f3de641405d70ae3124b8a635dc7c886ad4be9f001458ba5a7578e8b
sha256:cac57c2c61e207c5a61538022ef950f3bc90d82184a05b11df789aa5506904f2
sha256:cb202c47b7c57ea57da5264bf0b70244bc87143582107d595b6cba18d73bc942
sha256:ce9b83c5f3c59ad880ff51986f8387104f74457c112c7834e6afd6341ea3d729
sha256:cfb42266559182f6ff55182443ce45ebb540cc17b554488cbe7e5401f2a34368
sha256:de3a56ede3f00ba32334b6743b04ed2fcad832bfea7c6dd34ac6ebfa38ff2d49
sha256:e12dd7530533efdc6c321dde6b79dc3098afbe09829a4dec1102b0e7bcb3afbe
sha256:e428b4eebcfb81641db14251314dfd49bcdf0bf10377f4a34aa1d237d5da85d1
sha256:eb751c4a5a7d62385bde0f1cf17b884d773b983bf7e814f87352a39969177221
sha256:f11b2feb6de59765740576e3c53d9f897170d1ae19a5ff310e00ff0964294ffe
sha256:fe2c41b74cb2f5f64e0601f5dd9567706bb9d9161e441293d6f9430893d6df20
~~~

## 경고와 소요 시간

서버 표준 오류 전문

~~~text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.58s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.69s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.83s/it]
The following generation flags are not valid and may be ignored: ['temperature', 'top_p', 'top_k']. Set `TRANSFORMERS_VERBOSITY=info` for more details.
~~~

태그 조회 직전부터 재현 측정 종료까지 2817.7초. 완료한 측정에서 ENV_UNVERIFIABLE 및 RUN_ERROR 합계 0건. 측정 후 Windows 서버를 종료했습니다.

## Claude의 해석

- 통과한 본문 147개로 학습한 LoRA는 처음 보는 문제의 통과 수를 늘리지 못했습니다. 최종 통과 35 → 34, 1차 통과 34 → 29입니다.
- 1차 통과는 5개 줄었지만 갈린 15개 가운데 10 대 5라 우연으로도 나올 수 있는 차이입니다(p 0.30). "나빠졌다"고 말할 근거도, "그대로다"라고 말할 근거도 약합니다.
- 결과가 달라진 과제가 50개 중 19개입니다. 학습이 답을 바꾸기는 했지만 방향이 없었습니다.
- 기반 모델을 두 번 잰 상태가 50/50 같았습니다. 이 서버에서는 같은 요청에 같은 결과가 나오므로, 전후 차이는 실행 순서가 아니라 LoRA에서 나온 것입니다.
- 이 서버의 기반 모델(34/50 1차 통과)은 Ollama의 `qwen2.5:3b`와 양자화가 달라 이전 차수의 수치와 견주지 않습니다.

## 근거 범위 (2026-12-09 추가)

위 수치(1차 통과 34 → 29, 최종 통과 35 → 34)는 이 설정에서 관측한 값으로 그대로 둡니다. 다만 다음을 확인하지 않은 채 낸 결과입니다.

- **평가 실행과 어댑터의 대조가 없었습니다.** 당시 `compare.py`는 모델 이름의 묶음 번호만 봤습니다. 이름은 묶음 k인데 다른 묶음의 어댑터로 서버를 띄워도 가려내지 못했습니다. 이제 `--train-root`를 주면 평가 기록의 모델 digest를 그 묶음의 어댑터 파일과 대조합니다. 기존 기록에 대한 대조 결과는 `docs/experiments/2026-12-09-audit-stage1.md`의 후속 보고에 적습니다.
- **평가가 개선을 잡아낼 수 있는지 확인하지 않았습니다.** 같은 어댑터를 두 번 재는 A/A 대조는 기반 모델에 대해서만 했고(50/50 동일), 일부러 평가 과제를 학습시킨 어댑터로 통과 수가 실제로 오르는지 보는 민감도 확인은 없었습니다. "LoRA가 통과 수를 늘리지 못했다"는 이 평가 절차가 차이를 보여 줄 수 있다는 전제 위에 있습니다.
