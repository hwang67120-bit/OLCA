pod가 아직 켜져 있음 — 콘솔에서 직접 정지 필요

# RunPod 학습 조합 실행 (3차)

Windows 커밋 42a2e17c479bd01e2d349d23e391f13577decce3. 실험 스크립트는 639522a. 시각은 별도 표기가 없으면 KST.

## 실행 환경과 시각

T0 2026-12-12T16:46:30.107441+09:00. start 명령 완료 2026-12-12T16:48:38+09:00. 종료 확인 2026-12-12T18:23:09+09:00. 내려받기 확인 2026-12-12T18:23:16+09:00. T0부터 내려받기까지 96.8분. 콘솔에서 실제 과금이 끝난 시각은 별도다.

콘솔 표시 환경은 RTX A6000 1개, vCPU 16개 (AMD EPYC 7543), 메모리 62 GB, 컨테이너 디스크 50 GB, US-TX-1. 직접 TCP 38.147.83.12:47489. pod 단위 시험 38개 통과. 기반 모델 스냅샷 aa8e72537993ba99e69dfaafa59ed015b17504d1은 A/A와 같았다.

### 준비 로그 마지막 30줄

~~~~text
"base": "dry-run",
  "r16-lr2e-4-pt3/fold-0/train": "dry-run",
  "r16-lr2e-4-pt3/fold-0/generate": "dry-run",
  "r16-lr2e-4-pt3/fold-0": "완료",
  "r16-lr2e-4-pt3/fold-1/train": "dry-run",
  "r16-lr2e-4-pt3/fold-1/generate": "dry-run",
  "r16-lr2e-4-pt3/fold-1": "완료",
  "r16-lr2e-4-pt3/fold-2/train": "dry-run",
  "r16-lr2e-4-pt3/fold-2/generate": "dry-run",
  "r16-lr2e-4-pt3/fold-2": "완료",
  "r16-lr2e-4-pt3/fold-3/train": "dry-run",
  "r16-lr2e-4-pt3/fold-3/generate": "dry-run",
  "r16-lr2e-4-pt3/fold-3": "완료",
  "r16-lr2e-4-pt3/fold-4/train": "dry-run",
  "r16-lr2e-4-pt3/fold-4/generate": "dry-run",
  "r16-lr2e-4-pt3/fold-4": "완료"
}
........
----------------------------------------------------------------------
Ran 38 tests in 3.745s

OK
{
  "base": "기한이 지나 시작하지 않음",
  "r16-lr2e-4-pt3/fold-0/train": "기한이 지나 시작하지 않음"
}
2026-12-12T07:47:30+00:00 snapshot
Fetching 12 files:   0%|          | 0/12 [00:00<?, ?it/s]Fetching 12 files:  67%|██████▋   | 8/12 [00:00<00:00, 20.06it/s]Fetching 12 files:  83%|████████▎ | 10/12 [00:20<00:04,  2.00s/it]Fetching 12 files:  92%|█████████▏| 11/12 [00:25<00:02,  2.29s/it]Fetching 12 files: 100%|██████████| 12/12 [00:26<00:00,  2.25s/it]Fetching 12 files: 100%|██████████| 12/12 [00:26<00:00,  2.25s/it]
/root/.cache/huggingface/hub/models--Qwen--Qwen2.5-3B-Instruct/snapshots/aa8e72537993ba99e69dfaafa59ed015b17504d1
2026-12-12T07:47:57+00:00 ready
~~~~

## 최종 sweep-status.json

~~~~text
{
  "elapsedMinutes": 92.8,
  "steps": {
    "base": "완료 55초",
    "r16-lr2e-4-pt3/fold-0/train": "완료 604초",
    "r4-lr2e-4-pt3/fold-0/train": "완료 595초",
    "r16-lr2e-4-pt1/fold-0/train": "완료 283초",
    "r16-lr5e-5-pt3/fold-0/train": "완료 596초",
    "r16-lr2e-4-pt1/fold-0/generate": "완료 108초",
    "r16-lr2e-4-pt1/fold-0": "완료",
    "r16-lr2e-4-pt1/fold-1/train": "완료 230초",
    "r4-lr2e-4-pt3/fold-0/generate": "완료 92초",
    "r16-lr5e-5-pt3/fold-0/generate": "완료 94초",
    "r16-lr2e-4-pt3/fold-0/generate": "완료 96초",
    "r16-lr2e-4-pt1/fold-1/generate": "완료 91초",
    "r4-lr2e-4-pt3/fold-0": "완료",
    "r4-lr2e-4-pt3/fold-1/train": "완료 607초",
    "r16-lr5e-5-pt3/fold-0": "완료",
    "r16-lr5e-5-pt3/fold-1/train": "완료 614초",
    "r16-lr2e-4-pt3/fold-0": "완료",
    "r16-lr2e-4-pt3/fold-1/train": "완료 631초",
    "r16-lr2e-4-pt1/fold-1": "완료",
    "r16-lr2e-4-pt1/fold-2/train": "완료 272초",
    "r16-lr2e-4-pt1/fold-2/generate": "완료 99초",
    "r16-lr2e-4-pt1/fold-2": "완료",
    "r16-lr2e-4-pt1/fold-3/train": "완료 255초",
    "r4-lr2e-4-pt3/fold-1/generate": "완료 75초",
    "r16-lr5e-5-pt3/fold-1/generate": "완료 80초",
    "r16-lr2e-4-pt3/fold-1/generate": "완료 84초",
    "r16-lr2e-4-pt1/fold-3/generate": "완료 89초",
    "r4-lr2e-4-pt3/fold-1": "완료",
    "r4-lr2e-4-pt3/fold-2/train": "완료 585초",
    "r16-lr5e-5-pt3/fold-1": "완료",
    "r16-lr5e-5-pt3/fold-2/train": "완료 584초",
    "r16-lr2e-4-pt3/fold-1": "완료",
    "r16-lr2e-4-pt3/fold-2/train": "완료 580초",
    "r16-lr2e-4-pt1/fold-3": "완료",
    "r16-lr2e-4-pt1/fold-4/train": "완료 272초",
    "r16-lr2e-4-pt1/fold-4/generate": "완료 115초",
    "r16-lr2e-4-pt1/fold-4": "완료",
    "r64-lr2e-4-pt3/fold-0/train": "완료 560초",
    "r4-lr2e-4-pt3/fold-2/generate": "완료 89초",
    "r16-lr5e-5-pt3/fold-2/generate": "완료 93초",
    "r16-lr2e-4-pt3/fold-2/generate": "완료 89초",
    "r4-lr2e-4-pt3/fold-2": "완료",
    "r4-lr2e-4-pt3/fold-3/train": "완료 588초",
    "r16-lr5e-5-pt3/fold-2": "완료",
    "r16-lr5e-5-pt3/fold-3/train": "완료 596초",
    "r16-lr2e-4-pt3/fold-2": "완료",
    "r16-lr2e-4-pt3/fold-3/train": "완료 602초",
    "r64-lr2e-4-pt3/fold-0/generate": "완료 124초",
    "r64-lr2e-4-pt3/fold-0": "완료",
    "r64-lr2e-4-pt3/fold-1/train": "완료 612초",
    "r4-lr2e-4-pt3/fold-3/generate": "완료 89초",
    "r16-lr5e-5-pt3/fold-3/generate": "완료 93초",
    "r16-lr2e-4-pt3/fold-3/generate": "완료 100초",
    "r4-lr2e-4-pt3/fold-3": "완료",
    "r4-lr2e-4-pt3/fold-4/train": "완료 573초",
    "r16-lr5e-5-pt3/fold-3": "완료",
    "r16-lr5e-5-pt3/fold-4/train": "완료 594초",
    "r16-lr2e-4-pt3/fold-3": "완료",
    "r16-lr2e-4-pt3/fold-4/train": "완료 576초",
    "r64-lr2e-4-pt3/fold-1/generate": "완료 120초",
    "r64-lr2e-4-pt3/fold-1": "완료",
    "r64-lr2e-4-pt3/fold-2/train": "완료 542초",
    "r4-lr2e-4-pt3/fold-4/generate": "완료 101초",
    "r16-lr5e-5-pt3/fold-4/generate": "완료 99초",
    "r16-lr2e-4-pt3/fold-4/generate": "완료 105초",
    "r4-lr2e-4-pt3/fold-4": "완료",
    "r4-lr2e-4-pt1/fold-0/train": "완료 249초",
    "r16-lr5e-5-pt3/fold-4": "완료",
    "r4-lr5e-5-pt3/fold-0/train": "완료 545초",
    "r16-lr2e-4-pt3/fold-4": "완료",
    "r16-lr5e-5-pt1/fold-0/train": "완료 258초",
    "r4-lr2e-4-pt1/fold-0/generate": "완료 98초",
    "r16-lr5e-5-pt1/fold-0/generate": "완료 98초",
    "r4-lr2e-4-pt1/fold-0": "완료",
    "r4-lr2e-4-pt1/fold-1/train": "완료 242초",
    "r64-lr2e-4-pt3/fold-2/generate": "완료 289초",
    "r16-lr5e-5-pt1/fold-0": "완료",
    "r16-lr5e-5-pt1/fold-1/train": "완료 241초",
    "r4-lr2e-4-pt1/fold-1/generate": "완료 88초",
    "r4-lr5e-5-pt3/fold-0/generate": "완료 100초",
    "r64-lr2e-4-pt3/fold-2": "완료",
    "r64-lr2e-4-pt3/fold-3/train": "완료 558초",
    "r16-lr5e-5-pt1/fold-1/generate": "완료 89초",
    "r4-lr2e-4-pt1/fold-1": "완료",
    "r4-lr2e-4-pt1/fold-2/train": "완료 253초",
    "r4-lr5e-5-pt3/fold-0": "완료",
    "r4-lr5e-5-pt3/fold-1/train": "완료 577초",
    "r16-lr5e-5-pt1/fold-1": "완료",
    "r16-lr5e-5-pt1/fold-2/train": "완료 263초",
    "r4-lr2e-4-pt1/fold-2/generate": "완료 95초",
    "r16-lr5e-5-pt1/fold-2/generate": "완료 93초",
    "r4-lr2e-4-pt1/fold-2": "완료",
    "r4-lr2e-4-pt1/fold-3/train": "완료 243초",
    "r16-lr5e-5-pt1/fold-2": "완료",
    "r16-lr5e-5-pt1/fold-3/train": "완료 235초",
    "r64-lr2e-4-pt3/fold-3/generate": "완료 120초",
    "r4-lr2e-4-pt1/fold-3/generate": "완료 117초",
    "r4-lr5e-5-pt3/fold-1/generate": "완료 106초",
    "r64-lr2e-4-pt3/fold-3": "완료",
    "r64-lr2e-4-pt3/fold-4/train": "완료 552초",
    "r16-lr5e-5-pt1/fold-3/generate": "완료 109초",
    "r4-lr5e-5-pt3/fold-1": "완료",
    "r4-lr5e-5-pt3/fold-2/train": "완료 548초",
    "r4-lr2e-4-pt1/fold-3": "완료",
    "r4-lr2e-4-pt1/fold-4/train": "완료 259초",
    "r16-lr5e-5-pt1/fold-3": "완료",
    "r16-lr5e-5-pt1/fold-4/train": "완료 265초",
    "r4-lr2e-4-pt1/fold-4/generate": "완료 99초",
    "r16-lr5e-5-pt1/fold-4/generate": "완료 113초",
    "r4-lr2e-4-pt1/fold-4": "완료",
    "r64-lr2e-4-pt1/fold-0/train": "완료 253초",
    "r16-lr5e-5-pt1/fold-4": "완료",
    "r64-lr5e-5-pt3/fold-0/train": "완료 278초",
    "r64-lr2e-4-pt3/fold-4/generate": "완료 102초",
    "r4-lr5e-5-pt3/fold-2/generate": "완료 91초",
    "r64-lr2e-4-pt1/fold-0/generate": "기한이 지나 시작하지 않음",
    "r4-lr5e-5-pt1/fold-0/train": "기한이 지나 시작하지 않음",
    "r64-lr5e-5-pt1/fold-0/train": "기한이 지나 시작하지 않음",
    "r64-lr2e-4-pt3/fold-4": "완료",
    "r4-lr5e-5-pt3/fold-2": "완료",
    "r4-lr5e-5-pt3/fold-3/train": "기한이 지나 시작하지 않음",
    "r64-lr5e-5-pt3/fold-0/generate": "기한이 지나 시작하지 않음"
  }
}
~~~~

