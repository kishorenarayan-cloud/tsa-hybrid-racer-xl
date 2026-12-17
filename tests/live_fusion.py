"""Opt-in integration test. Requires Fusion, the add-in and access to the pinned Wedge."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class FusionAcceptance(unittest.TestCase):
    def run_cli(self, *args, code=0):
        proc = subprocess.run([sys.executable, 'scripts/run_fusion_build.py', *args],
                              cwd=ROOT, text=True, stdout=subprocess.PIPE)
        result = json.loads(proc.stdout)
        self.assertEqual(proc.returncode, code, result.get('traceback') or result.get('checks'))
        self.assertEqual(result['status'], 'passed' if not code else 'failed')
        self.assertEqual(result, json.loads(Path(result['result_path']).read_text()))
        session = result['session']
        self.assertEqual(session['documents_before'], session['documents_after'])
        self.assertTrue(session['active_restored'] and session['owned_closed'])
        self.assertEqual(set(result['views']), {'iso', 'top', 'front', 'side'})
        for key, view in result['views'].items():
            image = Path(result['directory']) / (key + '.png')
            self.assertEqual(str(image), view['path'])
            self.assertEqual(view['version'], result['source']['version'])
            self.assertEqual(view['sha256'], hashlib.sha256(image.read_bytes()).hexdigest())
        print(result['result_path'], file=sys.stderr, flush=True)
        return result

    def test_sample(self):
        a, b = self.run_cli('sample'), self.run_cli('sample')
        self.assertNotEqual(a['directory'], b['directory'])
        for field in ('installed', 'bounds_mm', 'solid_count', 'occurrence_count', 'volume_mm3'):
            self.assertEqual(a[field], b[field])
        collision = self.run_cli('sample', '--overlap', code=1)
        pair, = collision['checks']['static_interference']['pairs']
        self.assertEqual({pair['one'], pair['two']}, {'Base:1/Base', 'Block:1/Block'})
        self.assertAlmostEqual(pair['volume_mm3'], 320)

    def test_wedge(self):
        baseline = json.loads((ROOT / 'cad/specs/wedge_xl.json').read_text())['baseline']
        result = self.run_cli('wedge')
        for key in ('name', 'version', 'lineage_sha256', 'linked_versions', 'linked_lineages_sha256'):
            self.assertEqual(result['source'][key], baseline[key])
        for key in ('release_geometry', 'source_unchanged', 'static_interference'):
            self.assertEqual(result['checks'][key]['status'], 'passed')
        self.assertEqual(result['checks']['dynamic_fit']['status'], 'skipped')


if __name__ == '__main__':
    unittest.main()
