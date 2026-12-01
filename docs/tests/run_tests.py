#!/usr/bin/env python3
"""Run the trigger tests in docs/tests/*.md against the plugin, headlessly.

For each query it starts `claude -p` with the plugin loaded, LedeWire's tools
switched off (so nothing is searched or bought), and records which skills load.
A "should trigger" query is correct when its own skill loads. A "should not
trigger" query is correct when its own skill does not load.

The model does not answer the same way every time, so each query runs several
times. A skill passes when at least 90% of all its runs are correct.

Usage:
    python3 docs/tests/run_tests.py                       all skills, 3 runs each
    python3 docs/tests/run_tests.py --only ledewire-start
    python3 docs/tests/run_tests.py --repeat 1            quick pass
"""
import argparse, collections, hashlib, json, pathlib, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
PLUGIN = REPO / 'plugins' / 'ledewire'
OUT = REPO / '.test-output'
FUNCTION_SKILLS = {'finance-analyst-report', 'finance-thesis-test', 'finance-earnings-research', 'ledewire-coverage-review', 'ledewire-research-brief', 'journalism-fact-check'}


def parse(path):
    text = path.read_text()
    yes = text.split('## Should trigger')[1].split('## Should not trigger')[0]
    no = text.split('## Should not trigger')[1].split('## Behaviour')[0]

    def items(block):
        out = []
        for m in re.finditer(r'^\d+\. (.+)$', block, re.M):
            out.append(re.sub(r'\s*\([^()]*\)\s*$', '', m.group(1).strip()))  # drop trailing hint
        return out

    return items(yes), items(no)


def load_cases(only, repeat):
    cases = []
    for f in sorted(HERE.glob('*.md')):
        if f.name == 'README.md' or (only and f.stem != only):
            continue
        yes, no = parse(f)
        for rep in range(repeat):
            cases += [dict(skill=f.stem, kind='yes', q=q, rep=rep) for q in yes]
            cases += [dict(skill=f.stem, kind='no', q=q, rep=rep) for q in no]
    return cases


def run(case, turns):
    raw_dir = OUT / 'raw'
    raw_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.md5(f"{case['skill']}{case['kind']}{case['q']}{case['rep']}".encode()).hexdigest()[:10]
    cmd = ['claude', '-p', case['q'], '--plugin-dir', str(PLUGIN),
           '--output-format', 'stream-json', '--verbose', '--max-turns', str(turns),
           '--no-session-persistence',
           '--disallowedTools', 'mcp__*,Bash,Write,Edit,WebFetch,WebSearch,Task']
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=240,
                           stdin=subprocess.DEVNULL, cwd=tempfile.gettempdir())
        (raw_dir / f'{key}.jsonl').write_text(p.stdout)
        skills = []
        for line in p.stdout.splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get('type') == 'assistant':
                for blk in (e.get('message', {}).get('content') or []):
                    if blk.get('type') == 'tool_use' and blk.get('name') == 'Skill':
                        skills.append(blk.get('input', {}).get('skill'))
        # A usage limit or API failure produces an empty run that looks like "no skill loaded".
        # Count it as an error, never as a result.
        api_failed = '"terminal_reason":"api_error"' in p.stdout or '"status":"rejected"' in p.stdout
        # exit code 1 usually means the turn limit was reached after the skill loaded
        return dict(case, skills=skills, rc=p.returncode, error=api_failed or p.returncode not in (0, 1))
    except Exception as ex:  # timeout or launch failure
        return dict(case, skills=[], rc=-1, error=True, detail=str(ex))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only')
    ap.add_argument('--repeat', type=int, default=3)
    ap.add_argument('--turns', type=int, default=3)
    ap.add_argument('--workers', type=int, default=6)
    args = ap.parse_args()

    cases = load_cases(args.only, args.repeat)
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(lambda c: run(c, args.turns), cases))
    OUT.mkdir(exist_ok=True)
    (OUT / 'results.json').write_text(json.dumps(results, indent=1))

    for r in results:
        mine = 'ledewire:' + r['skill']
        r['ok'] = (mine in r['skills']) if r['kind'] == 'yes' else (mine not in r['skills'])

    errors = [r for r in results if r['error']]
    print(f'{len(results)} runs ({args.repeat} per query), {len(errors)} run errors\n')
    if errors:
        print('RUN ERRORS (usage limit or API failure). Results below leave these runs out. Re-run after the limit resets.\n')
        results = [r for r in results if not r['error']]
    failed, total_ok = [], 0
    for skill in sorted({r['skill'] for r in results}):
        rows = [r for r in results if r['skill'] == skill]
        ok = sum(r['ok'] for r in rows)
        total_ok += ok
        rate = ok / len(rows)
        status = 'PASS' if rate >= 0.9 else 'FAIL'
        if status == 'FAIL':
            failed.append(skill)
        print(f'{skill:28} {ok:3}/{len(rows):3}  {rate:5.1%}  {status}')
        per_query = collections.defaultdict(list)
        for r in rows:
            per_query[(r['kind'], r['q'])].append(r)
        for (kind, q), rs in per_query.items():
            good = sum(x['ok'] for x in rs)
            if good < len(rs):
                loaded = sorted({s.split(':')[-1] for x in rs if not x['ok'] for s in x['skills']}) or ['nothing']
                print(f"    {good}/{len(rs)} [{kind}] {q!r}  (wrong runs loaded: {', '.join(loaded)})")
    print(f'\nTOTAL {total_ok}/{len(results)} ({total_ok / len(results):.1%})')

    fired = [r for r in results if r['kind'] == 'yes' and r['skill'] in FUNCTION_SKILLS and r['ok']]
    if fired:
        co = sum('ledewire:ledewire-playbook' in r['skills'] for r in fired)
        print(f'Playbook loaded alongside a function skill in {co} of {len(fired)} runs')
    sys.exit(1 if failed or errors else 0)


if __name__ == '__main__':
    main()