### sweep-stdout.txt 마지막 5줄

~~~~text
  "r64-lr2e-4-pt3/fold-4": "완료",
  "r4-lr5e-5-pt3/fold-2": "완료",
  "r4-lr5e-5-pt3/fold-3/train": "기한이 지나 시작하지 않음",
  "r64-lr5e-5-pt3/fold-0/generate": "기한이 지나 시작하지 않음"
}
~~~~

## 조합별 완료 현황

| 조합 | train.json | 등록 모델 | 응답 줄 |
|---|---|---|---|
| base | 0 | 5 | 50 |
| r16-lr2e-4-pt3 | 5 | 15 | 150 |
| r4-lr2e-4-pt3 | 5 | 15 | 150 |
| r16-lr2e-4-pt1 | 5 | 15 | 150 |
| r16-lr5e-5-pt3 | 5 | 15 | 150 |
| r64-lr2e-4-pt3 | 5 | 15 | 150 |
| r4-lr2e-4-pt1 | 5 | 15 | 150 |
| r4-lr5e-5-pt3 | 3 | 9 | 90 |
| r16-lr5e-5-pt1 | 5 | 15 | 150 |
| r64-lr2e-4-pt1 | 1 | 0 | 0 |
| r64-lr5e-5-pt3 | 1 | 0 | 0 |
| r4-lr5e-5-pt1 | 0 | 0 | 0 |
| r64-lr5e-5-pt1 | 0 | 0 | 0 |

## 조합·묶음별 학습

