"""Immutable legacy split and a separate, geographically isolated development split."""
from collections import defaultdict
from functools import lru_cache
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from dataset import FREEZE
from fresh import isolate, xyz
from native import require


def version_hash(version):
    return hashlib.sha256(version.encode('utf8')).hexdigest()[:24]


@lru_cache(maxsize=1)
def registry():
    data = json.loads(Path(__file__).with_name('cohort15.json').read_bytes())
    first, second = set(FREEZE['training1']), set(FREEZE['training2'])
    test = set(FREEZE['hold'])
    require(first <= second and not test & second and not (second | test) & set(FREEZE['skip']),
            'invalid frozen split')
    levels = {i: level for level, keys in FREEZE['strata'].items() for i in keys}
    rows = {}
    for i, token, group, family, product in data['rows']:
        role = 'eval' if i in test else 'train' if i in first else 'second'
        rows[token] = (str(i), str(group), str(family), role, levels.get(i, '常规'), product)
    require(len(rows) == len(data['rows']) == len(second | test)
            and {int(v[0]) for v in rows.values()} == second | test, 'incomplete 1.5 registry')
    return data['snapshot'], rows


def frozen_versions(lib):
    snapshot, rows = registry()
    require(lib.baseline == FREEZE['library'] and lib.snapshot == snapshot, 'wrong 1.5 RouteKit snapshot')
    versions = {version_hash(v): v for v in lib.versions}
    require(len(versions) == len(lib.versions) and rows.keys() <= versions.keys(), 'missing 1.5 routes')
    return {versions[token]: row for token, row in rows.items()}


def signature(points):
    coords = np.round(points, 7).astype('<f8')
    return hashlib.sha256(min(coords.tobytes(), coords[::-1].tobytes())).digest()


def assign(rows, fraction):
    """Join neighbours transitively before selecting complete components for evaluation."""
    require(0 < fraction < 1 and len(rows) >= 2, 'need routes and a validation fraction in (0,1)')
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(a, b):
        a, b = find(a), find(b)
        parent[max(a, b)] = min(a, b)

    families = {}
    samples = []
    owners = []
    for i, route in enumerate(rows):
        join(i, families.setdefault(route.family, i))
        # Keep the end point. Each omitted station is within 500 m along the route
        # of a retained station. Expand the search radius by 500 m at each end.
        step = max(1, int(1000*(len(route.p)-1)/route.meters))
        ix = np.unique(np.r_[np.arange(0, len(route.p), step), len(route.p)-1])
        samples.append(xyz(route.p[ix]))
        owners.extend([i]*len(ix))
    tree = cKDTree(np.vstack(samples))
    owner = np.array(owners)
    for i, points in enumerate(samples):
        for neighbours in tree.query_ball_point(points, 6101):
            for j in np.unique(owner[neighbours]):
                if j < i:
                    join(i, int(j))
    groups = defaultdict(list)
    for i, route in enumerate(rows):
        groups[find(i)].append(route)
    require(len(groups) >= 2, 'only one independent geographic group')
    # A candidate warm-started from C must never be evaluated on its training data.
    _, history = registry()
    used = {k for k, v in history.items() if v[3] != 'eval'}
    choices = []
    for group in groups.values():
        tag = min(r.key for r in group)
        for row in group:
            row.group = tag
            row.role = 'train'
        if not any(version_hash(r.key) in used for r in group):
            choices.append(group)
    require(choices, 'no group independent of the 1.5 training set')
    target = round(len(rows)*fraction)
    n = 0
    for group in sorted(choices, key=lambda g: (abs(len(g)-target), g[0].group)):
        if n+len(group) == len(rows) or (n and abs(n+len(group)-target) >= abs(n-target)):
            continue
        for row in group:
            row.role = 'eval'
        n += len(group)
    isolate(rows)
