# Results

Current numbers for the recommended cheatsheet ([`v8`](../cheatsheets/v8.md)) on the latest tested version of each model. Older models and cheatsheet versions live in [history.md](./history.md); methodology and reproduction steps in [`bench/README.md`](../bench/README.md).

**Setup.** 5 scenarios × 3 variants × 50 runs per model — 850 calls per variant. Variants: **baseline** (plain prose), **terse** ("be concise", no protocol), **mormor** (the v8 cheatsheet). Baseline and mormor were measured on 2026-12-23, terse on 2026-12-25 on the same setup.

## Headline

| model | variant | billed Δ | response size | latency | quality (rubric) | quality (combined) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Haiku 5.5** | baseline | — | 1.00× | 5.8s | 4.75 | 100% |
| | terse | -28% | 0.64× | 4.5s | 4.78 | 98% |
| | **mormor** | **-66%** | **0.35×** | **3.0s** | 4.54 | 92% |
| **Sonnet 5.6** | baseline | — | 1.00× | 5.7s | 4.70 | 100% |
| | terse | -22% | 0.79× | 4.9s | 4.70 | 100% |
| | **mormor** | **-54%** | **0.44×** | **3.5s** | 4.58 | 98% |
| **Opus 5.6** | baseline | — | 1.00× | 8.6s | 4.70 | 100% |
| | terse | -21% | 0.79× | 6.9s | 4.68 | 99% |
| | **mormor** | **-48%** | **0.47×** | **5.0s** | 4.63 | 103% |
| **Fable 5.2** | baseline | — | 1.00× | 10.6s | 4.77 | 100% |
| | terse | -19% | 0.79× | 8.8s | 4.79 | 99% |
| | **mormor** | **-52%** | **0.37×** | **5.7s** | 4.66 | 102% |

