#!/usr/bin/env python3
import json
from pathlib import Path
import sys
from analisar import ROOT, decision

def analyze(folder=None):
    folder = Path(folder) if folder is not None else ROOT / 'dados_reparo'
    cases = {c['id']: c for c in json.loads((folder / 'inputs.json').read_text())}
    raw = json.loads((folder / 'executions.json').read_text())
    assert len(raw) == 240
    assert len({(r['case'], r['engine']) for r in raw}) == 240
    rows = []
    for r in raw:
        c = cases[r['case']]
        assert r['expected'] == c['expected_violation']
        obs = decision(r['engine'], (folder / c['id'] / (r['engine'] + '.stdout')).read_text(), r['execution']['exit_code'], c['id'], c['expected_violation'])
        rows.append({**r, 'observed': obs, 'position': c['position'], 'tag': c['tag'], 'cohort': 'transfer' if c['id'].startswith('h') else 'original'})
    groups = {}
    for cohort, engine in [('original', 'kyverno_reparo'), ('transfer', 'gator'), ('transfer', 'kyverno'), ('transfer', 'kyverno_reparo')]:
        data = [r for r in rows if r['cohort'] == cohort and r['engine'] == engine]
        groups[cohort + '_' + engine] = {'n': len(data), 'correct': sum(r['observed'] == r['expected'] for r in data), 'indeterminate': sum(r['observed'] is None for r in data), 'false_negative': sum(r['expected'] and r['observed'] is False for r in data), 'false_positive': sum(not r['expected'] and r['observed'] is True for r in data)}
    return {'summary': groups, 'rows': rows}

if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'dados_reparo'
    result = analyze(folder)
    dest = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'resumo_reparo.json'
    dest.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(result['summary'], indent=2))
