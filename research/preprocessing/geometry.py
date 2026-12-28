"""Original horizontal geometry, one continuous route per example."""
import xml.etree.ElementTree as ET

import numpy as np

from dataset import original_stations, vertices
from native import matrix, require


def stations(lib, version):
    row = lib.versions[version]
    key = row['目标路径']
    require(row['SHA256'] == lib.hashes[key], 'route digest conflict')
    path = lib.file(key)
    is_kml = path.suffix.lower() == '.kml'
    if is_kml:
        raw = path.read_bytes()
        require(b'<!DOCTYPE' not in raw.upper() and b'\0' not in raw and len(raw) <= 3_000_000,
                'invalid KML')
        lines = ET.fromstring(raw).findall('.//{*}LineString')
        require(len(lines) == 1, 'multiple KML lines')
        xy = matrix([[float(x) for x in s.split(',')[:2]]
                     for s in lines[0].findtext('{*}coordinates', '').split()], 2)
    else:
        require(path.suffix.lower() == '.gpx', 'unsupported geometry')
        xy = vertices(path)
    require((np.abs(xy) <= [180, 90]).all() and (np.abs(np.diff(xy[:, 0])) < 180).all(),
            'unsupported coordinates')
    # AFCD uses the original KML vertices without prior densification.
    points, meters = original_stations(xy, densify=not is_kml)
    require(meters >= 1020, 'shorter than 1.02 km')
    return points, meters


def classify(meters, z):
    intensity = np.abs(np.diff(z)).sum() * 500 / meters
    if intensity < 20:
        return '低'
    return '挑战' if meters > 120_000 or intensity >= 60 else '常规'
