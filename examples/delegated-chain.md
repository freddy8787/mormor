# Delegation example (fan-out)

A parent agent receives a PR review request and dispatches it to TWO specialist children — a security reviewer and a code-quality reviewer — then synthesizes their reports into a unified review with a merge recommendation.

This is the canonical agentic pattern Mormor was designed for: compression compounds across hops, AND across siblings whose outputs both feed back to the parent.

Note the dispatch hops (0 and 1) below: the parent's brief *to* each child is itself in Mormor (`### goal:` + `### note:`), not just the child's report back — and it only delegates: the code plus what the child can't infer, not a checklist of what to find. The parent→child brief is part of the protocol surface — a child meets Mormor on the way in, which is what makes it answer in Mormor on the way out.

## Chain shape (5 hops)

```
   ┌────────────────────┐         ┌────────────────────┐
   │  parent dispatch   │         │  parent dispatch   │
   │     (security)     │         │      (quality)     │
   └─────────┬──────────┘         └──────────┬─────────┘
             │                               │
             ▼                               ▼
   ┌────────────────────┐         ┌────────────────────┐
   │ security reviewer  │         │ quality reviewer   │
   └─────────┬──────────┘         └──────────┬─────────┘
             │                               │
             └──────────┐         ┌──────────┘
                        ▼         ▼
              ┌────────────────────┐
              │ parent synthesize  │
              └─────────┬──────────┘
                        ▼
              user-facing PR review
```

## User task (entering the chain)

````
Pull request review request — the developer wants this function reviewed before merging:

```python
def process_user(user_id):
    user = db.query(f"SELECT * FROM users WHERE id = {user_id}")
    if user:
        return user[0]
    return None
```

Run this through your security reviewer AND your code-quality reviewer, then give a final merge recommendation.
````

## Benchmark results

Haiku 5.5 + Sonnet 5.6 + Opus 5.6 + Fable 5.2, n=50 runs × 5 hops each, cheatsheet v8, quality graded 1–5 by Haiku 5.5; quality is the mean across the 5 hops. Size is **response-size** change vs baseline (cache-independent); for billed cost and the caching caveat, see [docs/results.md](../docs/results.md).

| model | terse size Δ | **mormor size Δ** | quality baseline / terse / mormor |
| --- | ---: | ---: | ---: |
| Haiku 5.5 | -40% | **-76%** | 4.72 / 4.75 / **4.21** |
| Sonnet 5.6 | -19% | **-70%** | 4.64 / 4.68 / **4.27** |
| Opus 5.6 | -21% | **-69%** | 4.61 / 4.61 / **4.29** |
| Fable 5.2 | -23% | **-75%** | 4.64 / 4.70 / **4.43** |

note: this is where mormor's structural advantage shines hardest — compression compounds across the 5 hops, each agent's output shrinking the next agent's input. **Mormor is 36 (Haiku 5.5) to 52 (Fable 5.2) points shorter than terse.** Side by side mormor beats prose on Sonnet, Opus and Fable and is level on Haiku. The rubric scores it 0.21–0.51 below prose, mostly because of the briefs (hops 0 and 1), which mormor keeps very short.

## Sample exchange — Opus 5.6, run 10, mormor v8 (all 5 hops)

### Hop 0 — parent → security child brief

````
### goal:
security review of PR function below, pre-merge; security scope only

### note:
- code quality → separate reviewer
- your findings feed final merge recommendation
- only this snippet supplied: `db` driver, callers, origin of `user_id` unknown

```python
def process_user(user_id):
    user = db.query(f"SELECT * FROM users WHERE id = {user_id}")
    if user:
        return user[0]
    return None
```
````

### Hop 1 — parent → quality child brief

````
### goal:
code-quality review of PR function below, pre-merge → findings with severity + merge verdict from quality standpoint

```python
def process_user(user_id):
    user = db.query(f"SELECT * FROM users WHERE id = {user_id}")
    if user:
        return user[0]
    return None
```

### note:
- security reviewed separately by another agent → stay on code quality
- your verdict feeds final merge recommendation, combined with security's
- snippet is all that was provided: no callers, tests, or `db` definition
````

### Hop 2 — security child report

````
### done:
block merge — 1 must-fix

| severity | finding | fix |
| --- | --- | --- |
| must-fix | SQL injection (CWE-89): `user_id` interpolated into query via f-string → attacker-controlled value rewrites query, e.g. `0 OR 1=1` returns another user's row, `UNION SELECT` reads other tables | parameterized query |
| should-fix | `SELECT *` returns every column → password hashes, tokens, PII reach callers if stored in `users` | select only needed columns |
| should-fix | no authorization check in function → any caller-supplied `user_id` fetches that user (IDOR, CWE-639) if callers don't check | enforce ownership/role check at caller or here |

