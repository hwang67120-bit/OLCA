# 11차 A/B 학습·평가 실행 기록

시험 커밋 `e4e0a0436c4b45222216357149153968adc65735`. 1~7단계 완료.

## 환경

Windows 11 빌드 26300 AMD64, character-redraw-app Python 3.12.10. torch 2.9.1+cu128, transformers 4.57.6, peft 0.21.2, bitsandbytes 0.50.2, accelerate 1.15.0, safetensors 0.9.0rc1. 검증 대상 컨테이너 olca-fix-verify. 

## 0. 단위 테스트

```powershell
$env:PYTHONUTF8='1'
& 'D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe' -m unittest discover -s scripts/finetune -p "test_*.py"
```

종료 코드 0. 명령 경과 2.952초, unittest 기록 시간 2.277초.

```text
........................
----------------------------------------------------------------------
Ran 24 tests in 2.277s

OK
```



직전 실행은 Docker 엔진 연결 오류로 1단계 전에 중단했습니다. 복구 후 같은 커밋의 1단계부터 재개했습니다. 기존 0단계 결과를 사용했습니다.



```text
time="2026-12-08T18:07:55+09:00" level=error msg="Can't add file \\\\?\\C:\\Users\\user\\.codex\\visualizations\\2026\\12\\06\\01a24b07-61f6-7901-bab4-a00dc66b1bcf\\OLCA-e4e0a04-eleventh\\experiments\\eleventh-2\\logs\\source.bundle to tar: io: read/write on closed pipe"
time="2026-12-08T18:07:55+09:00" level=error msg="Can't close tar writer: io: read/write on closed pipe"
failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; check if the path is correct and if the daemon is running: open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
```



자료 생성·측정·비교 환경은 Linux 컨테이너 `olca-fix-verify`, 컨테이너 Python 3.10.12, Docker 클라이언트 29.10.1 / 엔진 29.4.3, OpenJDK Temurin 21.0.13.1+2-LTS. 학습·서버 환경은 Windows character-redraw-app Python입니다. Windows 학습에 `PYTHONUTF8=1`, 서버에 `-X utf8`을 사용했습니다. GPU는 NVIDIA GeForce RTX 4060 (8 GiB)입니다.

판정 기록의 Docker 이미지 ID


````text
["sha256:008dbd4e3d0bb322a1537e24598b8a0d8a59c91040fe5105c1d3a71ebde52817", "sha256:01767d929b9918b754800092a70556554f87f61522332b4c04d8511456354f18", "sha256:0314c82a52e8bf79bdf925a4c7b006b9fc7f5dd07cfd22d86175874f32eb1f84", "sha256:054b770c44723fb8f12163ed4a538f7614ab8570156da4aaae6c152ff2a7a1e0", "sha256:0907457254f8eea6752fb4e1b38a7d187d4f97c5d91f219393ade26cbd91646d", "sha256:0920f44284024ba1d086c958bc1e73abfa5b6b4e76e8eedf2250643d5e8efc82", "sha256:0ca724f78a5cfc03d8ec63a71e30fcd4912fd17c5ceb29d2930fa27ba0affc44", "sha256:0e737c24a4822519297ff7a087e2582cdc72615bf97f3da14b45506325c5eae4", "sha256:0f2b904be20a0e08a99fb7d87aa0e6e9e5866c0b77933f0b621d31409021d1b2", "sha256:0f76e946d770ae91be9f2d5237bd112bd9d7ccf5afc27f7f217a87efa1b983af", "sha256:1097f70665106481010239031870416876e8c96ae6c41212ead7ae5149d46e23", "sha256:120787176f644282d82bb1818fcf2f28d6d044f7f519e6f750233dd267f8b937", "sha256:13edd8a69760bf4c216bde365955f9149515b89f21cc486251b4dcab4e2f71e6", "sha256:1ba760cb6f1aefa0d9db6ccaee8a68b20f6de53a39949048a1af8d05dab4e267", "sha256:1ec4d585188407db56838567add6d3dcf701e2e42ef37497b7911904ab765a02", "sha256:2367649418a42acdcfc66cbc8fe52e39edcb3229b88f01447dc5b84192129d12", "sha256:23a6d423cfa9f75711603cec86af56a6edcc6be8c3e17a7cb60a0f4e5d64e0b1", "sha256:2935b8d4c3ffae65e46cff0456349095a0049cd4e1d21bca7e3605d71cc9740c", "sha256:318a802bec3f15e40ab505bc4cc506070bcf92708996cc840ee842ea9f447291", "sha256:34efbb3b478e058992668b4ee967091c992511d906e9496a817265014b28d3ca", "sha256:3ad2a5504c33c55df22d46ba98cd8a3f2c7d152acd5ee04adf84b3c63dd1f132", "sha256:40aa1708e5993eebf5fb01b533295f4c47bac3026b9bb542d6d038e276f91370", "sha256:4271a943be48b6343283d641149dec93c94db9e83d97c9242ddf0a5e5a26bc8f", "sha256:455bdae8fa9d3e020eea703149971343c13bf94f3298f117748ca77925520197", "sha256:462f09050a2e009eca82b9de7795cf4ed06e3c5120aad0a8f7c84c6e50c875db", "sha256:48a8835a3fcab66267524d705d50eaff3bd04addcc864640c77fa0823bfa25d9", "sha256:491595d787fffccca203e81fa661a5e21018fb93cfbc89bedbd1cce791d50076", "sha256:4d85f5430f47a054f29091271f15b9bd36b742501f88621358955893555a01dc", "sha256:4d8a045ec8b0349a0ccef2e5e9ccd9048bce68dba9cd333dc9ed9ab71cacb6f2", "sha256:4e4fffdb7d5d4946ef2608dbc0108b111f280ee16fa1fadf5f4ed15a12a75755", "sha256:513228a02bb126913b286be1dd199e686379a7aada55cf56451f1f3188aa614f", "sha256:52db4a14e5a5854da346e0d6b91d6bf9b4d208a4433552072bcabc325bb15563", "sha256:55e8fbcd6f32f5365bc25ee1d31a1fc39177ee1f75109635ad4f9e0f17647c52", "sha256:568baac8023a6bdf1b0f8dcd0938866e1baf8a7cd2d475153d99e921a543589e", "sha256:5da8823fd0404f961b597b278a82194e2ab00bf255654e46809d2782ec233eb7", "sha256:6350949e4b88bcfce675d0f282fd8a5455f5361ecb7f7613e7e68f17c6927da5", "sha256:649e93c39d25cd4b0a2c76538ad5a5964a6735e593b543997e1e66762b4f0e13", "sha256:655c6347ec89b43aa087c7d1bc3fb47c9a8bd5f99c82936b5f44c1150a84e461", "sha256:6617405070ee8f1b5ffd7a54d2cf1076b44e8b20b185f100d56571fe51136657", "sha256:66dc15a791f2187b684fbf0e974d10f4e78fea6a9fb68b1a1b5b8c39b5a2b979", "sha256:677f646f39f965dc9ee60fb3e4954dfd56843a3c78691912a278506c81528e92", "sha256:6bb1fda32c0e7f1fcdd39e981d75d0fea082dea365b776aff722cd5b6d80db8b", "sha256:6bb70450d05ae08a8defa8b192372f8ab6463b34cb305d6aff43c462624908d7", "sha256:6be2be8a63c3dd86a0e72899be26a9d57b5f606d2dbe4bec0c71fd898a78daa2", "sha256:6c94de4031ce626570bedc92fc3374eaa929ec1ee2905b09e817c43cd32ab8d7", "sha256:6ed86f74c5c8f1ce54250059b29bfa4551b8ed8d4fe9321824aa7636c5828aa6", "sha256:6f2da91f92964a4e27a33aa4bf306d5cc0138756dcf166b1bac083c4c35c8d25", "sha256:7133822872d95164b5afa4aa1ccb881b19c64a4e30654ba6b3376295b4d5b014", "sha256:71ea29c8d05f0a3d97a260fec55f77bfc8e8b82cc1548995ebe697f6b1d17c04", "sha256:748a23f490b28c119b37dc8e226a4b4020b89020b9a4042b03766245cf8c047f", "sha256:76df763baa1f6df47e0c77f3b7ddbfc319967bdc4d55f9cf51d36b821fe25905", "sha256:78ed36555a01b5c32eb4378c64d888c19e98e15ce0c8e542e6fd01e75886d599", "sha256:7ce09f6295c024f6e8e8ee9d25fc24ec53d619c0b48218f9cc7c04cfe9e04b80", "sha256:7e5a7f66ba1c41f2dcdd41df057f05e41781a339a94153c3c65cef93a49686db", "sha256:7e687862bd304388dcfc0ef51ccb592d90fbb2a772654e5d139800b273f11176", "sha256:800f6e6a68c241f7e0b10649557c81f65b9ee29d10c2667ebdb855e58ca71316", "sha256:83869ddede9e427a788a08780f727a5cbe13403c76591db0199f7cd2abb241ce", "sha256:8415389d4b2b5a06787a41d336af961f12dd6ba87f2828f0e5179da464a22a92", "sha256:8eecaef53882233bd6c6e40fb742f39fd027878060f4bca1f8b9b99cd6edc372", "sha256:8ffb2d4bd038c966ca81756b2bc1684a32b6650a043ce89656ca1ea0c7a3c643", "sha256:977bfc4ee7edaf14d920c9aeceaffe1adc96f075901a9fa563d8c07f58c15226", "sha256:980ff407207313afe9212170e755fca3c3430fcb69da07a4e5ee035bbbfec3ad", "sha256:9acb81e1a8ac3d3abca43621e267f65adb98a767129ed04d19d6a1584f867d99", "sha256:9c17a88f6450b49ff60554e56ef86e3dab05e699f0620b02d62df75f9e19cf1d", "sha256:9ee47701d5fb2aab00b5a1a652167854842e51e9c9c84e20adc0586ee3d6f221", "sha256:a3c15a4a8a1dcc7841a8ac7e529aaabfae846d332ecdc32cbca47467122f067c", "sha256:a4b7238956811b5ef5a67b13bebe49ec052c0d852dae221c4bcfca1b527c14af", "sha256:a56546de8140a2fbc0e8075a9e6ec3e597e21a1b2d3c1ac0bbe4f09a005b863d", "sha256:a9d71870fd751b7c5b226eb19dab6c8c7929e25866bc9b02e10aa828a17f66e0", "sha256:abb301fe65ff01ab45508953f30824a3581c6585b07aacc345c8f8e2348447b5", "sha256:ad4d53356fda0061124ff8e3cd4e7009c7adcf0a95458385e4068e146008429a", "sha256:adc211eea4b313ea404dc415ca425ef3aa9c4227a2dc71e502f9f35481435c07", "sha256:af1de13bc8498bd46efb9f3af39c1f00629e2a92acbdf85a53b5453266e1b621", "sha256:b053fea6dbd97377486471eea7ea694cc7fe7e0a126112c210a06b34f97cdc76", "sha256:b23b051339f1bcfbee31dbd9dfa70a6d61a14b22e5718dfd0c3dee87d9e3d6e5", "sha256:bf85528d1b1fe727ce0986dcfeac505c805a8c3601ab56faf880a5649601a281", "sha256:c251611d709dbbe98cd7bbfca4765a929f103bff3659b40c2947a20e548a8c71", "sha256:c34c1943a59aa3efe58c1da80b3694d6abd6f2520c8aff540bf03096f60233d4", "sha256:c42c6aa1fce4fb94349a9a97929023919f53bb6f8ff6c38a5684eceb15dbcd2b", "sha256:c484ebca095aaec826e6d0afcd1866253af283072dbd886a4f94309f9b6bd9ea", "sha256:cc3e7c6c7757b1aae2a51f9791d51e3d6e260486a864efbfb4b9c15459cb5597", "sha256:ce36a0d2565f995cc88dda9a0eab71385c3e8ab07a9ff4718423543be66644aa", "sha256:cf46737f05756a6e32d56cb62d098da6da1fc7b764026d1a2a025efc669339db", "sha256:d1278571b43a049ef50e787938879bcdbc4fd25f38c51561b559e3492f5aed21", "sha256:d3fe52cc9306131fe06dcf93e49eb1e314bc95a88f665e7cf79de0a39cb945e0", "sha256:d4e5e043cd7077afad148246a16f038f538d7cb373ce65ace87ea55f02154a00", "sha256:de7e998928cc372cff1499c84131ef646340360e5792933c40610fbbae6b45a5", "sha256:e146a76741c382d4507a2ff070a3c6e69862823b64388eb48de0d7ac137a23a9", "sha256:e2675bb54bccb7760751d3945287607fdaa1cc8bfe97c8af270496d7c1549108", "sha256:e635c6faa66dbda07e5c01f9a39638438d5935d5ced7507a90100638a4b9da90", "sha256:e94d26ae0990725d7c00d1257460c9041ca05a5141e591db82c194402dd3e6ea", "sha256:ed8007f80eef0ba7ff30bc6b17a56e0aad1f7bd9d0001c6939e3f5f8c59ea516", "sha256:ed8e8a588073d1d960f541af2c8b6a1e731a18345c0eb5fee5da0786c12466ce", "sha256:ee39e3b7831a729dc8c5194cb93ccd2f6ac03625701168da54c83d23b316f8e2", "sha256:f2f770c0d900c2f539ca2f5bc12eb644671f07108150b56a878a46755cbb266e", "sha256:f33554a46605174968667a10b3cfecc4eae8406314cf6905222b0464f4ee492f", "sha256:f6136ab34f6307e47764eef627ad0e3a85428866e873b5ed4535704ceb6bc57d", "sha256:fb91a947bb76dcddb0e8dde0bbfc23f45197137a444f8f34a46e4782d0d9c19e", "sha256:fc500cf98beca0d7567daaabab45aac3a76af9c9e3d345dc8593a613b8dcceb2", "sha256:feac1bd5d30555a8491aa3a7db8bdafc7a34ac9ff33d7890afa96c914b9b21bb"]
````


