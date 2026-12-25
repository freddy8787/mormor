# Changelog

Mormor uses two independent version axes:

- **Cheatsheet version** (`v1`, `v2`, …) — the protocol artifact itself; bumps when the cheatsheet body changes. Every version is frozen in [`cheatsheets/`](./cheatsheets/); `cheatsheets/DEFAULT` names the recommended pick.
- **Repo / release version** — [SemVer](https://semver.org/), the entries below. A cheatsheet change is a **minor** bump; benchmark re-runs, docs, and tooling are **patch** bumps with the cheatsheet unchanged. 0.x is experimental.

## [1.1.0] — 2026-12-25

Cheatsheet **v7 → v8** — `cheatsheets/DEFAULT` now points to [`v8`](./cheatsheets/v8.md); v7 stays frozen.

- **v8 cheatsheet:** one route instead of a menu, designs without extra features, only commands the model is sure of, no planning before writing, and a worked review example. Cheaper than v7 on every tested model at the same overall quality.
- All four models (Haiku 5.5, Sonnet 5.6, Opus 5.6, Fable 5.2) re-measured at n=50, baseline and terse included. The v7 results moved to [`docs/history.md`](./docs/history.md).
- **Benchmark fix:** calls no longer pick up the local project's memory notes or working directory. Earlier published numbers include them.
- `delegated_chain` example now shows a v8 run.

## [1.0.2] — 2026-12-23

Maintenance — **cheatsheet unchanged (still v7)**.

- **Sonnet 5.6** and **Opus 5.6** replace Sonnet 5.5 and Opus 5.5 as tested models, measured at n=50 with same-day baselines. The 5.5 results moved to [`docs/history.md`](./docs/history.md).
- The 5.6 models were tested on `claude_agent_sdk` 0.2.202 (0.2.180 doesn't know them).

## [1.0.1] — 2026-11-10

Maintenance — **cheatsheet unchanged (still v7)**.

- **Fable 5.2** replaces Fable 5.1 as a tested model, measured at n=50 with same-day baselines. Fable 5.1's results moved to [`docs/history.md`](./docs/history.md).
- Benchmark needs `claude_agent_sdk` 0.2.180+ for Fable 5.2 (the SDK runs its own bundled CLI).

## [1.0.0] — 2026-10-13

Cheatsheet **v6 → v7** — `cheatsheets/DEFAULT` now points to [`v7`](./cheatsheets/v7.md); v6 stays frozen.

- **v7 cheatsheet:** replies open with the answer, follow-ups carry only what's new, `note:` only when something depends on it, code shows only the changed lines, briefs leave out local paths, designs name their inputs and outputs, plus a follow-up example. Cheaper and faster than v6 at the same quality.
- Added **Haiku 5.5** as a tested model. All four models (Haiku 5.5, Sonnet 5.5, Opus 5.5, Fable 5.1) re-measured at n=50 in one run, baselines included.
- **Grader is now Haiku 5.5** (was Haiku 4.5, which gave nearly every answer a 5). Earlier results keep their Haiku 4.5 scores.
- **New quality measure:** a side-by-side comparison with the plain-prose answer, combined with the rubric score into one quality number (`bench/pairwise.py`). New `bench/regrade.py` re-scores saved responses with another grader.
- README rewritten as a short overview; full results, history and subagent setup moved to [`docs/`](./docs/).
- `delegated_chain` example now shows a v7 run.

## [0.6.0] — 2026-10-02

Cheatsheet **v5 → v6** — `cheatsheets/DEFAULT` now points to [`v6`](./cheatsheets/v6.md); v5 stays frozen.

- **v6 cheatsheet:** v5's rules said once each, in well under half the size — cheaper on short one-line replies. Keep it above ~475 tokens if you trim it, or it falls under the cache minimum.
- Re-validated at n=50 on Opus 5.5, Sonnet 5.5 and Fable 5.1. Fable 5.1 re-measured on the current model; its September results moved to "Earlier results".
- `delegated_chain` example now shows a v6 run.
- **Benchmark fix:** CLI server errors ("API Error: 5xx") are no longer recorded as responses.

## [0.5.1] — 2026-09-30

Maintenance — **cheatsheet unchanged (still v5)**.

- Added **Sonnet 5.5** as a tested model, replacing Sonnet 5 in the headline; Sonnet 5 moved to "Earlier results".

## [0.5.0] — 2026-09-29

Cheatsheet **v4 → v5** — `cheatsheets/DEFAULT` now points to [`v5`](./cheatsheets/v5.md); v4 stays frozen.

- **v5 cheatsheet:** leaner messages to other agents (delegate the task, don't pre-solve it), no conditional caveats in `note:`, minimal code fixes.
- Re-validated at n=50 on Opus 5.5, Sonnet 5 and Fable 5.1. Sonnet 5 and Fable 5.1 re-measured on the current CLI; Sonnet 5's August results moved to "Earlier results".
- `delegated_chain` example now shows a v5 run.

## [0.4.2] — 2026-09-24

Maintenance — **cheatsheet unchanged (still v4)**.

- Added **Opus 5.5** as a tested model, replacing Opus 5 in the headline; Opus 5 moved to "Earlier results".

## [0.4.1] — 2026-09-11

Maintenance — **cheatsheet unchanged (still v4)**.

- Added **Fable 5.1** as a tested model (n=50), replacing Fable 5 in the headline; Fable 5 moved to "Earlier results". Fable 5.1 runs all 5 scenarios, including `delegated_chain`. Mormor: billed **-40%**, response size **0.56×** baseline, quality 4.98.
- Fable 5.1 was measured on a newer CLI where the baseline prompt caches too, so its billed Δ is not directly comparable to Opus 5 / Sonnet 5.
- **Benchmark:** the summary now excludes runs containing a runaway (a call looping to the output limit).
- Fixed stale v3 figures left in the README and examples by 0.4.0.

## [0.4.0] — 2026-09-09

Cheatsheet **v3 → v4** — `cheatsheets/DEFAULT` now points to [`v4`](./cheatsheets/v4.md); v3 stays frozen.

- **v4 cheatsheet:** adds an implied-coverage rule and a `note:` discipline rule; body tightened throughout.
- **Resolves the one soft quality cell** — Sonnet 5 `single_round_trip` **4.64 → 5.00**. Sonnet 5 aggregate: billed -62% → **-65%**, quality 4.87 → **4.92**.
- Re-validated at n=50 on all three models. Fable 5 -45% → **-46%**; Opus 5 holds at **-61%**. Numbers in [`README.md`](./README.md).
- **Benchmark fixes:** usage-limit notices are no longer recorded as responses; `thinking_tokens` and `visible_output_tokens` now come from exact API counts instead of a chars/4 estimate (billed cost was unaffected). Corrected v0.3.2 Opus 5 figures: aggregate -61%, `multi_turn` -51%.

## [0.3.2] — 2026-08-19

Maintenance — **cheatsheet unchanged (still v3)**.

- Added **Opus 5** as a tested model (n=50). The headline in [`README.md`](./README.md) now uses Sonnet 5 + Opus 5 + Fable 5; the earlier Opus 4.8 results moved to "Earlier results".
- **Benchmark fix:** the runner sends no built-in tools (`tools=[]`), so the cached prefix is just the cheatsheet — keeps billed cost isolated to the cheatsheet and independent of the local CLI version.

## [0.3.1] — 2026-07-03

Maintenance — **cheatsheet unchanged (still v3)**.

- Added **Sonnet 5** and **Fable 5** as tested models (n=50, cheatsheet v3). The headline in [`README.md`](./README.md) now uses Sonnet 5 + Opus 4.8 + Fable 5; the earlier Sonnet 4.6 results moved to the README's "Earlier results" section.
- **Fable 5** is measured on 4 of the 5 scenarios — it declines the `delegated_chain` agent-to-agent security review under its usage policy, so that scenario is excluded for Fable.

## [0.3.0] — 2026-06-17

Cheatsheet **v2 → v3** — `cheatsheets/DEFAULT` now points to [`v3`](./cheatsheets/v3.md).

- **v3 cheatsheet:** adds a completeness guard (compress wording, never coverage), a filler stop-list, a multi-turn compliance rule, and a sharpened atomic/multi-part rule with a classification example. Sized to clear Anthropic's 1,024-token cache minimum on Sonnet too.
- **Now caches on Sonnet** as well as Opus (v1/v2 sat under the cache floor on Sonnet single-message calls), so every scenario is a billed win on both models — and v3 resolves v2's Sonnet `single_round_trip` quality dip.
- Re-validated at n=50 (Opus 4.8 / Sonnet 4.6); numbers in [`README.md`](./README.md).

## [0.2.0] — 2026-06-10

Cheatsheet **v1 → v2** — `cheatsheets/DEFAULT` now points to [`v2`](./cheatsheets/v2.md); v1 stays frozen.

- **v2 cheatsheet:** dedup of v1 plus a classification cue, an `AskUserQuestion` rule, and a fragment-style compression rule. Smaller and cleaner than v1.
- **Re-validated at n=50 (Opus 4.8 / Sonnet 4.6).** vs v1: ~8–10% shorter responses, quality held, format compliance 1.000. Billed Δ vs baseline: Opus −52%, Sonnet −54%.
- **Caching finding:** the cheatsheet only caches above Anthropic's [1,024-token minimum](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — clears it on Opus but not Sonnet single-message calls (resolves the old "cache anomaly"; the Sonnet billed figure is conservative). See README → Empirical results.
- **Benchmark:** rubric v2 — `delegated_chain` dispatch hops no longer penalize a parent for sharing context with the child.

## [0.1.1] — 2026-05-29

Maintenance — **cheatsheet unchanged (still v1)**.

- Re-validated on Opus 4.8 (n=50) after its release. The headline numbers in [`README.md`](./README.md) now use Opus 4.8; the earlier Opus 4.7 results moved to the README's "Earlier results" section. Aggregate held: mormor ~-50% billed vs baseline, quality 4.82.
- Introduced cheatsheet versioning: frozen versions under [`cheatsheets/`](./cheatsheets/) (v1), with `cheatsheets/DEFAULT` naming the recommended pick.

## [0.1.0] — 2026-05-15

Initial release.

- 6-label vocabulary (`goal:`, `note:`, `case:`, `done:`, `ask:`, `test:`) rendered as level-3 markdown headings (`### label:`) on their own line, with content on the next line.
- Strict markdown discipline: only bullet lists, numbered lists, fenced code, tables, and backticks for code/paths/identifiers are allowed alongside the label headings. No bold, italics, other heading levels, or horizontal rules in responses.
- Empirically validated on Sonnet 4.6 and Opus 4.7 across 5 scenarios at 50 runs per cell — see [`README.md`](./README.md) for the headline numbers and [`bench/README.md`](./bench/README.md) for methodology.
