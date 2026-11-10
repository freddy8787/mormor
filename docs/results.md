# Results

Current numbers for the recommended cheatsheet ([`v7`](../cheatsheets/v7.md)) on the latest tested version of each model. Older models and cheatsheet versions live in [history.md](./history.md); methodology and reproduction steps in [`bench/README.md`](../bench/README.md).

**Setup.** 5 scenarios × 3 variants × 50 runs per model — 850 calls per variant, Haiku, Sonnet and Opus measured in one October 2026 run; Fable 5.2 in November 2026, with its baselines measured the same day. Variants: **baseline** (plain prose), **terse** ("be concise", no protocol), **mormor** (the v7 cheatsheet).

## Headline

| model | variant | billed Δ | response size | latency | quality (rubric) | quality (combined) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Haiku 5.5** | baseline | — | 1.00× | 6.3s | 4.74 | 100% |
| | terse | -34% | 0.65× | 5.0s | 4.78 | 98% |
| | **mormor** | **-56%** | **0.45×** | **3.9s** | 4.73 | 96% |
| **Sonnet 5.5** | baseline | — | 1.00× | 8.5s | 4.70 | 100% |
| | terse | -28% | 0.70× | 6.7s | 4.71 | 100% |
| | **mormor** | **-47%** | **0.49×** | **5.3s** | 4.75 | 104% |
| **Opus 5.5** | baseline | — | 1.00× | 10.0s | 4.80 | 100% |
| | terse | -24% | 0.74× | 8.2s | 4.77 | 99% |
| | **mormor** | **-54%** | **0.39×** | **5.6s** | 4.80 | 101% |
| **Fable 5.2** | baseline | — | 1.00× | 9.8s | 4.68 | 100% |
| | terse | -14% | 0.86× | 8.5s | 4.66 | 98% |
| | **mormor** | **-38%** | **0.45×** | **6.5s** | 4.51 | 99% |

