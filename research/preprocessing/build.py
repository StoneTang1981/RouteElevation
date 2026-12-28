"""Convert public RouteKit entries into checked station grids and independent references."""
from collections import Counter
import xml.etree.ElementTree as ET

import numpy as np

from dataset import Route, smooth80
from native import require
from .geometry import classify, stations
from .split import assign, frozen_versions, registry, signature, version_hash
from .surveys import Surveys


def family(lib, key):
    r = lib.versions[key]
    # Related editions and distances of an event stay together. Public trail
    # publishers can span entire countries, so keep the stable trail identity.
    identity = (r['国家或地区'], r['赛事或发布机构']) if r['来源类型'] != '公共步道' else (r['路线ID'],)
    return version_hash('/'.join(identity).casefold())


def build(lib, engine, *, frozen, fraction):
    surveys = Surveys(lib)
    tiles = lib.tiles()
    original = frozen_versions(lib) if frozen else {}
    _, prior = registry()
    candidates = list(original) if frozen else sorted(
        key for key in lib.versions if lib.links.get(key) or version_hash(key) in prior)
    require(candidates, 'no public routes with survey data')
    rows, evidence, excluded = [], {}, {}
    # Work in geographic order to reuse decoded DEMs. Keep the original order in
    # 1.5 because the optimiser shuffles sample indices with a fixed seed.
    grids = {}
    if not frozen:
        order = {}
        for version in candidates:
            try:
                points, meters = stations(lib, version)
            except (ValueError, ET.ParseError) as exc:
                excluded[version] = str(exc)
                continue
            grids[version] = points, meters
            x, y = min(tuple(points[0]), tuple(points[-1]))
            order[version] = (int(np.floor(x)), int(np.floor(y)),
                              version_hash(version) not in prior, x, y, version)
        candidates = sorted(grids, key=order.get)
    seen = set()
    for index, version in enumerate(candidates):
        if index % 100 == 0:
            print('checked', index, '/', len(candidates), 'accepted', len(rows), flush=True)
        try:
            points, meters = stations(lib, version) if frozen else grids.pop(version)
            if frozen:
                key, group, fam, role, level, required = original[version]
            else:
                required = None
                key, group, fam, role, level = version, version, family(lib, version), 'train', '常规'
            # Check reserved areas before reading any survey heights.
            row = Route(key, group, fam, role, level, meters, points[::2], np.zeros(len(points)))
            sig = signature(row.p)
            require(frozen or sig not in seen, 'duplicate or reversed route')
            raw, product, used = surveys.reference(version, points, required)
            row.z = smooth80(raw)
            if not frozen:
                row.level = classify(meters, row.z)
            engine.fields(row, tiles)
        except (ValueError, ET.ParseError) as exc:
            if frozen:
                raise ValueError(f'1.5 sample {original[version][0]}: {exc}') from exc
            excluded[version] = str(exc)
            continue
        seen.add(sig)
        rows.append(row)
        evidence[key] = dict(version=version, route=lib.versions[version]['SHA256'],
                             product=product, assets=[lib.hashes[k] for k in used])
    if not frozen:
        assign(rows, fraction)
    print('accepted', len(rows), 'excluded', len(excluded), flush=True)
    return rows, tiles, dict(sources=evidence, excluded=excluded,
                             reasons=dict(Counter(excluded.values())))
