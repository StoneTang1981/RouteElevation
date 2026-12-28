"""Independent survey readers. All samples are unsmoothed, in metres."""
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image

from native import require

GEOGRAPHIC = ('高程服务', 'RGE-ALTI', '3DEP', 'DEM-z14', 'MDT', 'swissALTI3D')
PROJECTED = ('LiDAR-DTM-2020', 'ALS-DTM-1m', 'LiDAR-DEM-1m', 'MNT-LiDAR-HD')


def corners(x, y):
    a, b = np.floor(x).astype(int), np.floor(y).astype(int)
    for i, j in ((a, b), (a+1, b), (a, b+1), (a+1, b+1)):
        yield i, j, (1-abs(x-i))*(1-abs(y-j))


def sample_tiles(x, y, width, height, load, *, flip=False):
    result = np.zeros(len(x))
    for i, j, weight in corners(x, y):
        cells = np.column_stack((i//width, j//height))
        for a, b in np.unique(cells, axis=0):
            ix = (cells[:, 0] == a) & (cells[:, 1] == b) & (weight > 1.e-10)
            if not ix.any():
                continue
            grid = load(int(a), int(b))
            row = j[ix] % height
            result[ix] += weight[ix]*grid[height-1-row if flip else row, i[ix] % width]
    return result


def swiss_xy(p):
    # Historical swisstopo LV95 approximation used by swiss6.py.
    l, b = p.T
    l, b = (l*3600-26782.5)/10000, (b*3600-169028.66)/10000
    x = 2600072.37+211455.93*l-10938.51*l*b-.36*l*b*b-44.54*l**3
    y = 1200147.07+308807.95*b+3745.25*l*l+76.63*b*b-194.56*l*l*b+119.79*b**3
    return x/2-.5, y/2-.5


def point_reference(paths, p, read):
    out = []
    def offset(key):
        return int(Path(key).stem.split('_')[-1])
    for key in sorted(paths, key=offset):
        rows = json.loads(read(key).read_bytes())['elevations']
        # RouteKit may deduplicate the last packet against a different route.
        # Accept it only when it finishes this grid and all coordinates match.
        require(offset(key) == len(out) or len(out)+len(rows) == len(p), 'noncontiguous IGN samples')
        require(rows and all(r.get('measures') and r['measures'][0].get('source_name') == 'RGE Alti IGN'
                             and -500 < r['z'] < 7000 for r in rows), 'invalid IGN source')
        out.extend(rows)
    xy = np.asarray([[r['lon'], r['lat']] for r in out])
    require(len(out) == len(p) and np.max(abs(xy-p)) <= 1.e-6, 'IGN station mismatch')
    return np.array([r['z'] for r in out], dtype=float)


def tile_index(product, names):
    result = {}
    for key in names:
        if product == 'swissALTI3D':
            m = re.search(r'_(\d+)-(\d+)_2_2056_', key)
        else:
            m = re.search(r'(-?\d+)_(-?\d+)$', Path(key).stem)
        if m:
            cell = tuple(map(int, m.groups()))
            require(cell not in result or result[cell] == key, 'ambiguous survey tile')
            result[cell] = key
    return result


@lru_cache(maxsize=32)
def raster(product, cell, path):
    if product == 'RGE-ALTI':
        a = np.frombuffer(path.read_bytes(), '<f4').reshape(512, 512).astype(float)
    elif product == 'DEM-z14':
        body = path.read_bytes().replace(b'e', b'nan').replace(b'\r', b'').strip()
        a = np.fromstring(body.replace(b'\n', b',').strip(b','), sep=',').reshape(256, 256)
    else:
        with Image.open(path) as im:
            a = np.array(im, dtype=float)
            t = im.tag_v2
            size, scale = (500, 2.) if product == 'swissALTI3D' else (512, 1/10800)
            expected = np.array([cell[0], cell[1]+1])*size*scale
            require(im.size == (size, size) and im.mode == 'F'
                    and np.max(abs(np.array(t[33550][:2])-scale)) < 1.e-9
                    and np.max(abs(np.array(t[33922][3:5])-expected)) < 1.e-7, 'misregistered survey')
            if 42113 in t:
                a[a == float(t[42113])] = np.nan
    a[(a <= -500) | (a >= 5000)] = np.nan
    return a


def spanish(table, p, read):
    result = np.full(len(p), np.nan)
    cells = np.floor(p/.04).astype(int)
    for cell in map(tuple, np.unique(cells, axis=0)):
        require(cell in table, 'missing MDT tile')
        ix = (cells == cell).all(axis=1)
        with Image.open(read(table[cell])) as im:
            tags = im.tag_v2
            dx, dy = tags[33550][:2]
            x, y = tags[33922][3:5]
            require(abs(x-cell[0]*.04+.0002) < 1.e-6 and abs(y-cell[1]*.04-.0402) < 1.e-6
                    and max(abs(dx-.000045), abs(dy-.000045)) < 1.e-6, 'misregistered MDT')
            a = np.array(im, dtype=float)
            u, v = (p[ix, 0]-x)/dx-.5, (y-p[ix, 1])/dy-.5
            i, j = np.floor(u).astype(int), np.floor(v).astype(int)
            require(i.min() >= 0 and j.min() >= 0 and i.max()+1 < im.width
                    and j.max()+1 < im.height, 'MDT edge')
            fx, fy = u-i, v-j
            a[(a <= -20) | (a >= 5000)] = np.nan
            result[ix] = ((1-fy)*((1-fx)*a[j,i]+fx*a[j,i+1])
                          + fy*((1-fx)*a[j+1,i]+fx*a[j+1,i+1]))
    return result


def sample(product, paths, p, read):
    if product in PROJECTED:
        from .projected import projected
        return projected(product, paths, p, read)
    if product == '高程服务':
        return point_reference(paths, p, read)
    table = tile_index(product, paths)
    if product == 'MDT':
        return spanish(table, p, read)

    def load(x, y):
        require((x, y) in table, 'missing survey tile')
        return raster(product, (x, y), read(table[x, y]))

    if product == 'DEM-z14':
        x, y = np.deg2rad(p.T)
        x = (x/np.pi+1)*.5*(256<<14)-.5
        y = (1-np.arcsinh(np.tan(y))/np.pi)*.5*(256<<14)-.5
        return sample_tiles(x, y, 256, 256, load)
    if product == 'swissALTI3D':
        return sample_tiles(*swiss_xy(p), 500, 500, load, flip=True)
    require(product in ('RGE-ALTI', '3DEP'), 'unsupported survey')
    return sample_tiles(*(p*10800-.5).T, 512, 512, load, flip=True)


class Surveys:
    def __init__(self, lib):
        self.lib = lib
        self.swiss = [k for k, v in lib.resources.items()
                      if v.get('产品') == 'swissALTI3D' and k.endswith('.tif')]
        # Some early IGN responses were archived without a route-resource link.
        # Index by the first coordinate; still verify every station before use.
        linked = {k for g in lib.links.values() for k in g.get('高程服务', [])}
        groups = defaultdict(list)
        for k, v in lib.resources.items():
            if k not in linked and v.get('产品') == '高程服务' and k.endswith('.json'):
                groups[k.rsplit('_', 1)[0]].append(k)
        self.ign = []
        for prefix, paths in groups.items():
            if prefix+'_0.json' in paths:
                a = json.loads(lib.file(prefix+'_0.json').read_bytes())['elevations']
                if a:
                    self.ign.append((np.array([a[0]['lon'], a[0]['lat']]), paths))

    def reference(self, version, points, required=None):
        linked = self.lib.links[version]
        choices = []
        if '高程服务' in linked:
            choices.append(('高程服务', linked['高程服务']))
        if not linked or 'RGE-ALTI' in linked:
            choices.extend(('高程服务', names) for xy, names in self.ign
                           if max(abs(xy-points[0])) < 1.e-6)
            if not linked and self.lib.versions[version]['国家或地区'] == '瑞士':
                choices.append(('swissALTI3D', self.swiss))
        choices.extend((prod, linked[prod]) for prod in (*GEOGRAPHIC[1:], *PROJECTED) if prod in linked)
        failures = []
        for product, names in choices:
            if required is not None and product != required:
                continue
            used = set()
            def read(key):
                used.add(key)
                return self.lib.file(key)
            try:
                z = sample(product, names, points, read)
                require(np.isfinite(z).all() and -500 < z.min() and z.max() < 9000,
                        'invalid ground samples')
                return z, product, sorted(used)
            except ValueError as exc:
                failures.append(f'{product}: {exc}')
        raise ValueError('; '.join(failures) or 'no supported survey')