## 1. 자료 생성


````text
python3 scripts/finetune/build-repair-dataset.py --sources experiments/first experiments/second experiments/third experiments/fourth experiments/fifth experiments/sixth experiments/seventh experiments/eighth experiments/ninth experiments/eleventh-collect/batch-1 experiments/eleventh-collect/batch-2 experiments/eleventh-collect/batch-3 experiments/eleventh-collect/batch-4 experiments/eleventh-collect/batch-5 experiments/eleventh-collect/batch-6 --out experiments/eleventh-2/data
````


종료 코드 0, 1.893초.


````text
{"cases": 44, "enough": true, "lacking": [], "out": "experiments/eleventh-2/data"}
````


두 cases.jsonl 모두 44개 사례. 생성본과 수집 당시 data-check-2의 SHA-256이 일치했습니다.


````text
7ff1e9ab895c487b0d23918fceece05b350838a86e3614a72f57542290e9d3a8
````


### data/summary.md 전문

# 11차 학습 자료: 틀린 값을 낸 답안을 고쳐 통과한 사례

- 출처: experiments/first, experiments/second, experiments/third, experiments/fourth, experiments/fifth, experiments/sixth, experiments/seventh, experiments/eighth, experiments/ninth, experiments/eleventh-collect/batch-1, experiments/eleventh-collect/batch-2, experiments/eleventh-collect/batch-3, experiments/eleventh-collect/batch-4, experiments/eleventh-collect/batch-5, experiments/eleventh-collect/batch-6
- 조건에 맞는 수정 70건에서 서로 다른 (고치기 전, 고친 뒤) 쌍을 과제당 최대 3개까지 골라 사례 44개.
- 사례가 있는 문제 18개, 과제 23개. 묶음 5개(문제 단위), 나눔 시드 1.
- 흐름별: base 21, basic 23
- 원래 답안을 낸 모델별: None 1, llama3.2:3b 29, qwen2.5 11, qwen2.5:3b 3

## 진행 여부

기준을 채웠습니다.

## 쓰지 않은 수정 (별도 집계)

- guided·diagnose 흐름(고친 기준 본문을 확정할 수 없음): 61
- 공개 사례에서 틀린 값이 없음(비공개 사례·예외·입력 변경으로만 실패): 60
- 직전 시도 기록 없음: 6
- 직전 시도가 틀린 값이 아님: COMPILE_ERROR: 41
- 직전 시도가 틀린 값이 아님: FORMAT_ERROR: 96
- 직전 시도가 틀린 값이 아님: OPERATION_BLOCKED: 21

## 묶음별

| 묶음 | 이 묶음을 평가할 때 학습에 쓰는 사례 | 그 사례의 문제 수 | 평가 과제 수 |
|---|---|---|---|
| 0 | 34 | 14 | 10 |
| 1 | 39 | 15 | 10 |
| 2 | 32 | 13 | 10 |
| 3 | 32 | 14 | 10 |
| 4 | 39 | 16 | 10 |

## 문제별

| 묶음 | 문제 | 과제별 사례 수 |
|---|---|---|
| 0 | count-greater | java 3, python 0 |
| 0 | evens-first | java 0, python 3 |
| 0 | has-pair-sum | java 2, python 0 |
| 0 | local-peaks | java 0, python 0 |
| 0 | longest-run | java 0, python 2 |
| 1 | is-palindrome | java 0, python 0 |
| 1 | majority-value | java 0, python 2 |
| 1 | rotate-left | java 0, python 0 |
| 1 | smallest-missing-positive | java 0, python 1 |
| 1 | swap-pairs | java 0, python 2 |
| 2 | chunk-sums | java 2, python 0 |
| 2 | count-distinct | java 2, python 0 |
| 2 | max-adjacent-diff | java 3, python 0 |
| 2 | second-largest | java 1, python 1 |
| 2 | unique-only | java 0, python 3 |
| 3 | insert-position | java 1, python 3 |
| 3 | most-frequent | java 2, python 3 |
| 3 | remove-value | java 1, python 1 |
| 3 | running-sum | java 0, python 1 |
| 3 | sum-evens | java 0, python 0 |
| 4 | collapse-runs | java 0, python 0 |
| 4 | dedupe-first-occurrence | java 0, python 0 |
| 4 | is-sorted | java 1, python 3 |
| 4 | prefix-max | java 0, python 1 |
| 4 | two-sum-indices | java 0, python 0 |

## 사례 출처

