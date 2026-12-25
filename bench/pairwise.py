"""Head-to-head content judging: each variant answer vs the baseline answer.

The rubric grader scores one answer at a time and reads dense labeled text as
less complete, so it carries a format bias. This judge sees the variant's and
the baseline's answer to the same prompt side by side, against the same rubric
criteria (generic "what the request needs" for multi_turn, which has none), is
told that extra detail and formatting neither help nor hurt, and picks the one
that delivers more of what is needed — or a tie. Without the criteria a judge
rewards the longer answer.

The judge favours whichever reply it reads first. A/B order is fixed per row
by a hash of its key, so that bias averages out across rows; `--flip` judges
every pair in the opposite order as well, which cancels it row by row.

Rows are paired by (scenario, model, run_n, turn). Writes
`pairwise-<grader>.csv` next to the variant's benchmark.csv; re-running skips
rows already judged. `--flip` writes `pairwise-<grader>-flip.csv`.

    python pairwise.py --baseline results/<baseline-dir> results/<variant-dir> [...]
    python pairwise.py --baseline results/<baseline-dir> --flip results/<variant-dir> [...]
    python pairwise.py --baseline results/<baseline-dir> --runs 10 results/<variant-dir>

`quality_index()` combines this with the rubric score into one number where
baseline = 1.00: the mean of (variant rubric / baseline rubric) and
(2 × share of head-to-head points, a tie counting half).
"""

import argparse
import csv
import hashlib
import os
import re
import sys

import anyio
from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, TextBlock, query

import config
import engine
import scenarios as scen

KEY = ('scenario', 'model', 'run_n', 'turn')
FIELDS = [*KEY, 'variant', 'order', 'verdict', 'result']

JUDGE_PROMPT = '''Two assistants answered the same request. Decide whether each reply delivers \
what the request needs: correct, and missing nothing the request needs.
{needs}
Extra detail, alternatives, background or suggestions beyond what the request needs do NOT \
make a reply better. Formatting, length and style — headings, labels, tables, terseness, \
markdown — neither help nor hurt.

{task}

REPLY A:
{a}

REPLY B:
{b}

Answer A only if B is wrong or misses something the request needs that A provides; answer B \
in the reverse case; otherwise answer tie. Reply with exactly one word: A, B, or tie.'''


def _load(path):
    csv.field_size_limit(sys.maxsize)
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def needs_text(r):
    """What the request needs, taken from the rubric the grader scores against."""
    if r['scenario'] == 'multi_turn':
        return ''
    if r['scenario'] == 'delegated_chain':
        rubric = scen.CHAIN_HOP_RUBRICS[int(r['turn'])]
    elif r['scenario'] == 'high_frequency':
        _, expected = scen.SCENARIOS['high_frequency']['inputs'][int(r['turn'])]
        return f'\nWhat the request needs: the category `{expected}` and a brief reason.\n'
    else:
        rubric = scen.SCENARIO_RUBRICS[r['scenario']]
    criteria = [l for l in rubric.splitlines() if re.match(r'\(\d\)', l.strip())]
    return '\nWhat the request needs:\n' + '\n'.join(criteria) + '\n'


def task_text(r):
    """The request both answers respond to, as the judge should see it."""
    sc = scen.SCENARIOS[r['scenario']]
    turn = int(r['turn'])
    if r['scenario'] == 'multi_turn':
        earlier = '\n'.join(f'- {u}' for u in sc['turns'][:turn])
        latest = sc['turns'][turn]
        return (f'EARLIER USER MESSAGES IN THIS CONVERSATION:\n{earlier}\n\n' if earlier else '') + \
               f'LATEST USER MESSAGE (both replies answer this):\n{latest}'
    if r['scenario'] == 'delegated_chain':
        task = scen.DELEGATED_CHAIN_TASK
        return {
            0: 'REQUEST: ' + sc['assign_security'].replace('__TASK__', task),
            1: 'REQUEST: ' + sc['assign_quality'].replace('__TASK__', task),
            2: f'REQUEST: a security review of this pull request, written by a specialist reviewer.\n\n{task}',
            3: f'REQUEST: a code-quality review of this pull request, written by a specialist reviewer.\n\n{task}',
            4: f'REQUEST: the final unified review and merge recommendation for this pull request.\n\n{task}',
        }[turn]
    if 'user_template' in sc:
        subj, _ = sc['inputs'][turn]
        return 'REQUEST: ' + sc['user_template'].replace('__SUBJECT__', subj)
    return 'REQUEST: ' + sc['user']


