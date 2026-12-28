"""Offline tests. Use the same practice cohort for all cases."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from dataset import vertices, within, smooth80
from fresh import read_manifest, isolate
from lab_paths import ROOT, WORK, destination, new_run, runtime
from metrics import scores
from native import Engine, Tiles, digest
from prepare import prepare
from train import build, unpack, export, inputs, layers, stage1
import torch


class ResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = Engine(args.bridge)
        cls.rows, cls.tiles = read_manifest(args.manifest, cls.engine)

    @classmethod
    def tearDownClass(cls):
        cls.engine.close()

    def test_run_paths(self):
        self.assertEqual(destination(WORK / 'trial'), WORK / 'trial')
        with self.assertRaisesRegex(ValueError, 'below temp'):
            destination(ROOT / 'models' / 'trial')
        with self.assertRaisesRegex(ValueError, 'separate'):
            destination(WORK / 'practice' / 'trial', [WORK / 'practice'])
        with tempfile.TemporaryDirectory(dir=WORK) as base:
            with patch('lab_paths.WORK', Path(base)):
                a = new_run(None, [], 'train')
                b = new_run(None, [], 'train')
            self.assertNotEqual(a, b)
            self.assertEqual(a.parent, Path(base) / 'runs')
            self.assertTrue(a.is_dir() and b.is_dir())
            with self.assertRaises(FileExistsError):
                new_run(a, [], 'replay')

    def test_grid(self):
        a = self.rows[0]
        self.assertEqual(len(a.z), 2*len(a.p)-1)
        self.assertAlmostEqual(a.meters, 6371000*np.deg2rad(.05), places=5)
        self.assertGreater(a.z.min(), 200)
        self.assertLess(abs(smooth80(a.z)[0]-a.z[0]), 1e-10)
        with self.assertRaisesRegex(ValueError, 'gap'):
            self.engine.grid([[10, .1], [10, .5]])
        with self.assertRaisesRegex(ValueError, 'excluded'):
            self.engine.grid([[4, 47], [4.001, 47]])

    def test_split(self):
        from dataclasses import replace
        a, b = self.rows[0], self.rows[-1]
        with self.assertRaisesRegex(ValueError, 'spatial'):
            isolate([a, replace(b, p=a.p)])
        with self.assertRaisesRegex(ValueError, 'group'):
            isolate([a, replace(b, group=a.group)])

    def test_no_refetch(self):
        with patch('prepare.fetch', side_effect=AssertionError('network not allowed')):
            self.assertEqual(prepare(args.manifest, download=True)[1], 0)

    def test_bad_inputs(self):
        base = args.manifest.parent
        with self.assertRaises(ValueError):
            within(base, '../outside')
        with tempfile.TemporaryDirectory() as d:
            file = Path(d)/'multi.gpx'
            file.write_text('<gpx><trk><trkseg/><trkseg/></trk></gpx>')
            with self.assertRaisesRegex(ValueError, 'segment'):
                vertices(file)
            file.write_text('<!DOCTYPE x><gpx/>')
            with self.assertRaisesRegex(ValueError, 'DTD'):
                vertices(file)
        with self.assertRaisesRegex(ValueError, 'tile missing'):
            self.engine.fields(self.rows[0], Tiles({}))
        bad = Tiles({(10, 0): (args.manifest, '0'*64)})
        with self.assertRaisesRegex(ValueError, 'changed'):
            self.engine.fields(self.rows[0], bad)

    def test_metrics(self):
        from dataclasses import replace
        a = self.rows[0]
        # The single high-error family outweighs nine independent rows from one family.
        rows = [a]*9+[replace(a, family='different')]
        truth = np.array([a.truth()])
        table = scores(rows, [truth]*9+[truth+10], ['control'])
        self.assertAlmostEqual(table['常规']['m'][0], 5)
        self.assertAlmostEqual(table['常规']['p90'][0], 1000/truth.mean())

    def test_pack_and_inference(self):
        before = digest(args.manifest)
        raw, info = build(self.engine, self.tiles, self.rows, None, [1, 1], 'cpu', .001)
        self.assertEqual((info['stage1'], info['stage2']), (2, 3))
        self.assertEqual(export(unpack(raw)), raw)
        bad = raw[:-1]+bytes([raw[-1]^1])
        with self.assertRaisesRegex(ValueError, 'checksum'):
            self.engine.models({'corrupt': bad})
        self.engine.models({'candidate': raw})
        out = self.engine.evaluate(self.rows[-1], self.tiles)
        self.assertTrue(np.isfinite(out).all())
        self.assertGreater(np.max(abs(out[0]-out[1])), 1e-5)
        self.assertAlmostEqual(out[0, 0]-out[0, 1], out[1, 0]-out[1, 1], places=6)
        self.assertEqual(digest(args.manifest), before)

    def test_encoder_matches_native(self):
        import torch.nn as nn
        from dataset import FREEZE, HERE
        file = HERE.parent/'models'/'324C.e15'
        if not file.exists():
            self.skipTest('frozen model unavailable')
        raw = file.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), FREEZE['models']['C'])
        params = unpack(raw)
        net = nn.ModuleList([nn.Linear(65, 20), *[nn.Linear(60, 20) for _ in range(5)],
                             nn.Linear(20, 1)]).double()
        layers(net, params[98:7539], True)
        r = self.rows[0]
        f = self.engine.fields(r, self.tiles)
        target, _ = self.engine.local(r, f, params)
        x = torch.from_numpy(inputs(r.p, f, params)).double()
        with torch.no_grad():
            v = stage1(net, x).numpy()
        fade = np.minimum(np.arange(len(f)), np.arange(len(f))[::-1]).clip(0, 3)/3
        y = f[:, 58]+np.clip(8*np.tanh(v/4)*fade, f[:, 59], f[:, 60])
        cap, predicted = [np.abs(np.diff(q)).sum() for q in (f[:, 0], y)]
        if predicted > cap+2e-8:
            line = np.linspace(y[0], y[-1], len(y))
            low = abs(y[-1]-y[0])
            y = line+(cap-low)/(predicted-low)*(y-line)
        np.testing.assert_allclose(y, target, atol=1e-7, rtol=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bridge', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    args = parser.parse_args()
    if json.loads(args.manifest.read_bytes()).get('synthetic') is not True:
        parser.error('use the manifest produced by demo.py')
    runtime([args.manifest.resolve().parent])
    unittest.main(argv=['research'], verbosity=2)
