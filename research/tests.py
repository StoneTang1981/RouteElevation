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
from lab_paths import PACKAGES, ROOT, WORK, destination, new_run, runtime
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

    def test_local_torch(self):
        local = PACKAGES['ml'] / 'torch' / '__init__.py'
        if not local.is_file():
            self.skipTest('no local PyTorch installation')
        self.assertTrue(local.samefile(torch.__file__))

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

    def test_routekit(self):
        from dataset import original_stations
        from preprocessing.build import build as prepare_dataset
        from preprocessing.library import Library
        from preprocessing.package import load, save
        from preprocessing.split import signature

        with tempfile.TemporaryDirectory(dir=WORK) as folder:
            root = Path(folder)/'library'
            base = root/'数据'
            hashes = {}

            def add(name, data):
                file = base/name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(data)
                hashes[name] = digest(file)
                return hashes[name]

            tile = '其他数据源/JAXA/AW3D30/v3.2/aw_10_0.tif'
            resources = [dict(路径=tile, 类别='JAXA', SHA256=add(
                tile, (args.manifest.parent/'example.tif').read_bytes()))]
            routes, sources, links = [], [], []
            for i in range(4):
                key = str(i)
                gpx = f'线路/case{i}.gpx'
                sha = add(gpx, (args.manifest.parent/f'case{i}.gpx').read_bytes())
                routes.append(dict(版本ID=key, 路线ID=key, 来源类型='公共步道', 目标路径=gpx, SHA256=sha))
                sources.append(dict(版本ID=key, 路线摘要=sha))
                xy, _ = original_stations(vertices(base/gpx))
                self.assertEqual(signature(xy), signature(xy[::-1]))
                name = f'其他数据源/独立测绘/case{i}_0.json'
                points = [dict(lon=x, lat=y, z=300+y, measures=[dict(source_name='RGE Alti IGN')])
                          for x, y in xy]
                if i == 3:
                    points[-1]['lon'] += .01
                h = add(name, json.dumps(dict(elevations=points)).encode())
                resources.append(dict(路径=name, 类别='独立测绘', 产品='高程服务', SHA256=h))
                links.append(dict(版本ID=key, 资源路径=name, 路线摘要=sha, 资源摘要=h))
            for title, records in [('路线索引/路线分类', routes), ('来源记录/路线来源', sources),
                                   ('资源索引/资源', resources), ('关联关系/路线资源', links)]:
                add('目录与索引/'+title+'.jsonl', '\n'.join(map(json.dumps, records)).encode())
            raw = ''.join(f'{hashes[k]}  {k}\n' for k in sorted(hashes))
            (base/'SHA256SUMS.txt').write_bytes(raw.encode())
            lib = Library(root)
            options = dict(frozen=False, fraction=.33)
            rows, tiles, audit = prepare_dataset(lib, self.engine, **options)
            self.assertIn('station mismatch', audit['excluded']['3'])
            out = Path(folder)/'set'
            out.mkdir()
            doc = save(out, lib, rows, tiles, audit, **options)
            self.assertEqual(doc['counts'], dict(stage1=2, stage2=2, evaluation=1, excluded=1))
            path = out/'dataset.json'
            restored, catalog, frozen = load(path, root)
            self.assertFalse(frozen)
            self.assertEqual(catalog.catalog, tiles.catalog)
            self.assertEqual([r.role for r in rows], [r.role for r in restored])
            np.testing.assert_array_equal(restored[0].z, rows[0].z)
            self.assertGreater(restored[0].z.min(), 300)
            with self.assertRaisesRegex(ValueError, 'noncontiguous'):
                Library(root, 1)
            overlay = root/'待导入'/'暂存'/lib.baseline/'000001'
            overlay.mkdir(parents=True)
            state = overlay/'状态.json'
            change = dict(基线=lib.baseline, 前次='0'*64, 写入={})
            state.write_bytes(json.dumps(change).encode())
            with self.assertRaisesRegex(ValueError, 'snapshot mismatch'):
                Library(root)
            change['前次'] = lib.baseline
            state.write_bytes(json.dumps(change).encode())
            self.assertEqual(Library(root).stage, 1)
            self.assertEqual(Library(root, 0).stage, 0)
            clean = path.read_bytes()
            doc['rows'][0]['group'] = 'changed'
            path.write_bytes(json.dumps(doc).encode())
            with self.assertRaisesRegex(ValueError, 'changed development split'):
                load(path, root)
            path.write_bytes(clean)
            (out/'audit.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'changed input'):
                load(path, root)

    def test_group_assignment(self):
        from dataclasses import replace
        from preprocessing.split import assign, version_hash
        a, b, c, d = [replace(r) for r in self.rows]
        b.family = a.family
        c.p = b.p + [.001, 0]
        with patch('preprocessing.split.registry', return_value=(
                'snapshot', {version_hash(a.key): ('0', '0', '0', 'train')})):
            assign([d, c, b, a], .75)
        self.assertEqual({r.group for r in (a, b, c)}, {a.key})
        self.assertEqual([r.role for r in (a, b, c, d)], ['train']*3+['eval'])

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
