"""Resolve the published RouteKit manifest and an immutable prefix of its overlay chain."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

from dataset import within
from native import Tiles, digest, require


class Library:
    def __init__(self, root, stage=None):
        self.root = Path(root).resolve(strict=True)
        raw = within(self.root, '数据/SHA256SUMS.txt').read_bytes()
        self.baseline = self.snapshot = hashlib.sha256(raw).hexdigest()
        self.hashes = {}
        self.overlay = {}
        self.verified = set()
        for line in raw.decode('utf8').splitlines():
            sha, name = line.split('  ', 1)
            require(name not in self.hashes, 'duplicate library entry')
            self.hashes[name] = sha
        prefix = '待导入/暂存/' + self.baseline
        queue = within(self.root, prefix)
        numbers = sorted(int(p.name) for p in queue.iterdir()
                         if re.fullmatch('[0-9]{6}', p.name)) if queue.is_dir() else []
        self.stage = stage if stage is not None else max(numbers, default=0)
        require(0 <= self.stage <= len(numbers) and numbers[:self.stage] == list(range(1, self.stage+1)),
                'missing or noncontiguous RouteKit stages')
        for n in range(1, self.stage+1):
            folder = f'{prefix}/{n:06d}/'
            info = json.loads(within(self.root, folder+'状态.json').read_bytes())
            require(info['基线'] == self.baseline and info['前次'] == self.snapshot,
                    f'RouteKit snapshot mismatch at stage {n}')
            for key, sha in info['写入'].items():
                require(key.startswith('目录与索引/') or key not in self.hashes, 'overwritten original')
                self.overlay[key] = folder+'变更/'
                self.hashes[key] = sha
            manifest = ''.join(f'{self.hashes[k]}  {k}\n' for k in sorted(self.hashes))
            self.snapshot = hashlib.sha256(manifest.encode('utf8')).hexdigest()
        self.versions = {r['版本ID']: r for r in self.index('路线索引/路线分类')
                         if r['来源类型'] in ('公共步道', '赛事原版', '计时地图转GPX')
                         and r['目标路径'].startswith('线路/')}
        self.sources = {r['版本ID']: r for r in self.index('来源记录/路线来源')
                        if r['版本ID'] in self.versions}
        self.resources = {r['路径']: r for r in self.index('资源索引/资源')
                          if r['类别'] in ('JAXA', '独立测绘')}
        self.links = defaultdict(lambda: defaultdict(list))
        for r in self.index('关联关系/路线资源'):
            k, name = r['版本ID'], r['资源路径']
            if k not in self.versions or name not in self.resources:
                continue
            resource = self.resources[name]
            require(r['路线摘要'] == self.versions[k]['SHA256'] == self.sources[k]['路线摘要']
                    and r['资源摘要'] == resource['SHA256'] == self.hashes[name], 'broken asset link')
            if resource['类别'] == '独立测绘' and name.startswith('其他数据源/独立测绘/'):
                self.links[k][resource['产品']].append(name)
        self.terrain = {}
        for name, r in self.resources.items():
            if r['类别'] != 'JAXA' or not name.startswith('其他数据源/JAXA/AW3D30/v3.2/'):
                continue
            match = re.fullmatch(r'aw_(-?\d+)_(-?\d+)\.tif', Path(name).name)
            if match:
                cell = tuple(map(int, match.groups()))
                require(cell not in self.terrain and self.hashes[name] == r['SHA256'], 'terrain conflict')
                self.terrain[cell] = name

    def path(self, key):
        require(key in self.hashes and '..' not in Path(key).parts and not Path(key).drive,
                'unknown or unsafe asset')
        return within(self.root, self.overlay.get(key, '数据/') + key)

    def file(self, key):
        path = self.path(key)
        if key not in self.verified:
            if digest(path) != self.hashes[key]:
                raise RuntimeError('RouteKit file changed: '+path.name)
            self.verified.add(key)
        return path

    def index(self, name):
        with self.file('目录与索引/'+name+'.jsonl').open(encoding='utf-8-sig') as f:
            yield from map(json.loads, f)

    def tiles(self):
        return Tiles({cell: (self.path(k), self.hashes[k]) for cell, k in self.terrain.items()})