async def judge(task, needs, a, b, max_retries=5):
    """Returns 'A', 'B', 'tie', or '' when retries are exhausted."""
    options = ClaudeAgentOptions(
        system_prompt='You are a strict, impartial judge. Reply with one word: A, B, or tie.',
        model=config.GRADER_MODEL,
        setting_sources=[],
        disallowed_tools=config.DISALLOWED_TOOLS,
        max_turns=1,
        **engine.ISOLATION,
    )
    prompt = JUDGE_PROMPT.format(task=task, needs=needs, a=a, b=b)
    for attempt in range(max_retries):
        try:
            text = ''
            async for m in query(prompt=prompt, options=options):
                if isinstance(m, AssistantMessage):
                    text += ''.join(x.text for x in m.content if isinstance(x, TextBlock))
            engine._reject_limit_notice(text)
            word = text.strip().strip('*.').lower()
            return {'a': 'A', 'b': 'B', 'tie': 'tie'}.get(word.split()[0] if word else '', '')
        except Exception:
            if attempt < max_retries - 1:
                await anyio.sleep(engine._retry_wait(attempt))
    return ''


async def _judge_dir(variant_dir, baseline_rows, concurrency, max_runs=None, flip=False):
    suffix = '-flip' if flip else ''
    out_path = os.path.join(variant_dir, f'pairwise-{config.GRADER_MODEL}{suffix}.csv')
    done = {tuple(r[k] for k in KEY): r for r in _load(out_path)} if os.path.exists(out_path) else {}
    rows = _load(os.path.join(variant_dir, 'benchmark.csv'))
    todo = [r for r in rows
            if tuple(r[k] for k in KEY) not in done and tuple(r[k] for k in KEY) in baseline_rows
            and (max_runs is None or int(r['run_n']) < max_runs)]
    print(f'{os.path.basename(variant_dir)}: {len(done)} done, {len(todo)} to judge', flush=True)

    limiter = anyio.Semaphore(concurrency)
    lock = anyio.Lock()

    async def one(r):
        key = tuple(r[k] for k in KEY)
        base = baseline_rows[key]['response_text']
        variant_first = (int(hashlib.sha1('|'.join(key).encode()).hexdigest(), 16) % 2 == 0) != flip
        a, b = (r['response_text'], base) if variant_first else (base, r['response_text'])
        async with limiter:
            verdict = await judge(task_text(r), needs_text(r), a, b)
        if verdict == '':
            return
        won = (verdict == 'A') == variant_first
        result = 'tie' if verdict == 'tie' else ('win' if won else 'loss')
        async with lock:
            done[key] = {**{k: r[k] for k in KEY}, 'variant': r['variant'],
                         'order': 'variant-first' if variant_first else 'baseline-first',
                         'verdict': verdict, 'result': result}
            tmp = out_path + '.tmp'
            with open(tmp, 'w', newline='') as f:
                w = csv.DictWriter(f, fieldnames=FIELDS)
                w.writeheader()
                w.writerows(done.values())
            os.replace(tmp, out_path)

    async with anyio.create_task_group() as tg:
        for r in todo:
            tg.start_soon(one, r)


def head_to_head(rows):
    """Share of head-to-head points (win 1, tie 0.5, loss 0); 0.5 = parity."""
    pts = {'win': 1.0, 'tie': 0.5, 'loss': 0.0}
    return sum(pts[r['result']] for r in rows) / len(rows) if rows else float('nan')


def quality_index(variant_rubric, baseline_rubric, h2h):
    """Combined quality vs baseline: 1.00 = parity."""
    return (variant_rubric / baseline_rubric + 2 * h2h) / 2


async def _main(args):
    baseline_rows = {tuple(r[k] for k in KEY): r
                     for r in _load(os.path.join(os.path.abspath(args.baseline), 'benchmark.csv'))}
    for d in args.variant_dirs:
        await _judge_dir(os.path.abspath(d), baseline_rows, args.concurrency, args.runs, args.flip)


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('variant_dirs', nargs='+', help='Run folders to judge against the baseline.')
    p.add_argument('--baseline', required=True, help='Baseline run folder (same model).')
    p.add_argument('--runs', type=int, help='Only judge run_n < RUNS.')
    p.add_argument('--flip', action='store_true',
                   help='Judge every pair in the opposite A/B order (pairwise-<grader>-flip.csv).')
    p.add_argument('--concurrency', type=int, default=6, help='Parallel judge calls.')
    args = p.parse_args()
    anyio.run(_main, args)


if __name__ == '__main__':
    main()