| 조합 | 묶음 | rank | alpha | learningRate | maxPerTask | seed | examples | updates | meanLossPerEpoch | adapterSha256PerEpoch | seconds | peakReservedGib |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r16-lr2e-4-pt3 | fold-0 | 16 | 32 | 0.0002 | 3 | 1 | 98 | 75 | [0.2627, 0.137, 0.096] | ["c38788bc6853bb3aee8abce5c49e884e6f92ad35b55ad07eff5c40e80c7c5555", "5f82c14da13deaea03c0c716f36b9fab1778cd8e5b6d021fd9a1946a5e700998", "935dcaf7407dbc6d7198cdba0feb88753b0d9fe15911a64072535a768040c20e"] | 596.0 | 4.67 |
| r16-lr2e-4-pt3 | fold-1 | 16 | 32 | 0.0002 | 3 | 1 | 106 | 81 | [0.2206, 0.1192, 0.087] | ["8aa25f53de13fe58fe0ca415b9e14e37c6a2b365d6688ea10207fc07394ddf51", "705c03e5794b0c15b60f557b1ece24e58f3a0f6aca751f14df3f37bfd25ade95", "6c779a45e23b44af2f27f78457e169579f661860e228afb9dae93426895056be"] | 622.5 | 4.67 |
| r16-lr2e-4-pt3 | fold-2 | 16 | 32 | 0.0002 | 3 | 1 | 101 | 78 | [0.2454, 0.1235, 0.0889] | ["edd966de00472de8b69543a4729664729420851d7b582031281d332dbafeb794", "124fb22932e25d9976963896e571fa0f52ba9938e030e68cf74d82292141f0b2", "a8d217761d048a3561dfcb15e17ad07afff04d4fe5fb24b225441a04ca566f8b"] | 572.3 | 7.13 |
| r16-lr2e-4-pt3 | fold-3 | 16 | 32 | 0.0002 | 3 | 1 | 100 | 75 | [0.2426, 0.1209, 0.0866] | ["da3cc21f07a70c7ab7488e68af34dba3511de5fbd1f2f3b5d58eda874e790ab3", "67914409451ddc33dca50d158f51eed49c69dc234267c9cf524e4a9f7f47b39d", "00303690a17edd96c465902445204739ae21f18a92602d971c4ece4546b67743"] | 592.6 | 4.67 |
| r16-lr2e-4-pt3 | fold-4 | 16 | 32 | 0.0002 | 3 | 1 | 99 | 75 | [0.242, 0.1204, 0.0882] | ["1ce82c9f44896b5ebaa5ef62b534b1b741bab51c60d2da5d860021b4d912dce9", "2a567767cb11e97ebb6e4b4ff3af4816bdc185d2f12d8b1581435b6ce9d98b76", "47e023e2a96fabd75e2778b57357b7f2ea22dc1d777b35170860b1e618ad6c52"] | 567.9 | 4.67 |
| r4-lr2e-4-pt3 | fold-0 | 4 | 8 | 0.0002 | 3 | 1 | 98 | 75 | [0.2642, 0.1506, 0.1215] | ["6c37650464051c921b61453f67554cad8b9a2589cc2fded918053df92b0c13f6", "b899e820d99652bd2eb36fb99adda3b0a74bc79dd16898f042cfe0639f6ae6fe", "8e51b8f03bbff71a2afa9c1b3ee855ce4efb2a627db3ca97e6c0aec5ed5cab30"] | 587.0 | 4.24 |
| r4-lr2e-4-pt3 | fold-1 | 4 | 8 | 0.0002 | 3 | 1 | 106 | 81 | [0.2191, 0.1276, 0.0989] | ["db366ab771affb8196ab2fb84e85265ab52df479e0473d130cff8c681859bb28", "ca6dc7a7a7d44ee255686339dd67ccacdf6f3421ee6ec7c4f345017ee0e53de5", "7701145b1ae7e6302e6078aab29ea49392bccaad10519fb5ff4bd0a6f7b26920"] | 599.9 | 4.24 |
| r4-lr2e-4-pt3 | fold-2 | 4 | 8 | 0.0002 | 3 | 1 | 101 | 78 | [0.2454, 0.1473, 0.1025] | ["d35689ea3036d4c25915e0cf373b66b6808b517ccd3bf50ecb5da8b097db8111", "4ccccb9e0637d5abc2808756e2334272c8d42624076e66dfb2f8143929c3b3c2", "b6bce04a0cfbc4d88f707b4c9bce331dcbeeefaa34f984638deb9d491fd364dc"] | 576.4 | 6.7 |
| r4-lr2e-4-pt3 | fold-3 | 4 | 8 | 0.0002 | 3 | 1 | 100 | 75 | [0.2496, 0.1428, 0.1025] | ["5c1ab34b742051f0774796cbc07d20a9567a61d804f31ebb5812684f93963859", "112d291926701e8482b9a12b6c2e7b2ad2e14f441b41cea9d8372fabf3f55e7e", "c8676bba7044daa84d694b57e3b1e48d670f4717e38214e23ed02966cba64a21"] | 578.4 | 4.24 |
| r4-lr2e-4-pt3 | fold-4 | 4 | 8 | 0.0002 | 3 | 1 | 99 | 75 | [0.2513, 0.1409, 0.1015] | ["bd4de37ccf24806ac49f3da3a22c92ee9f7e3bf5e7b6f54a233af77a534dcad3", "28dcc7015c4d4982247a1c79471cf0840432bbcc958f32fbb7b5c67fb39030e5", "9294776a7081b7e5980341057dff810f8b323b82490098c7edeff39661636aa3"] | 563.7 | 4.24 |
| r16-lr2e-4-pt1 | fold-0 | 16 | 32 | 0.0002 | 1 | 1 | 40 | 30 | [0.2836, 0.0913, 0.0412] | ["7ea836d7412e4cf3b6a9aec83c1781853804e36aaaaafb9a6d1b2861cca54173", "e4a16ec1af4ccc60c88205df41297d6bd9c1a6f246179a23a19446e2283db07b", "2ed0838cd29fa664a4ef4a487fec1aa27d41fa3729bff4c19ff7a13497fece65"] | 274.4 | 4.67 |
| r16-lr2e-4-pt1 | fold-1 | 16 | 32 | 0.0002 | 1 | 1 | 40 | 30 | [0.2294, 0.0598, 0.0263] | ["e27a799bf6cd2e576ef057c9f62ebf1e41a6bc0239e4d5976b3545c03b9a02f0", "f2ca9fdab9d216c9da58fcaa96f72ee461342b4b9c7d8c137c579774289fb3bd", "25ee284b00ad3479c12ab7877115505bf9fa8329f84b48289e5fdcb5c765a5d6"] | 222.6 | 4.67 |
| r16-lr2e-4-pt1 | fold-2 | 16 | 32 | 0.0002 | 1 | 1 | 40 | 30 | [0.2518, 0.0875, 0.0358] | ["ba3cd1ce2236cee6d3a5417c51810409a3617b08bf46128fbff9c32ce6e5d729", "0991e58aa14d586eac186ea72452a1e0d2d4584015a79654ee9c21c793fdac5f", "0017e63ec1ff7ac702eeb9e5ababeea0e094947566f62e7cfcc4d7254d98100c"] | 264.2 | 6.07 |
| r16-lr2e-4-pt1 | fold-3 | 16 | 32 | 0.0002 | 1 | 1 | 40 | 30 | [0.2505, 0.0791, 0.0332] | ["039ed00ec9d1548af6d7ad39b254eaa90e220d97a6156cd66d74f4548b6e1632", "951e30465c283e524a369c61b0ccaae796cb7197b44f01fd921551141066fa95", "74832effacbb4a27d8b1649e0809082f46d7608bffef788d6eb1d825a29a15eb"] | 246.0 | 4.67 |
| r16-lr2e-4-pt1 | fold-4 | 16 | 32 | 0.0002 | 1 | 1 | 40 | 30 | [0.2449, 0.0832, 0.0438] | ["05af165f8a6b366b482d21ef2f8f45868a39458a863191b120c016180149668c", "e33565194e8b5ca71e15f34592a239e9688d376a209ab3ac4eaf5e5c5535f5f1", "12fee532a7db7184eec1091d6675f7a069d7a6753450d60db6f8263e8bd13a3d"] | 264.8 | 5.71 |
| r16-lr5e-5-pt3 | fold-0 | 16 | 32 | 5e-05 | 3 | 1 | 98 | 75 | [0.2697, 0.1541, 0.1229] | ["bcc8d63d40ea46556101c4e3289921539c45708c66c6174cda79df4c886f8477", "34c0cb6873bdaf27359b1e0f069f3ad4b78ec59d6cb9d65e6fb35104a787dac9", "b8ee6d7340de6473a2ddba43c88481a376d406f9085f79e5071f3e7559f03b9a"] | 588.0 | 4.67 |
| r16-lr5e-5-pt3 | fold-1 | 16 | 32 | 5e-05 | 3 | 1 | 106 | 81 | [0.2221, 0.1272, 0.097] | ["e61d8556b5dbcb62f6df3fd297da490a5cdfaa1a0da077009e7dad585c557805", "bae0895519d928c0f31e63d029f81e3717d24e72f989cf6cfc5f0c0f43ac2012", "01547c24ea854dd94e52617f2236fcab6f11c93ed97f9ddae140a53d49d6300b"] | 604.8 | 4.67 |
| r16-lr5e-5-pt3 | fold-2 | 16 | 32 | 5e-05 | 3 | 1 | 101 | 78 | [0.2487, 0.1478, 0.1046] | ["13957a6aeff50cd970650e2c0d124688f0c06037f487b30d1817b3be353d62e1", "7b8f93234d2b79dae7427c1ef8af812853081668da5e9ab271ff5d11a91b4c19", "d2cd5be7958cd16390196436929b0b0a5a30703cbdeb459cf77fc02ff464b6f3"] | 575.6 | 7.13 |
| r16-lr5e-5-pt3 | fold-3 | 16 | 32 | 5e-05 | 3 | 1 | 100 | 75 | [0.256, 0.1444, 0.1052] | ["c052676ee22facd4d60034bcdd5ee18dd4ce9e9cadb4d41f22dea2e9ed4380c4", "1d595d6229068737a674e4f2b1034a97f4ad367087dcb0b89ae426c5921e88a8", "d945d433583505bc96b918cc8b94f1ff4a852daee5f53a2601663de66c15c8e3"] | 583.6 | 4.67 |
| r16-lr5e-5-pt3 | fold-4 | 16 | 32 | 5e-05 | 3 | 1 | 99 | 75 | [0.2569, 0.1432, 0.1049] | ["56fd6fca571dfb9dd12b848139c2165959d2996a64e6dae6f844dc3193c4f9bf", "4afd84827366c12417d268af568c1ef0213e060fce4c9be62b44e66e58472619", "2f2947a15d23c5a3206ed0b0da289c47813a3806adb67dc5390831be63afe22a"] | 585.1 | 4.67 |
| r64-lr2e-4-pt3 | fold-0 | 64 | 128 | 0.0002 | 3 | 1 | 98 | 75 | [0.4187, 0.1721, 0.1228] | ["72ffbb695fc3f668bf703b9330162a233ae3f533f7014713048396b7363c498b", "18d76fde3297038b036b6300ecd9c91f97be2d5a526d5687cc86aecc78c8a25b", "5375347930decfd1d30d9f6faa90213dbd1188e188e122677387f5e9bf0bfe66"] | 552.8 | 8.32 |
| r64-lr2e-4-pt3 | fold-1 | 64 | 128 | 0.0002 | 3 | 1 | 106 | 81 | [0.2478, 0.1315, 0.0953] | ["937b96b183d7112d44f5624c05314c13a595703bc81d50bb2e5d5fa4f68d4296", "a97218f4c5afddcdbea405d1552511f95d15134da0642f7e83091bf00b44449e", "8779ab1aed58162c8f0eff7a1171db725a9ef76a72c9782b4c19a4cc1f6ddf6a"] | 604.6 | 7.62 |
| r64-lr2e-4-pt3 | fold-2 | 64 | 128 | 0.0002 | 3 | 1 | 101 | 78 | [0.2742, 0.1414, 0.1035] | ["773b532e2cfa13cbac03013fc04263b00b98d1896a83b6ea09608f2be10b65d0", "b988c5e78bace1b27a1623d810684403c860357d39e6cce84820becc13bbfb62", "b0bfbc826f7d7eb6810caf5bf9e0a4317cd0d1a13248a908cb1e6ccc1c1263a1"] | 534.2 | 8.36 |
| r64-lr2e-4-pt3 | fold-3 | 64 | 128 | 0.0002 | 3 | 1 | 100 | 75 | [0.2727, 0.1277, 0.1002] | ["539f0738ee7dd1ae394f1bf535ad38ec8887a3c04f2233fb934e8e6a3d12b3ca", "711012487d71c27ceefb7434d7ddee39daf6679c23829039009a75ab669caaa8", "7c045ca7c25f432014434ff49957a3562564e8a34a7303f9bbfeb374db0ba384"] | 549.5 | 7.01 |
| r64-lr2e-4-pt3 | fold-4 | 64 | 128 | 0.0002 | 3 | 1 | 99 | 75 | [0.2744, 0.151, 0.1383] | ["6a7dbed599a21d61321dfad9d1c5b3efa56fe19149a2b11f915463713cb6382f", "356b0f50bc87246642c8f7289e161ffa51e4da8b0e2322bf85c90188cf75e7ff", "67863892698560bcc1ca8188f4577bbbf08b2d63a7e75b4b21b0081022628af1"] | 544.5 | 6.94 |
| r4-lr2e-4-pt1 | fold-0 | 4 | 8 | 0.0002 | 1 | 1 | 40 | 30 | [0.313, 0.1354, 0.0718] | ["8660a32bfea6b04b3a5d20f7a95098ab92cbed19977435a09dc4c76aba35c071", "e69920f06fa4040ff856017025efb6a0d3287d1ce04768e7097fc97b59c2497c", "f1da8b3d4b28713859c7fa1477ec1cc6ea3719258a5f7fd08a68d276556a21f5"] | 241.0 | 4.24 |
| r4-lr2e-4-pt1 | fold-1 | 4 | 8 | 0.0002 | 1 | 1 | 40 | 30 | [0.2432, 0.0998, 0.0543] | ["e810ccccd856b27584f6c20edfc336536facd06838ca9cc872adfee63e7f0953", "3bbd8949613d26f5a3dbee35927542a68e5fee2182f38ff691c58cbe5fe91bf2", "7a15f7cb89243ca09d7d448896feb5ede045e490ecf0bed075673caf3413b640"] | 232.1 | 4.24 |
| r4-lr2e-4-pt1 | fold-2 | 4 | 8 | 0.0002 | 1 | 1 | 40 | 30 | [0.2768, 0.1358, 0.075] | ["ed3603247b0089d38030803607940838da32be34367cd6a0e531377b2624051a", "468066165d0036aa39ccbb7e6b7ace7b4127639a0b86da457802d046e140c41c", "4529ea8dd6a37b54e2130d764b7a1bb1f8166e4d7d74bafa09f61a4d3ab45910"] | 240.4 | 5.64 |
| r4-lr2e-4-pt1 | fold-3 | 4 | 8 | 0.0002 | 1 | 1 | 40 | 30 | [0.2913, 0.1258, 0.0665] | ["65c3f2260287c6f2cc61df83849b2b3ddbd533d264a89abfdb2c5812a6c0d986", "011c97120dc6d6c15c6ba9ff7a39800cbadbaaa2c4e7c07a2cff7becf3f09274", "cf1d537526633eb3c8f1ea03788d4ce62a3b6d8f68838cf4dd81c25d5a2e6228"] | 235.2 | 4.24 |
| r4-lr2e-4-pt1 | fold-4 | 4 | 8 | 0.0002 | 1 | 1 | 40 | 30 | [0.2881, 0.1278, 0.0719] | ["00639c6513c2ee97b094e53ced9fcb3c664769cc021e3e8a998219e3195a7017", "9a76297c31cd274abfa1708f04f4fc98a199caae4397dc7106c522a2d1c59dc1", "db47116487a2afa8f89a8db61fbf20332fda533675a8be8ab4361a5e33b014d8"] | 251.7 | 5.28 |
| r4-lr5e-5-pt3 | fold-0 | 4 | 8 | 5e-05 | 3 | 1 | 98 | 75 | [0.3323, 0.2011, 0.1679] | ["bcc4ec8b02d8c05ce16f5b69d8b4f302dcea8e33affcbce5d84d8bd09d448431", "a144b066558c9fbd7e868034d59b8a9e828dd3e7fc99ecee6f10e2211db1da37", "e1166d8e6ae0e57bf1d29666da5e392a2c5c5a14cd1e1e595db55e88b2605f73"] | 537.5 | 4.24 |
| r4-lr5e-5-pt3 | fold-1 | 4 | 8 | 5e-05 | 3 | 1 | 106 | 81 | [0.264, 0.154, 0.128] | ["06555a48ff03a731c703215608679cf86596f6bd4e10365eb83d9df753b51ccf", "3c0557a7ea1bd238a121b4c1c2667e758e4f2689836c27d08e3e3a2945d1e383", "31f9a991876caede7c11d9b126ef8440ca6fdc61b88567c6993093466024fbaf"] | 569.5 | 4.24 |
| r4-lr5e-5-pt3 | fold-2 | 4 | 8 | 5e-05 | 3 | 1 | 101 | 78 | [0.3078, 0.176, 0.1437] | ["c316e708f504044e383b280d4814208c9b0ca31514e006f3a82e26de6cb2db0e", "3c98b4ab38dc78ebfc1654ec822d0112b4e1568f939c75edcd5de7b1534eadfc", "e99a67710a8fdc677d04d15c8688e996d6db0efd23ab180864aa435ced4bdca2"] | 537.7 | 6.7 |
| r16-lr5e-5-pt1 | fold-0 | 16 | 32 | 5e-05 | 1 | 1 | 40 | 30 | [0.3169, 0.1427, 0.0839] | ["0ff8b510b5bbbbb1d00cc5b6050d96b430ffacf13bbef777d860e55fd790bb2c", "78cc8d9bb27b89405ff81228278515eaba8e2d95af3bcba4466e0057f63363da", "fb7d385eb71e3811e53e5e978e10d504030a16d5dfb8b866103af70bca0c8775"] | 251.0 | 4.67 |
| r16-lr5e-5-pt1 | fold-1 | 16 | 32 | 5e-05 | 1 | 1 | 40 | 30 | [0.2452, 0.1019, 0.0548] | ["4250f8822c9b19b2973d2758c3c69dc9c0dc5800be96e01767408adf2dad1da0", "7e70e182a90c1a5a5e6ba2bade9546dec29ded9fc930e5a8c77fa913015f691d", "58d8a641e02a147f683b78e74d4d69b0ebca33c5aee7634a57eea51b65815d0d"] | 233.5 | 4.67 |
| r16-lr5e-5-pt1 | fold-2 | 16 | 32 | 5e-05 | 1 | 1 | 40 | 30 | [0.2883, 0.1406, 0.0853] | ["542c3fed6eb37b6791ab71866621ef667ba38656fa3b26c55045023e0e1e9c7b", "43c60fb3ab6c6f866a2710abbedc08ff3d0e89207560e0a8b8ddd2e421c9d648", "4648d5afc651d6bac1d19ac25a9b88dee482d35236866baa8cc9d66c837413c9"] | 255.9 | 6.07 |
| r16-lr5e-5-pt1 | fold-3 | 16 | 32 | 5e-05 | 1 | 1 | 40 | 30 | [0.2943, 0.1288, 0.0761] | ["509962c41df440432ee2c228b2f43f5e5e73903754a3086fc411fc836cb10006", "f263a0fd84c629d9371fcc0ce0a1ca6e3b804835da5a49062d63ac291a03f4a7", "31c31daf7dfe8d45a971cefb0cedffbdd3b8fe0de42f5dd4789857c3e4179e2a"] | 226.7 | 4.67 |
| r16-lr5e-5-pt1 | fold-4 | 16 | 32 | 5e-05 | 1 | 1 | 40 | 30 | [0.2942, 0.1299, 0.079] | ["e8044c8035a69ddf4f5afe87eb20bff54a563d8671efda2c1bf8e8ad4fe272c9", "d18176f0e106f5c042e5eda95f18f67c23689ef656a90256d7a45a3dd0ea399b", "cbd4046d62e96b8685824238ef90b9187461a12edae473faa433b9f7701ee5cf"] | 257.8 | 5.71 |
| r64-lr2e-4-pt1 | fold-0 | 64 | 128 | 0.0002 | 1 | 1 | 40 | 30 | [0.3034, 0.0896, 0.0562] | ["dc4f9d3ac5965290cc4f489b228d0f1b50bfaaa9f46036f8f53f49b0fd4a9d73", "5ea9643da0464ce9782c5d025ba7dbfe545c8e7f647898d06785397b85737ec1", "36f8830361b8fa7133fe21dae2e93cbc07d6df32e89648b8a54d2aebc2e5e980"] | 242.3 | 7.25 |
| r64-lr5e-5-pt3 | fold-0 | 64 | 128 | 5e-05 | 3 | 1 | 98 | 75 | [0.266, 0.1365, 0.0948] | ["a0a19fdd91bbe4f353b4611dfbb80c4a9ba2aa0f69b2c95313b4791c6c357422", "376efd8050ab62ea289fb44e3a47e9fd20f0f1d35c0f7cc8c59be6a4c7f0fe96", "de451dfa0b1d079a7fab14feab8088573786f4da463017cea3a80b050dac9390"] | 270.4 | 8.32 |

