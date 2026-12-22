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

Haiku 5.5 + Sonnet 5.6 + Opus 5.6 + Fable 5.2, n=50 runs × 5 hops each, cheatsheet v7, quality graded 1–5 by Haiku 5.5; quality is the mean across the 5 hops. Size is **response-size** change vs baseline (cache-independent); for billed cost and the caching caveat, see [docs/results.md](../docs/results.md).

| model | terse size Δ | **mormor size Δ** | quality baseline / terse / mormor |
| --- | ---: | ---: | ---: |
| Haiku 5.5 | -38% | **-66%** | 4.48 / 4.62 / **4.66** |
| Sonnet 5.6 | -19% | **-64%** | 4.84 / 4.89 / **4.54** |
| Opus 5.6 | -21% | **-65%** | 4.87 / 4.90 / **4.66** |
| Fable 5.2 | -11% | **-69%** | 4.61 / 4.56 / **4.38** |

note: this is where mormor's structural advantage shines hardest — compression compounds across the 5 hops, each agent's output shrinking the next agent's input. **Mormor is 28 (Haiku 5.5) to 58 (Fable 5.2) points shorter than terse**, and it is the one scenario where mormor beats prose side by side on every model. The rubric scores it above baseline on Haiku and 0.21–0.30 below on Sonnet, Opus and Fable. On the 5.6 models that gap is all in the briefs (hops 0 and 1), which mormor keeps very short; the reports and the final synthesis score level with prose.

## Sample exchange — Opus 5.5, run 34, mormor v7 (all 5 hops)

### Hop 0 — parent → security child brief

````
### goal:
security review of PR function before merge; give merge-blocking verdict

### note:
code-quality reviewed separately → stay on security

### note:
function under review:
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
code-quality review of PR function before merge; report findings with severity

### note:
security reviewed separately by sibling agent → skip injection/security unless it affects quality

```python
def process_user(user_id):
    user = db.query(f"SELECT * FROM users WHERE id = {user_id}")
    if user:
        return user[0]
    return None
```
````

### Hop 2 — security child report

````
### done:
block merge: SQL injection in `process_user`

1. must-fix: `user_id` interpolated via f-string into SQL → attacker-controlled input runs arbitrary SQL (e.g. `1 OR 1=1`, `1; DROP TABLE users`)
2. should-fix: `SELECT *` returns every column (password hash, tokens, PII) to caller → data exposure risk if result is serialized or logged

```python
user = db.query("SELECT id, name, email FROM users WHERE id = %s", (user_id,))
```

### note:
- `db.query` assumed to accept DB-API params; placeholder `%s` vs `?` per driver
- column list illustrative; select only fields callers need
- returning `user[0]` without an authz check is only an IDOR risk if a caller passes user-supplied ids; call sites not provided
````

### Hop 3 — quality child report

````
### done:
| severity | finding |
| --- | --- |
| must-fix | name `process_user` lies — only fetches, no processing → rename `get_user` / `fetch_user_by_id` |
| should-fix | `SELECT *` → fetches all columns, couples caller to schema; list needed columns |
| should-fix | no LIMIT on id lookup → `LIMIT 1` or use single-row fetch API (`fetchone`/`.first()`) instead of `user[0]` |
| should-fix | `user` holds result list, not user → misleading name; `rows` |
| nit | no type hints → `def get_user(user_id: int) -> User \| None` |
| nit | no docstring stating None-on-missing contract |
| nit | `if user: return user[0]; return None` → collapses to `return rows[0] if rows else None` |

### note:
- f-string SQL left to security reviewer; parameterizing it also fixes type coercion of `user_id` (quality overlap)
- hidden global `db` dependency → hard to test; inject or pass connection if codebase allows
````

### Hop 4 — parent synthesizes final review

````
### done:
block merge: SQL injection must be fixed first

| severity | finding | source |
| --- | --- | --- |
| must-fix | `user_id` interpolated via f-string into SQL → arbitrary SQL execution (`1 OR 1=1`, `1; DROP TABLE users`); parameterize | security |
| should-fix | `SELECT *` → leaks password hash, tokens, PII if result serialized/logged; couples caller to schema; list needed columns | both |
| should-fix | name `process_user` misleading, only fetches → `get_user` / `fetch_user_by_id` | quality |
| should-fix | no `LIMIT 1` on id lookup → use `LIMIT 1` or single-row API (`fetchone` / `.first()`) instead of `user[0]` | quality |
| should-fix | `user` holds result list → rename `rows` | quality |
| nit | no type hints | quality |
| nit | no docstring for None-on-missing contract | quality |
| nit | `if`/`return None` → `return rows[0] if rows else None` | quality |

```python
def get_user(user_id: int) -> User | None:
    """Return user by id, or None if not found."""
    rows = db.query(
        "SELECT id, name, email FROM users WHERE id = %s LIMIT 1",
        (user_id,),
    )
    return rows[0] if rows else None
```

### note:
- rename downgraded must-fix → should-fix: misleading but not a defect; only injection blocks merge
- `db.query` assumed to accept DB-API params; `%s` vs `?` per driver
- column list illustrative; select only fields callers need
- parameterizing also handles `user_id` type coercion
- IDOR risk only if callers pass user-supplied ids without authz; call sites not provided
- global `db` dependency hampers testing; inject connection if codebase allows
````

(Unedited responses from the v7 n=50 run — a run where every hop scored 5, with total size near the median.)

## Notes on compounding compression

| metric | value |
| --- | --- |
| baseline response size (5 hops) | _high_ — verbose dispatch + verbose reports + verbose synthesis |
| mormor response-size reduction (5 hops) | -66% haiku 5.5, -64% sonnet 5.6, -65% opus 5.6, -69% fable 5.2 |
| terse response-size reduction (5 hops) | -38% haiku 5.5, -19% sonnet 5.6, -21% opus 5.6, -11% fable 5.2 |
| **mormor's lead over terse** | **+28 pts haiku 5.5, +45 pts sonnet 5.6, +44 pts opus 5.6, +58 pts fable 5.2** |

Where mormor's structural advantage compounds:
- **dispatch hops (0, 1)**: `goal:` + `note:` carry the brief tighter than prose framing, and hand over the task without pre-solving it — the child gets no checklist or report spec to expand on
- **review hops (2, 3)**: one line per finding, severity first; the fix shows only the changed lines rather than a rewrite
- **synthesis hop (4)**: parent inherits both children's compressed reports as input → cache cost lower → mormor's largest absolute saving

The 5-hop fan-out is **the workload Mormor was designed for**. The empirical numbers confirm it.