| 사례 | 과제 | 실행 | 고치기 전 → 고친 뒤 시도 | 흐름 | 같은 수정이 나온 실행 수 | 공개 반례 수 |
|---|---|---|---|---|---|---|
| ab2660be8a98 | java-chunk-sums | experiments/ninth / 20261207T115044Z-java-chunk-sums-31e727 | 3 → 4 | base | 1 | 1 |
| 5f8221b67be1 | java-chunk-sums | experiments/eleventh-collect/batch-3 / 20261207T180937Z-java-chunk-sums-c6a422 | 1 → 2 | base | 1 | 4 |
| 919b185fcebd | java-count-distinct | experiments/eleventh-collect/batch-5 / 20261207T200856Z-java-count-distinct-14b6c1 | 1 → 2 | base | 1 | 5 |
| f51f52b33f20 | java-count-distinct | experiments/eleventh-collect/batch-5 / 20261207T200915Z-java-count-distinct-b188a4 | 1 → 2 | basic | 1 | 5 |
| 7bb060cabd1f | java-count-greater | experiments/eleventh-collect/batch-6 / 20261207T203927Z-java-count-greater-c01cbb | 1 → 2 | basic | 1 | 2 |
| da59adb48913 | java-count-greater | experiments/eleventh-collect/batch-3 / 20261207T175151Z-java-count-greater-654d61 | 1 → 2 | base | 1 | 2 |
| 8462fec424e7 | java-count-greater | experiments/eleventh-collect/batch-1 / 20261207T165212Z-java-count-greater-6b1da8 | 3 → 4 | basic | 1 | 2 |
| d0fc945a3fc4 | java-has-pair-sum | experiments/eleventh-collect/batch-6 / 20261207T204042Z-java-has-pair-sum-f755ab | 1 → 2 | base | 2 | 1 |
| d4e75c84eaa1 | java-has-pair-sum | experiments/eighth / 20261207T082406Z-java-has-pair-sum-d1c134 | 1 → 2 | basic | 2 | 2 |
| c510083b2f69 | java-insert-position | experiments/eleventh-collect/batch-5 / 20261207T190927Z-java-insert-position-88a815 | 1 → 2 | basic | 1 | 2 |
| 0f3b6dfaa9e4 | java-is-sorted | experiments/eleventh-collect/batch-2 / 20261207T172359Z-java-is-sorted-42b41c | 1 → 2 | basic | 1 | 2 |
| 30b32f911c59 | java-max-adjacent-diff | experiments/eighth / 20261207T083036Z-java-max-adjacent-diff-ef1ed0 | 1 → 2 | base | 5 | 1 |
| b8a04237af93 | java-max-adjacent-diff | experiments/eleventh-collect/batch-4 / 20261207T184756Z-java-max-adjacent-diff-8cf5b7 | 1 → 2 | base | 1 | 1 |
| 9aae919ddccb | java-max-adjacent-diff | experiments/eleventh-collect/batch-2 / 20261207T172705Z-java-max-adjacent-diff-68977d | 1 → 2 | base | 1 | 1 |
| 54f2a752d63c | java-most-frequent | experiments/third / 20261206T161638Z-java-most-frequent-f4e5a4 | 1 → 2 | base | 3 | 3 |
| 9694223844f1 | java-most-frequent | experiments/eleventh-collect/batch-1 / 20261207T163424Z-java-most-frequent-7ab3e4 | 2 → 3 | basic | 1 | 3 |
| bc736395dd9c | java-remove-value | experiments/eleventh-collect/batch-5 / 20261207T195958Z-java-remove-value-0c4d70 | 1 → 2 | base | 2 | 4 |
| 7ab8232da06b | java-second-largest | experiments/eighth / 20261207T083957Z-java-second-largest-d04ebf | 3 → 4 | basic | 2 | 5 |
| dbbabcd0ced9 | python-evens-first | experiments/third / 20261206T162657Z-python-evens-first-cac318 | 1 → 2 | base | 3 | 3 |
| 06879c6f876a | python-evens-first | experiments/eighth / 20261207T075528Z-python-evens-first-54a7e6 | 1 → 2 | base | 3 | 1 |
| b1c6de210f16 | python-evens-first | experiments/fourth / 20261206T172640Z-python-evens-first-889f5b | 1 → 2 | base | 1 | 3 |
| 5d2f07b72c45 | python-insert-position | experiments/eleventh-collect/batch-6 / 20261207T204606Z-python-insert-position-90544d | 1 → 2 | base | 1 | 4 |
| 012f451c6e3b | python-insert-position | experiments/eleventh-collect/batch-3 / 20261207T181636Z-python-insert-position-f768ce | 1 → 2 | basic | 1 | 1 |
| 1611b946c529 | python-insert-position | experiments/eleventh-collect/batch-6 / 20261207T204619Z-python-insert-position-3b2fb4 | 1 → 2 | basic | 1 | 4 |
| 21aaa6afe388 | python-is-sorted | experiments/eleventh-collect/batch-2 / 20261207T172543Z-python-is-sorted-532164 | 1 → 2 | basic | 1 | 1 |
| 893124704c6c | python-is-sorted | experiments/eleventh-collect/batch-2 / 20261207T172517Z-python-is-sorted-31b431 | 1 → 2 | basic | 1 | 1 |
| 23a4d06abf15 | python-is-sorted | experiments/ninth / 20261207T122128Z-python-is-sorted-4e21fc | 2 → 3 | base | 1 | 1 |
| 27800e6b3313 | python-longest-run | experiments/eighth / 20261207T085949Z-python-longest-run-133cad | 1 → 2 | basic | 2 | 1 |
| edb73a541628 | python-longest-run | experiments/eleventh-collect/batch-3 / 20261207T180857Z-python-longest-run-480366 | 1 → 2 | base | 1 | 1 |
| 7ba85ba101ab | python-majority-value | experiments/eleventh-collect/batch-2 / 20261207T171303Z-python-majority-value-764d29 | 2 → 3 | basic | 1 | 2 |
| cac81ce0cbde | python-majority-value | experiments/eleventh-collect/batch-3 / 20261207T180027Z-python-majority-value-57f8a3 | 3 → 4 | basic | 1 | 1 |
| e75dbb6d32f2 | python-most-frequent | experiments/first / 20261206T140150Z-python-most-frequent-561dbc | 1 → 2 | base | 2 | 1 |
| 677d5a189458 | python-most-frequent | experiments/seventh / 20261207T070009Z-python-most-frequent-97b819 | 3 → 4 | basic | 2 | 2 |
| aacdd3f24f59 | python-most-frequent | experiments/eleventh-collect/batch-3 / 20261207T174022Z-python-most-frequent-648a48 | 2 → 3 | basic | 1 | 2 |
| 449054b10a0e | python-prefix-max | experiments/eleventh-collect/batch-5 / 20261207T195726Z-python-prefix-max-0a8850 | 3 → 4 | basic | 1 | 4 |
| d08633f7425c | python-remove-value | experiments/eleventh-collect/batch-5 / 20261207T200257Z-python-remove-value-107b56 | 1 → 2 | base | 1 | 4 |
| 6bee1d15f013 | python-running-sum | experiments/eleventh-collect/batch-5 / 20261207T200418Z-python-running-sum-3c946c | 2 → 3 | basic | 1 | 3 |
| e732f194b899 | python-second-largest | experiments/eleventh-collect/batch-5 / 20261207T201214Z-python-second-largest-8eda2f | 2 → 3 | basic | 1 | 6 |
| fd74c9b2fb5e | python-smallest-missing-positive | experiments/eleventh-collect/batch-5 / 20261207T195042Z-python-smallest-missing-positive-e0b74f | 3 → 4 | basic | 1 | 4 |
| e20971657cfa | python-swap-pairs | experiments/eleventh-collect/batch-3 / 20261207T175845Z-python-swap-pairs-f31a38 | 3 → 4 | basic | 1 | 3 |
| a04cf5435635 | python-swap-pairs | experiments/eleventh-collect/batch-6 / 20261207T203701Z-python-swap-pairs-666d9e | 1 → 2 | basic | 1 | 1 |
| 0e477bc0d1c7 | python-unique-only | experiments/third / 20261206T163408Z-python-unique-only-469216 | 1 → 2 | base | 8 | 3 |
| 46d06f861ee0 | python-unique-only | experiments/eleventh-collect/batch-2 / 20261207T170933Z-python-unique-only-461dc1 | 1 → 2 | base | 2 | 3 |
| 8fade08680f5 | python-unique-only | experiments/eleventh-collect/batch-2 / 20261207T170901Z-python-unique-only-54710c | 1 → 2 | base | 2 | 3 |


## 2. 묶음별 계획

### plan-0-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 0 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --plan-only
````


종료 코드 0, 126.432초.


````text
{
  "fold": 0,
  "cases": 34,
  "droppedForLength": [],
  "extraCodeExamplesInA": 33,
  "updatesPerEpoch": 17,
  "perEpoch": {
    "A": {
      "examples": 101,
      "inputTokens": 57505,
      "lossTokens": 7466,
      "passBodyExposures": 101,
      "longestExample": 636
    },
    "B": {
      "examples": 68,
      "inputTokens": 45661,
      "lossTokens": 7454,
      "passBodyExposures": 68,
      "longestExample": 976
    }
  },
  "lossTokenDifference": 0.0016,
  "tokenTolerance": 0.03,
  "matched": true
}
````


### plan-1-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 1 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --plan-only
````


종료 코드 0, 8.397초.


````text
{
  "fold": 1,
  "cases": 39,
  "droppedForLength": [],
  "extraCodeExamplesInA": 38,
  "updatesPerEpoch": 20,
  "perEpoch": {
    "A": {
      "examples": 116,
      "inputTokens": 65905,
      "lossTokens": 8486,
      "passBodyExposures": 116,
      "longestExample": 630
    },
    "B": {
      "examples": 78,
      "inputTokens": 52116,
      "lossTokens": 8466,
      "passBodyExposures": 78,
      "longestExample": 976
    }
  },
  "lossTokenDifference": 0.0024,
  "tokenTolerance": 0.03,
  "matched": true
}
````


### plan-2-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 2 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --plan-only
````


종료 코드 0, 8.318초.


````text
{
  "fold": 2,
  "cases": 32,
  "droppedForLength": [],
  "extraCodeExamplesInA": 30,
  "updatesPerEpoch": 16,
  "perEpoch": {
    "A": {
      "examples": 94,
      "inputTokens": 53974,
      "lossTokens": 7135,
      "passBodyExposures": 94,
      "longestExample": 636
    },
    "B": {
      "examples": 64,
      "inputTokens": 43085,
      "lossTokens": 7119,
      "passBodyExposures": 64,
      "longestExample": 943
    }
  },
  "lossTokenDifference": 0.0022,
  "tokenTolerance": 0.03,
  "matched": true
}
````


### plan-3-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 3 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --plan-only
````


종료 코드 0, 8.385초.


````text
{
  "fold": 3,
  "cases": 32,
  "droppedForLength": [],
  "extraCodeExamplesInA": 31,
  "updatesPerEpoch": 16,
  "perEpoch": {
    "A": {
      "examples": 95,
      "inputTokens": 54421,
      "lossTokens": 7329,
      "passBodyExposures": 95,
      "longestExample": 636
    },
    "B": {
      "examples": 64,
      "inputTokens": 42930,
      "lossTokens": 7320,
      "passBodyExposures": 64,
      "longestExample": 976
    }
  },
  "lossTokenDifference": 0.0012,
  "tokenTolerance": 0.03,
  "matched": true
}
````


### plan-4-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 4 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --plan-only
````


종료 코드 0, 8.654초.


````text
{
  "fold": 4,
  "cases": 39,
  "droppedForLength": [],
  "extraCodeExamplesInA": 37,
  "updatesPerEpoch": 20,
  "perEpoch": {
    "A": {
      "examples": 115,
      "inputTokens": 65770,
      "lossTokens": 8763,
      "passBodyExposures": 115,
      "longestExample": 636
    },
    "B": {
      "examples": 78,
      "inputTokens": 52644,
      "lossTokens": 8765,
      "passBodyExposures": 78,
      "longestExample": 976
    }
  },
  "lossTokenDifference": 0.0002,
  "tokenTolerance": 0.03,
  "matched": true
}
````


## 3. A/B 학습

| 묶음 | 조건 | 업데이트 | 예시 | 입력 토큰 | 손실 대상 토큰 | 통과 본문 노출 | epoch별 meanLoss | peakReservedGib | train.json seconds |

|---|---|---:|---:|---:|---:|---:|---|---:|---:|

| 0 | A | 51 | 303 | 172515 | 22398 | 303 | [0.2465, 0.0588, 0.0365] | 5.38 | 409.9 |