## 생성 환경

| 조건이 같은 조합 | gpu | torch | versions | batchSize | generation | baseRevision |
|---|---|---|---|---|---|---|
| base, r16-lr2e-4-pt3, r4-lr2e-4-pt3, r16-lr2e-4-pt1, r16-lr5e-5-pt3, r64-lr2e-4-pt3, r4-lr2e-4-pt1, r4-lr5e-5-pt3, r16-lr5e-5-pt1 | NVIDIA RTX A6000 | 2.8.0+cu129 | {"accelerate": "1.15.0", "bitsandbytes": "0.50.2", "peft": "0.21.2", "transformers": "4.57.6"} | 10 | {"do_sample": false, "modelDefaultRepetitionPenalty": 1.05, "num_beams": 1, "repetition_penalty": 1.0} | aa8e72537993ba99e69dfaafa59ed015b17504d1 |

## 길이 제한

| 모델 | length 응답 |
|---|---|
| r64-lr2e-4-pt3-e2-fold2 | 1 |

## 어댑터 digest 대조

| 같음 | 다름 | 확인 불가 |
|---|---|---|
| 114 | 0 | 0 |

## 첫 조합 fold-0

| 단계 | 최종 상태 |
|---|---|
| train | 완료 604초 |
| generate | 완료 96초 |

