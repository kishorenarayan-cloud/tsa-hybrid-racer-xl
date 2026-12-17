#!/usr/bin/env python3
"""Submit exactly one Fusion script through the project's existing loopback client."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback
import uuid

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / 'cad/specs/wedge_xl.json'
RELEASE = ROOT / 'output/wedge_v9/checks/cloud_reopened.json'
VIEWS = ('iso', 'top', 'front', 'side')


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def provenance():
    def git(*args):
        return subprocess.run(['git', *args], cwd=ROOT, text=True,
                              capture_output=True, check=True).stdout.strip()
    try:
        sha = git('rev-parse', '--verify', 'HEAD')
        added = git('ls-files', '--others', '--exclude-standard', '--',
                    'scripts/run_fusion_build.py', 'scripts/fusion_call.py',
                    'cad/cad_utils.py', 'cad/inspect_wedge.py', 'cad/sample.py', 'cad/specs')
        dirty = bool(git('status', '--porcelain', '--untracked-files=no') or added)
        return {'revision': sha, 'state': 'uncommitted' if dirty else 'clean'}
    except (OSError, subprocess.CalledProcessError):
        return {'revision': None, 'state': 'uncommitted'}


def submit(script, folder):
    # Capturing images writes to disk and changes the camera, even in inspection mode.
    request = {'name': 'fusion_mcp_execute', 'arguments': {
        'featureType': 'script', 'object': {'script': script, 'readOnly': False}}}
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        path = Path(temp) / 'request.json'
        path.write_text(json.dumps(request))
        proc = subprocess.run([sys.executable, str(ROOT / 'scripts/fusion_call.py'), str(path)],
                              text=True, stdout=subprocess.PIPE, check=True, timeout=210)
    rpc = json.loads(proc.stdout)
    if 'error' in rpc:
        raise RuntimeError(rpc['error'])
    content = rpc['result']['content'][0]['text']
    if rpc['result'].get('isError'):
        raise RuntimeError(content)
    response = json.loads(content)
    if not response.get('success'):
        raise RuntimeError(response.get('error', response))
    if response.get('message', '').strip():
        print(response['message'], file=sys.stderr)


def execute(args, result):
    mode = args.mode
    if mode == 'wedge' and args.overlap or mode == 'sample' and args.version is not None:
        raise ValueError('Use --overlap only with sample and --version only with wedge')
    name = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder = ROOT / 'renders' / f'{name}-{mode}-{uuid.uuid4().hex[:10]}'
    folder.mkdir(parents=True, exist_ok=False)
    result.update(mode=mode, git=provenance(), directory=str(folder),
                  result_path=str(folder / 'result.json'))
    job = {'folder': str(folder), 'overlap': args.overlap}
    if mode == 'wedge':
        spec = json.loads(SPEC.read_text())
        base = spec['baseline']
        version = args.version if args.version is not None else base['version']
        if version < 1:
            raise ValueError('A positive cloud version is required')
        job.update(baseline=base, tolerances=spec['tolerances'], version=version)
        if RELEASE.exists():
            release = json.loads(RELEASE.read_text())
            job.update(lineage=release['assembly']['id'], installed=release['occurrences'])
        result['requested_version'] = version
    result['target_scope'] = ('fresh unsaved two-block scratch' if mode == 'sample'
                              else 'read-only installed Wedge assembly including linked parts and hardware')
    module = 'sample' if mode == 'sample' else 'inspect_wedge'
    sources = [(ROOT / 'cad' / f'{m}.py').read_text() for m in ('cad_utils', module)]
    script = '\n'.join(sources + ['def run(_context: str):', f'    run_job({job!r})', ''])
    submit(script, folder)
    payload = json.loads((folder / 'fusion.json').read_text())
    result.update(payload)
    if result['status'] == 'error':
        return
    for key in VIEWS:
        image = folder / (key + '.png')
        data = image.read_bytes()
        if (not data.startswith(b'\x89PNG\r\n\x1a\n') or b'IEND' not in data[-12:]
                or hashlib.sha256(data).hexdigest() != result['views'][key]['sha256']):
            raise RuntimeError(f'Incomplete or mismatched Fusion capture {image}')


def main():
    parser = Parser(description=__doc__)
    parser.add_argument('mode', choices=('sample', 'wedge'))
    parser.add_argument('--overlap', action='store_true', help='Place sample blocks in collision')
    parser.add_argument('--version', type=int, help='Inspect this Wedge revision against the pinned release')
    result = {'status': 'error', 'warnings': []}
    try:
        execute(parser.parse_args(), result)
    except Exception:
        result.update(status='error', traceback=traceback.format_exc())
    if 'result_path' in result:
        try:
            Path(result['result_path']).write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        except Exception:
            result.update(status='error', traceback=traceback.format_exc())
    if result.get('traceback'):
        print(result['traceback'], file=sys.stderr)
    print(json.dumps(result, allow_nan=False))
    return {'passed': 0, 'failed': 1, 'error': 2}[result['status']]


if __name__ == '__main__':
    sys.exit(main())