Mormor answers are 0.39–0.49× the size of plain prose, cost 38–56% less, and arrive 33–44% faster. Asking for concise prose gets about half of that saving. Quality holds: the rubric score is within 0.05 of baseline on Haiku, Sonnet and Opus (0.17 below on Fable 5.2), and combined quality (see [below](#how-quality-is-measured)) is 96–104% of baseline.

## Per scenario

**Billed cost, mormor vs baseline**

| scenario | haiku 5.5 | sonnet 5.5 | opus 5.5 | fable 5.2 |
| --- | ---: | ---: | ---: | ---: |
| `single_round_trip` — planning task | -56% | -44% | -58% | -39% |
| `branching` — security review with severity table | -57% | -42% | -48% | -32% |
| `multi_turn` — 5-turn debugging conversation | -51% | -39% | -42% | -23% |
| `high_frequency` — one-line email classification | +2% | +7% | +7% | +1% |
| `delegated_chain` — 5-hop agent fan-out | **-61%** | **-60%** | **-66%** | **-52%** |

**Response size, terse / mormor vs baseline**

| scenario | haiku 5.5 | sonnet 5.5 | opus 5.5 | fable 5.2 |
| --- | ---: | ---: | ---: | ---: |
| `single_round_trip` | -42% / **-57%** | -31% / **-47%** | -30% / **-61%** | -13% / **-56%** |
| `branching` | -33% / **-48%** | -38% / **-46%** | -39% / **-57%** | -19% / **-47%** |
| `multi_turn` | -25% / **-46%** | -27% / **-42%** | -23% / **-46%** | -15% / **-43%** |
| `high_frequency` | -15% / **-25%** | -10% / **-19%** | -6% / **-20%** | +2% / **-28%** |
| `delegated_chain` | -38% / **-66%** | -29% / **-70%** | -18% / **-75%** | -11% / **-69%** |

**Quality (rubric), baseline / terse / mormor**

| scenario | haiku 5.5 | sonnet 5.5 | opus 5.5 | fable 5.2 |
| --- | ---: | ---: | ---: | ---: |
| `single_round_trip` | 4.88 / 4.68 / 4.88 | 5.00 / 4.96 / 4.94 | 5.00 / 4.98 / 5.00 | 5.00 / 4.98 / 4.94 |
| `branching` | 5.00 / 5.00 / 5.00 | 5.00 / 5.00 / 5.00 | 5.00 / 5.00 / 4.98 | 4.58 / 4.50 / 4.62 |
| `multi_turn` | 4.66 / 4.70 / **4.44** | 4.59 / 4.62 / **4.34** | 4.71 / 4.68 / **4.48** | 4.39 / 4.38 / **4.04** |
| `high_frequency` | 5.00 / 5.00 / 5.00 | 5.00 / 5.00 / 5.00 | 5.00 / 5.00 / 5.00 | 5.00 / 5.00 / 5.00 |
| `delegated_chain` | 4.48 / 4.62 / **4.66** | 4.38 / 4.40 / **4.84** | 4.60 / 4.53 / **4.83** | 4.61 / 4.56 / **4.38** |

### Where it shines

- **Agent-to-agent chains.** `delegated_chain` is the strongest scenario on every model: -52% to -66% billed, responses a quarter to a third the size of prose, and side by side mormor beats prose on all four models (57–61% of pairs). Compression compounds across hops, and a labeled brief hands the child the task without pre-solving it.
- **Planning and reviews.** `single_round_trip` and `branching` save 32–58% at the same quality as prose.
- **Long conversations.** `multi_turn` saves 23–51%: every follow-up re-reads the conversation so far, and shorter turns keep that history small.

### Where it doesn't pay as much

- **One-line answers.** `high_frequency` costs 1–7% more than plain prose: a one-line answer leaves little to compress, and every call still reads the cheatsheet from cache. Mormor's answers are 19–28% shorter, which almost pays for that read.
- **Debugging follow-ups score lower on the rubric** (4.04–4.48 vs 4.39–4.71 for prose). Side by side the gap closes on Sonnet, Opus and Fable — part of it is the grader reacting to the labeled format — but Haiku's follow-ups stay behind, leaning on the user's own evidence less than prose does.

## How quality is measured

Two measures, combined into one number:

- **Rubric score (1–5).** Claude Haiku 5.5 grades each answer on its own against 5 scenario-specific criteria. Graded one at a time, dense labeled text reads as less complete, so this score leans slightly against the format.
- **Head-to-head.** The same grader sees the mormor (or terse) answer and the baseline answer to the same prompt side by side, against the same criteria, and picks the one that delivers more of what the request needs — or a tie. Extra detail and formatting count for nothing. Every pair is judged in both orders, since the grader slightly favours whichever answer it reads first.
- **Combined quality** = the average of (rubric ÷ baseline rubric) and (head-to-head share × 2, a tie counting half). Baseline is 100% by definition; above 100% means better than plain prose.

## How cost and speed are computed

- **Aggregates are scenario-equal.** For billed cost and response size, the per-scenario mean is summed over the 5 scenarios, then compared — every scenario counts the same regardless of how many calls it makes. Latency is the mean over every call.
- **Cost is all-in.** Billed cost uses the API's `output_tokens`, which include extended-thinking tokens, weighted like Anthropic's pricing: input 1.0, cache write 1.25, cache read 0.10, output 5.0. Runs use the SDK's `effort='low'`.
- **Response size** is visible output only (thinking excluded) and does not depend on caching — the cleanest comparison across models and CLI versions.
- **Caching.** Billed savings assume the cheatsheet caches. The system prompt is cached as its own entry only above Anthropic's [minimum cacheable length](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — 512 tokens on the current models; v7 is about 760. Every call reads it from cache at a tenth of the input price, so 100 tokens of cheatsheet cost the same as 2 output tokens — rules that shorten answers pay for themselves. In the benchmark every prompt repeats across runs, so whole requests cache for all three variants; that narrows the billed gap without changing the compression.
- **Runaways.** Now and then a model loops on a code-investigation prompt until the output limit instead of answering — far more often in plain prose than in mormor. Runs containing one are excluded from every number here.