## GPU 표본

| 관측 시각 | 사용률 % | 사용 메모리 MiB |
|---|---|---|
| 2026-12-12T16:47:19+09:00 | 0 | 1 |
| 2026-12-12T16:57:47+09:00 | 100 | 20037 |
| 2026-12-12T17:07:57+09:00 | 100 | 19461 |
| 2026-12-12T17:18:07+09:00 | 100 | 25789 |
| 2026-12-12T17:28:16+09:00 | 100 | 23773 |
| 2026-12-12T17:38:25+09:00 | 100 | 23063 |
| 2026-12-12T17:48:34+09:00 | 100 | 23361 |
| 2026-12-12T17:58:44+09:00 | 100 | 22229 |
| 2026-12-12T18:08:54+09:00 | 7 | 15099 |
| 2026-12-12T18:19:03+09:00 | 42 | 24773 |

## 단계 변화 관측 시각

2분 간격으로 조회한 당시의 상태다.
| 관측 시각 | 단계 | 상태 |
|---|---|---|
| 2026-12-12T16:49:40+09:00 | base | 완료 55초 |
| 2026-12-12T16:49:40+09:00 | r16-lr2e-4-pt3/fold-0/train | 실행 중 |
| 2026-12-12T16:49:40+09:00 | r4-lr2e-4-pt3/fold-0/train | 실행 중 |
| 2026-12-12T16:49:40+09:00 | r16-lr2e-4-pt1/fold-0/train | 실행 중 |
| 2026-12-12T16:49:40+09:00 | r16-lr5e-5-pt3/fold-0/train | 실행 중 |
| 2026-12-12T16:55:45+09:00 | r16-lr2e-4-pt1/fold-0/train | 완료 283초 |
| 2026-12-12T16:55:45+09:00 | r16-lr2e-4-pt1/fold-0/generate | 실행 중 |
| 2026-12-12T16:57:47+09:00 | r16-lr2e-4-pt1/fold-0/generate | 완료 108초 |
| 2026-12-12T16:57:47+09:00 | r16-lr2e-4-pt1/fold-0 | 완료 |
| 2026-12-12T16:57:47+09:00 | r16-lr2e-4-pt1/fold-1/train | 실행 중 |
| 2026-12-12T16:59:49+09:00 | r16-lr2e-4-pt3/fold-0/train | 완료 604초 |
| 2026-12-12T16:59:49+09:00 | r4-lr2e-4-pt3/fold-0/train | 완료 595초 |
| 2026-12-12T16:59:49+09:00 | r16-lr5e-5-pt3/fold-0/train | 완료 596초 |
| 2026-12-12T16:59:49+09:00 | r4-lr2e-4-pt3/fold-0/generate | 실행 중 |
| 2026-12-12T16:59:49+09:00 | r16-lr5e-5-pt3/fold-0/generate | 실행 중 |
| 2026-12-12T16:59:49+09:00 | r16-lr2e-4-pt3/fold-0/generate | 실행 중 |
| 2026-12-12T17:01:51+09:00 | r16-lr2e-4-pt1/fold-1/train | 완료 230초 |
| 2026-12-12T17:01:51+09:00 | r4-lr2e-4-pt3/fold-0/generate | 완료 92초 |
| 2026-12-12T17:01:51+09:00 | r16-lr5e-5-pt3/fold-0/generate | 완료 94초 |
| 2026-12-12T17:01:51+09:00 | r16-lr2e-4-pt3/fold-0/generate | 완료 96초 |
| 2026-12-12T17:01:51+09:00 | r16-lr2e-4-pt1/fold-1/generate | 완료 91초 |
| 2026-12-12T17:01:51+09:00 | r4-lr2e-4-pt3/fold-0 | 완료 |
| 2026-12-12T17:01:51+09:00 | r4-lr2e-4-pt3/fold-1/train | 실행 중 |
| 2026-12-12T17:01:51+09:00 | r16-lr5e-5-pt3/fold-0 | 완료 |
| 2026-12-12T17:01:51+09:00 | r16-lr5e-5-pt3/fold-1/train | 실행 중 |
| 2026-12-12T17:01:51+09:00 | r16-lr2e-4-pt3/fold-0 | 완료 |
| 2026-12-12T17:01:51+09:00 | r16-lr2e-4-pt3/fold-1/train | 실행 중 |
| 2026-12-12T17:01:51+09:00 | r16-lr2e-4-pt1/fold-1 | 완료 |
| 2026-12-12T17:01:51+09:00 | r16-lr2e-4-pt1/fold-2/train | 실행 중 |
| 2026-12-12T17:07:57+09:00 | r16-lr2e-4-pt1/fold-2/train | 완료 272초 |
| 2026-12-12T17:07:57+09:00 | r16-lr2e-4-pt1/fold-2/generate | 완료 99초 |
| 2026-12-12T17:07:57+09:00 | r16-lr2e-4-pt1/fold-2 | 완료 |
| 2026-12-12T17:07:57+09:00 | r16-lr2e-4-pt1/fold-3/train | 실행 중 |
| 2026-12-12T17:12:01+09:00 | r4-lr2e-4-pt3/fold-1/train | 완료 607초 |
| 2026-12-12T17:12:01+09:00 | r16-lr5e-5-pt3/fold-1/train | 완료 614초 |
| 2026-12-12T17:12:01+09:00 | r16-lr2e-4-pt3/fold-1/train | 완료 631초 |
| 2026-12-12T17:12:01+09:00 | r16-lr2e-4-pt1/fold-3/train | 완료 255초 |
| 2026-12-12T17:12:01+09:00 | r4-lr2e-4-pt3/fold-1/generate | 실행 중 |
| 2026-12-12T17:12:01+09:00 | r16-lr5e-5-pt3/fold-1/generate | 실행 중 |
| 2026-12-12T17:12:01+09:00 | r16-lr2e-4-pt3/fold-1/generate | 실행 중 |
| 2026-12-12T17:12:01+09:00 | r16-lr2e-4-pt1/fold-3/generate | 실행 중 |
| 2026-12-12T17:14:04+09:00 | r4-lr2e-4-pt3/fold-1/generate | 완료 75초 |
| 2026-12-12T17:14:04+09:00 | r16-lr5e-5-pt3/fold-1/generate | 완료 80초 |
| 2026-12-12T17:14:04+09:00 | r16-lr2e-4-pt3/fold-1/generate | 완료 84초 |
| 2026-12-12T17:14:04+09:00 | r16-lr2e-4-pt1/fold-3/generate | 완료 89초 |
| 2026-12-12T17:14:04+09:00 | r4-lr2e-4-pt3/fold-1 | 완료 |
| 2026-12-12T17:14:04+09:00 | r4-lr2e-4-pt3/fold-2/train | 실행 중 |
| 2026-12-12T17:14:04+09:00 | r16-lr5e-5-pt3/fold-1 | 완료 |
| 2026-12-12T17:14:04+09:00 | r16-lr5e-5-pt3/fold-2/train | 실행 중 |
| 2026-12-12T17:14:04+09:00 | r16-lr2e-4-pt3/fold-1 | 완료 |
| 2026-12-12T17:14:04+09:00 | r16-lr2e-4-pt3/fold-2/train | 실행 중 |
| 2026-12-12T17:14:04+09:00 | r16-lr2e-4-pt1/fold-3 | 완료 |
| 2026-12-12T17:14:04+09:00 | r16-lr2e-4-pt1/fold-4/train | 실행 중 |
| 2026-12-12T17:18:07+09:00 | r16-lr2e-4-pt1/fold-4/train | 완료 272초 |
| 2026-12-12T17:18:07+09:00 | r16-lr2e-4-pt1/fold-4/generate | 실행 중 |
| 2026-12-12T17:20:09+09:00 | r16-lr2e-4-pt1/fold-4/generate | 완료 115초 |
| 2026-12-12T17:20:09+09:00 | r16-lr2e-4-pt1/fold-4 | 완료 |
| 2026-12-12T17:20:09+09:00 | r64-lr2e-4-pt3/fold-0/train | 실행 중 |
| 2026-12-12T17:22:11+09:00 | r4-lr2e-4-pt3/fold-2/train | 완료 585초 |
| 2026-12-12T17:22:11+09:00 | r4-lr2e-4-pt3/fold-2/generate | 실행 중 |
| 2026-12-12T17:24:13+09:00 | r16-lr5e-5-pt3/fold-2/train | 완료 584초 |
| 2026-12-12T17:24:13+09:00 | r16-lr2e-4-pt3/fold-2/train | 완료 580초 |
| 2026-12-12T17:24:13+09:00 | r4-lr2e-4-pt3/fold-2/generate | 완료 89초 |
| 2026-12-12T17:24:13+09:00 | r16-lr5e-5-pt3/fold-2/generate | 완료 93초 |
| 2026-12-12T17:24:13+09:00 | r16-lr2e-4-pt3/fold-2/generate | 실행 중 |
| 2026-12-12T17:24:13+09:00 | r4-lr2e-4-pt3/fold-2 | 완료 |
| 2026-12-12T17:24:13+09:00 | r4-lr2e-4-pt3/fold-3/train | 실행 중 |
| 2026-12-12T17:24:13+09:00 | r16-lr5e-5-pt3/fold-2 | 완료 |
| 2026-12-12T17:24:13+09:00 | r16-lr5e-5-pt3/fold-3/train | 실행 중 |
| 2026-12-12T17:26:15+09:00 | r16-lr2e-4-pt3/fold-2/generate | 완료 89초 |
| 2026-12-12T17:26:15+09:00 | r16-lr2e-4-pt3/fold-2 | 완료 |
| 2026-12-12T17:26:15+09:00 | r16-lr2e-4-pt3/fold-3/train | 실행 중 |
| 2026-12-12T17:30:18+09:00 | r64-lr2e-4-pt3/fold-0/train | 완료 560초 |
| 2026-12-12T17:30:18+09:00 | r64-lr2e-4-pt3/fold-0/generate | 실행 중 |
| 2026-12-12T17:32:20+09:00 | r64-lr2e-4-pt3/fold-0/generate | 완료 124초 |
| 2026-12-12T17:32:20+09:00 | r64-lr2e-4-pt3/fold-0 | 완료 |
| 2026-12-12T17:32:20+09:00 | r64-lr2e-4-pt3/fold-1/train | 실행 중 |
| 2026-12-12T17:34:21+09:00 | r4-lr2e-4-pt3/fold-3/train | 완료 588초 |
| 2026-12-12T17:34:21+09:00 | r16-lr5e-5-pt3/fold-3/train | 완료 596초 |
| 2026-12-12T17:34:21+09:00 | r16-lr2e-4-pt3/fold-3/train | 완료 602초 |
| 2026-12-12T17:34:21+09:00 | r4-lr2e-4-pt3/fold-3/generate | 실행 중 |
| 2026-12-12T17:34:21+09:00 | r16-lr5e-5-pt3/fold-3/generate | 실행 중 |
| 2026-12-12T17:34:21+09:00 | r16-lr2e-4-pt3/fold-3/generate | 실행 중 |
| 2026-12-12T17:36:23+09:00 | r4-lr2e-4-pt3/fold-3/generate | 완료 89초 |
| 2026-12-12T17:36:23+09:00 | r16-lr5e-5-pt3/fold-3/generate | 완료 93초 |
| 2026-12-12T17:36:23+09:00 | r16-lr2e-4-pt3/fold-3/generate | 완료 100초 |
| 2026-12-12T17:36:23+09:00 | r4-lr2e-4-pt3/fold-3 | 완료 |
| 2026-12-12T17:36:23+09:00 | r4-lr2e-4-pt3/fold-4/train | 실행 중 |
| 2026-12-12T17:36:23+09:00 | r16-lr5e-5-pt3/fold-3 | 완료 |
| 2026-12-12T17:36:23+09:00 | r16-lr5e-5-pt3/fold-4/train | 실행 중 |
| 2026-12-12T17:36:23+09:00 | r16-lr2e-4-pt3/fold-3 | 완료 |
| 2026-12-12T17:36:23+09:00 | r16-lr2e-4-pt3/fold-4/train | 실행 중 |
| 2026-12-12T17:42:29+09:00 | r64-lr2e-4-pt3/fold-1/train | 완료 612초 |
| 2026-12-12T17:42:29+09:00 | r64-lr2e-4-pt3/fold-1/generate | 실행 중 |
| 2026-12-12T17:44:30+09:00 | r4-lr2e-4-pt3/fold-4/train | 완료 573초 |
| 2026-12-12T17:44:30+09:00 | r64-lr2e-4-pt3/fold-1/generate | 완료 120초 |
| 2026-12-12T17:44:30+09:00 | r64-lr2e-4-pt3/fold-1 | 완료 |
| 2026-12-12T17:44:30+09:00 | r64-lr2e-4-pt3/fold-2/train | 실행 중 |
| 2026-12-12T17:44:30+09:00 | r4-lr2e-4-pt3/fold-4/generate | 실행 중 |
| 2026-12-12T17:46:33+09:00 | r16-lr5e-5-pt3/fold-4/train | 완료 594초 |
| 2026-12-12T17:46:33+09:00 | r16-lr2e-4-pt3/fold-4/train | 완료 576초 |
| 2026-12-12T17:46:33+09:00 | r4-lr2e-4-pt3/fold-4/generate | 완료 101초 |
| 2026-12-12T17:46:33+09:00 | r16-lr5e-5-pt3/fold-4/generate | 실행 중 |
| 2026-12-12T17:46:33+09:00 | r16-lr2e-4-pt3/fold-4/generate | 실행 중 |
| 2026-12-12T17:46:33+09:00 | r4-lr2e-4-pt3/fold-4 | 완료 |
| 2026-12-12T17:46:33+09:00 | r4-lr2e-4-pt1/fold-0/train | 실행 중 |
| 2026-12-12T17:48:34+09:00 | r16-lr5e-5-pt3/fold-4/generate | 완료 99초 |
| 2026-12-12T17:48:34+09:00 | r16-lr2e-4-pt3/fold-4/generate | 완료 105초 |
| 2026-12-12T17:48:34+09:00 | r16-lr5e-5-pt3/fold-4 | 완료 |
| 2026-12-12T17:48:34+09:00 | r4-lr5e-5-pt3/fold-0/train | 실행 중 |
| 2026-12-12T17:48:34+09:00 | r16-lr2e-4-pt3/fold-4 | 완료 |
| 2026-12-12T17:48:34+09:00 | r16-lr5e-5-pt1/fold-0/train | 실행 중 |
| 2026-12-12T17:50:36+09:00 | r4-lr2e-4-pt1/fold-0/train | 완료 249초 |
| 2026-12-12T17:50:36+09:00 | r4-lr2e-4-pt1/fold-0/generate | 실행 중 |
| 2026-12-12T17:52:38+09:00 | r64-lr2e-4-pt3/fold-2/train | 완료 542초 |
| 2026-12-12T17:52:38+09:00 | r16-lr5e-5-pt1/fold-0/train | 완료 258초 |
| 2026-12-12T17:52:38+09:00 | r4-lr2e-4-pt1/fold-0/generate | 완료 98초 |
| 2026-12-12T17:52:38+09:00 | r16-lr5e-5-pt1/fold-0/generate | 실행 중 |
| 2026-12-12T17:52:38+09:00 | r4-lr2e-4-pt1/fold-0 | 완료 |
| 2026-12-12T17:52:38+09:00 | r4-lr2e-4-pt1/fold-1/train | 실행 중 |
| 2026-12-12T17:52:38+09:00 | r64-lr2e-4-pt3/fold-2/generate | 실행 중 |
| 2026-12-12T17:54:40+09:00 | r16-lr5e-5-pt1/fold-0/generate | 완료 98초 |
| 2026-12-12T17:54:40+09:00 | r16-lr5e-5-pt1/fold-0 | 완료 |
| 2026-12-12T17:54:40+09:00 | r16-lr5e-5-pt1/fold-1/train | 실행 중 |
| 2026-12-12T17:56:42+09:00 | r4-lr5e-5-pt3/fold-0/train | 완료 545초 |
| 2026-12-12T17:56:42+09:00 | r4-lr2e-4-pt1/fold-1/train | 완료 242초 |
| 2026-12-12T17:56:42+09:00 | r4-lr2e-4-pt1/fold-1/generate | 실행 중 |
| 2026-12-12T17:56:42+09:00 | r4-lr5e-5-pt3/fold-0/generate | 실행 중 |
| 2026-12-12T17:58:44+09:00 | r64-lr2e-4-pt3/fold-2/generate | 완료 289초 |
| 2026-12-12T17:58:44+09:00 | r16-lr5e-5-pt1/fold-1/train | 완료 241초 |
| 2026-12-12T17:58:44+09:00 | r4-lr2e-4-pt1/fold-1/generate | 완료 88초 |
| 2026-12-12T17:58:44+09:00 | r4-lr5e-5-pt3/fold-0/generate | 완료 100초 |
| 2026-12-12T17:58:44+09:00 | r64-lr2e-4-pt3/fold-2 | 완료 |
| 2026-12-12T17:58:44+09:00 | r64-lr2e-4-pt3/fold-3/train | 실행 중 |
| 2026-12-12T17:58:44+09:00 | r16-lr5e-5-pt1/fold-1/generate | 실행 중 |
| 2026-12-12T17:58:44+09:00 | r4-lr2e-4-pt1/fold-1 | 완료 |
| 2026-12-12T17:58:44+09:00 | r4-lr2e-4-pt1/fold-2/train | 실행 중 |
| 2026-12-12T17:58:44+09:00 | r4-lr5e-5-pt3/fold-0 | 완료 |
| 2026-12-12T17:58:44+09:00 | r4-lr5e-5-pt3/fold-1/train | 실행 중 |
| 2026-12-12T18:00:46+09:00 | r16-lr5e-5-pt1/fold-1/generate | 완료 89초 |
| 2026-12-12T18:00:46+09:00 | r16-lr5e-5-pt1/fold-1 | 완료 |
| 2026-12-12T18:00:46+09:00 | r16-lr5e-5-pt1/fold-2/train | 실행 중 |
| 2026-12-12T18:02:48+09:00 | r4-lr2e-4-pt1/fold-2/train | 완료 253초 |
| 2026-12-12T18:02:48+09:00 | r4-lr2e-4-pt1/fold-2/generate | 실행 중 |
| 2026-12-12T18:04:50+09:00 | r16-lr5e-5-pt1/fold-2/train | 완료 263초 |
| 2026-12-12T18:04:50+09:00 | r4-lr2e-4-pt1/fold-2/generate | 완료 95초 |
| 2026-12-12T18:04:50+09:00 | r16-lr5e-5-pt1/fold-2/generate | 완료 93초 |
| 2026-12-12T18:04:50+09:00 | r4-lr2e-4-pt1/fold-2 | 완료 |
| 2026-12-12T18:04:50+09:00 | r4-lr2e-4-pt1/fold-3/train | 실행 중 |
| 2026-12-12T18:04:50+09:00 | r16-lr5e-5-pt1/fold-2 | 완료 |
| 2026-12-12T18:04:50+09:00 | r16-lr5e-5-pt1/fold-3/train | 실행 중 |
| 2026-12-12T18:06:51+09:00 | r64-lr2e-4-pt3/fold-3/train | 완료 558초 |
| 2026-12-12T18:06:51+09:00 | r64-lr2e-4-pt3/fold-3/generate | 실행 중 |
| 2026-12-12T18:08:54+09:00 | r4-lr5e-5-pt3/fold-1/train | 완료 577초 |
| 2026-12-12T18:08:54+09:00 | r4-lr2e-4-pt1/fold-3/train | 완료 243초 |
| 2026-12-12T18:08:54+09:00 | r16-lr5e-5-pt1/fold-3/train | 완료 235초 |
| 2026-12-12T18:08:54+09:00 | r64-lr2e-4-pt3/fold-3/generate | 완료 120초 |
| 2026-12-12T18:08:54+09:00 | r4-lr2e-4-pt1/fold-3/generate | 실행 중 |
| 2026-12-12T18:08:54+09:00 | r4-lr5e-5-pt3/fold-1/generate | 실행 중 |
| 2026-12-12T18:08:54+09:00 | r64-lr2e-4-pt3/fold-3 | 완료 |
| 2026-12-12T18:08:54+09:00 | r64-lr2e-4-pt3/fold-4/train | 실행 중 |
| 2026-12-12T18:08:54+09:00 | r16-lr5e-5-pt1/fold-3/generate | 실행 중 |
| 2026-12-12T18:10:56+09:00 | r4-lr2e-4-pt1/fold-3/generate | 완료 117초 |
| 2026-12-12T18:10:56+09:00 | r4-lr5e-5-pt3/fold-1/generate | 완료 106초 |
| 2026-12-12T18:10:56+09:00 | r16-lr5e-5-pt1/fold-3/generate | 완료 109초 |
| 2026-12-12T18:10:56+09:00 | r4-lr5e-5-pt3/fold-1 | 완료 |
| 2026-12-12T18:10:56+09:00 | r4-lr5e-5-pt3/fold-2/train | 실행 중 |
| 2026-12-12T18:10:56+09:00 | r4-lr2e-4-pt1/fold-3 | 완료 |
| 2026-12-12T18:10:56+09:00 | r4-lr2e-4-pt1/fold-4/train | 실행 중 |
| 2026-12-12T18:10:56+09:00 | r16-lr5e-5-pt1/fold-3 | 완료 |
| 2026-12-12T18:10:56+09:00 | r16-lr5e-5-pt1/fold-4/train | 실행 중 |
| 2026-12-12T18:15:00+09:00 | r4-lr2e-4-pt1/fold-4/train | 완료 259초 |
| 2026-12-12T18:15:00+09:00 | r16-lr5e-5-pt1/fold-4/train | 완료 265초 |
| 2026-12-12T18:15:00+09:00 | r4-lr2e-4-pt1/fold-4/generate | 실행 중 |
| 2026-12-12T18:15:00+09:00 | r16-lr5e-5-pt1/fold-4/generate | 실행 중 |
| 2026-12-12T18:17:01+09:00 | r4-lr2e-4-pt1/fold-4/generate | 완료 99초 |
| 2026-12-12T18:17:01+09:00 | r16-lr5e-5-pt1/fold-4/generate | 완료 113초 |
| 2026-12-12T18:17:01+09:00 | r4-lr2e-4-pt1/fold-4 | 완료 |
| 2026-12-12T18:17:01+09:00 | r64-lr2e-4-pt1/fold-0/train | 실행 중 |
| 2026-12-12T18:17:01+09:00 | r16-lr5e-5-pt1/fold-4 | 완료 |
| 2026-12-12T18:17:01+09:00 | r64-lr5e-5-pt3/fold-0/train | 실행 중 |
| 2026-12-12T18:19:03+09:00 | r64-lr2e-4-pt3/fold-4/train | 완료 552초 |
| 2026-12-12T18:19:03+09:00 | r4-lr5e-5-pt3/fold-2/train | 완료 548초 |
| 2026-12-12T18:19:03+09:00 | r64-lr2e-4-pt3/fold-4/generate | 실행 중 |
| 2026-12-12T18:19:03+09:00 | r4-lr5e-5-pt3/fold-2/generate | 실행 중 |
| 2026-12-12T18:21:05+09:00 | r64-lr2e-4-pt1/fold-0/train | 완료 253초 |
| 2026-12-12T18:21:05+09:00 | r64-lr2e-4-pt3/fold-4/generate | 완료 102초 |
| 2026-12-12T18:21:05+09:00 | r4-lr5e-5-pt3/fold-2/generate | 완료 91초 |
| 2026-12-12T18:21:05+09:00 | r64-lr2e-4-pt1/fold-0/generate | 기한이 지나 시작하지 않음 |
| 2026-12-12T18:21:05+09:00 | r4-lr5e-5-pt1/fold-0/train | 기한이 지나 시작하지 않음 |
| 2026-12-12T18:21:05+09:00 | r64-lr5e-5-pt1/fold-0/train | 기한이 지나 시작하지 않음 |
| 2026-12-12T18:21:05+09:00 | r64-lr2e-4-pt3/fold-4 | 완료 |
| 2026-12-12T18:21:05+09:00 | r4-lr5e-5-pt3/fold-2 | 완료 |
| 2026-12-12T18:21:05+09:00 | r4-lr5e-5-pt3/fold-3/train | 기한이 지나 시작하지 않음 |
| 2026-12-12T18:23:07+09:00 | r64-lr5e-5-pt3/fold-0/train | 완료 278초 |
| 2026-12-12T18:23:07+09:00 | r64-lr5e-5-pt3/fold-0/generate | 기한이 지나 시작하지 않음 |