| 0 | B | 51 | 204 | 136983 | 22362 | 204 | [0.2806, 0.1246, 0.0741] | 6.29 | 316.8 |

| 1 | A | 60 | 348 | 197715 | 25458 | 348 | [0.2282, 0.0594, 0.0409] | 4.67 | 433.9 |

| 1 | B | 60 | 234 | 156348 | 25398 | 234 | [0.2764, 0.1317, 0.0682] | 6.17 | 344.4 |

| 2 | A | 48 | 282 | 161922 | 21405 | 282 | [0.2605, 0.053, 0.0319] | 5.02 | 356.7 |

| 2 | B | 48 | 192 | 129255 | 21357 | 192 | [0.2739, 0.1238, 0.0683] | 6.25 | 286.8 |

| 3 | A | 48 | 285 | 163263 | 21987 | 285 | [0.2624, 0.073, 0.0335] | 6.04 | 361.3 |

| 3 | B | 48 | 192 | 128790 | 21960 | 192 | [0.2756, 0.1287, 0.0745] | 6.22 | 297.9 |

| 4 | A | 60 | 345 | 197310 | 26289 | 345 | [0.2377, 0.0634, 0.0387] | 6.06 | 460.3 |

| 4 | B | 60 | 234 | 157932 | 26295 | 234 | [0.2733, 0.1173, 0.0752] | 5.77 | 368.7 |

### train-0-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 0 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/a-fold-0
````


종료 코드 0, 명령 경과 440.197초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:07<00:07,  7.38s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:11<00:00,  5.68s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:11<00:00,  5.94s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2465}
{"epoch": 2, "meanLoss": 0.0588}
{"epoch": 3, "meanLoss": 0.0365}
{"out": "experiments\\eleventh-2\\a-fold-0", "trained": {"updates": 51, "examples": 303, "inputTokens": 172515, "lossTokens": 22398, "passBodyExposures": 303}, "peakReservedGib": 5.38, "seconds": 409.9}
````


### train-0-B


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 0 --condition B --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/b-fold-0
````


종료 코드 0, 명령 경과 328.748초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.48s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.80s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.90s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2806}
{"epoch": 2, "meanLoss": 0.1246}
{"epoch": 3, "meanLoss": 0.0741}
{"out": "experiments\\eleventh-2\\b-fold-0", "trained": {"updates": 51, "examples": 204, "inputTokens": 136983, "lossTokens": 22362, "passBodyExposures": 204}, "peakReservedGib": 6.29, "seconds": 316.8}
````


### train-1-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 1 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/a-fold-1
````


종료 코드 0, 명령 경과 444.925초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.18s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.45s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.56s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2282}
{"epoch": 2, "meanLoss": 0.0594}
{"epoch": 3, "meanLoss": 0.0409}
{"out": "experiments\\eleventh-2\\a-fold-1", "trained": {"updates": 60, "examples": 348, "inputTokens": 197715, "lossTokens": 25458, "passBodyExposures": 348}, "peakReservedGib": 4.67, "seconds": 433.9}
````


### train-1-B


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 1 --condition B --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/b-fold-1
````


종료 코드 0, 명령 경과 355.438초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.20s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.48s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.59s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2764}
{"epoch": 2, "meanLoss": 0.1317}
{"epoch": 3, "meanLoss": 0.0682}
{"out": "experiments\\eleventh-2\\b-fold-1", "trained": {"updates": 60, "examples": 234, "inputTokens": 156348, "lossTokens": 25398, "passBodyExposures": 234}, "peakReservedGib": 6.17, "seconds": 344.4}
````


### train-2-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 2 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/a-fold-2
````


종료 코드 0, 명령 경과 367.663초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.20s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.47s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.58s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2605}
{"epoch": 2, "meanLoss": 0.053}
{"epoch": 3, "meanLoss": 0.0319}
{"out": "experiments\\eleventh-2\\a-fold-2", "trained": {"updates": 48, "examples": 282, "inputTokens": 161922, "lossTokens": 21405, "passBodyExposures": 282}, "peakReservedGib": 5.02, "seconds": 356.7}
````


### train-2-B


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 2 --condition B --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/b-fold-2
````


종료 코드 0, 명령 경과 297.746초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.21s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.47s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.58s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2739}
{"epoch": 2, "meanLoss": 0.1238}
{"epoch": 3, "meanLoss": 0.0683}
{"out": "experiments\\eleventh-2\\b-fold-2", "trained": {"updates": 48, "examples": 192, "inputTokens": 129255, "lossTokens": 21357, "passBodyExposures": 192}, "peakReservedGib": 6.25, "seconds": 286.8}
````


### train-3-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 3 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/a-fold-3
````


종료 코드 0, 명령 경과 372.464초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.18s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.44s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.55s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2624}
{"epoch": 2, "meanLoss": 0.073}
{"epoch": 3, "meanLoss": 0.0335}
{"out": "experiments\\eleventh-2\\a-fold-3", "trained": {"updates": 48, "examples": 285, "inputTokens": 163263, "lossTokens": 21987, "passBodyExposures": 285}, "peakReservedGib": 6.04, "seconds": 361.3}
````


### train-3-B


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 3 --condition B --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/b-fold-3
````


종료 코드 0, 명령 경과 309.262초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.19s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.61s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.70s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2756}
{"epoch": 2, "meanLoss": 0.1287}
{"epoch": 3, "meanLoss": 0.0745}
{"out": "experiments\\eleventh-2\\b-fold-3", "trained": {"updates": 48, "examples": 192, "inputTokens": 128790, "lossTokens": 21960, "passBodyExposures": 192}, "peakReservedGib": 6.22, "seconds": 297.9}
````


### train-4-A


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 4 --condition A --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/a-fold-4
````


종료 코드 0, 명령 경과 471.871초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.42s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.63s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.75s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2377}
{"epoch": 2, "meanLoss": 0.0634}
{"epoch": 3, "meanLoss": 0.0387}
{"out": "experiments\\eleventh-2\\a-fold-4", "trained": {"updates": 60, "examples": 345, "inputTokens": 197310, "lossTokens": 26289, "passBodyExposures": 345}, "peakReservedGib": 6.06, "seconds": 460.3}
````


### train-4-B


````text
python scripts/finetune/train-pair.py --data experiments/eleventh-2/data --fold 4 --condition B --base-model Qwen/Qwen2.5-3B-Instruct --out experiments/eleventh-2/b-fold-4
````


종료 코드 0, 명령 경과 380.951초.


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.38s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.70s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.80s/it]
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\Lib\site-packages\torch\_dynamo\eval_frame.py:1044: UserWarning: torch.utils.checkpoint: the use_reentrant parameter should be passed explicitly. Starting in PyTorch 2.9, calling checkpoint without use_reentrant will raise an exception. use_reentrant=False is recommended, but if you need to preserve the current default behavior, you can pass use_reentrant=True. Refer to docs for more details on the differences between the two variants.
  return fn(*args, **kwargs)
{"epoch": 1, "meanLoss": 0.2733}
{"epoch": 2, "meanLoss": 0.1173}
{"epoch": 3, "meanLoss": 0.0752}
{"out": "experiments\\eleventh-2\\b-fold-4", "trained": {"updates": 60, "examples": 234, "inputTokens": 157932, "lossTokens": 26295, "passBodyExposures": 234}, "peakReservedGib": 5.77, "seconds": 368.7}
````


## 4. Windows 모델 서버


````text
python -X utf8 -u scripts/finetune/serve-hf.py --base-model Qwen/Qwen2.5-3B-Instruct --host 0.0.0.0 --adapter a-fold0=experiments/eleventh-2/a-fold-0/adapter --adapter b-fold0=experiments/eleventh-2/b-fold-0/adapter --adapter a-fold1=experiments/eleventh-2/a-fold-1/adapter --adapter b-fold1=experiments/eleventh-2/b-fold-1/adapter --adapter a-fold2=experiments/eleventh-2/a-fold-2/adapter --adapter b-fold2=experiments/eleventh-2/b-fold-2/adapter --adapter a-fold3=experiments/eleventh-2/a-fold-3/adapter --adapter b-fold3=experiments/eleventh-2/b-fold-3/adapter --adapter a-fold4=experiments/eleventh-2/a-fold-4/adapter --adapter b-fold4=experiments/eleventh-2/b-fold-4/adapter
````


기동 확인까지 32.2161727초. 서비스형 프로세스는 평가 종료 후 정리했습니다.


````text
{"url": "http://0.0.0.0:11500", "models": ["a-fold0", "a-fold1", "a-fold2", "a-fold3", "a-fold4", "b-fold0", "b-fold1", "b-fold2", "b-fold3", "b-fold4", "base"]}
````


서버 표준 오류 전문


````text

Loading checkpoint shards:   0%|          | 0/2 [00:00<?, ?it/s]
Loading checkpoint shards:  50%|█████     | 1/2 [00:03<00:03,  3.48s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.64s/it]
Loading checkpoint shards: 100%|██████████| 2/2 [00:05<00:00,  2.77s/it]
The following generation flags are not valid and may be ignored: ['temperature', 'top_p', 'top_k']. Set `TRANSFORMERS_VERBOSITY=info` for more details.
````


컨테이너에서 확인한 /api/tags (HTTP 요청 종료 코드 0)


````text
{"models": [{"name": "a-fold0", "model": "a-fold0", "digest": "5af9b3d2ad1256d95cb869f6dbe01939e994e7abaff4b1d320c47a9bc4abe688"}, {"name": "a-fold1", "model": "a-fold1", "digest": "bce7429d56f3167fce7efea0f321a729f007f357fc03b1d6cfe08c7d57cacc3f"}, {"name": "a-fold2", "model": "a-fold2", "digest": "8377b85f7ab1bb36fb35b7cda7d5890fd20ddf33e5a9f2caeae4565d42f6fa16"}, {"name": "a-fold3", "model": "a-fold3", "digest": "7cc5296a9da18fb1c736e8bdcbe0e35a733214169571de2ff5f027954839dec1"}, {"name": "a-fold4", "model": "a-fold4", "digest": "2c151098548cd0577f02e9bb939e15fdce1424a31754c45f19c8ad57f1a3bb7c"}, {"name": "b-fold0", "model": "b-fold0", "digest": "a6c61f72106aadc714f8b28b7957bc7f69613004ea9aebaaa6b276eebeccf78e"}, {"name": "b-fold1", "model": "b-fold1", "digest": "95a619eebd265cbfb58fbb8c02c59210126cae311472f5e4d6f985ff8a9aa271"}, {"name": "b-fold2", "model": "b-fold2", "digest": "d97ba425b0690bd70ab8991a180b816f9ca711eaefd004c85f9cbb82748a4507"}, {"name": "b-fold3", "model": "b-fold3", "digest": "a512cc84da533e6dab21f6bfee1a58d30f976e37d88ff631af433ddf71582c61"}, {"name": "b-fold4", "model": "b-fold4", "digest": "afba53cff45278bd19707306a6ff652e1931ddcaf1a683dca9b1e2a1a5e40b2f"}, {"name": "base", "model": "base", "digest": "465086700efe638a6e76ad6c66fb431b8a8d06369f3a92c52f320ed8b2696e9a"}]}
````


