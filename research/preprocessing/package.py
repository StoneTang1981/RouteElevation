"""Portable station cache. The corresponding version of the original library stays read-only."""
from collections import Counter
import json

import numpy as np

from dataset import FREEZE, Route, within
from native import Tiles, checked, digest, require
from .geometry import classify
from .split import assign, frozen_versions, signature


def store(folder, name, doc):
    with (folder/name).open('x', encoding='utf8', newline='\n') as f:
        json.dump(doc, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')


def counts(rows, evidence):
    counts = Counter(r.role for r in rows)
    return dict(stage1=counts['train'], stage2=counts['train']+counts['second'],
                evaluation=counts['eval'], excluded=len(evidence['excluded']))


def save(folder, lib, rows, tiles, evidence, *, frozen, fraction):
    meta = [dict(key=r.key, group=r.group, family=r.family, role=r.role, level=r.level,
                 meters=r.meters, size=len(r.p)) for r in rows]
    data = folder/'stations.npz'
    with data.open('xb') as f:
        np.savez(f, p=np.vstack([r.p for r in rows]), z=np.concatenate([r.z for r in rows]))
    store(folder, 'audit.json', evidence)
    doc = dict(format='routekit-stations-1', frozen=frozen, baseline=lib.baseline, stage=lib.stage,
               snapshot=lib.snapshot, stations=digest(data), audit=digest(folder/'audit.json'),
               tiles=tiles.used, rows=meta, validation_fraction=None if frozen else fraction,
               counts=counts(rows, evidence))
    # The manifest is the completion marker. Never publish it before both payloads.
    store(folder, 'dataset.json', doc)
    return doc


def load(path, root):
    from .build import family
    from .library import Library
    doc = json.loads(path.read_bytes())
    require(doc['format'] == 'routekit-stations-1' and type(doc['frozen']) is bool, 'unknown dataset')
    lib = Library(root, doc['stage'])
    require((lib.baseline, lib.snapshot) == (doc['baseline'], doc['snapshot']), 'library mismatch')
    base = path.resolve().parent
    audit = json.loads(checked(within(base, 'audit.json'), doc['audit']).read_bytes())
    with np.load(checked(within(base, 'stations.npz'), doc['stations']), allow_pickle=False) as arrays:
        p, z = arrays['p'], arrays['z']
    routes = []
    i = j = 0
    registered = frozen_versions(lib) if doc['frozen'] else {}
    seen = set()
    geometries = set()
    for entry in doc['rows']:
        n = entry['size']
        require(type(n) is int and n >= 52, 'invalid station count')
        r = Route(entry['key'], entry['group'], entry['family'], entry['role'], entry['level'],
                  entry['meters'], p[i:i+n], z[j:j+2*n-1])
        i += n
        j += 2*n-1
        evidence = audit['sources'][r.key]
        version = evidence['version']
        require(version not in seen and lib.versions[version]['SHA256'] == evidence['route'],
                'duplicate or changed route')
        seen.add(version)
        if doc['frozen']:
            require(registered[version] == (r.key, r.group, r.family, r.role, r.level, evidence['product']),
                    'changed 1.5 split or survey')
        else:
            require(version == r.key and r.family == family(lib, version)
                    and r.level == classify(r.meters, r.z), 'invalid route metadata')
            sig = signature(r.p)
            require(sig not in geometries, 'duplicate or reversed route')
            geometries.add(sig)
        routes.append(r)
    require(i == len(p) and j == len(z) and len(routes) == len(audit['sources']), 'invalid dataset size')
    if doc['frozen']:
        require(seen == set(registered), 'incomplete 1.5 snapshot')
        require(doc['tiles'] == {k: v[1] for k, v in FREEZE['tiles'].items()}, 'changed 1.5 tiles')
    else:
        split = [(r.group, r.role) for r in routes]
        assign(routes, doc['validation_fraction'])
        require(split == [(r.group, r.role) for r in routes], 'changed development split')
    require(counts(routes, audit) == doc['counts'], 'invalid dataset counts')
    catalog = {}
    for name, sha in doc['tiles'].items():
        cell = tuple(map(int, name.split(',')))
        tile = lib.terrain[cell]
        require(lib.hashes[tile] == sha, 'changed JAXA tile')
        catalog[cell] = lib.path(tile), sha
    return routes, Tiles(catalog), doc['frozen']