## 실패·중단·회수

첫 실행 상태를 수집한 Windows 프로세스의 한글 출력이 깨져 로컬 수집기만 UTF-8로 교체했다. pod의 sweep 실행은 한 번이었다.
다운로드 2026-12-12T18:23:16+09:00, 종료 코드 0

~~~~text
SHA-256 b4733c24135738175250f3015bc024b9e12b7cdd94e18b0e0bed7214c43f938a responses 1190
~~~~

## 실행 명령

Windows 준비와 최초 접속 명령.

~~~~text
git -c safe.directory=D:/Code/OLCA fetch origin claude/pensive-mendel-wqjv1v
git -c safe.directory=D:/Code/OLCA merge --ff-only 42a2e17
git -c safe.directory=D:/Code/OLCA status --porcelain --untracked-files=no
Test-Path -LiteralPath experiments/sweep
cd tools/runpod-sweep
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B build_payload.py
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py connect 38.147.83.12 47489
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py prepare 38.147.83.12 47489
D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
~~~~


~~~~text
2026-12-12T16:47:16+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:47:54+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:48:31+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:48:34+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "tail -30 /root/olca-control/setup.log"
2026-12-12T16:48:36+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py start 38.147.83.12 47489
2026-12-12T16:48:54+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:48:56+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T16:49:38+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:49:40+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T16:51:40+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:51:42+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T16:53:41+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:53:44+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T16:55:43+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:55:45+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T16:57:45+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:57:47+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T16:59:47+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T16:59:49+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:01:49+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:01:51+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:03:51+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:03:53+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:05:53+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:05:55+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:07:55+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:07:57+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:09:57+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:09:59+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:11:59+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:12:01+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:14:01+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:14:04+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:16:03+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:16:05+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:18:04+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:18:07+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:20:06+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:20:09+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:22:09+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:22:11+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:24:10+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:24:13+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:26:12+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:26:15+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:28:14+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:28:16+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:30:15+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:30:18+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:32:17+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:32:20+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:34:19+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:34:21+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:36:21+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:36:23+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:38:23+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:38:25+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:40:25+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:40:27+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:42:26+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:42:29+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:44:28+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:44:30+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:46:30+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:46:33+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:48:32+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:48:34+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:50:34+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:50:36+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:52:35+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:52:38+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:54:37+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:54:40+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:56:39+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:56:42+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T17:58:42+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T17:58:44+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:00:44+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:00:46+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:02:45+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:02:48+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:04:47+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:04:50+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:06:49+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:06:51+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:08:51+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:08:54+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:10:54+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:10:56+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:12:55+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:12:58+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:14:57+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:15:00+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:16:59+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:17:01+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:19:01+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:19:03+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:21:03+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:21:05+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:23:04+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py status 38.147.83.12 47489
2026-12-12T18:23:07+09:00 ssh -o BatchMode=yes -o ConnectTimeout=8 -i C:\Users\grim6\.ssh\id_ed25519 -p 47489 root@38.147.83.12 "pgrep -f '^[^ ]*python[^ ]* scripts/finetune/sweep[.]py( |$)' || echo none"
2026-12-12T18:23:09+09:00 D:\genai-test\release-20261203-3.3b\GenAILab\runtime-main\python.exe -B pod.py download 38.147.83.12 47489
~~~~