## 5. 묶음별 Docker 평가

### eval-fold-0


````text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models a-fold0,b-fold0 --tasks java-count-greater,java-evens-first,java-has-pair-sum,java-local-peaks,java-longest-run,python-count-greater,python-evens-first,python-has-pair-sum,python-local-peaks,python-longest-run --evidence off --out experiments/eleventh-2/eval-fold-0
````


종료 코드 0, 452.760초.


````text
실행할 조건 20개 (이미 끝난 0개는 건너뜀)
[1/20] a-fold0 · java-count-greater · 시드 42 · 근거 없음 → 1차 통과 (26초)
[2/20] a-fold0 · java-evens-first · 시드 42 · 근거 없음 → 고쳤지만 실패 (26초)
[3/20] a-fold0 · java-has-pair-sum · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (32초)
[4/20] a-fold0 · java-local-peaks · 시드 42 · 근거 없음 → 1차 통과 (20초)
[5/20] a-fold0 · java-longest-run · 시드 42 · 근거 없음 → 1차 통과 (23초)
[6/20] a-fold0 · python-count-greater · 시드 42 · 근거 없음 → 1차 통과 (10초)
[7/20] a-fold0 · python-evens-first · 시드 42 · 근거 없음 → 고쳤지만 실패 (19초)
[8/20] a-fold0 · python-has-pair-sum · 시드 42 · 근거 없음 → 1차 통과 (12초)
[9/20] a-fold0 · python-local-peaks · 시드 42 · 근거 없음 → 1차 통과 (12초)
[10/20] a-fold0 · python-longest-run · 시드 42 · 근거 없음 → 1차 통과 (16초)
[11/20] b-fold0 · java-count-greater · 시드 42 · 근거 없음 → 1차 통과 (14초)
[12/20] b-fold0 · java-evens-first · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (48초)
[13/20] b-fold0 · java-has-pair-sum · 시드 42 · 근거 없음 → 고쳤지만 실패 (32초)
[14/20] b-fold0 · java-local-peaks · 시드 42 · 근거 없음 → 1차 통과 (21초)
[15/20] b-fold0 · java-longest-run · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (50초)
[16/20] b-fold0 · python-count-greater · 시드 42 · 근거 없음 → 1차 통과 (8초)
[17/20] b-fold0 · python-evens-first · 시드 42 · 근거 없음 → 고쳤지만 실패 (19초)
[18/20] b-fold0 · python-has-pair-sum · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (24초)
[19/20] b-fold0 · python-local-peaks · 시드 42 · 근거 없음 → 1차 통과 (12초)
[20/20] b-fold0 · python-longest-run · 시드 42 · 근거 없음 → 1차 통과 (16초)
결과: /var/lib/docker/volumes/olca-judge-fix-work/_data/coding-runs/handoff-e4e0a04-eleventh/experiments/eleventh-2/eval-fold-0/summary.md
````


### eval-fold-1


````text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models a-fold1,b-fold1 --tasks java-is-palindrome,java-majority-value,java-rotate-left,java-smallest-missing-positive,java-swap-pairs,python-is-palindrome,python-majority-value,python-rotate-left,python-smallest-missing-positive,python-swap-pairs --evidence off --out experiments/eleventh-2/eval-fold-1
````


종료 코드 0, 437.880초.


````text
실행할 조건 20개 (이미 끝난 0개는 건너뜀)
[1/20] a-fold1 · java-is-palindrome · 시드 42 · 근거 없음 → 1차 통과 (18초)
[2/20] a-fold1 · java-majority-value · 시드 42 · 근거 없음 → 고쳤지만 실패 (45초)
[3/20] a-fold1 · java-rotate-left · 시드 42 · 근거 없음 → 1차 통과 (16초)
[4/20] a-fold1 · java-smallest-missing-positive · 시드 42 · 근거 없음 → 1차 통과 (18초)
[5/20] a-fold1 · java-swap-pairs · 시드 42 · 근거 없음 → 고쳤지만 실패 (40초)
[6/20] a-fold1 · python-is-palindrome · 시드 42 · 근거 없음 → 1차 통과 (8초)
[7/20] a-fold1 · python-majority-value · 시드 42 · 근거 없음 → 고쳤지만 실패 (27초)
[8/20] a-fold1 · python-rotate-left · 시드 42 · 근거 없음 → 고쳤지만 실패 (12초)
[9/20] a-fold1 · python-smallest-missing-positive · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (19초)
[10/20] a-fold1 · python-swap-pairs · 시드 42 · 근거 없음 → 1차 통과 (12초)
[11/20] b-fold1 · java-is-palindrome · 시드 42 · 근거 없음 → 1차 통과 (18초)
[12/20] b-fold1 · java-majority-value · 시드 42 · 근거 없음 → 공개 사례만 통과 (49초)
[13/20] b-fold1 · java-rotate-left · 시드 42 · 근거 없음 → 1차 통과 (16초)
[14/20] b-fold1 · java-smallest-missing-positive · 시드 42 · 근거 없음 → 1차 통과 (13초)
[15/20] b-fold1 · java-swap-pairs · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (47초)
[16/20] b-fold1 · python-is-palindrome · 시드 42 · 근거 없음 → 1차 통과 (11초)
[17/20] b-fold1 · python-majority-value · 시드 42 · 근거 없음 → 1차 통과 (18초)
[18/20] b-fold1 · python-rotate-left · 시드 42 · 근거 없음 → 고쳤지만 실패 (14초)
[19/20] b-fold1 · python-smallest-missing-positive · 시드 42 · 근거 없음 → 고쳤지만 실패 (22초)
[20/20] b-fold1 · python-swap-pairs · 시드 42 · 근거 없음 → 1차 통과 (13초)
결과: /var/lib/docker/volumes/olca-judge-fix-work/_data/coding-runs/handoff-e4e0a04-eleventh/experiments/eleventh-2/eval-fold-1/summary.md
````


### eval-fold-2


````text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models a-fold2,b-fold2 --tasks java-chunk-sums,java-count-distinct,java-max-adjacent-diff,java-second-largest,java-unique-only,python-chunk-sums,python-count-distinct,python-max-adjacent-diff,python-second-largest,python-unique-only --evidence off --out experiments/eleventh-2/eval-fold-2
````


종료 코드 0, 387.280초.


````text
실행할 조건 20개 (이미 끝난 0개는 건너뜀)
[1/20] a-fold2 · java-chunk-sums · 시드 42 · 근거 없음 → 1차 통과 (20초)
[2/20] a-fold2 · java-count-distinct · 시드 42 · 근거 없음 → 1차 통과 (18초)
[3/20] a-fold2 · java-max-adjacent-diff · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (41초)
[4/20] a-fold2 · java-second-largest · 시드 42 · 근거 없음 → 1차 통과 (27초)
[5/20] a-fold2 · java-unique-only · 시드 42 · 근거 없음 → 연산 제한 위반 (13초)
[6/20] a-fold2 · python-chunk-sums · 시드 42 · 근거 없음 → 1차 통과 (11초)
[7/20] a-fold2 · python-count-distinct · 시드 42 · 근거 없음 → 1차 통과 (8초)
[8/20] a-fold2 · python-max-adjacent-diff · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (24초)
[9/20] a-fold2 · python-second-largest · 시드 42 · 근거 없음 → 연산 제한 위반 (20초)
[10/20] a-fold2 · python-unique-only · 시드 42 · 근거 없음 → 1차 통과 (10초)
[11/20] b-fold2 · java-chunk-sums · 시드 42 · 근거 없음 → 1차 통과 (19초)
[12/20] b-fold2 · java-count-distinct · 시드 42 · 근거 없음 → 1차 통과 (16초)
[13/20] b-fold2 · java-max-adjacent-diff · 시드 42 · 근거 없음 → 1차 통과 (21초)
[14/20] b-fold2 · java-second-largest · 시드 42 · 근거 없음 → 1차 통과 (27초)
[15/20] b-fold2 · java-unique-only · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (37초)
[16/20] b-fold2 · python-chunk-sums · 시드 42 · 근거 없음 → 1차 통과 (14초)
[17/20] b-fold2 · python-count-distinct · 시드 42 · 근거 없음 → 1차 통과 (6초)
[18/20] b-fold2 · python-max-adjacent-diff · 시드 42 · 근거 없음 → 1차 통과 (15초)
[19/20] b-fold2 · python-second-largest · 시드 42 · 근거 없음 → 연산 제한 위반 (20초)
[20/20] b-fold2 · python-unique-only · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (18초)
결과: /var/lib/docker/volumes/olca-judge-fix-work/_data/coding-runs/handoff-e4e0a04-eleventh/experiments/eleventh-2/eval-fold-2/summary.md
````


### eval-fold-3


````text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models a-fold3,b-fold3 --tasks java-insert-position,java-most-frequent,java-remove-value,java-running-sum,java-sum-evens,python-insert-position,python-most-frequent,python-remove-value,python-running-sum,python-sum-evens --evidence off --out experiments/eleventh-2/eval-fold-3
````


종료 코드 0, 309.900초.


