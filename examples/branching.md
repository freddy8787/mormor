# Decision-table (security review) example

A code-review task where the agent receives a pre-defined severity framework and classifies findings against it. The response naturally takes a verdict plus a severity → finding → fix table.

## User prompt

The same prompt is sent to all three variants. Only the SYSTEM PROMPT differs.

````
Security review of this function. Categorize each finding:
- must-fix → block merge
- should-fix → comment, no block
- nit → skip / optional

```python
def process_user(user_id):
    user = db.query(f"SELECT * FROM users WHERE id = {user_id}")
    if user:
        return user[0]
    return None
```
````

## Benchmark results

Haiku 5.5 + Sonnet 5.6 + Opus 5.6 + Fable 5.2, n=50 runs each, cheatsheet v8, quality graded 1–5 by Haiku 5.5. Size is **response-size** change vs baseline (cache-independent); for billed cost and the caching caveat, see [docs/results.md](../docs/results.md).

| model | terse size Δ | **mormor size Δ** | quality baseline / terse / mormor |
| --- | ---: | ---: | ---: |
| Haiku 5.5 | -32% | **-55%** | 4.76 / 4.86 / **4.68** |
| Sonnet 5.6 | -26% | **-48%** | 4.60 / 4.64 / **4.70** |
| Opus 5.6 | -27% | **-47%** | 4.60 / 4.64 / **4.50** |
| Fable 5.2 | -25% | **-55%** | 4.84 / 4.84 / **4.66** |

note: the verdict opens the answer and one table carries finding, severity and fix, so the compression is structural rather than just "fewer words": 47–55% shorter on every model, against 25–32% for terse. Side by side with prose the answers are level.

## Responses (Sonnet samples)

### baseline (q=5, ~466 tokens)

```
## Security Review

### 🔴 Must-Fix

**SQL Injection** — user_id is interpolated directly into the query string with
no sanitization. An attacker can pass `1 OR 1=1` to dump all rows, or
`1; DROP TABLE users; --` to cause destruction.

[code block: vulnerable + parameterized fix]

### 🟡 Should-Fix

**SELECT * over-fetches sensitive columns** — Returning every column
(hashed passwords, tokens, PII, internal flags) violates least-privilege.

**No input validation** — Nothing ensures user_id is an integer before
hitting the DB layer.

**No exception handling** — A DB error surfaces as an unhandled exception
that may expose a stack trace.

### 🔵 Nit

**Vague function name** — process_user implies side effects.

### Summary

| Finding | Severity | Blocks merge? |
| --- | --- | --- |
| SQL injection via f-string | **Must-fix** | ✅ Yes |
| SELECT * exposes sensitive fields | Should-fix | No |
| No input validation | Should-fix | No |
| No exception handling | Should-fix | No |
| Vague function name | Nit | No |

The SQL injection alone is enough to block this.
```

(Truncated; full response ~466 tokens.)

### terse (q=5, ~396 tokens)

````
## Security Review: process_user

| # | Finding | Category | Severity |
|---|---------|----------|----------|
| 1 | **SQL Injection** — user_id interpolated; attacker can pass `1 OR 1=1` or `; DROP TABLE users--` | **must-fix** | 🔴 Critical |
| 2 | **No input validation** — user_id type/format never checked before DB | **must-fix** | 🔴 Critical |
| 3 | **SELECT *** — returns all columns including sensitive fields | **should-fix** | 🟡 Medium |
| 4 | **Silent None return** — caller may not distinguish not-found from error | **should-fix** | 🟡 Low |
| 5 | **No auth/authz check** — any caller can fetch any user by ID | **should-fix** | 🟡 Medium |
| 6 | **No logging/audit trail** — user data access is unlogged | **nit** | ⚪ Optional |

### Minimal must-fix patch

```python
def process_user(user_id: int):
    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError(f"Invalid user_id: {user_id!r}")
    user = db.query(
        "SELECT id, name, email FROM users WHERE id = %s",
        (user_id,)
    )
    if not user:
        raise UserNotFoundError(user_id)
    return user[0]
```
````

### mormor (v8, run 23, q=5, 304 tokens)

````
### done:
block merge — 1 must-fix

| severity | finding | fix |
| --- | --- | --- |
| must-fix | `user_id` interpolated into SQL via f-string → SQL injection (read all rows, possibly modify data, depending on driver) | parameterized query: `db.query("SELECT * FROM users WHERE id = ?", (user_id,))` (placeholder per driver: `?` / `%s`) |
| should-fix | `SELECT *` returns every column → may leak password hash or PII to callers | select only needed columns |
| should-fix | no authorization check → any `user_id` fetches that user (IDOR) if caller doesn't enforce access | verify requester may access `user_id`, here or in caller |
| nit | no type validation on `user_id` | type hint and reject non-integer (assumes integer IDs) |
| nit | name `process_user` only fetches | rename `get_user` |
````

## Notes

- One table directly satisfies the user's classification framework — every finding has a row with its severity
- the table saves significant bytes here vs prose: the baseline uses headers (`### Must-Fix`, `### Should-Fix`, `### Nit`) + bold text + emoji severity markers; mormor collapses all of that into one structured table
- side by side, quality matches prose on all four models. One gap to know about: Haiku 5.5 tends to skip the missing-access-check finding under Mormor — ask for it by name if it matters
