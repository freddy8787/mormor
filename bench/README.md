# Mormor benchmark

Empirical validation of Mormor against a prose baseline and a "terse prose" middle variant.

## What it measures

For each (scenario, variant, model) combination, it measures:

- **input/output tokens** — separate counts for input, cache-creation, cache-read, output. `output_tokens` is the SDK's total generation count and includes any extended-thinking tokens the model emitted before the visible response. Runs use `effort='low'` (passed in [engine.py make_options](engine.py)) to dampen extended thinking where the SDK accepts it; older SDK builds silently fall back to default thinking.
- **thinking_tokens** — extended-thinking tokens, taken from the API's exact `usage.output_tokens_details.thinking_tokens` (chars/4 off the SDK's `ThinkingBlock` only as a fallback). At `effort='low'` this is 6-13% of output on Sonnet 5.6 and Opus 5.6.
- **visible_output_tokens** — size of the displayed response, computed exactly as `output_tokens - thinking_tokens`. Both were previously estimated as `len(response_text) // 4`; measured against real counts that undercounts by ~55-60% (true density on this suite is ~2.2-2.6 chars/token, not 4) and the bias is **not** uniform across variants, so derived size-ratios carried a few points of error in either direction. Billed cost was never affected — it always used `output_tokens`.
- **latency_ms** — how long each call took, in milliseconds (request → full response)
- **quality_score (1–5)** — graded by Claude Haiku 5.5 (LLM-as-judge) against scenario-specific rubrics — one constant grader across all models for fair comparison (Haiku 4.5 until October 2026; see [Re-grading](#re-grading))
- **format_compliance** — binary; is the response in a Mormor-compliant shape? `1` when any of the 6 labels appears at line start OR the entire response is a bare atomic answer (number / yes / no), which the cheatsheet allows for prompts with no accompanying-context requirement. `0` otherwise. Across the current scenario suite the atomic branch fires rarely — every scenario is multi-part (`category + reason`, decision-table, multi-hop synthesis), so the labeled form is the dominant compliance path.

Aggregated metrics derived from those:

- **billed_cost** — token spend with cache-aware weights (input 1.0, cache_creation 1.25, cache_read 0.10, output 5.0). These ratios match [Anthropic's published pricing multipliers](https://platform.claude.com/docs/en/about-claude/pricing): 5-minute cache write at 1.25× input, cache reads at 0.10× input, output at 5× input (consistent across Opus 4.x, Sonnet 4.x, Haiku 4.x). The 1-hour cache TTL (2× input) is not modeled — defaults to 5-min caching.
- **vis_out_ratio** — ratio of response sizes — mormor responses divided by baseline responses (lower = better compression). Unaffected by cache state, so it's the cleanest cross-run comparison. Now exact, since `visible_output_tokens` is derived from real token counts rather than estimated.
- **q/kt** — quality score per 1,000 tokens spent — efficiency metric (higher is better). If mormor saves tokens but loses quality at the same rate, q/kt stays flat. If it saves tokens AND keeps quality, q/kt rises.

## Scenarios

| scenario | shape | turns per run |
| --- | --- | ---: |
| `single_round_trip` | one user message → one agent response | 1 |
| `branching` | review-with-classification (severity → action) | 1 |
| `multi_turn` | 5-turn debugging conversation | 5 |
| `high_frequency` | 5 inputs, 1 turn each (classification) | 5 |
| `delegated_chain` | 5-hop fan-out (parent → 2 children → parent synthesize) | 5 |

Each scenario has three matched variants: `baseline` (verbose prose), `terse` (short prose, no protocol), `mormor` (full labeled protocol).

## Per-run folders

Every invocation lands in its own dated folder under `results/`:

```
bench/results/
├── 2026-05-10_15-30-22_sonnet_cheatsheet/
│   ├── benchmark.csv            # per-row data (one SDK call per row)
│   ├── run.log                  # full stdout+stderr (retries, checkpoints, summary)
│   ├── summary.txt              # the final summary tables, no noise
│   └── meta.json                # CLI args + model ids + system-prompt path + status
└── 2026-05-10_16-45-10_opus_cheatsheet/
    └── ...
```

Folder name format: `<DATE>_<TIME>_<MODEL>_<DETAILS>[_<LABEL>]`

| element | example | rules |
| --- | --- | --- |
| date | `2026-05-10` | ISO; sorts chronologically |
| time | `15-30-22` | HH-MM-SS; disambiguates parallel starts |
| model | `sonnet`, `opus`, `multi` | from `--only-models`; `multi` if multiple |
| details | `cheatsheet`, `smoke`, or custom file basename | derived from `--system-prompt-file`, `--smoke` |
| label | `<sanitized-string>` | from `--label` (optional) |

The `results/` directory is `.gitignore`d — runs are local-only artifacts.

## Run it

Requires `claude_agent_sdk` (0.2.180+ for Fable 5.2; the 5.6 models were tested on 0.2.202 — the SDK runs its own bundled `claude` CLI, not the one on PATH) and Python 3.10+.

```bash
# full default run (opus + sonnet + fable, all 5 scenarios, all 3 variants, RUNS=5)
python run.py

# smoke (1 RUN, sonnet only, baseline + mormor only)
python run.py --smoke

# only specific scenarios
python run.py --only-scenarios multi_turn,branching

# only specific models — haiku is opt-in (config.EXTRA_MODELS), so it runs only when named
python run.py --only-models sonnet
python run.py --only-models haiku

# only specific variants — useful for splitting a canonical run across
# parallel processes (one per variant; 9 processes total = 3 models × 3
# variants). Each process gets its own (model, system_prompt) cache and runs
# independently. Merge the per-variant benchmark.csv files afterward.
python run.py --only-variants mormor --label canonical-mormor

# override RUNS
python run.py --runs 3

# use a custom file as the system prompt (e.g. testing a candidate revision)
python run.py --system-prompt-file /tmp/cheatsheet_candidate.md

# tag an ad-hoc experiment with a custom label
python run.py --label test-x --only-models sonnet

# resume a partial run after a crash or plan-limit
python run.py --resume bench/results/2026-05-10_15-30-22_sonnet_cheatsheet
```

Combine flags freely. The folder name auto-derives from them.

## Resuming

`--resume PATH` continues an existing run by re-using its `benchmark.csv` and skipping `(scenario, variant, model, run_n)` tuples already complete in the CSV. Useful when:

- A long run hit an Anthropic plan-limit ceiling and exited partway
- An SDK transient failure exhausted the retry budget on a single call
- You stopped a run with Ctrl-C and want to pick up where it left off

The `--resume` flag is **explicit** — there's no auto-detect. Pass the same flags you originally used (model filter, system prompt, etc.); the script doesn't re-derive them from `meta.json`.

## Head-to-head quality

`pairwise.py` adds a second quality measure next to the rubric score. The rubric grader scores one answer at a time and reads dense labeled text as less complete; the head-to-head judge sees the variant's answer and the baseline's answer to the same prompt side by side, against the same rubric criteria (generic "what the request needs" for `multi_turn`, which has none), is told that extra detail and formatting count for nothing, and answers A, B or tie. Without the criteria a judge simply rewards the longer answer.

The judge favours whichever answer it reads first, so run it twice — the second time with `--flip`, which shows every pair in the opposite order:

```bash
python pairwise.py --baseline results/<baseline-dir> results/<terse-dir> results/<mormor-dir>
python pairwise.py --baseline results/<baseline-dir> --flip results/<terse-dir> results/<mormor-dir>
```

Verdicts go to `pairwise-<grader>.csv` and `pairwise-<grader>-flip.csv` next to each `benchmark.csv`. The head-to-head share counts a win 1, a tie 0.5 and a loss 0, so 0.50 means parity with baseline. **Combined quality** (`pairwise.quality_index`) is the average of (rubric ÷ baseline rubric) and (head-to-head share × 2): 100% = as good as baseline.

## Re-grading

`regrade.py` re-scores a finished run's saved responses with a different grader. It rebuilds every grading prompt from `benchmark.csv` and `scenarios.py` exactly as the runner did, so only the grader changes and no model under test is called. Scores go to `regrade-<grader>.csv` next to `benchmark.csv` (original and new score per row); `benchmark.csv` is left untouched, and re-running skips rows already scored.

```bash
python regrade.py --grader claude-haiku-5-5 results/<run-dir> [results/<run-dir> ...]
python regrade.py --grader claude-haiku-5-5 --runs 10 results/<run-dir>   # first 10 runs only
```

Re-scoring a run with its original grader reproduces its scores, which is a quick check that the prompts are rebuilt faithfully. This is how the results were moved from Haiku 4.5 to Haiku 5.5 in October 2026: Haiku 4.5 gave 96% of answers a 5, Haiku 5.5 gives 76% — it uses more of the scale and marks down real errors (invalid commands, missing rubric items). Across the 7,650 re-scored answers it averages 0.23 lower and agrees with Haiku 4.5 within one point on 97%.

## Reliability

- **Per-call atomic save:** rows are persisted incrementally (tmp file + rename) after each call. Mid-run crashes don't lose more than one row.
- **Usage-limit notices:** when the plan limit is reached the CLI returns its limit notice ("You've hit your session limit ...") as ordinary assistant text with exit 0. The same goes for the CLI's server errors ("API Error: 529 Overloaded ..."). The runner rejects both (`UsageLimitError`) and retries rather than recording them as responses — left unchecked they land in the CSV as real rows and silently poison every aggregate. If the limit outlasts the retry budget the run fails loudly and `--resume` picks it up later.
- **Retry:** transient SDK errors (e.g. "Command failed exit 1") get exponential-backoff retry — up to 7 retries (8 attempts total) before failing the call. Grader calls retry up to 4 times (5 attempts total); on exhaustion the row records `quality_score=0` and the run continues.
- **Disallowed tools:** the agent runs with no tool access (no Task, Bash, Edit, etc.) so the benchmark measures system-prompt + user-prompt → text-response, with nothing else in the loop.

## Methodology notes

- **Quality grader is constant.** Always Claude Haiku 5.5, regardless of which model is being benchmarked. This isolates protocol effects from model effects. Haiku 5.5 is also a tested model, so it grades its own answers there — keep that in mind when reading the Haiku column.
- **Per-scenario rubrics.** Each scenario has 5 binary criteria worth 1 point each, anchored to factual content (e.g. "names the missing index", "doesn't include extraneous frameworks"). This catches the case where a response "looks good" but misses the actual point.
- **Cache state is non-deterministic across runs.** `cache_read_input_tokens` swings between runs due to prompt-cache eviction. Cross-run comparisons should prefer `vis_out_ratio` or `billed_cost`, not raw `input_tokens`.
- **Multi-turn caveat.** Multi-turn scenarios accumulate cache across turns; compression appears smaller on raw token counts because cache_read dwarfs visible output. The `billed_cost` weighting (cache_read at 0.10× input per Anthropic's published rate) reflects real spend.
- **Grader=0 handling.** When grader retries exhaust (e.g. during plan-limit windows), the row records `quality_score=0`. The summary's quality aggregations (`qual`, `q_std`, `q/kt`, the `qual_drop` used by verdicts) automatically exclude these rows. The averages table's `q0` column shows the count of excluded rows per cell, and `meta.json.rows_grader_zero` gives the run total. If you re-aggregate a CSV yourself, filter with `quality_score > 0`.
- **Runaway handling.** Occasionally a model loops — re-emitting the same tool call until the output limit — instead of answering (seen on Fable 5.1's and Opus 5.5's prose variants on code-investigation prompts). The summary drops every run containing a row at or above `config.RUNAWAY_TOKENS` (10k output tokens; the largest legitimate response in the suite is ~6.3k), and prints how many runs it excluded. The whole run goes, since a looping turn or hop is fed into every later one.

## Cleanup snippets

Common housekeeping:

```bash
# delete all runs older than 7 days
find bench/results -mindepth 1 -maxdepth 1 -type d -mtime +7 -exec rm -rf {} +

# delete all sonnet runs
rm -rf bench/results/*_sonnet_*

# delete all smoke runs
rm -rf bench/results/*_smoke*

# delete a specific run
rm -rf bench/results/2026-05-10_15-30-22_sonnet_cheatsheet

# wipe everything
rm -rf bench/results/*

# list runs with their final mormor-vs-baseline summary line
for d in bench/results/*/; do
  if [ -f "$d/summary.txt" ]; then
    echo "$(basename "$d") → $(grep -A2 'mormor vs baseline — BILLED' "$d/summary.txt" | tail -1)"
  fi
done

# show meta.json status of every run (requires jq)
for d in bench/results/*/; do
  status=$(jq -r '.exit_status' "$d/meta.json" 2>/dev/null)
  rows=$(jq -r '.rows_total' "$d/meta.json" 2>/dev/null)
  echo "$(basename "$d") → $status, $rows rows"
done
```

## Adding a scenario

Scenarios live in the `SCENARIOS` dict in `scenarios.py`. Each scenario has a single `user` key (or `user_template` for parameterized inputs, `turns` for multi-turn, `assign_security`/`assign_quality`/`synthesize` for chained ones). The grading rubric goes in `SCENARIO_RUBRICS` (or `CHAIN_HOP_RUBRICS` for chained scenarios).

Three matched variants per scenario. Same task, three different framings — that's what we're measuring.

## Files

```
bench/
├── run.py           # entry point — argparse, CLI overrides, main orchestrator
├── config.py        # knobs: MODELS, EXTRA_MODELS, RUNS, GRADER_MODEL, COST_WEIGHTS, DISALLOWED_TOOLS
├── prompts.py       # BASELINE_SYSTEM, TERSE_SYSTEM, cheatsheet loader, label detection
├── scenarios.py     # SCENARIOS dict, DELEGATED_CHAIN_TASK, SCENARIO_RUBRICS, CHAIN_HOP_RUBRICS
├── engine.py        # SDK calls, grading, scenario runners, CSV/folder I/O
├── regrade.py       # re-score saved responses with another grader
├── pairwise.py      # head-to-head content judge vs baseline + combined quality
├── reporting.py     # print_summary + aggregate row helpers
├── results/         # per-run output folders (gitignored)
└── README.md        # this file
```

Edit `config.py` to retarget models or change cost weights. Edit `scenarios.py` to add a new workload. Other files rarely need touching.

## Limitations

- Four models tested (Haiku 5.5, Sonnet 5.6, Opus 5.6, Fable 5.2); earlier model results are in [`docs/history.md`](../docs/history.md). Add models to `MODELS` (run by default) or `EXTRA_MODELS` (run only when named with `--only-models`).
- Billed cost depends on the client as well as the protocol: whether the short baseline prompt caches changes with the CLI's prompt preamble and each model's caching threshold. On the current CLI it does, which narrows the billed gap without changing the compression — compare across CLI versions on response size, not billed cost. A CLI bump can change the preamble, so for a multi-day run keep one CLI build for the whole run — the SDK bundles its CLI, so that means not upgrading `claude_agent_sdk` mid-run.
- Five scenarios. Coverage is intentionally narrow but representative; broader workload coverage is a future expansion.
- Quality grader is itself a model. We use a constant grader and per-scenario rubrics to mitigate, but absolute quality scores are noisier than relative comparisons.
- Cache-aware billed cost uses standard public-pricing weights. Your actual cost depends on your contract.

## Reproducing the results

The numbers in [`docs/results.md`](../docs/results.md) come from `--runs 50` runs, one process per (model, variant), each in its own folder:

```bash
# 3 parallel processes for one model; ~2–6h end-to-end at RUNS=50 depending on the model
for variant in baseline terse mormor; do
  python run.py --only-models sonnet --only-variants $variant \
    --runs 50 --label n50-$variant &
done
wait
```

Each invocation creates an independent run folder; nothing is shared between processes. To get the combined summary, concatenate the three `benchmark.csv` files and run `reporting.print_summary` on the result — the `AGGREGATE (scen-eq)` row in the delta matrices is the headline number. Then run the [head-to-head judge](#head-to-head-quality) in both orders for the combined quality. For a multi-day run, pin one CLI build for the whole run (see Limitations).