````text
실행할 조건 20개 (이미 끝난 0개는 건너뜀)
[1/20] a-fold3 · java-insert-position · 시드 42 · 근거 없음 → 고쳤지만 실패 (24초)
[2/20] a-fold3 · java-most-frequent · 시드 42 · 근거 없음 → 연산 제한 위반 (24초)
[3/20] a-fold3 · java-remove-value · 시드 42 · 근거 없음 → 1차 통과 (16초)
[4/20] a-fold3 · java-running-sum · 시드 42 · 근거 없음 → 1차 통과 (18초)
[5/20] a-fold3 · java-sum-evens · 시드 42 · 근거 없음 → 1차 통과 (16초)
[6/20] a-fold3 · python-insert-position · 시드 42 · 근거 없음 → 1차 통과 (13초)
[7/20] a-fold3 · python-most-frequent · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (35초)
[8/20] a-fold3 · python-remove-value · 시드 42 · 근거 없음 → 1차 통과 (9초)
[9/20] a-fold3 · python-running-sum · 시드 42 · 근거 없음 → 1차 통과 (10초)
[10/20] a-fold3 · python-sum-evens · 시드 42 · 근거 없음 → 1차 통과 (9초)
[11/20] b-fold3 · java-insert-position · 시드 42 · 근거 없음 → 연산 제한 위반 (12초)
[12/20] b-fold3 · java-most-frequent · 시드 42 · 근거 없음 → 연산 제한 위반 (18초)
[13/20] b-fold3 · java-remove-value · 시드 42 · 근거 없음 → 1차 통과 (16초)
[14/20] b-fold3 · java-running-sum · 시드 42 · 근거 없음 → 1차 통과 (15초)
[15/20] b-fold3 · java-sum-evens · 시드 42 · 근거 없음 → 1차 통과 (15초)
[16/20] b-fold3 · python-insert-position · 시드 42 · 근거 없음 → 1차 통과 (11초)
[17/20] b-fold3 · python-most-frequent · 시드 42 · 근거 없음 → 1차 통과 (17초)
[18/20] b-fold3 · python-remove-value · 시드 42 · 근거 없음 → 1차 통과 (9초)
[19/20] b-fold3 · python-running-sum · 시드 42 · 근거 없음 → 1차 통과 (13초)
[20/20] b-fold3 · python-sum-evens · 시드 42 · 근거 없음 → 1차 통과 (9초)
결과: /var/lib/docker/volumes/olca-judge-fix-work/_data/coding-runs/handoff-e4e0a04-eleventh/experiments/eleventh-2/eval-fold-3/summary.md
````


### eval-fold-4


````text
python3 scripts/experiments/run-matrix.py --ollama-url http://host.docker.internal:11500 --models a-fold4,b-fold4 --tasks java-collapse-runs,java-dedupe-first-occurrence,java-is-sorted,java-prefix-max,java-two-sum-indices,python-collapse-runs,python-dedupe-first-occurrence,python-is-sorted,python-prefix-max,python-two-sum-indices --evidence off --out experiments/eleventh-2/eval-fold-4
````


종료 코드 0, 462.599초.


````text
실행할 조건 20개 (이미 끝난 0개는 건너뜀)
[1/20] a-fold4 · java-collapse-runs · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (54초)
[2/20] a-fold4 · java-dedupe-first-occurrence · 시드 42 · 근거 없음 → 1차 통과 (18초)
[3/20] a-fold4 · java-is-sorted · 시드 42 · 근거 없음 → 1차 통과 (18초)
[4/20] a-fold4 · java-prefix-max · 시드 42 · 근거 없음 → 고쳐서 통과 (48초)
[5/20] a-fold4 · java-two-sum-indices · 시드 42 · 근거 없음 → 1차 통과 (21초)
[6/20] a-fold4 · python-collapse-runs · 시드 42 · 근거 없음 → 1차 통과 (12초)
[7/20] a-fold4 · python-dedupe-first-occurrence · 시드 42 · 근거 없음 → 1차 통과 (11초)
[8/20] a-fold4 · python-is-sorted · 시드 42 · 근거 없음 → 1차 통과 (10초)
[9/20] a-fold4 · python-prefix-max · 시드 42 · 근거 없음 → 1차 통과 (10초)
[10/20] a-fold4 · python-two-sum-indices · 시드 42 · 근거 없음 → 고쳐서 통과 (28초)
[11/20] b-fold4 · java-collapse-runs · 시드 42 · 근거 없음 → 1차 통과 (26초)
[12/20] b-fold4 · java-dedupe-first-occurrence · 시드 42 · 근거 없음 → 고쳐서 통과 (30초)
[13/20] b-fold4 · java-is-sorted · 시드 42 · 근거 없음 → 1차 통과 (16초)
[14/20] b-fold4 · java-prefix-max · 시드 42 · 근거 없음 → 1차 통과 (20초)
[15/20] b-fold4 · java-two-sum-indices · 시드 42 · 근거 없음 → 1차 통과 (23초)
[16/20] b-fold4 · python-collapse-runs · 시드 42 · 근거 없음 → 고쳤지만 실패 (35초)
[17/20] b-fold4 · python-dedupe-first-occurrence · 시드 42 · 근거 없음 → 같은 본문 반복 후 실패 (21초)
[18/20] b-fold4 · python-is-sorted · 시드 42 · 근거 없음 → 1차 통과 (11초)
[19/20] b-fold4 · python-prefix-max · 시드 42 · 근거 없음 → 고쳐서 통과 (19초)
[20/20] b-fold4 · python-two-sum-indices · 시드 42 · 근거 없음 → 고쳤지만 실패 (30초)
결과: /var/lib/docker/volumes/olca-judge-fix-work/_data/coding-runs/handoff-e4e0a04-eleventh/experiments/eleventh-2/eval-fold-4/summary.md
````


## 6. A/B 비교

### compare


````text
python3 scripts/finetune/compare-pair.py --data experiments/eleventh-2/data --train-root experiments/eleventh-2 --evals experiments/eleventh-2/eval-fold-0 experiments/eleventh-2/eval-fold-1 experiments/eleventh-2/eval-fold-2 experiments/eleventh-2/eval-fold-3 experiments/eleventh-2/eval-fold-4 --out experiments/eleventh-2/compare.md
````


종료 코드 0, 1.022초.


````text
# 11차: 정답 코드 학습(A)과 수정 과정 학습(B) 비교

## 누출과 학습량 확인

어긋난 항목이 없습니다.

- 학습 10번이 같은 기반 모델·양자화·LoRA 설정·시드·길이 상한·라이브러리 버전을 썼습니다.
- 모델 digest를 학습 결과 파일과 대조한 실행 100개.

| 묶음 | 사례 | 길이 초과로 뺀 사례 | 업데이트 A / B | 손실 대상 토큰 A / B | 차이 (허용) | 입력 토큰 A / B | 통과 본문 노출 A / B | 마지막 에포크 손실 A / B | GPU 예약 최고 A / B |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 34 | 0 | 51 / 51 | 22398 / 22362 | 0.2% (3%) | 172515 / 136983 | 303 / 204 | 0.0365 / 0.0741 | 5.38 / 6.29 |
| 1 | 39 | 0 | 60 / 60 | 25458 / 25398 | 0.2% (3%) | 197715 / 156348 | 348 / 234 | 0.0409 / 0.0682 | 4.67 / 6.17 |
| 2 | 32 | 0 | 48 / 48 | 21405 / 21357 | 0.2% (3%) | 161922 / 129255 | 282 / 192 | 0.0319 / 0.0683 | 5.02 / 6.25 |
| 3 | 32 | 0 | 48 / 48 | 21987 / 21960 | 0.1% (3%) | 163263 / 128790 | 285 / 192 | 0.0335 / 0.0745 | 6.04 / 6.22 |
| 4 | 39 | 0 | 60 / 60 | 26289 / 26295 | 0.0% (3%) | 197310 / 157932 | 345 / 234 | 0.0387 / 0.0752 | 6.06 / 5.77 |

토큰과 노출 수는 학습 전체(모든 에포크)에서 실제로 손실 계산에 들어간 값입니다. B의 입력 토큰이 많은 것은 수정 예시의 입력에 틀린 본문과 반례가 들어가기 때문이고, 그 부분은 손실 대상이 아닙니다.

## 판단표

유효 평가 과제 50개(두 조건 모두 판정까지 끝난 과제). 두 모델은 같은 1차 프롬프트를 받았고, 재시도에서 각 모델이 받은 피드백은 자기 첫 답안에 대한 것입니다.

| 지표 | 분모 | A | B | A만 | B만 | 부호 검정 p |
|---|---|---|---|---|---|---|
| **1차 통과 (주지표)** | 유효 과제 50 | 32 | 31 | 7 | 6 | 1.000 |
| 재시도로 추가 통과 | 실제 재시도한 과제 A 15 · B 16 (1차 실패 A 18 · B 19) | 2 | 2 | | | |
| 최종 통과 | 유효 과제 50 | 34 | 33 | 6 | 5 | 1.000 |

둘 다 1차에 실패했고 둘 다 재시도한 과제 8개: A만 복구 1, B만 복구 0, 둘 다 복구 0, 둘 다 실패 7.

1차 답안의 판정 결과(유효 과제): A — COMPILE_ERROR 1, PASSED 32, RULE_VIOLATION 3, TESTS_FAILED 14 / B — PASSED 31, RULE_VIOLATION 3, TESTS_FAILED 16

- java 25개: 1차 통과 A 15 · B 16, 최종 통과 A 16 · B 17
- python 25개: 1차 통과 A 17 · B 15, 최종 통과 A 18 · B 16

## 성적 비교에서 뺀 과제 (0개)

없음

## 과제별

