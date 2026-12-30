# Local model scorecard: qwen2.5, llama3.1 and llama3.2

Five models on the same 228 MMLU questions, recorded on one laptop on 2026-12-29 (llama3.1 8B on 2026-12-30). Guessing would score 25%.

## Results

| Metric | llama3.2 3B | llama3.1 8B | qwen2.5 3B | qwen2.5 7B | qwen2.5 14B |
|---|---|---|---|---|---|
| Accuracy | 61.8% | 66.7% | 60.5% | 72.8% | 75.4% |
| Correct | 141 of 228 | 152 of 228 | 138 of 228 | 166 of 228 | 172 of 228 |
| 95% range for accuracy | 55.4% to 67.9% | 60.3% to 72.5% | 54.1% to 66.6% | 66.7% to 78.2% | 69.5% to 80.6% |
| Coverage | 100% | 100% | 100% | 100% | 100% |
| ECE | 0.253 | 0.299 | 0.393 | 0.218 | 0.226 |
| p50 latency | 283 ms | 841 ms | 260 ms | 772 ms | 1941 ms |
| p95 latency | 390 ms | 1058 ms | 314 ms | 926 ms | 2701 ms |
| Slowest answer | 448 ms | 1287 ms | 414 ms | 1035 ms | 3024 ms |
| Where it ran | 100% GPU | 75% GPU, 25% CPU | 100% GPU | 84% GPU, 16% CPU | 43% GPU, 57% CPU |
| Model revision | `a80c4f17acd5` | `46e0c10c039e` | `357c53fb659c` | `845dbda0ea48` | `7cdf5a0187d5` |

## Model against model

Each row compares two models question by question. If the range includes 0, the difference could be chance.

| Comparison | Only the first right | Only the second right | Accuracy change | 95% range |
|---|---|---|---|---|
| llama3.2 3B to llama3.1 8B | 19 | 30 | +4.8 points | -1.2 to +10.8 |
| llama3.2 3B to qwen2.5 3B | 25 | 22 | -1.3 points | -7.2 to +4.6 |
| llama3.2 3B to qwen2.5 7B | 16 | 41 | +11.0 points | +4.6 to +17.3 |
| llama3.2 3B to qwen2.5 14B | 19 | 50 | +13.6 points | +6.7 to +20.5 |
| llama3.1 8B to qwen2.5 3B | 36 | 22 | -6.1 points | -12.6 to +0.4 |
| llama3.1 8B to qwen2.5 7B | 18 | 32 | +6.1 points | +0.1 to +12.2 |
| llama3.1 8B to qwen2.5 14B | 17 | 37 | +8.8 points | +2.6 to +15.0 |
| qwen2.5 3B to qwen2.5 7B | 12 | 40 | +12.3 points | +6.3 to +18.3 |
| qwen2.5 3B to qwen2.5 14B | 12 | 46 | +14.9 points | +8.7 to +21.2 |
| qwen2.5 7B to qwen2.5 14B | 17 | 23 | +2.6 points | -2.8 to +8.1 |

## Can the confidence be trusted?

What each model was right about, grouped by the confidence it stated (rounded to three decimals).

| Model | Stated confidence | Answers | Actually right |
|---|---|---|---|
| llama3.2 3B | 0.2 | 1 | 0% (0) |
| llama3.2 3B | 0.8 | 84 | 60% (50) |
| llama3.2 3B | 0.81 | 1 | 100% (1) |
| llama3.2 3B | 0.85 | 1 | 0% (0) |
| llama3.2 3B | 0.9 | 113 | 66% (75) |
| llama3.2 3B | 0.999 | 2 | 50% (1) |
| llama3.2 3B | 1 | 26 | 54% (14) |
| llama3.1 8B | 0.8 | 15 | 33% (5) |
| llama3.1 8B | 0.9 | 48 | 77% (37) |
| llama3.1 8B | 1 | 165 | 67% (110) |
| qwen2.5 3B | 0.8 | 2 | 0% (0) |
| qwen2.5 3B | 0.95 | 1 | 0% (0) |
| qwen2.5 3B | 1 | 225 | 61% (138) |
| qwen2.5 7B | 0.75 | 1 | 100% (1) |
| qwen2.5 7B | 0.85 | 17 | 65% (11) |
| qwen2.5 7B | 0.9 | 1 | 0% (0) |
| qwen2.5 7B | 0.95 | 200 | 73% (146) |
| qwen2.5 7B | 1 | 9 | 89% (8) |
| qwen2.5 14B | 0.9 | 16 | 56% (9) |
| qwen2.5 14B | 0.95 | 56 | 77% (43) |
| qwen2.5 14B | 1 | 156 | 77% (120) |

All five are overconfident, so a rule such as "accept above 0.9" would let many wrong answers through.

## Reading the results

- The qwen2.5 7B is the best fit for this laptop: clearly more accurate than both 3B models, and about 2.5 times faster than the 14B.
- llama3.1 8B is no better a choice than the qwen2.5 7B here: it scored 6.1 points lower and was slightly slower. The accuracy gap is borderline: the range only just excludes 0, and an exact test on the same answers gives p = 0.065.
- llama3.1 8B scored 4.8 points above llama3.2 3B and 6.1 above qwen2.5 3B, but both ranges include 0, so 228 questions do not settle it. It took about 3 times as long per question.
- The two 3B models are tied. The 14B's lead over the 7B is also too small to tell apart from chance with 228 questions.
- llama3.2 3B has a lower ECE than qwen2.5 3B mainly because it states lower confidence. It is not better at knowing when it is right.
- The latencies describe this laptop. The 7B, 8B and 14B do not fit fully on its 6 GB GPU.
- Do not compare these scores with published MMLU results, which use a different setup and all 14,042 questions.

## Setup

- Compression: 4-bit (Q4_K_M) for every model
- Hardware: NVIDIA GeForce RTX 3050 6GB Laptop GPU, 6144 MiB, Ollama 0.40.26, laptop, WSL2
- Prompt: `structured-classification-v1+json-schema`, temperature 0, 60 second limit per question
- Confidence: model self-report, not calibrated probability
- Labels SHA-256: `0fac11d7c09101959308d255c884af69f963689b43057ded0e7a898cd28356b8`
- Questions: [`cases.json`](../cases.json), described in [`SOURCE.md`](../SOURCE.md)
- Full scorecards: [llama3.2 3B](llama3.2-3b-vs-qwen2.5-3b.json), [llama3.1 8B](llama3.1-8b-vs-llama3.2-3b.json), [qwen2.5 3B](3b-scorecard.json), [qwen2.5 7B](7b-vs-3b.json), [qwen2.5 14B](14b-vs-3b.json)
