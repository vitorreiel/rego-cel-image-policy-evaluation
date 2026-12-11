#!/usr/bin/env python3
"""Reconstruct decisions from raw logs, preserving errors as indeterminate."""
import json
import hashlib
from pathlib import Path
import re
import statistics
import sys

ROOT = Path(__file__).resolve().parent

def decision(engine, text, code, case, expected):
    if code not in (0, 1):
        return None
    if engine == 'opa':
        if code != 0:
            return None
        value = json.loads(text)['result'][0]['expressions'][0]['value']
        assert isinstance(value, list)
        return bool(value)
    if engine == 'gator':
        if code == 0 and re.search(r'--- PASS: ' + re.escape(case) + r'\s', text):
            return expected
        m = re.search(r'--- FAIL: ' + re.escape(case) + r'\s.*?got (\d+) violations?', text, re.S)
        return int(m.group(1)) > 0 if m else None
    report = json.loads(text)
    results = report['results']
    assert results and all(x['resources'][0]['name'] == case for x in results)
    assert all(x['policy'] == 'disallow-latest-tag' for x in results)
    values = [x['result'] for x in results]
    if any(x not in ('pass', 'fail') for x in values):
        return None
    observed = 'fail' in values
    assert code == int(observed)
    return observed

def analyze(folder):
    env = json.loads((folder / 'environment.json').read_text())
    for name, checksum in env['manifest']['files'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == checksum, name
    cases = json.loads((folder / 'inputs.json').read_text())
    lookup = {c['id']: c for c in cases}
    raw = json.loads((folder / 'executions.json').read_text())
    assert len(raw) == len(cases) * 3
    assert len({(r['case'], r['engine']) for r in raw}) == len(raw)
    rows = []
    for r in raw:
        c = lookup[r['case']]
        assert r['expected'] == c['expected_violation']
        obs = decision(r['engine'], (folder / c['id'] / (r['engine'] + '.stdout')).read_text(), r['execution']['exit_code'], c['id'], c['expected_violation'])
        rows.append({**r, 'observed': obs, 'position': c['position'], 'prefix': c['prefix'], 'tag': c['tag']})
    summary = {}
    for e in ['opa', 'gator', 'kyverno']:
        x = [r for r in rows if r['engine'] == e]
        summary[e] = {'n': len(x), 'correct': sum(r['observed'] == r['expected'] for r in x),
                      'indeterminate': sum(r['observed'] is None for r in x),
                      'false_negative': sum(r['expected'] and r['observed'] is False for r in x),
                      'false_positive': sum(not r['expected'] and r['observed'] is True for r in x),
                      'process_median_seconds': statistics.median(r['execution']['seconds'] for r in x),
                      'process_total_seconds': sum(r['execution']['seconds'] for r in x)}
    by_key = {(c['prefix'], c['path'], c['tag'], c['position']): c for c in cases}
    relations = {}
    for e in ['opa', 'gator', 'kyverno']:
        obs = {r['case']: r['observed'] for r in rows if r['engine'] == e}
        pairs = {'prefix': [], 'path': [], 'position': []}
        for c in cases:
            if c['prefix'] == '':
                for pref in ['registry.example/', 'registry.example:5000/', '[2001:db8::1]:5000/']:
                    pairs['prefix'].append((c, by_key[pref, c['path'], c['tag'], c['position']]))
            if c['path'] == 'app':
                pairs['path'].append((c, by_key[c['prefix'], 'team/app', c['tag'], c['position']]))
            if c['position'] == 'containers':
                for pos in ['initContainers', 'ephemeralContainers']:
                    pairs['position'].append((c, by_key[c['prefix'], c['path'], c['tag'], pos]))
        relations[e] = {n: {'pairs': len(ps), 'changed_decision': sum(obs[a['id']] != obs[b['id']] for a, b in ps), 'indeterminate': sum(obs[a['id']] is None or obs[b['id']] is None for a, b in ps)} for n, ps in pairs.items()}
    return {'summary': summary, 'relations': relations, 'rows': rows}

if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'dados'
    x = analyze(folder)
    dest = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'resumo.json'
    dest.write_text(json.dumps(x, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(x['summary'], indent=2))