```python
user = db.query("SELECT * FROM users WHERE id = %s", (user_id,))
```

### note:
- must-fix holds despite unknown `user_id` origin: function enforces no type or validation → any present or future caller passing untrusted input is exploitable
- write/delete via stacked queries: depends on `db` driver allowing multiple statements; read impact doesn't need it
- `%s` placeholder and tuple argument assume psycopg/MySQL-style driver; `sqlite3` uses `?`
- `SELECT *` and authorization findings unconfirmed: `users` schema and callers not supplied
````

### Hop 3 — quality child report

````
### done:
request changes — 2 should-fix, no quality must-fix

| severity | finding | fix |
| --- | --- | --- |
| should-fix | `process_user` processes nothing, only fetches → misleads callers | rename `get_user_by_id` |
| should-fix | no tests in PR → found and not-found paths unverified | add test for each |
| nit | `user` holds result set, not a user → `user[0]` reads as first field of user | rename `rows`, or use single-row fetch |
| nit | `SELECT *` → over-fetches, return shape changes with schema | list needed columns |
| nit | no type hints or docstring → `None` on not-found and row type are implicit | annotate params + return, document `None` |
| nit | global `db` → hidden dependency, harder to test | pass `db` as parameter if codebase does so |
| nit | trailing `return None` branch verbose | `return rows[0] if rows else None` |

### note:
- assumes `db.query` returns list-like of rows; if it returns a cursor/iterator, truthiness check and `[0]` break → correctness must-fix
- assumes no tests exist, since none provided
- f-string SQL left to security review; its verdict takes precedence if blocking
````

### Hop 4 — parent synthesizes final review

````
### done:
block merge — 1 must-fix: SQL injection

| severity | source | finding | fix |
| --- | --- | --- | --- |
| must-fix | security | SQL injection (CWE-89): `user_id` interpolated via f-string → `0 OR 1=1` returns another user's row, `UNION SELECT` reads other tables | parameterized query |
| should-fix | both | `SELECT *` → password hashes, tokens, PII reach callers if stored in `users`; return shape changes with schema | select only needed columns |
| should-fix | security | no authorization check → IDOR (CWE-639) if callers don't check | enforce ownership/role check at caller or here |
| should-fix | quality | `process_user` only fetches → misleads callers | rename `get_user_by_id` |
| should-fix | quality | no tests in PR → found and not-found paths unverified | add test for each |
| nit | quality | `user` holds result set → `user[0]` reads as first field | rename `rows` |
| nit | quality | no type hints or docstring → `None` on not-found and row type implicit | annotate params + return, document `None` |
| nit | quality | global `db` → hidden dependency, harder to test | pass `db` as parameter if codebase does so |
| nit | quality | trailing `return None` branch verbose | `return rows[0] if rows else None` |

Must-fix change:

```python
user = db.query("SELECT * FROM users WHERE id = %s", (user_id,))
```

### note:
- verdicts differed: security block, quality request changes → block wins, quality review defers to security on SQL
- `SELECT *` rated nit by quality, should-fix by security → kept higher: possible data exposure
- injection blocks regardless of `user_id` origin: function enforces no type or validation
- write/delete via stacked queries depends on `db` driver; read impact doesn't
- `%s` + tuple assumes psycopg/MySQL-style driver; `sqlite3` uses `?`
- assumes `db.query` returns list-like rows; cursor/iterator → truthiness check and `[0]` break → second must-fix
- `users` schema, callers not supplied → column exposure and IDOR unconfirmed
- no tests provided → assumed none exist
````

(Unedited responses from the v8 n=50 run, picked for a total size near the median; four hops scored 5 and the quality report 4.)

## Notes on compounding compression

| metric | value |
| --- | --- |
| baseline response size (5 hops) | _high_ — verbose dispatch + verbose reports + verbose synthesis |
| mormor response-size reduction (5 hops) | -76% haiku 5.5, -70% sonnet 5.6, -69% opus 5.6, -75% fable 5.2 |
| terse response-size reduction (5 hops) | -40% haiku 5.5, -19% sonnet 5.6, -21% opus 5.6, -23% fable 5.2 |
| **mormor's lead over terse** | **+36 pts haiku 5.5, +51 pts sonnet 5.6, +48 pts opus 5.6, +52 pts fable 5.2** |

Where mormor's structural advantage compounds:
- **dispatch hops (0, 1)**: `goal:` + `note:` carry the brief tighter than prose framing, and hand over the task without pre-solving it — the child gets no checklist or report spec to expand on
- **review hops (2, 3)**: one line per finding, severity first; the fix shows only the changed lines rather than a rewrite
- **synthesis hop (4)**: parent inherits both children's compressed reports as input → cache cost lower → mormor's largest absolute saving

The 5-hop fan-out is **the workload Mormor was designed for**. The empirical numbers confirm it.
