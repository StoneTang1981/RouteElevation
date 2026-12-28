"""Read-only native feature and inference adapter. One engine per process."""
import ctypes as ct
import hashlib
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def checked(path, expected):
    require(path.is_file() and digest(path) == expected, f'missing or changed input: {path.name}')
    return path


def matrix(a, columns):
    a = np.ascontiguousarray(a, dtype=np.float64)
    require(a.ndim == 2 and a.shape[1] == columns and len(a) >= 2 and np.isfinite(a).all(),
            f'invalid matrix, expected {columns} columns')
    return a


def check(err):
    if err:
        raise ValueError(err.decode('utf8', 'replace'))


ReadTile = ct.CFUNCTYPE(ct.c_void_p, ct.c_int, ct.c_int)


class Tiles:
    """Every tile must be registered, north-up and pixel-is-area."""
    def __init__(self, catalog):
        self.catalog = catalog
        self.used = {}
        self.failure = None
        self.callback = ReadTile(self.read)
        self.cached = lru_cache(maxsize=6)(self.load)

    def load(self, x, y):
        if (x, y) not in self.catalog:
            raise ValueError(f'AW3D30 v3.2 tile missing at {x},{y}')
        path, sha = self.catalog[x, y]
        with Image.open(checked(path, sha)) as im:
            tags = im.tag_v2
            require(im.size == (3600, 3600) and im.mode in ('I', 'I;16', 'I;16B') and
                    len(tags.get(33922, ())) == 6 and
                    np.allclose(tags[33922], (0, 0, 0, x, y+1, 0), rtol=0, atol=1e-11) and
                    len(tags.get(33550, ())) >= 2 and
                    np.allclose(tags[33550][:2], 1/3600, rtol=0, atol=1e-12) and
                    34264 not in tags, 'unexpected JAXA pixel registration')
            keys = tags.get(34735, ())
            geo = {a: d for a, b, c, d in zip(keys[4::4], keys[5::4], keys[6::4], keys[7::4])
                   if not b and c == 1}
            require(geo.get(2048) == 4326 and geo.get(1025) == 1, 'expected WGS84 pixel areas')
            values = np.ascontiguousarray(im, dtype=np.int32)
            require(values.shape == (3600, 3600), 'invalid tile')
            if 42113 in tags:
                bad = int(float(str(tags[42113]).strip('\0')))
                if -500 <= bad <= 9000:
                    values = values.copy()
                    values[values == bad] = -32768
        self.used[f'{x},{y}'] = sha
        return values

    def read(self, x, y):
        try:
            # Retain storage until the next callback, including on LRU eviction.
            self.current = self.cached(x, y)
            return self.current.ctypes.data
        except BaseException as exc:
            self.failure = exc
            return None

    def check(self, err):
        if self.failure:
            cause, self.failure = self.failure, None
            raise cause
        check(err)


class Engine:
    def __init__(self, path):
        file = str(Path(path).resolve(strict=True))
        try:
            # On Windows also search the bridge directory for its compiler runtime.
            self.api = ct.CDLL(file)
        except FileNotFoundError:
            if not hasattr(ct, 'WinDLL'):
                raise
            # Older local builds use the compiler environment on PATH.
            self.api = ct.CDLL(file, winmode=0)
        self.handle = ct.c_void_p()
        self.tags = []
        i, p, d, c = ct.c_int, ct.c_void_p, ct.c_double, ReadTile
        for name, args in {
            'load': [p, i, p, p], 'free': [p], 'grid': [i, p, i, p, p, p],
            'eval': [i, p, d, c, p, p], 'fields': [i, p, c, p],
            'local': [i, p, d, p, p, p, p],
        }.items():
            func = getattr(self.api, 'lab_' + name)
            func.argtypes = args
            func.restype = None if name == 'free' else ct.c_char_p

    def close(self):
        if self.handle.value:
            self.api.lab_free(self.handle)
            self.handle = ct.c_void_p()
            self.tags = []

    def models(self, models):
        self.close()
        n = len(models)
        blobs = list(models.values())
        check(self.api.lab_load(ct.byref(self.handle), n, (ct.c_char_p*n)(*blobs),
                                (ct.c_int*n)(*map(len, blobs))))
        self.tags = ['1.0', *models]

    def grid(self, xy):
        p = matrix(xy, 2)
        meters, count = ct.c_double(), ct.c_int()
        def fill(size, dst):
            check(self.api.lab_grid(len(p), p.ctypes.data, size, dst, ct.byref(count), ct.byref(meters)))
        fill(0, None)
        q = np.empty((count.value, 2))
        fill(len(q), q.ctypes.data)
        return q, meters.value

    def evaluate(self, route, tiles):
        require(self.handle.value, 'load models before evaluation')
        p = matrix(route.p, 2)
        out = np.empty((len(self.tags), 2))
        tiles.check(self.api.lab_eval(len(p), p.ctypes.data, route.meters, tiles.callback,
                                      self.handle, out.ctypes.data))
        require(np.isfinite(out).all(), 'nonfinite native prediction')
        return out

    def fields(self, route, tiles):
        p = matrix(route.p, 2)
        out = np.empty((len(p), 61))
        tiles.check(self.api.lab_fields(len(p), p.ctypes.data, tiles.callback, out.ctypes.data))
        return matrix(out, 61)

    def local(self, route, fields, params):
        p = matrix(route.p, 2)
        fields = matrix(fields, 61)
        params = np.ascontiguousarray(params, dtype=np.float64)
        require(len(fields) == len(p) and params.shape == (16749,), 'incorrect local dimensions')
        y = np.empty(len(p))
        out = np.empty(((len(p)+3)//5, 200))
        check(self.api.lab_local(len(p), p.ctypes.data, route.meters, fields.ctypes.data,
                                 params.ctypes.data, y.ctypes.data, out.ctypes.data))
        return y, matrix(out, 200)
