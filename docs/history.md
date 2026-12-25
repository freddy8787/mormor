# History

Earlier results, kept for reference as models and cheatsheet versions advance. Current numbers are in [results.md](./results.md).

Quality scores on this page were graded by **Claude Haiku 4.5** unless marked otherwise. Haiku 4.5 scored almost everything 4.9–5.0; since October 2026 the grader is Haiku 5.5, which scores about 0.2 lower and separates answers more sharply (it gives 76% of answers a 5, against Haiku 4.5's 96%). Compare quality within a table, not across graders. Billed cost and response size are unaffected by the grader.

## Cheatsheet versions

| version | release | what changed |
| --- | --- | --- |
| [v8](../cheatsheets/v8.md) | 1.1.0, 2026-12-25 | one route instead of a menu, designs without extra features, only commands it is sure of, no planning before writing, a worked review example — ~930 tokens |
| [v7](../cheatsheets/v7.md) | 1.0.0 | answer-first replies, follow-ups carry only what's new, optional `note:`, changed lines only, no local paths in briefs, designs cover inputs and outputs, a follow-up example — ~760 tokens |
| [v6](../cheatsheets/v6.md) | 0.6.0, 2026-10-02 | v5's rules said once each, ~570 tokens instead of ~1,460 — cheaper on one-line answers |
| [v5](../cheatsheets/v5.md) | 0.5.0, 2026-09-29 | lean agent briefs (delegate, don't pre-solve), no conditional caveats, minimal code fixes |
| [v4](../cheatsheets/v4.md) | 0.4.0, 2026-09-09 | implied-coverage rule, `note:` discipline |
| [v3](../cheatsheets/v3.md) | 0.3.0, 2026-06-17 | completeness guard, filler stop-list, multi-turn rule; sized over the 1,024-token cache minimum |
| [v2](../cheatsheets/v2.md) | 0.2.0, 2026-06-10 | dedup of v1, classification cue, fragment-style compression |
| [v1](../cheatsheets/v1.md) | 0.1.0, 2026-05-15 | initial release |

Full notes per release in [`CHANGELOG.md`](../CHANGELOG.md).

## v8 vs v7

Both measured on 2026-12-23 at n=50 against the same baselines, on the same setup.

| model | billed vs prose, v7 → v8 | v8 vs v7 billed | response size, v7 → v8 | quality (combined), v7 → v8 |
| --- | ---: | ---: | ---: | ---: |
| Haiku 5.5 | -57% → **-66%** | **-20%** | 0.40× → 0.35× | 93% → 92% |
| Sonnet 5.6 | -44% → **-54%** | **-18%** | 0.54× → 0.44× | 96% → 98% |
| Opus 5.6 | -36% → **-48%** | **-20%** | 0.62× → 0.47× | 102% → 103% |
| Fable 5.2 | -43% → **-52%** | **-16%** | 0.45× → 0.37× | 101% → 102% |

v8 adds rules that keep answers to the point — one route instead of a menu, designs without extra features, only commands the model is sure of, and no planning before writing — and swaps the severity-table example for a worked review. It grew from about 760 to 930 tokens, which costs little: every call reads the cheatsheet from cache at a tenth of the input price.

## v7 as published in 1.0.2

Cheatsheet v7, n=50, measured between October and December 2026. Until 1.1.0 the benchmark let the CLI add the local project's memory notes to every call, in all three variants, so compare these numbers with each other, not with the current ones.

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

Per-scenario billed (mormor vs baseline, haiku / sonnet / opus / fable): `single_round_trip` -56 / -28 / -10 / -39%, `branching` -57 / -20 / -33 / -32%, `multi_turn` -51 / -21 / -16 / -23%, `high_frequency` +2 / +6 / +6 / +1%, `delegated_chain` -61 / -54 / -57 / -52%.

## Sonnet 5.5 and Opus 5.5, October 2026 (v7)

Cheatsheet v7, n=50, published in 1.0.0 — superseded by Sonnet 5.6 and Opus 5.6 in December 2026.

| model | variant | billed Δ | response size | latency | quality (rubric) | quality (combined) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Sonnet 5.5** | baseline | — | 1.00× | 8.5s | 4.70 | 100% |
| | terse | -28% | 0.70× | 6.7s | 4.71 | 100% |
| | **mormor** | **-47%** | **0.49×** | **5.3s** | 4.75 | 104% |
| **Opus 5.5** | baseline | — | 1.00× | 10.0s | 4.80 | 100% |
| | terse | -24% | 0.74× | 8.2s | 4.77 | 99% |
| | **mormor** | **-54%** | **0.39×** | **5.6s** | 4.80 | 101% |

Per-scenario billed (mormor vs baseline, sonnet / opus): `single_round_trip` -44 / -58%, `branching` -42 / -48%, `multi_turn` -39 / -42%, `high_frequency` +7 / +7%, `delegated_chain` -60 / -66%.

## Fable 5.1, October 2026 (v7)

Cheatsheet v7, n=50, published in 1.0.0 — superseded by Fable 5.2 in November 2026.

| variant | billed Δ | response size | latency | quality (rubric) | quality (combined) |
| --- | ---: | ---: | ---: | ---: | ---: |
| baseline | — | 1.00× | 13.1s | 4.67 | 100% |
| terse | -32% | 0.65× | 9.7s | 4.76 | 104% |
| **mormor** | **-56%** | **0.39×** | **6.1s** | 4.72 | 105% |

Per-scenario billed (mormor vs baseline): `single_round_trip` -57%, `branching` -46%, `multi_turn` -52%, `high_frequency` +1%, `delegated_chain` -66%.

## v6, October 2026 (Haiku 5.5 grader)

Cheatsheet v6, n=50 per model, quality re-scored with Haiku 5.5. Baselines were measured between 2026-09-23 and 2026-10-09, not on one day.

| model | billed Δ (terse / mormor) | response size | latency (baseline → mormor) | quality (baseline → mormor) |
| --- | ---: | ---: | ---: | ---: |
| Haiku 5.5 | -36% / **-53%** | 0.49× | 6.2s → 3.9s | 4.72 → 4.63 |
| Sonnet 5.5 | -29% / **-40%** | 0.54× | 8.6s → 6.4s | 4.72 → 4.70 |
| Opus 5.5 | -21% / **-46%** | 0.49× | 10.7s → 6.9s | 4.76 → 4.73 |
| Fable 5.1 | -14% / **-44%** | 0.51× | 10.2s → 6.5s | 4.79 → 4.67 |

Per-scenario billed (mormor vs baseline, haiku / sonnet / opus / fable): `single_round_trip` -58 / -39 / -42 / -41%, `branching` -57 / -47 / -47 / -44%, `multi_turn` -40 / -21 / -31 / -23%, `high_frequency` -3 / +2 / +7 / -6%, `delegated_chain` -60 / -57 / -63 / -63%.

**v7 vs v6.** v7 adds rules that shorten answers — replies open with the verdict, follow-ups carry only what's new, `note:` only when something depends on it, code shows only changed lines — plus a follow-up example, and one rule that adds coverage (designs name their inputs and outputs). It grew from about 570 to 760 tokens, which costs almost nothing: every call reads the cheatsheet from cache at a tenth of the input price. Side by side on the same day (n=20, all four models), v7 against v6: billed -7%, response size -11%, latency -8%, combined quality 99% vs 98%. One-line answers cost about 5% more. The coverage rule fixed Haiku 5.5's planning answers, which used to drop the request/response shapes (`single_round_trip` 4.48 → 4.88).

## v6 headline as published in 0.6.0 (Haiku 4.5 grader)

| | baseline | terse | mormor |
| --- | ---: | ---: | ---: |
| **Fable 5.1** — billed Δ | — | -14% | **-44%** |
| **Fable 5.1** — quality | 4.98 | 4.98 | 4.94 |
| **Opus 5.5** — billed Δ | — | -21% | **-46%** |
| **Opus 5.5** — quality | 4.96 | 4.96 | 4.95 |
| **Sonnet 5.5** — billed Δ | — | -29% | **-40%** |
| **Sonnet 5.5** — quality | 4.97 | 4.94 | 4.97 |

Same runs as the v6 table above (without Haiku 5.5); only the grader differs.

**v6 vs v5.** v6 is a subtraction: v5's rules, each said once, in about 570 tokens instead of 1,460. Every call reads the cheatsheet from cache, so on a one-line answer v5 cost more than mormor saved — `high_frequency` was a +21% to +33% billed loss. v6 brings that to about even and makes the whole suite cheaper: against the same baselines, Opus 5.5 goes from -36% to **-46%** billed (0.54× → 0.49× response size) and Sonnet 5.5 from -35% to **-40%** (0.59× → 0.54×). The one-line coverage rule also stops Sonnet 5.5 over-specifying planning answers (`single_round_trip` -15% → -39%). Fable 5.1 started writing longer answers after its September run, so it was re-measured; side by side on the current model (n=15), v5 is -35% and v6 -45%.

## Earlier models

**Fable 5.1, September 2026** (n=50, cheatsheet v5 — superseded: Fable 5.1 later changed behaviour and was re-measured):

| variant | billed Δ | quality |
| --- | ---: | ---: |
| baseline | — | 4.90 |
| terse | -31% | 4.97 |
| **mormor** | **-46%** | **4.97** |

Per-scenario (mormor vs baseline): `single_round_trip` -42%, `branching` -36%, `multi_turn` -35%, `high_frequency` +25%, `delegated_chain` -67%. Response size 0.48× baseline.

**Sonnet 5, September 2026** (n=50, cheatsheet v5 — superseded by Sonnet 5.5):

| variant | billed Δ | quality |
| --- | ---: | ---: |
| baseline | — | 4.98 |
| terse | -28% | 4.98 |
| **mormor** | **-30%** | **4.97** |

Per-scenario (mormor vs baseline): `single_round_trip` +4%, `branching` -25%, `multi_turn` -28%, `high_frequency` +19%, `delegated_chain` -61%. Response size 0.60× baseline.

**Sonnet 5, August 2026** (n=50, cheatsheet v4 — superseded: Sonnet 5 later changed behaviour and was re-measured in September):

| variant | billed Δ | quality |
| --- | ---: | ---: |
| baseline | — | 4.98 |
| terse | -30% | 4.96 |
| **mormor** | **-65%** | **4.92** |

Per-scenario (mormor vs baseline): `single_round_trip` -64%, `branching` -75%, `multi_turn` -60%, `high_frequency` -41%, `delegated_chain` -67%.

**Opus 5** (n=50, cheatsheet v4 — superseded by Opus 5.5):

| variant | billed Δ | quality |
| --- | ---: | ---: |
| baseline | — | 4.98 |
| terse | -30% | 4.98 |
| **mormor** | **-61%** | **4.99** |

Per-scenario (mormor vs baseline): `single_round_trip` -44%, `branching` -74%, `multi_turn` -53%, `high_frequency` -38%, `delegated_chain` -74%.

**Fable 5** (n=50, cheatsheet v4, 4 scenarios — superseded by Fable 5.1; it declined the `delegated_chain` security-review chain under its usage policy):

| variant | billed Δ | quality |
| --- | ---: | ---: |
| baseline | — | 5.00 |
| terse | -33% | 4.94 |
| **mormor** | **-46%** | **4.98** |

Per-scenario (mormor vs baseline): `single_round_trip` -34%, `branching` -45%, `multi_turn` -54%, `high_frequency` -38%.

**Sonnet 4.6** (n=50, cheatsheet v3 — superseded by Sonnet 5):

| variant | billed Δ | quality |
| --- | ---: | ---: |
| baseline | — | 4.93 |
| terse | -44% | 4.90 |
| **mormor** | **-64%** | **4.90** |

Per-scenario (mormor vs baseline): `single_round_trip` -66%, `branching` -64%, `multi_turn` -55%, `high_frequency` -34%, `delegated_chain` -71%.

**Opus 4.8** (n=50, cheatsheet v3 — superseded by Opus 5):

| variant | billed Δ | quality |
| --- | ---: | ---: |
| baseline | — | 4.95 |
| terse | -24% | 4.94 |
| **mormor** | **-53%** | **4.86** |

Per-scenario (mormor vs baseline): `single_round_trip` -55%, `branching` -51%, `multi_turn` -49%, `high_frequency` -35%, `delegated_chain` -58%.

**Opus 4.7** (n=50, cheatsheet v1 — superseded by Opus 4.8):

| variant | billed Δ | quality |
| --- | ---: | ---: |
| baseline | — | 4.85 |
| terse | -20% | 4.85 |
| **mormor** | **-50%** | **4.87** |

Per-scenario (mormor vs baseline): `single_round_trip` -57%, `branching` -65%, `multi_turn` -32%, `high_frequency` -26%, `delegated_chain` -68%.

Opus 4.7 billed costs aren't directly comparable to 4.8 — the SDK/CLI context regime changed between the runs (4.7 prompts carried more cached context, so baseline economics differ). Each model's run is internally consistent: all three variants were measured under the same regime.

**Haiku 4.5** was tested early on but consistently lost on billed cost — heavy thinking overhead and noisy protocol compliance — so it was left out until Haiku 5.5.

## Caching through the versions

The cheatsheet only saves money if it caches, and the minimum cacheable length has moved: 1,024 tokens on Sonnet 4.6 / Opus 4.8 / Sonnet 5, 512 on the 5.5 generation and Fable 5.1. v1 and v2 sat under the 1,024 floor on Sonnet, so v3 was sized to clear it; v6 went back under 1,024 once the floor dropped to 512, which is what made one-line answers break even.
