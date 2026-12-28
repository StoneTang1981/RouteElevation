"""Start from GPX, registered AW3D30 tiles and independent survey data."""
import csv
import json
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

from dataset import Route, smooth80, vertices, within
from native import Tiles, checked, matrix, require


def read_reference(path, points, meters):
    if path.suffix.lower() == '.csv':
        with path.open(encoding='utf-8-sig', newline='') as f:
            data = matrix([(float(r['distance_m']), float(r['height_m'])) for r in csv.DictReader(f)], 2)
        x, y = data.T
        require(x[0] == 0 and abs(x[-1]-meters) < .5 and (np.diff(x) > 0).all()
                and np.diff(x).max() <= 20, 'incomplete or misaligned ground survey')
        return np.interp(np.linspace(0, x[-1], len(points)), x, y)
    with Image.open(path) as im:
        tags = im.tag_v2
        k = tags.get(34735, ())
        geo = {a: d for a, b, c, d in zip(k[4::4], k[5::4], k[6::4], k[7::4])
               if not b and c == 1}
        require(geo.get(2048) == 4326 and geo.get(1025) == 1 and 3072 not in geo and
                34264 not in tags and im.mode in ('F', 'I', 'I;16', 'I;16B'),
                'ground raster must be a WGS84 north-up GeoTIFF in metres')
        i, j, _, left, top, _ = tags[33922]
        dx, dy, _ = tags[33550]
        require(dx > 0 and dy > 0 and max(dx, dy)*111320 <= 20, 'ground raster too coarse')
        x = i+(points[:, 0]-left)/dx-.5
        y = j+(top-points[:, 1])/dy-.5
        u, v = np.floor(x).astype(int), np.floor(y).astype(int)
        require(u.min() >= 0 and v.min() >= 0 and u.max()+1 < im.width and v.max()+1 < im.height,
                'missing survey support')
        a = np.asarray(im)
        missing = float(str(tags.get(42113, 'nan')).strip('\0'))
        z = np.zeros(len(points))
        for col in (u, u+1):
            for row in (v, v+1):
                val = a[row, col]
                require(np.isfinite(val).all() and not (val == missing).any()
                        and val.min() >= -500 and val.max() <= 9000, 'invalid ground pixel')
                z += val*(1-abs(x-col))*(1-abs(y-row))
        return z


def xyz(p):
    lon, lat = np.radians(p.T)
    return 6371000*np.column_stack((np.cos(lon)*np.cos(lat), np.sin(lon)*np.cos(lat), np.sin(lat)))


def isolate(routes):
    a = [r for r in routes if r.role != 'eval']
    b = [r for r in routes if r.role == 'eval']
    require(a and b, 'need both training and evaluation routes')
    for attr in ('family', 'group'):
        require(not {getattr(r, attr) for r in a} & {getattr(r, attr) for r in b},
                'a family or merged group crosses the split')
    tree = cKDTree(np.vstack([xyz(r.p) for r in a]))
    for route in b:
        distances = tree.query(xyz(route.p), distance_upper_bound=5101)[0]
        require(distances.min() > 5100, 'spatial leakage within 5100 m')


def read_manifest(path, engine):
    doc = json.loads(path.read_bytes())
    require(doc['format'] == 1 and doc['terrain'] == 'AW3D30 v3.2', 'unsupported data manifest')
    base = path.resolve().parent
    assets = doc['files']

    def asset(key):
        item = assets[key]
        return checked(within(base, item['path']), item['sha256'])

    cat = {}
    for tile in doc['tiles']:
        k = (tile['west'], tile['south'])
        require(k not in cat and all(type(x) is int for x in k), 'duplicate or invalid tile')
        f = assets[tile['file']]
        cat[k] = (within(base, f['path']), f['sha256'])
    rows, seen = [], set()
    for item in doc['routes']:
        key, gpx, ref = item['id'], item['gpx'], item['survey']
        require(item['survey_source'].strip() and
                assets[ref]['sha256'] not in {assets[gpx]['sha256'], *(sha for _, sha in cat.values())},
                'an independent ground source is required')
        points, meters = engine.grid(vertices(asset(gpx), item.get('segment')))
        require(meters >= 1020, 'new training/evaluation routes must cover at least 1.02 km')
        # Ignore all GPX elevation fields. Exact reversals cannot count as another route.
        def signature(a):
            return np.round(a, 7).astype('<f8').tobytes()
        sig = min(signature(points), signature(points[::-1]))
        require(sig not in seen and key not in {r.key for r in rows}, 'duplicate geometry or ID')
        seen.add(sig)
        z = read_reference(asset(ref), points, meters)
        require(np.isfinite(z).all() and z.min() >= -500 and z.max() <= 9000, 'bad reference')
        rows.append(Route(key, item['group'], item['family'], item['split'], item['level'],
                          meters, points[::2], smooth80(z)))
    isolate(rows)
    return rows, Tiles(cat)
