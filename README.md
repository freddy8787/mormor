# Mormor

**Six labels that make AI agents write about half as much — and cost a third to a half less.**

Mormor is a tiny protocol for messages between agents and from agents to people. Instead of prose, the model writes labeled facts: `### goal:`, `### note:`, `### case:`, `### done:`, `### ask:`, `### test:`. Filler disappears; code, paths, errors and numbers stay verbatim. Nothing to install — paste one ~760-token cheatsheet into your system prompt.

I built it because I kept hitting the limit on Anthropic's biggest plan. My agents and their subagents send a lot of long text, and every token counts.

## The numbers

| model | cost | answer size | speed | quality vs prose |
| --- | ---: | ---: | ---: | ---: |
| **Haiku 5.5** | **-56%** | 0.45× | 38% faster | 96% |
| **Sonnet 5.6** | **-35%** | 0.59× | 29% faster | 96% |
| **Opus 5.6** | **-33%** | 0.63× | 33% faster | 103% |
| **Fable 5.2** | **-38%** | 0.45× | 33% faster | 99% |

<sub>vs plain prose · 5 scenarios × 50 runs per model · cheatsheet v7 · quality graded by Haiku 5.5, on its own and side by side with the prose answer; 100% = as good as prose. Just asking for "concise" saves 14–34%. Full breakdown in [docs/results.md](./docs/results.md).</sub>

The biggest win is agent-to-agent work: in a 5-hop review chain (parent → two specialist subagents → synthesis), Mormor cuts cost by **52–61%** and beats prose side by side on every model.

## What it looks like

A parent agent hands a task to a subagent:

````
### goal:
diagnose the slow PostgreSQL query and recommend a specific fix

### note:
user reports query takes 8s to return 50 rows; EXPLAIN ANALYZE output provided

```
Seq Scan on users (cost=0.00..125000.00 rows=50 width=128) (actual time=8200.123..8200.456 rows=50 loops=1)
  Filter: (email = 'user@example.com'::text)
  Rows Removed by Filter: 1999950
```
````

The subagent answers in Mormor too:

````
### done:
missing index on `users.email` — full table scan of ~2M rows; fix is one DDL

```sql
CREATE INDEX CONCURRENTLY idx_users_email ON users (email);
```

### note:
- `Seq Scan` + `Rows Removed by Filter: 1,999,950` → planner has no index path
- selectivity 0.0025% → ideal B-tree candidate
````

| label | carries |
| --- | --- |
| `goal:` | the task and its constraints |
| `note:` | context the answer depends on |
| `case:` | condition → action (a table when there are many) |
| `done:` | the answer or finished output |
| `ask:` | a question — only when truly stuck |
| `test:` | a test to run, or its result |

Real exchanges for every benchmark scenario: [`examples/`](./examples/).

## Get started

1. Copy [`cheatsheets/v7.md`](./cheatsheets/v7.md) into your system prompt or `CLAUDE.md`. That's it for a single agent.
2. For subagents, hand them the cheatsheet directly and brief them in Mormor — a cheatsheet left only in `CLAUDE.md` gets ignored. Three steps: [docs/agent-setup.md](./docs/agent-setup.md).

If you edit the cheatsheet, keep it above ~475 tokens — below Anthropic's 512-token cache minimum it bills in full on every call.

## Where it shines — and where it doesn't

- ✅ **Agent chains and fan-outs** — compression compounds hop by hop.
- ✅ **Reviews and decisions** — `case:` turns a severity → action framework into one table.
- ✅ **Planning answers** — 28–56% cheaper on Haiku, Sonnet and Fable; only 10% on Opus 5.6.
- ✅ **Long conversations** — 16–51% cheaper; follow-up answers score lower when graded on their own.
- ➖ **One-line answers** — about break-even; there's little to compress.

## How I use it

Every day, in my own Claude Code setup. My main agent briefs its subagents in Mormor, and they report back in it:

![Parallel subagents, each briefed with a labeled Mormor message collapsed to its goal line](assets/usage-subagents.png)

![Main agent briefing a performance-reviewer subagent with an expanded Mormor goal/note/test brief](assets/usage-kit-commit.png)

## Status

Version 1.0 — the six labels are stable, and every cheatsheet version stays frozen in [`cheatsheets/`](./cheatsheets/). Adapt the cheatsheet if the defaults don't fit your work.

| | |
| --- | --- |
| [docs/results.md](./docs/results.md) | current numbers per model and scenario, and how they're computed |
| [docs/history.md](./docs/history.md) | earlier models and cheatsheet versions |
| [docs/agent-setup.md](./docs/agent-setup.md) | subagent setup in detail |
| [cheatsheets/](./cheatsheets/) | every cheatsheet version, frozen |
| [bench/](./bench/) | the benchmark — rerun it yourself |
| [CHANGELOG.md](./CHANGELOG.md) | release notes |