Mormor answers are 0.35–0.47× the size of plain prose, cost 48–66% less, and arrive 39–48% faster. Asking for concise prose saves 19–28%, less than half as much, at 98–100% quality. Combined quality (see [below](#how-quality-is-measured)) is level with prose on Sonnet, Opus and Fable (98–103%) and 92% on Haiku; the rubric score alone sits 0.07–0.21 below baseline.

These numbers aren't directly comparable with the ones published before 1.1.0, which were measured on an earlier benchmark setup. For v8 against v7 on the same setup, see [history.md](./history.md#v8-vs-v7).

## Per scenario

**Billed cost, mormor vs baseline**

| scenario | haiku 5.5 | sonnet 5.6 | opus 5.6 | fable 5.2 |
| --- | ---: | ---: | ---: | ---: |
| `single_round_trip` — planning task | -67% | -51% | -51% | -56% |
| `branching` — security review with severity table | -65% | -50% | -44% | -51% |
| `multi_turn` — 5-turn debugging conversation | -60% | -40% | -26% | -36% |
| `high_frequency` — one-line email classification | +1% | -3% | 0% | -2% |
| `delegated_chain` — 5-hop agent fan-out | **-72%** | **-68%** | **-66%** | **-66%** |

**Response size, terse / mormor vs baseline**

| scenario | haiku 5.5 | sonnet 5.6 | opus 5.6 | fable 5.2 |
| --- | ---: | ---: | ---: | ---: |
| `single_round_trip` | -41% / **-68%** | -27% / **-55%** | -26% / **-53%** | -17% / **-58%** |
| `branching` | -32% / **-55%** | -26% / **-48%** | -27% / **-47%** | -25% / **-55%** |
| `multi_turn` | -28% / **-58%** | -14% / **-46%** | -12% / **-36%** | -20% / **-60%** |
| `high_frequency` | -17% / **-24%** | -5% / **-35%** | -4% / **-31%** | -1% / **-31%** |
| `delegated_chain` | -40% / **-76%** | -19% / **-70%** | -21% / **-69%** | -23% / **-75%** |

**Quality (rubric), baseline / terse / mormor**

| scenario | haiku 5.5 | sonnet 5.6 | opus 5.6 | fable 5.2 |
| --- | ---: | ---: | ---: | ---: |
| `single_round_trip` | 4.64 / 4.50 / 4.54 | 4.92 / 4.74 / 4.78 | 4.96 / 4.60 / 4.82 | 5.00 / 4.94 / 4.94 |
| `branching` | 4.76 / 4.86 / 4.68 | 4.60 / 4.64 / 4.70 | 4.60 / 4.64 / 4.50 | 4.84 / 4.84 / 4.66 |
| `multi_turn` | 4.55 / 4.63 / 4.37 | 4.44 / 4.44 / 4.40 | 4.45 / 4.46 / 4.59 | 4.60 / 4.62 / 4.50 |
| `high_frequency` | 5.00 / 5.00 / 5.00 | 4.99 / 4.98 / 5.00 | 5.00 / 4.98 / 5.00 | 5.00 / 5.00 / 5.00 |
| `delegated_chain` | 4.72 / 4.75 / 4.21 | 4.64 / 4.68 / 4.27 | 4.61 / 4.61 / 4.29 | 4.64 / 4.70 / 4.43 |

### Where it shines

- **Agent-to-agent chains.** `delegated_chain` is the strongest scenario on every model: -66% to -72% billed, responses a quarter to a third the size of prose. Side by side mormor beats prose on Sonnet, Opus and Fable (56–65% of the points) and is level on Haiku. Compression compounds across hops, and a labeled brief hands the child the task without pre-solving it.
- **Planning and reviews.** `single_round_trip` and `branching` save 44–67%. Side by side they are level with prose, except planning on Haiku, where prose covers more.
- **Long conversations.** `multi_turn` saves 26–60%: every follow-up re-reads the conversation so far, and shorter turns keep that history small.

### Where it doesn't pay as much

- **One-line answers.** `high_frequency` costs about the same as plain prose (-3% to +1%): a one-line answer leaves little to compress, and every call still reads the cheatsheet from cache. Asking for concise prose does at least as well here (-3% to -5%, and -16% on Haiku).
- **Debugging follow-ups lose some detail.** Side by side with prose, `multi_turn` is close on Opus, slightly behind on Sonnet and Fable, and clearly behind on Haiku.
- **Short briefs score lower on the rubric.** The `delegated_chain` rubric is 0.21–0.51 below prose, mostly because of the very short briefs to the subagents.
- **Security reviews on Haiku.** Haiku 5.5 names the missing access check in 72% of prose reviews and in none of its mormor reviews. If that matters, ask for it by name.

## How quality is measured

Two measures, combined into one number:

- **Rubric score (1–5).** Claude Haiku 5.5 grades each answer on its own against 5 scenario-specific criteria. Graded one at a time, dense labeled text reads as less complete, so this score leans slightly against the format.
- **Head-to-head.** The same grader sees the mormor (or terse) answer and the baseline answer to the same prompt side by side, against the same criteria, and picks the one that delivers more of what the request needs — or a tie. Extra detail and formatting count for nothing. Every pair is judged in both orders, since the grader slightly favours whichever answer it reads first.
- **Combined quality** = the average of (rubric ÷ baseline rubric) and (head-to-head share × 2, a tie counting half). Baseline is 100% by definition; above 100% means better than plain prose.

## How cost and speed are computed

- **Aggregates are scenario-equal.** For billed cost and response size, the per-scenario mean is summed over the 5 scenarios, then compared — every scenario counts the same regardless of how many calls it makes. Latency is the mean over every call.
- **Cost is all-in.** Billed cost uses the API's `output_tokens`, which include extended-thinking tokens, weighted like Anthropic's pricing: input 1.0, cache write 1.25, cache read 0.10, output 5.0. Runs use the SDK's `effort='low'`.
- **Response size** is visible output only (thinking excluded) and does not depend on caching — the cleanest comparison across models and CLI versions.
- **Caching.** Billed savings assume the cheatsheet caches. The system prompt is cached as its own entry only above Anthropic's [minimum cacheable length](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — 512 tokens on the current models; v8 is about 930. Every call reads it from cache at a tenth of the input price, so 100 tokens of cheatsheet cost the same as 2 output tokens — rules that shorten answers pay for themselves. In the benchmark every prompt repeats across runs, so whole requests cache for all three variants; that narrows the billed gap without changing the compression.
- **Runaways.** Now and then a model loops on a code-investigation prompt until the output limit instead of answering — far more often in plain prose than in mormor. Runs containing one are excluded from every number here.
