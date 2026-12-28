"""Data contracts for new experiments and the frozen 1.5 development cohort."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET

import numpy as np

from native import Tiles, checked, matrix, require

HERE = Path(__file__).resolve().parent
FREEZE = json.loads((HERE / 'frozen.json').read_bytes())


def within(base, name):
    path = (base / name).resolve()
    require(not Path(name).is_absolute() and path.is_relative_to(base.resolve()), 'outside data root')
    return path


def vertices(file, segment=None):
    raw = file.read_bytes()
    require(len(raw) <= 64*1024**2 and b'<!DOCTYPE' not in raw.upper() and b'\0' not in raw,
            'GPX must be UTF-8 without a DTD')
    doc = ET.fromstring(raw)
    tracks, routes = doc.findall('.//{*}trkseg'), doc.findall('.//{*}rte')
    require(bool(tracks) != bool(routes), 'select one GPX geometry type')
    legs = tracks or routes
    require((segment is not None or len(legs) == 1) and 1 <= (segment or 1) <= len(legs)
            and segment != 0, 'explicit one-based segment required')
    nodes = legs[(segment or 1)-1].findall('{*}trkpt' if tracks else '{*}rtept')
    xy = matrix([(float(n.get('lon')), float(n.get('lat'))) for n in nodes], 2)
    require((np.abs(xy) <= [180, 90]).all(), 'bad coordinates')
    return xy


def smooth80(z):
    w = np.bartlett(11)[1:-1]
    if len(z) < 9:
        return z
    a = np.convolve(np.pad(z, 4, mode='reflect', reflect_type='odd'), w/w.sum(), 'valid')
    a[0], a[-1] = z[0], z[-1]
    return a


@dataclass
class Route:
    key: str
    group: str
    family: str
    role: str
    level: str
    meters: float
    p: np.ndarray
    z: np.ndarray

    def __post_init__(self):
        self.p = matrix(self.p, 2)
        self.z = np.asarray(self.z, dtype=float)
        require(0 < self.meters <= 20_000_000 and len(self.p) == round(self.meters/20)+1 and
                self.z.shape == (2*len(self.p)-1,) and np.isfinite(self.z).all(), 'bad station grid')
        require(self.role in ('train', 'second', 'eval') and self.level in ('低', '常规', '挑战'),
                'unknown split or level')
        require(all(isinstance(k, str) and k.strip() for k in (self.key, self.family, self.group)),
                'missing identity')
        require(not (((self.p[:, 0] > 3.35) & (self.p[:, 0] < 4.65) &
                      (self.p[:, 1] > 46.45) & (self.p[:, 1] < 47.8)) |
                     ((self.p[:, 0] > -.75) & (self.p[:, 0] < 1.2) &
                      (self.p[:, 1] > 42.35) & (self.p[:, 1] < 43.65))).any(), 'reserved location')

    def truth(self):
        d = np.diff(self.z)
        return [np.maximum(d, 0).sum(), np.maximum(-d, 0).sum()]


def original_stations(xy, *, densify=True):
    # Preserve the operation order of the 26 added survey profiles from New Zealand.
    def distance(p):
        x, y = np.radians(p.T)
        a = np.sin(np.diff(y)/2)**2 + np.cos(y[1:])*np.cos(y[:-1])*np.sin(np.diff(x)/2)**2
        return np.r_[0, np.cumsum(12742000*np.arcsin(np.sqrt(a)))]
    dense = xy
    s = distance(xy)
    d = np.diff(s)
    require(d.max() <= 500 and 0 < s[-1] <= 20_000_000, 'gap or length')
    if densify:
        n = np.maximum(1, np.ceil(d/10).astype(int))
        i = np.repeat(np.arange(len(n)), n)
        t = (np.arange(len(i))-np.repeat(np.cumsum(n)-n, n))/n[i]
        dense = np.vstack([xy[:-1][i]+np.diff(xy, axis=0)[i]*t[:, None], xy[-1]])
        s = distance(dense)
    grid = np.linspace(0, s[-1], 2*round(s[-1]/20)+1)
    return np.stack([np.interp(grid, s, v) for v in dense.T], axis=1), float(s[-1])


def original_grid(xy):
    return original_stations(xy)[0]


def snapshot(library):
    # Only the registered baseline and overlays through the original cut-off.
    data = library / '数据'
    sha = FREEZE['library']
    checked(data/'SHA256SUMS.txt', sha)
    stages = library/'待导入'/'暂存'/sha
    roots = [p/'变更' for p in sorted(stages.glob('*'), reverse=True)
             if p.name.isdigit() and int(p.name) <= FREEZE['snapshot']] + [data]

    def find(name):
        for base in roots:
            if (base/name).is_file():
                return within(base, name)
        raise FileNotFoundError(name)

    tiles = {tuple(map(int, key.split(','))): (find(path), sha256)
             for key, (path, sha256) in FREEZE['tiles'].items()
             if (data/path).is_file() or any((p/path).is_file() for p in roots[:-1])}
    return find, Tiles(tiles)


def cohort(library, archive, training):
    """No imports from the legacy workspace, no old training caches or predictions."""
    find, tiles = snapshot(library)
    roles = {i: 'eval' for i in FREEZE['hold']}
    if training:
        roles.update(dict.fromkeys(FREEZE['training2'], 'second'))
        roles.update(dict.fromkeys(FREEZE['training1'], 'train'))
    require(not set(FREEZE['hold']) & set(FREEZE['training2']) and
            not set(roles) & set(FREEZE['skip']), 'invalid frozen split')
    levels = {i: k for k, ids in FREEZE['strata'].items() for i in ids}
    source = {k: checked(within(archive, FREEZE['paths'][k]), h) for k, h in FREEZE['sources'].items()
              if training or k == '空间冻结140.json'}
    meta = json.loads(source['空间冻结140.json'].read_bytes())['rows']
    rows = []
    def add(i, entry, p, z):
        rows.append(Route(str(i), entry['group'], entry['prev'], roles[i], levels.get(i, '常规'),
                          float(entry['km'])*1000, p, z))

    start = 0
    for name, size in [('development40.npz', 1223), ('extra44.npz', 35), ('extra51.npz', 39),
                       ('新增监督124.npz', 220), ('增补监督100.npz', 155)]:
        if not training and start >= 1297:
            break
        path = (checked(archive/'1.5.0研究-15'/name, FREEZE['archive'][name])
                if start < 1297 else source[name])
        with np.load(path, allow_pickle=False) as a:
            for j in range(size):
                i = start+j
                if i in roles:
                    z = a[f'z{j}']
                    add(i, meta[i], a[f'p{j}'], z if i < 1297 else smooth80(z))
        start += size

    if training:
        for name in ('扩域入选340.json', 'new_ground_agent/增量预审52.json'):
            for rec in json.loads(source[name].read_bytes())['extra']:
                i = rec['idx']
                if i not in roles:
                    continue
                require(roles[i] == 'second' and rec['gap'] > 5100 and
                        rec['ecef'] == rec['cell'] == 0, 'bad additional training group')
                if i < 1807:
                    with np.load(source[rec['inputs']], allow_pickle=False) as a:
                        p = a['p'+str(rec['slot'])]
                else:
                    gpx = checked(find(rec['path']), rec['raw'])
                    q = original_grid(vertices(gpx, 1))
                    require(hashlib.sha256(q.astype('<f8').tobytes()).hexdigest() == rec['geometry_sha'],
                            'survey geometry mismatch')
                    p = q[::2]
                with np.load(source[rec['source']], allow_pickle=False) as a:
                    z = smooth80(a[rec['field']])
                if 'refhash' in rec:
                    require(hashlib.sha256(z.astype('<f8').tobytes()).hexdigest() == rec['refhash'],
                            'survey profile mismatch')
                add(i, rec, p, z)
    require(sorted(int(a.key) for a in rows) == sorted(roles), 'incomplete frozen cohort')
    require(not {r.group for r in rows if r.role == 'eval'} &
            {r.group for r in rows if r.role != 'eval'}, 'train/eval overlap')
    return rows, tiles