| 과제 | 묶음 모델 | A | B |
|---|---|---|---|
| java-chunk-sums | fold2 | 1차 통과 | 1차 통과 |
| java-collapse-runs | fold4 | 최종 실패 | 1차 통과 |
| java-count-distinct | fold2 | 1차 통과 | 1차 통과 |
| java-count-greater | fold0 | 1차 통과 | 1차 통과 |
| java-dedupe-first-occurrence | fold4 | 1차 통과 | 재시도 통과 |
| java-evens-first | fold0 | 최종 실패 | 최종 실패 |
| java-has-pair-sum | fold0 | 최종 실패 | 최종 실패 |
| java-insert-position | fold3 | 최종 실패 | 최종 실패 (규칙 위반) |
| java-is-palindrome | fold1 | 1차 통과 | 1차 통과 |
| java-is-sorted | fold4 | 1차 통과 | 1차 통과 |
| java-local-peaks | fold0 | 1차 통과 | 1차 통과 |
| java-longest-run | fold0 | 1차 통과 | 최종 실패 |
| java-majority-value | fold1 | 최종 실패 | 최종 실패 |
| java-max-adjacent-diff | fold2 | 최종 실패 | 1차 통과 |
| java-most-frequent | fold3 | 최종 실패 (규칙 위반) | 최종 실패 (규칙 위반) |
| java-prefix-max | fold4 | 재시도 통과 | 1차 통과 |
| java-remove-value | fold3 | 1차 통과 | 1차 통과 |
| java-rotate-left | fold1 | 1차 통과 | 1차 통과 |
| java-running-sum | fold3 | 1차 통과 | 1차 통과 |
| java-second-largest | fold2 | 1차 통과 | 1차 통과 |
| java-smallest-missing-positive | fold1 | 1차 통과 | 1차 통과 |
| java-sum-evens | fold3 | 1차 통과 | 1차 통과 |
| java-swap-pairs | fold1 | 최종 실패 | 최종 실패 |
| java-two-sum-indices | fold4 | 1차 통과 | 1차 통과 |
| java-unique-only | fold2 | 최종 실패 (규칙 위반) | 최종 실패 |
| python-chunk-sums | fold2 | 1차 통과 | 1차 통과 |
| python-collapse-runs | fold4 | 1차 통과 | 최종 실패 |
| python-count-distinct | fold2 | 1차 통과 | 1차 통과 |
| python-count-greater | fold0 | 1차 통과 | 1차 통과 |
| python-dedupe-first-occurrence | fold4 | 1차 통과 | 최종 실패 |
| python-evens-first | fold0 | 최종 실패 | 최종 실패 |
| python-has-pair-sum | fold0 | 1차 통과 | 최종 실패 |
| python-insert-position | fold3 | 1차 통과 | 1차 통과 |
| python-is-palindrome | fold1 | 1차 통과 | 1차 통과 |
| python-is-sorted | fold4 | 1차 통과 | 1차 통과 |
| python-local-peaks | fold0 | 1차 통과 | 1차 통과 |
| python-longest-run | fold0 | 1차 통과 | 1차 통과 |
| python-majority-value | fold1 | 최종 실패 | 1차 통과 |
| python-max-adjacent-diff | fold2 | 최종 실패 | 1차 통과 |
| python-most-frequent | fold3 | 최종 실패 | 1차 통과 |
| python-prefix-max | fold4 | 1차 통과 | 재시도 통과 |
| python-remove-value | fold3 | 1차 통과 | 1차 통과 |
| python-rotate-left | fold1 | 최종 실패 | 최종 실패 |
| python-running-sum | fold3 | 1차 통과 | 1차 통과 |
| python-second-largest | fold2 | 최종 실패 (규칙 위반) | 최종 실패 (규칙 위반) |
| python-smallest-missing-positive | fold1 | 최종 실패 | 최종 실패 |
| python-sum-evens | fold3 | 1차 통과 | 1차 통과 |
| python-swap-pairs | fold1 | 1차 통과 | 1차 통과 |
| python-two-sum-indices | fold4 | 재시도 통과 | 최종 실패 |
| python-unique-only | fold2 | 1차 통과 | 최종 실패 |
````


### compare.md 전문

# 11차: 정답 코드 학습(A)과 수정 과정 학습(B) 비교

## 누출과 학습량 확인

어긋난 항목이 없습니다.

- 학습 10번이 같은 기반 모델·양자화·LoRA 설정·시드·길이 상한·라이브러리 버전을 썼습니다.
- 모델 digest를 학습 결과 파일과 대조한 실행 100개.

| 묶음 | 사례 | 길이 초과로 뺀 사례 | 업데이트 A / B | 손실 대상 토큰 A / B | 차이 (허용) | 입력 토큰 A / B | 통과 본문 노출 A / B | 마지막 에포크 손실 A / B | GPU 예약 최고 A / B |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 34 | 0 | 51 / 51 | 22398 / 22362 | 0.2% (3%) | 172515 / 136983 | 303 / 204 | 0.0365 / 0.0741 | 5.38 / 6.29 |
| 1 | 39 | 0 | 60 / 60 | 25458 / 25398 | 0.2% (3%) | 197715 / 156348 | 348 / 234 | 0.0409 / 0.0682 | 4.67 / 6.17 |
| 2 | 32 | 0 | 48 / 48 | 21405 / 21357 | 0.2% (3%) | 161922 / 129255 | 282 / 192 | 0.0319 / 0.0683 | 5.02 / 6.25 |
| 3 | 32 | 0 | 48 / 48 | 21987 / 21960 | 0.1% (3%) | 163263 / 128790 | 285 / 192 | 0.0335 / 0.0745 | 6.04 / 6.22 |
| 4 | 39 | 0 | 60 / 60 | 26289 / 26295 | 0.0% (3%) | 197310 / 157932 | 345 / 234 | 0.0387 / 0.0752 | 6.06 / 5.77 |

토큰과 노출 수는 학습 전체(모든 에포크)에서 실제로 손실 계산에 들어간 값입니다. B의 입력 토큰이 많은 것은 수정 예시의 입력에 틀린 본문과 반례가 들어가기 때문이고, 그 부분은 손실 대상이 아닙니다.

## 판단표

유효 평가 과제 50개(두 조건 모두 판정까지 끝난 과제). 두 모델은 같은 1차 프롬프트를 받았고, 재시도에서 각 모델이 받은 피드백은 자기 첫 답안에 대한 것입니다.

| 지표 | 분모 | A | B | A만 | B만 | 부호 검정 p |
|---|---|---|---|---|---|---|
| **1차 통과 (주지표)** | 유효 과제 50 | 32 | 31 | 7 | 6 | 1.000 |
| 재시도로 추가 통과 | 실제 재시도한 과제 A 15 · B 16 (1차 실패 A 18 · B 19) | 2 | 2 | | | |
| 최종 통과 | 유효 과제 50 | 34 | 33 | 6 | 5 | 1.000 |

둘 다 1차에 실패했고 둘 다 재시도한 과제 8개: A만 복구 1, B만 복구 0, 둘 다 복구 0, 둘 다 실패 7.

1차 답안의 판정 결과(유효 과제): A — COMPILE_ERROR 1, PASSED 32, RULE_VIOLATION 3, TESTS_FAILED 14 / B — PASSED 31, RULE_VIOLATION 3, TESTS_FAILED 16

- java 25개: 1차 통과 A 15 · B 16, 최종 통과 A 16 · B 17
- python 25개: 1차 통과 A 17 · B 15, 최종 통과 A 18 · B 16

## 성적 비교에서 뺀 과제 (0개)

없음

## 과제별

| 과제 | 묶음 모델 | A | B |
|---|---|---|---|
| java-chunk-sums | fold2 | 1차 통과 | 1차 통과 |
| java-collapse-runs | fold4 | 최종 실패 | 1차 통과 |
| java-count-distinct | fold2 | 1차 통과 | 1차 통과 |
| java-count-greater | fold0 | 1차 통과 | 1차 통과 |
| java-dedupe-first-occurrence | fold4 | 1차 통과 | 재시도 통과 |
| java-evens-first | fold0 | 최종 실패 | 최종 실패 |
| java-has-pair-sum | fold0 | 최종 실패 | 최종 실패 |
| java-insert-position | fold3 | 최종 실패 | 최종 실패 (규칙 위반) |
| java-is-palindrome | fold1 | 1차 통과 | 1차 통과 |
| java-is-sorted | fold4 | 1차 통과 | 1차 통과 |
| java-local-peaks | fold0 | 1차 통과 | 1차 통과 |
| java-longest-run | fold0 | 1차 통과 | 최종 실패 |
| java-majority-value | fold1 | 최종 실패 | 최종 실패 |
| java-max-adjacent-diff | fold2 | 최종 실패 | 1차 통과 |
| java-most-frequent | fold3 | 최종 실패 (규칙 위반) | 최종 실패 (규칙 위반) |
| java-prefix-max | fold4 | 재시도 통과 | 1차 통과 |
| java-remove-value | fold3 | 1차 통과 | 1차 통과 |
| java-rotate-left | fold1 | 1차 통과 | 1차 통과 |
| java-running-sum | fold3 | 1차 통과 | 1차 통과 |
| java-second-largest | fold2 | 1차 통과 | 1차 통과 |
| java-smallest-missing-positive | fold1 | 1차 통과 | 1차 통과 |
| java-sum-evens | fold3 | 1차 통과 | 1차 통과 |
| java-swap-pairs | fold1 | 최종 실패 | 최종 실패 |
| java-two-sum-indices | fold4 | 1차 통과 | 1차 통과 |
| java-unique-only | fold2 | 최종 실패 (규칙 위반) | 최종 실패 |
| python-chunk-sums | fold2 | 1차 통과 | 1차 통과 |
| python-collapse-runs | fold4 | 1차 통과 | 최종 실패 |
| python-count-distinct | fold2 | 1차 통과 | 1차 통과 |
| python-count-greater | fold0 | 1차 통과 | 1차 통과 |
| python-dedupe-first-occurrence | fold4 | 1차 통과 | 최종 실패 |
| python-evens-first | fold0 | 최종 실패 | 최종 실패 |
| python-has-pair-sum | fold0 | 1차 통과 | 최종 실패 |
| python-insert-position | fold3 | 1차 통과 | 1차 통과 |
| python-is-palindrome | fold1 | 1차 통과 | 1차 통과 |
| python-is-sorted | fold4 | 1차 통과 | 1차 통과 |
| python-local-peaks | fold0 | 1차 통과 | 1차 통과 |
| python-longest-run | fold0 | 1차 통과 | 1차 통과 |
| python-majority-value | fold1 | 최종 실패 | 1차 통과 |
| python-max-adjacent-diff | fold2 | 최종 실패 | 1차 통과 |
| python-most-frequent | fold3 | 최종 실패 | 1차 통과 |
| python-prefix-max | fold4 | 1차 통과 | 재시도 통과 |
| python-remove-value | fold3 | 1차 통과 | 1차 통과 |
| python-rotate-left | fold1 | 최종 실패 | 최종 실패 |
| python-running-sum | fold3 | 1차 통과 | 1차 통과 |
| python-second-largest | fold2 | 최종 실패 (규칙 위반) | 최종 실패 (규칙 위반) |
| python-smallest-missing-positive | fold1 | 최종 실패 | 최종 실패 |
| python-sum-evens | fold3 | 1차 통과 | 1차 통과 |
| python-swap-pairs | fold1 | 1차 통과 | 1차 통과 |
| python-two-sum-indices | fold4 | 재시도 통과 | 최종 실패 |
| python-unique-only | fold2 | 1차 통과 | 최종 실패 |


## 7. 원본 추적 확인

