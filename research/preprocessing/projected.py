"""Metric grids, including sparse BEV/LINZ Cloud Optimized GeoTIFF byte ranges."""
from collections import defaultdict
from functools import lru_cache
import io
from pathlib import Path
import struct
import sys
import zipfile

import numpy as np
from PIL import Image

from lab_paths import PACKAGES
from native import require
from .surveys import corners

_geo = PACKAGES['geo']
if _geo.is_dir():
    sys.path.insert(0, str(_geo))
import imagecodecs
import pyproj
import tifffile

pyproj.network.set_network_enabled(False)


@lru_cache(maxsize=8)
def transformer(epsg):
    return pyproj.Transformer.from_crs(4326, epsg, always_xy=True, allow_ballpark=False)


@lru_cache(maxsize=10)
def tile(path, hk):
    if hk:
        with zipfile.ZipFile(path) as archive:
            files = [f for f in archive.infolist() if f.filename.lower().endswith(('.tif', '.tiff'))]
            require(len(files) == 1 and files[0].file_size < 25_000_000, 'invalid CEDD archive')
            source = io.BytesIO(archive.read(files[0]))
    else:
        source = path
    with Image.open(source) as im:
        t = im.tag_v2
        require(im.mode == 'F' and im.size == ((1500, 1200) if hk else (2000, 2000))
                and t[33550][:2] == (.5, .5) and t[33922][:2] == (0., 0.), 'unexpected DTM grid')
        require(('Hong_Kong_1980' if hk else 'EPSG:2154') in t[34737], 'unexpected DTM projection')
        west, north = t[33922][3:5]
        a = np.asarray(im, dtype=float)
        if 42113 in t:
            a[a == float(t[42113])] = np.nan
        if hk:
            a[(a < -100) | (a > 1200)] = np.nan
        return west, north, a


def half_metre(x, y, paths, read, hk):
    # The first IGN pixel is centred on the integer kilometre corner.
    shift = .5 if hk else 0.
    x, y = x*2-shift, y*2-shift
    hits = np.zeros(len(x), dtype=int)
    result = np.zeros(len(x))
    for name in sorted(paths):
        if not name.lower().endswith('.zip' if hk else '.tif'):
            continue
        west, north, data = tile(read(name), hk)
        col, row = round(west*2+(.5-shift)), round(north*2-(.5+shift))
        for i, j, w in corners(x, y):
            u, v = i-col, row-j
            take = (u >= 0) & (u < data.shape[1]) & (v >= 0) & (v < data.shape[0])
            hits[take] += 1
            result[take] += data[v[take], u[take]]*w[take]
    require((hits == 4).all(), 'incomplete or overlapping DTM coverage')
    return result


@lru_cache(maxsize=12)
def part(path):
    return path.read_bytes()


def block(parts, offset, size, nz, read):
    require(0 < size < 5_000_000 and offset >= 4, 'empty COG tile')
    for lo, (hi, name) in parts.items():
        if not (lo <= offset-4 and offset+size+3 <= hi):
            continue
        buf = part(read(name))
        pos = offset-lo
        require(len(buf) == hi-lo+1 and struct.unpack_from('<I', buf, pos-4)[0] == size
                and buf[pos+size-4:pos+size] == buf[pos+size:pos+size+4], 'invalid COG range')
        body = buf[pos:pos+size]
        if nz:
            require(body.startswith(b'Lerc2 '), 'invalid LERC tile')
            a, mask = imagecodecs.lerc_decode(body, masks=True)
            if mask is not None:
                a = np.where(np.asarray(mask, bool).reshape(a.shape), a, np.nan)
        else:
            raw = imagecodecs.lzw_decode(body, out=512*512*4)
            a = imagecodecs.floatpred_decode(np.frombuffer(raw, '<f4').reshape(512, 512))
        require(a.shape == (512, 512) and a.dtype == np.float32, 'invalid COG block dimensions')
        return a
    raise ValueError('missing COG byte range')


def cog(x, y, paths, read, nz):
    sheets = defaultdict(dict)
    for key in paths:
        sheet, lo, hi = Path(key).stem.rsplit('_', 2)
        require(int(lo) not in sheets[sheet], 'duplicate COG range')
        sheets[sheet][int(lo)] = int(hi), key
    result = np.zeros(len(x))
    count = np.zeros(len(x), dtype=int)
    for parts in sheets.values():
        require(0 in parts and (nz or 16384 in parts), 'missing COG header')
        header = b''.join(part(read(parts[i][1])) for i in ([0] if nz else [0, 16384]))
        with tifffile.TiffFile(io.BytesIO(header)) as tif:
            page = tif.pages[0]
            require(page.shape == ((7200, 4800) if nz else (50001, 50001))
                    and page.dtype == np.float32 and page.tilewidth == page.tilelength == 512
                    and page.compression == (34887 if nz else 5) and page.predictor == (1 if nz else 3)
                    and page.geotiff_tags['ProjectedCSTypeGeoKey'] == (2193 if nz else 3035)
                    and page.tags[33550].value[:2] == (1., 1.), 'unsupported COG header')
            west, north = page.tags[33922].value[3:5]
            offsets, sizes = page.dataoffsets, page.databytecounts
            nodata = float(page.tags[42113].value)
        if nz:
            # LINZ cells belong to one sheet even at seams.
            visits = ((i-west, north-1-j, w) for i,j,w in corners(x-.5, y-.5))
        else:
            # BEV sheets share their boundary nodes. Choose the sheet before rounding.
            u, v = x-(west+.5), (north-.5)-y
            inside = (u >= 0) & (u < 50000) & (v > 0) & (v <= 50000)
            visits = ((i, j, w*inside) for i,j,w in corners(u, v))
        @lru_cache(maxsize=32)
        def decode(b):
            return block(parts, offsets[b], sizes[b], nz, read)

        for i, j, weight in visits:
            i, j = i.astype(int), j.astype(int)
            valid = (i >= 0) & (j >= 0) & (i < page.shape[1]) & (j < page.shape[0]) & (weight > 0)
            ids = (j//512)*((page.shape[1]+511)//512) + i//512
            for b in np.unique(ids[valid]):
                use = valid & (ids == b)
                a = decode(b)
                z = a[j[use] % 512, i[use] % 512]
                require((z != nodata).all() and (z > (-500 if nz else 0)).all()
                        and (z < 5000).all(), 'invalid COG pixel')
                result[use] += weight[use]*z
                count[use] += 1
    require((count == 4).all(), 'incomplete COG coverage')
    return result


def projected(product, paths, p, read):
    epsg = {'LiDAR-DTM-2020': 2326, 'MNT-LiDAR-HD': 2154, 'ALS-DTM-1m': 3035,
            'LiDAR-DEM-1m': 2193}[product]
    x, y = transformer(epsg).transform(*p.T, errcheck=True)
    if epsg in (2326, 2154):
        return half_metre(x, y, paths, read, epsg == 2326)
    return cog(x, y, paths, read, epsg == 2193)
