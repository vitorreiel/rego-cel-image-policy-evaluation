#!/usr/bin/env python3
import argparse
import datetime
import json
from pathlib import Path
import platform
import shutil
import subprocess
from executar import ROOT, run, sha, write

def main():
    ap = argparse.ArgumentParser()
    for name in ['gator', 'kyverno', 'parser', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    a = ap.parse_args()
    bins = {n: getattr(a, n).resolve() for n in ['gator', 'kyverno', 'parser']}
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    freeze = json.loads((ROOT / 'reparo/freeze.json').read_text())
    for p, h in freeze.items():
        assert sha(ROOT / p) == h
    shutil.copytree(ROOT / 'fontes', out / 'fontes')
    shutil.copytree(ROOT / 'reparo', out / 'reparo')
    shutil.copy2(ROOT / 'constraint.json', out / 'constraint.json')
    shutil.copy2(__file__, out / 'executor.py')
    env = {'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'platform': platform.platform(), 'freeze': freeze, 'runner_sha256': sha(Path(__file__)), 'helper_sha256': sha(ROOT / 'executar.py'), 'bins': {n: {'path': str(p), 'sha256': sha(p)} for n, p in bins.items()}}
    write(out / 'environment.json', env)
    base = json.loads((ROOT / 'inputs.json').read_text())
    new = json.loads((ROOT / 'reparo/inputs.json').read_text())
    refs = [{'image': image} for c in base + new for p in ['containers', 'initContainers', 'ephemeralContainers'] for image in [x['image'] for x in c['object']['spec'].get(p, [])]]
    checked = subprocess.run([str(bins['parser'])], input=json.dumps(refs), text=True, capture_output=True, check=True)
    (out / 'parser.stdout').write_text(checked.stdout)
    assert all(x['valid'] for x in json.loads(checked.stdout))
    write(out / 'inputs.json', base + new)
    records = []
    for c in base + new:
        work = out / c['id']
        work.mkdir()
        write(work / 'object.json', c['object'])
        write(work / 'suite.yaml', {'apiVersion': 'test.gatekeeper.sh/v1alpha1', 'kind': 'Suite', 'metadata': {'name': 'p40'}, 'tests': [{'name': 'grid', 'template': '../fontes/gatekeeper/template.yaml', 'constraint': '../constraint.json', 'cases': [{'name': c['id'], 'object': 'object.json', 'assertions': [{'violations': 'yes' if c['expected_violation'] else 'no'}]}]}]})
        commands = {'kyverno_reparo': [str(bins['kyverno']), 'apply', '../reparo/disallow-latest-tag.yaml', '-r', 'object.json', '--policy-report', '--output-format', 'json', '--remove-color']}
        if c['id'].startswith('h'):
            commands['gator'] = [str(bins['gator']), 'verify', 'suite.yaml', '--enable-k8s-native-validation=false', '--verbose']
            commands['kyverno'] = [str(bins['kyverno']), 'apply', '../fontes/kyverno/disallow-latest-tag.yaml', '-r', 'object.json', '--policy-report', '--output-format', 'json', '--remove-color']
        for n, cmd in commands.items():
            records.append({'case': c['id'], 'engine': n, 'expected': c['expected_violation'], 'execution': run(cmd, work, work / n)})
            write(out / 'executions.json', records)
        print(c['id'], flush=True)
    native = run([str(bins['kyverno']), 'test', '.kyverno-test', '--remove-color'], out / 'reparo', out / 'native')
    write(out / 'native.json', native)
    env['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    write(out / 'environment.json', env)

if __name__ == '__main__':
    main()
