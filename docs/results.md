# Results

Current numbers for the recommended cheatsheet ([`v7`](../cheatsheets/v7.md)) on the latest tested version of each model. Older models and cheatsheet versions live in [history.md](./history.md); methodology and reproduction steps in [`bench/README.md`](../bench/README.md).

**Setup.** 5 scenarios × 3 variants × 50 runs per model — 850 calls per variant, Haiku 5.5 measured in October 2026, Fable 5.2 in November, Sonnet 5.6 and Opus 5.6 in December, each with its baselines from the same run. Variants: **baseline** (plain prose), **terse** ("be concise", no protocol), **mormor** (the v7 cheatsheet).

## Headline

| model | variant | billed Δ | response size | latency | quality (rubric) | quality (combined) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Haiku 5.5** | baseline | — | 1.00× | 6.3s | 4.74 | 100% |
| | terse | -34% | 0.65× | 5.0s | 4.78 | 98% |
| | **mormor** | **-56%** | **0.45×** | **3.9s** | 4.73 | 96% |
| **Sonnet 5.6** | baseline | — | 1.00× | 5.6s | 4.81 | 100% |
| | terse | -18% | 0.81× | 4.8s | 4.81 | 99% |
| | **mormor** | **-35%** | **0.59×** | **4.0s** | 4.58 | 96% |
| **Opus 5.6** | baseline | — | 1.00× | 8.1s | 4.82 | 100% |
| | terse | -17% | 0.82× | 6.9s | 4.82 | 101% |
| | **mormor** | **-33%** | **0.63×** | **5.5s** | 4.68 | 103% |
| **Fable 5.2** | baseline | — | 1.00× | 9.8s | 4.68 | 100% |
| | terse | -14% | 0.86× | 8.5s | 4.66 | 98% |
| | **mormor** | **-38%** | **0.45×** | **6.5s** | 4.51 | 99% |

Mormor answers are 0.45–0.63× the size of plain prose, cost 33–56% less, and arrive 29–38% faster. Asking for concise prose gets about half of that saving. Combined quality (see [below](#how-quality-is-measured)) is 96–103% of baseline; the rubric score alone matches baseline on Haiku and sits 0.14–0.23 below it on Opus, Fable and Sonnet.

The 5.6 models save less than 5.5 did ([history](./history.md)): Sonnet 5.6 already writes shorter prose, and Opus 5.6 writes longer answers under the cheatsheet.

## Per scenario

**Billed cost, mormor vs baseline**

| scenario | haiku 5.5 | sonnet 5.6 | opus 5.6 | fable 5.2 |
| --- | ---: | ---: | ---: | ---: |
| `single_round_trip` — planning task | -56% | -28% | -10% | -39% |
| `branching` — security review with severity table | -57% | -20% | -33% | -32% |
| `multi_turn` — 5-turn debugging conversation | -51% | -21% | -16% | -23% |
| `high_frequency` — one-line email classification | +2% | +6% | +6% | +1% |
| `delegated_chain` — 5-hop agent fan-out | **-61%** | **-54%** | **-57%** | **-52%** |

**Response size, terse / mormor vs baseline**

| scenario | haiku 5.5 | sonnet 5.6 | opus 5.6 | fable 5.2 |
| --- | ---: | ---: | ---: | ---: |
| `single_round_trip` | -42% / **-57%** | -22% / **-32%** | -21% / **-12%** | -13% / **-56%** |
| `branching` | -33% / **-48%** | -21% / **-33%** | -20% / **-41%** | -19% / **-47%** |
| `multi_turn` | -25% / **-46%** | -14% / **-27%** | -10% / **-23%** | -15% / **-43%** |
| `high_frequency` | -15% / **-25%** | -4% / **-25%** | +3% / **-21%** | +2% / **-28%** |
| `delegated_chain` | -38% / **-66%** | -19% / **-64%** | -21% / **-65%** | -11% / **-69%** |

**Quality (rubric), baseline / terse / mormor**

| scenario | haiku 5.5 | sonnet 5.6 | opus 5.6 | fable 5.2 |
| --- | ---: | ---: | ---: | ---: |
| `single_round_trip` | 4.88 / 4.68 / 4.88 | 4.94 / 4.88 / 5.00 | 5.00 / 4.92 / 5.00 | 5.00 / 4.98 / 4.94 |
| `branching` | 5.00 / 5.00 / 5.00 | 4.98 / 4.98 / 5.00 | 4.94 / 4.98 / 5.00 | 4.58 / 4.50 / 4.62 |
| `multi_turn` | 4.66 / 4.70 / **4.44** | 4.52 / 4.50 / **4.05** | 4.53 / 4.52 / **4.26** | 4.39 / 4.38 / **4.04** |
| `high_frequency` | 5.00 / 5.00 / 5.00 | 5.00 / 5.00 / 5.00 | 5.00 / 5.00 / 5.00 | 5.00 / 5.00 / 5.00 |
| `delegated_chain` | 4.48 / 4.62 / **4.66** | 4.84 / 4.89 / **4.54** | 4.87 / 4.90 / **4.66** | 4.61 / 4.56 / **4.38** |

### Where it shines

- **Agent-to-agent chains.** `delegated_chain` is the strongest scenario on every model: -52% to -61% billed, responses about a third the size of prose, and side by side mormor beats prose on all four models (57–67% of pairs). Compression compounds across hops, and a labeled brief hands the child the task without pre-solving it.
- **Planning and reviews.** `single_round_trip` and `branching` save 20–57% at the same quality as prose. The exception is planning on Opus 5.6: 10%, where asking for concise prose saves more (20%).
- **Long conversations.** `multi_turn` saves 16–51%: every follow-up re-reads the conversation so far, and shorter turns keep that history small.

### Where it doesn't pay as much

- **One-line answers.** `high_frequency` costs 1–6% more than plain prose: a one-line answer leaves little to compress, and every call still reads the cheatsheet from cache. Mormor's answers are 21–28% shorter, which almost pays for that read.
- **Debugging follow-ups score lower on the rubric** (4.04–4.44 vs 4.39–4.66 for prose). Side by side the gap narrows on Opus and Fable — part of it is the grader reacting to the labeled format — but Haiku's and Sonnet's follow-ups stay behind.
- **Short briefs score lower on the rubric.** On Sonnet, Opus and Fable the `delegated_chain` rubric is 0.21–0.30 below prose, though side by side mormor wins. On the 5.6 models the gap comes from the briefs to the subagents; the reviews and the final synthesis score level with prose.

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
