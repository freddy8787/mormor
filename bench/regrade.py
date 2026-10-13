"""Re-score a finished run's saved responses with a different grader model.

Grading prompts are rebuilt from the run's benchmark.csv plus scenarios.py
exactly as the engine built them, so only the grader changes — no model under
test is called. Writes `regrade-<grader>.csv` next to benchmark.csv with the
original and new score per row; re-running skips rows already scored.

    python regrade.py --grader claude-haiku-5-5 results/<run-dir> [...]
    python regrade.py --grader claude-haiku-5-5 --runs 10 results/<run-dir>
"""

import argparse
import csv
import os
import sys

import anyio

import config
import engine
import scenarios as scen

KEY = ('scenario', 'variant', 'model', 'run_n', 'turn')


def _load(path):
    csv.field_size_limit(sys.maxsize)
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def _jobs(rows, max_runs):
    """Yield (row, coroutine-factory) for every gradable row, grouped by run."""
    groups = {}
    for r in rows:
        if max_runs is not None and int(r['run_n']) >= max_runs:
            continue
        groups.setdefault((r['scenario'], r['variant'], r['model'], r['run_n']), []).append(r)

    for (scenario, _, _, _), rs in groups.items():
        rs.sort(key=lambda r: int(r['turn']))
        sc = scen.SCENARIOS[scenario]
        if scenario == 'multi_turn':
            prior = []
            for r, user_msg in zip(rs, sc['turns']):
                yield r, (lambda p=list(prior), u=user_msg, t=r['response_text']:
                          engine.grade_with_history(p, u, t))
                prior.append({'user': user_msg, 'assistant': r['response_text']})
        elif scenario == 'delegated_chain':
            task = scen.DELEGATED_CHAIN_TASK
            by_hop = {int(r['turn']): r['response_text'] for r in rs}
            if len(by_hop) < 5:
                continue
            p4 = (sc['synthesize'].replace('__TASK__', task)
                  .replace('__SECURITY_REPORT__', by_hop[2])
                  .replace('__QUALITY_REPORT__', by_hop[3]))
            inputs = {
                0: sc['assign_security'].replace('__TASK__', task),
                1: sc['assign_quality'].replace('__TASK__', task),
                2: by_hop[0], 3: by_hop[1], 4: p4,
            }
            for r in rs:
                h = int(r['turn'])
                yield r, (lambda h=h, i=inputs[h], t=r['response_text']:
                          engine.grade_chain_hop(h, i, t))
        elif 'user_template' in sc:
            for r in rs:
                subj, expected = sc['inputs'][int(r['turn'])]
                user_msg = sc['user_template'].replace('__SUBJECT__', subj)
                yield r, (lambda u=user_msg, t=r['response_text'], e=expected, s=scenario:
                          engine.grade(u, t, scenario=s, expected=e))
        else:
            for r in rs:
                yield r, (lambda u=sc['user'], t=r['response_text'], s=scenario:
                          engine.grade(u, t, scenario=s))


async def _regrade_dir(run_dir, grader, max_runs, concurrency):
    out_path = os.path.join(run_dir, f'regrade-{grader}.csv')
    done = {tuple(r[k] for k in KEY): r for r in _load(out_path)} if os.path.exists(out_path) else {}
    todo = [(r, f) for r, f in _jobs(_load(os.path.join(run_dir, 'benchmark.csv')), max_runs)
            if tuple(r[k] for k in KEY) not in done]
    print(f'{os.path.basename(run_dir)}: {len(done)} done, {len(todo)} to grade', flush=True)

    limiter = anyio.Semaphore(concurrency)
    lock = anyio.Lock()

    async def one(r, make):
        async with limiter:
            score = await make()
        async with lock:
            done[tuple(r[k] for k in KEY)] = {
                **{k: r[k] for k in KEY},
                'score_orig': r['quality_score'],
                'score_new': score,
            }
            tmp = out_path + '.tmp'
            with open(tmp, 'w', newline='') as f:
                w = csv.DictWriter(f, fieldnames=[*KEY, 'score_orig', 'score_new'])
                w.writeheader()
                w.writerows(done.values())
            os.replace(tmp, out_path)

    async with anyio.create_task_group() as tg:
        for r, make in todo:
            tg.start_soon(one, r, make)


async def _main(args):
    for d in args.run_dirs:
        await _regrade_dir(os.path.abspath(d), args.grader, args.runs, args.concurrency)


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('run_dirs', nargs='+', help='Run folders holding benchmark.csv.')
    p.add_argument('--grader', required=True, help='Grader model id.')
    p.add_argument('--runs', type=int, help='Only re-grade run_n < RUNS.')
    p.add_argument('--concurrency', type=int, default=6, help='Parallel grader calls.')
    args = p.parse_args()
    config.GRADER_MODEL = args.grader
    anyio.run(_main, args)


if __name__ == '__main__':
    main()