## Windows 집계 명령

지정 Python으로 저장소 루트에서 다음 Python 코드를 실행했다.

~~~~text
from collections import Counter
from pathlib import Path
import json,re
root=Path("experiments/sweep")
read=lambda p:json.loads(p.read_text(encoding="utf8"))
status=read(root/"sweep-status.json")
stdout=(root/"sweep-stdout.txt").read_text(encoding="utf8").splitlines()[-5:]
sets="r16-lr2e-4-pt3 r4-lr2e-4-pt3 r16-lr2e-4-pt1 r16-lr5e-5-pt3 r64-lr2e-4-pt3 r4-lr2e-4-pt1 r4-lr5e-5-pt3 r16-lr5e-5-pt1 r64-lr2e-4-pt1 r64-lr5e-5-pt3 r4-lr5e-5-pt1 r64-lr5e-5-pt1".split()
cols="rank alpha learningRate maxPerTask seed examples updates meanLossPerEpoch adapterSha256PerEpoch seconds peakReservedGib".split()
genCols="gpu torch versions batchSize generation baseRevision".split()
groups=[];training=[];generations={};limited=Counter();matches=Counter()
for name in ["base",*sets]:
 d=root/name;ts={p.parent.name:read(p) for p in sorted(d.glob("fold-*/train.json"))}
 training.extend([[name,k,*[v[c] for c in cols]] for k,v in ts.items()])
 gp=d/"gen/generation.json";g=read(gp) if gp.exists() else {}
 if g:generations[name]={k:g[k] for k in genCols}
 for model,meta in g.get("models",{}).items():
  if name=="base":continue
  m=re.fullmatch(re.escape(name)+r"-e(\d+)-fold(\d+)",model)
  if not m or "fold-"+m[2] not in ts:matches["unverified"]+=1;continue
  digest=ts["fold-"+m[2]]["adapterSha256PerEpoch"][int(m[1])-1]
  matches["match" if digest and digest==meta["digest"] else "mismatch"]+=1
 count=0;rp=d/"gen/responses.jsonl"
 if rp.exists():
  with rp.open(encoding="utf8") as fh:
   for line in fh:
    row=json.loads(line);count+=1
    if row["done_reason"]=="length":limited[row["model"]]+=1
 groups.append([name,len(ts),len(g.get("models",{})),count])
