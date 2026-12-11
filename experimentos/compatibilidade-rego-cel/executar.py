#!/usr/bin/env python3
"""Run a frozen finite grid. Never overwrite an execution directory."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write(p, value):
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')

def run(cmd, cwd, prefix):
    start = time.perf_counter()
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120)
        out, err, code = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b'').decode() if isinstance(e.stdout, bytes) else e.stdout or ''
        err = (e.stderr or b'').decode() if isinstance(e.stderr, bytes) else e.stderr or ''
        code = None
    elapsed = time.perf_counter() - start
    prefix.with_suffix('.stdout').write_text(out)
    prefix.with_suffix('.stderr').write_text(err)
    return {'command': cmd, 'cwd': str(cwd), 'exit_code': code, 'seconds': elapsed}

def main():
    ap = argparse.ArgumentParser()
    for name in ['opa', 'gator', 'kyverno', 'parser', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--qualification', action='store_true')
    args = ap.parse_args()
    bins = {n: getattr(args, n).resolve() for n in ['opa', 'gator', 'kyverno', 'parser']}
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    for rel, checksum in manifest['files'].items():
        assert sha(ROOT / rel) == checksum, rel
    cases = json.loads((ROOT / ('qualification.json' if args.qualification else 'inputs.json')).read_text())
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    shutil.copytree(ROOT / 'fontes', out / 'fontes')
    shutil.copy2(ROOT / 'constraint.json', out / 'constraint.json')
    shutil.copy2(__file__, out / 'executor.py')
    write(out / 'inputs.json', cases)
    env = {'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
           'platform': platform.platform(), 'qualification': args.qualification,
           'runner_sha256': sha(Path(__file__)), 'manifest': manifest,
           'bins': {n: {'path': str(p), 'sha256': sha(p)} for n, p in bins.items()}}
    for n in ['opa', 'gator', 'kyverno']:
        env['bins'][n]['version'] = subprocess.check_output([str(bins[n]), 'version'], text=True)
    write(out / 'environment.json', env)
    parsed = subprocess.run([str(bins['parser'])], input=(ROOT / 'inputs.json').read_text(), text=True, capture_output=True, check=True)
    (out / 'parser.stdout').write_text(parsed.stdout)
    (out / 'parser.stderr').write_text(parsed.stderr)
    refs = {x['image']: x for x in json.loads(parsed.stdout)}
    # The independent parser validates syntax and extracts the explicit tag.
    for c in cases:
        x = refs[c['image']]
        assert x['valid'], c['image']
        assert x['explicit_tag'] == bool(c['tag'])
        assert x.get('tag', '') == c['tag']
    records = []
    for c in cases:
        work = out / c['id']
        work.mkdir()
        write(work / 'object.json', c['object'])
        write(work / 'input.json', {'review': {'kind': {'kind': 'Pod', 'version': 'v1', 'group': ''}, 'object': c['object']}, 'parameters': {'tags': ['latest'], 'exemptImages': []}})
        write(work / 'suite.yaml', {'apiVersion': 'test.gatekeeper.sh/v1alpha1', 'kind': 'Suite', 'metadata': {'name': 'p40'}, 'tests': [{'name': 'grid', 'template': '../fontes/gatekeeper/template.yaml', 'constraint': '../constraint.json', 'cases': [{'name': c['id'], 'object': 'object.json', 'assertions': [{'violations': 'yes' if c['expected_violation'] else 'no'}]}]}]})
        commands = {
            'opa': [str(bins['opa']), 'eval', '--v0-compatible', '-f', 'json', '-d', '../fontes/gatekeeper/src.rego', '-d', '../fontes/gatekeeper/lib_exempt_container.rego', '-i', 'input.json', 'data.k8sdisallowedtags.violation'],
            'gator': [str(bins['gator']), 'verify', 'suite.yaml', '--enable-k8s-native-validation=false', '--verbose'],
            'kyverno': [str(bins['kyverno']), 'apply', '../fontes/kyverno/disallow-latest-tag.yaml', '-r', 'object.json', '--policy-report', '--output-format', 'json', '--remove-color'],
        }
        for engine, command in commands.items():
            rec = {'case': c['id'], 'engine': engine, 'expected': c['expected_violation'], 'execution': run(command, work, work / engine)}
            records.append(rec)
            write(out / 'executions.json', records)
        print(c['id'], flush=True)
    env['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    write(out / 'environment.json', env)

if __name__ == '__main__':
    main()