사례 출처 표의 첫째, 가운데(23번째), 마지막 행을 대조했습니다. 본문은 자료 생성기와 동일하게 끝 개행을 제거해 대조했고, 공개 반례는 입력·기대값·실제값과 이름까지 대조했습니다. 검증 명령은 Python 3 읽기 전용 대조 스크립트이며 종료 코드는 0입니다.


````text
{
  "rows": [
    {
      "row": 1,
      "caseId": "ab2660be8a98",
      "source": "experiments/ninth",
      "runId": "20261207T115044Z-java-chunk-sums-31e727",
      "attempts": [
        3,
        4
      ],
      "outcomes": [
        "TESTS_FAILED",
        "PASSED"
      ],
      "consecutive": true,
      "wrongBody": true,
      "passBody": true,
      "counterexamples": true,
      "publicExamples": 1
    },
    {
      "row": 23,
      "caseId": "012f451c6e3b",
      "source": "experiments/eleventh-collect/batch-3",
      "runId": "20261207T181636Z-python-insert-position-f768ce",
      "attempts": [
        1,
        2
      ],
      "outcomes": [
        "TESTS_FAILED",
        "PASSED"
      ],
      "consecutive": true,
      "wrongBody": true,
      "passBody": true,
      "counterexamples": true,
      "publicExamples": 1
    },
    {
      "row": 44,
      "caseId": "8fade08680f5",
      "source": "experiments/eleventh-collect/batch-2",
      "runId": "20261207T170901Z-python-unique-only-54710c",
      "attempts": [
        1,
        2
      ],
      "outcomes": [
        "TESTS_FAILED",
        "PASSED"
      ],
      "consecutive": true,
      "wrongBody": true,
      "passBody": true,
      "counterexamples": true,
      "publicExamples": 3
    }
  ],
  "seconds": 0.005838056999891705
}
````


실행한 대조 명령 전문 (컨테이너 Bash)


````text
python3 - <<'PY'
from pathlib import Path
import json,time
t=time.monotonic()
p=Path('experiments/eleventh-2')
rows=(p/'data/summary.md').read_text().split('## \uc0ac\ub840 \ucd9c\ucc98')[1].splitlines()
rows=[x.split('|')[1].strip() for x in rows if x.startswith('| ') and x.split('|')[1].strip()!='\uc0ac\ub840']
cases=[json.loads(s) for s in (p/'data/cases.jsonl').read_text().splitlines()]
out=[]
for i in [0,len(rows)//2,len(rows)-1]:
    c,=[c for c in cases if c['caseId'].startswith(rows[i])]
    base=Path(c['source'])/'coding-runs'/c['runId']
    n,m=c['wrongAttempt'],c['passAttempt']
    w=base/('attempt-%d'%n); b=base/('attempt-%d'%m)
    j=json.loads((w/'judge/judge-result.json').read_text())
    ex=[{k:x.get(k) for k in ['name','input','expected','actual']} for x in j['cases'] if x.get('visibility')=='public' and not x.get('passed') and x.get('error') is None and x.get('actual') is not None and not x.get('inputMutated')][:3]
    r=json.loads((base/'result.json').read_text())
    a={x['attempt']:x['outcome'] for x in r['attempts']}
    out.append(dict(row=i+1,caseId=c['caseId'],source=c['source'],runId=c['runId'],attempts=[n,m],outcomes=[a[n],a[m]],consecutive=(r['runId']==c['runId'] and m==n+1),wrongBody=(w/'body.txt').read_text().rstrip('\n')==c['wrongBody'],passBody=(b/'body.txt').read_text().rstrip('\n')==c['passBody'],counterexamples=c['counterexamples']==ex,publicExamples=len(ex)))
text=json.dumps(dict(rows=out,seconds=time.monotonic()-t),ensure_ascii=False,indent=2)
(p/'logs/provenance.json').write_text(text)
print(text)
PY
````

## 원문 대조 및 실험 종료 후 환경 확인

compare.md의 입력 토큰 설명에는 B가 더 많다고 적혀 있습니다. 같은 파일의 다섯 묶음 표와 train.json에서는 모두 A의 전체 입력 토큰 수가 더 많습니다. 위 compare.md 전문은 생성된 그대로입니다.

실험과 원본 대조가 완료되고 기록이 Windows에 저장된 뒤, 컨테이너의 로그 디렉터리를 한 번 더 조회한 명령은 종료 코드 1이었습니다. 다섯 평가 명령과 비교 명령의 기록된 종료 코드는 모두 0입니다.

```text
docker exec -w /var/lib/docker/volumes/olca-judge-fix-work/_data/coding-runs/handoff-e4e0a04-eleventh olca-fix-verify ls experiments/eleventh-2/logs
failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; check if the path is correct and if the daemon is running: open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
```

## Claude의 해석

**주지표에서 두 조건의 차이는 없습니다.** 1차 통과는 A 32, B 31이고, A만 통과 7개, B만 통과 6개입니다(p 1.00). 오답·반례·바뀐 줄을 함께 학습시켜도 처음 보는 과제의 첫 답안이 더 정확해지지 않았습니다.

**재시도에서도 차이가 없습니다.** 재시도로 추가 통과한 과제는 두 조건 모두 2개입니다(재시도한 과제 A 15, B 16). 둘 다 1차에 실패하고 둘 다 재시도한 8개에서는 A만 복구 1, 둘 다 실패 7입니다. 수정 예시를 학습한 B가 실패 피드백을 받고 더 잘 고친다는 근거도 없습니다. 최종 통과는 A 34, B 33입니다.

**비교는 계획대로 성립했습니다.** 누출과 학습량 검사에서 어긋난 항목이 없고, 50개 과제 모두 유효합니다. 묶음마다 업데이트 수는 같고 손실 대상 토큰 차이는 0.0~0.2%입니다. 평가 실행 100개의 모델 digest가 학습 결과 파일과 일치했습니다. 길이 초과로 빠진 사례는 없고 GPU 예약 최고치는 6.29GiB였습니다.

**두 조건이 같지 않았던 것.**

- 통과 본문 노출은 A가 약 48% 많습니다(묶음 0 기준 303 대 204). 손실 대상 토큰을 맞추려고 A에 같은 예시를 더 넣었기 때문입니다. B의 수정 예시는 응답에 바뀐 줄이 들어가 예시당 손실 토큰이 많았습니다.
- 입력 토큰도 A가 약 26% 많습니다. 설계 문서에 "B가 더 많다"고 적은 것은 틀렸고, 문서와 비교 스크립트의 문장을 고쳤습니다. 더 넣은 예시마다 긴 1차 프롬프트가 붙어서 그렇습니다.
- 마지막 에포크 손실은 A가 낮습니다(0.03~0.04 대 0.07). A는 같은 예시를 더 여러 번 봤으므로 이 차이는 외운 정도의 차이로 읽습니다.

이 차이들은 모두 A에 유리한 쪽이지만 결과는 같았습니다. "B가 덜 보고도 같았다"고 읽을 수도 있으나, 13개 과제에서 갈려 7 대 6인 결과로 그렇게 말할 근거는 없습니다.

**기반 모델과의 비교(참고).** 10차에서 같은 서버·같은 양자화로 잰 기반 모델은 1차 통과 34, 최종 통과 35였습니다. 이번 A(32 / 34)와 B(31 / 33)는 그보다 높지 않습니다. 커밋과 실행 시점이 달라 같은 실험 안의 비교는 아니지만, 그때 기반 모델은 두 번 재서 50개가 모두 같았습니다. 10차(통과 본문 147개)에 이어 이번에도 LoRA가 기반 모델을 넘지 못했습니다.

**과제별로 보면.** 결과가 갈린 과제는 13개입니다. 두 조건 모두 끝내 실패한 과제가 12개이고, 그중 여럿(java-evens-first, java-has-pair-sum, java-swap-pairs, python-rotate-left, python-smallest-missing-positive 등)은 수집에서도 틀리기만 하고 고치지 못하던 과제입니다. 학습 방식과 무관하게 이 모델이 못 푸는 과제가 고정돼 있다는 쪽에 가깝습니다.

**한계.** 과제 50개, 시드 하나의 짝 비교라 작은 차이는 가려내지 못합니다. 사례는 44개(어댑터당 32~39개)뿐입니다. 그래서 "수정 과정 학습은 효과가 없다"가 아니라 "이 규모에서는 효과가 보이지 않았다"까지만 말할 수 있습니다.

## 근거 범위 (2026-12-09 추가)

위 수치(1차 통과 A 32 / B 31, 재시도 복구 2 / 2, 최종 34 / 33)는 이 설정에서 관측한 값으로 그대로 둡니다. 해석의 범위를 다음과 같이 좁힙니다.

- **B가 배운 수정 형식과 평가의 재시도 형식이 달랐습니다.** B의 수정 예시는 별도의 시스템 프롬프트와 `[틀린 본문]` / `[이 본문이 틀린 값을 낸 공개 사례]` → `[바뀐 줄]` + 코드 형식입니다. 평가에서 재시도는 실행기의 평소 재시도 요청 형식으로 나갔습니다. 따라서 "재시도에서도 차이가 없다"는 **학습한 형식이 아닌 요청에서** 차이가 없었다는 뜻입니다. 학습한 형식으로 물었을 때의 수정 능력은 재지 않았습니다. 둘 다 재시도한 과제도 8개뿐입니다.
- **A/A 대조가 없었습니다.** 같은 조건을 시드만 바꿔 두 번 학습했을 때 과제 몇 개가 갈리는지 모릅니다. A만 통과 7 / B만 통과 6이 그 흔들림 안인지 밖인지 판단할 기준이 없습니다.
- **평가 민감도 확인이 없었습니다.** 이 학습·서빙·평가 절차가 실제 개선을 수치로 보여 주는지(예: 평가 과제를 일부러 학습시킨 어댑터) 확인하지 않았습니다.
- **"학습량을 맞췄다"는 업데이트 수와 손실 대상 토큰 수가 같다는 뜻입니다.** 예시마다 손실을 토큰 평균으로 내고 업데이트마다 묶음 평균을 내므로, 토큰 수를 맞춘 것이 기울기 기여를 맞춘 것은 아닙니다. A에 더 넣은 예시는 사례 ID 순으로 골랐고 어느 사례가 몇 번 들어갔는지는 기록하지 않았습니다.

후속 대조 실험의 순서는 `docs/audit-next-stages.md`에 있습니다.