~~~~


## Claude의 해석

이 실행은 학습과 답안 생성까지입니다. 판정을 하지 않았으므로 **어느 조합이 나은지는 아직 아무것도 말할 수 없습니다.**

### 얻은 것

| 항목 | 값 |
|---|---|
| 묶음 다섯 개가 모두 끝난 벌 | 7개 (에폭 3개씩, 조합 21개) |
| 일부만 끝난 벌 | `r4-lr5e-5-pt3` 묶음 3개 (조합 3개, 과제 30개 기준) |
| 답안이 없는 벌 | 4개 (`r64-lr2e-4-pt1`, `r64-lr5e-5-pt3`는 학습 1회만, 나머지 둘은 시작 전) |
| 응답 | 1,190줄 (기반 50 + 조합 1,140) |
| 어댑터 해시 대조 | 114개 모두 일치 |
| 길이 제한에 걸린 응답 | 1개 (`r64-lr2e-4-pt3-e2-fold2`) |

끝난 벌 7개로 견줄 수 있는 쌍:

- 랭크: 4 / 16 / 64 (학습률 2e-4, 과제당 3), 4 / 16 (학습률 2e-4, 과제당 1)
- 학습률: 5e-5 / 2e-4 (랭크 16, 과제당 3과 1 각각)
- 과제당 예시: 1 / 3 (랭크 4와 16의 학습률 2e-4, 랭크 16의 학습률 5e-5)
- 에폭: 모든 벌에서 1 / 2 / 3

랭크 64와 낮은 학습률의 조합, 랭크 4와 낮은 학습률의 조합은 비었습니다.

### 읽을 때 주의

- 학습 손실은 모든 벌에서 에폭마다 내려갔고, 과제당 예시 1개인 벌이 가장 낮습니다(3에폭 0.03~0.08). 예시가 적어 외우기 쉬웠다는 뜻일 뿐, 본 적 없는 문제의 통과와는 관계가 확인되지 않았습니다. 누출 대조에서 본 것처럼 이 학습은 예시를 잘 외웁니다.
- 답안은 A6000에서 10개씩 함께 계산했습니다. RTX 4060 서버의 기록(기반 1차 36)과 섞지 않고, 같은 조건으로 만든 `base-fold<k>` 답안과 견줍니다.
- 준비 문서에 적은 "가진 장비로 먼저 확인"(재생 판정의 1차 결과가 A/A 기록과 같은지)은 하지 않은 채 실행했습니다. 그래서 판정의 첫 단계로 기반 답안 50개의 1차 통과 수를 먼저 보고, 4060 기록(36)과 크게 다르면 조합 판정 전에 멈춥니다. 같은 값이 나와야 하는 것은 아닙니다(GPU와 함께 계산한 수가 다릅니다).
- 조합마다 학습 시드는 하나입니다. 50개 중 8개 안팎의 차이는 시드만 바꾼 것과 구별되지 않습니다.

### 기타

- 보고서 첫 줄대로 보고 시점에 pod가 켜져 있었습니다. 콘솔에서 정지했는지 확인이 필요합니다. T0부터 내려받기까지 96.8분이었습니다.
- 보고서에 답안 본문은 없습니다. `responses.jsonl`은 커밋되지 않았습니다.

### 다음

노트북에서 재생 서버로 1,190개를 판정합니다. 도구는 `scripts/finetune/judge-sweep.py`입니다.
