"""Check a local manifest, register local files, or explicitly fetch missing public assets."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request

from dataset import HERE, within
from native import checked, digest, require


class DirectOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('use the publisher’s final HTTPS location, no redirects')


def fetch(item, target):
    sha = item['sha256']
    url = urllib.parse.urlsplit(item['url'])
    size = item['bytes']
    require(url.scheme == 'https' and url.hostname and not url.username and not url.password
            and not url.query and not url.fragment and type(size) is int and size > 0,
            'expected a public HTTPS URL and known file size')
    partial = target.with_name(target.name+'.partial')
    require(not target.exists() and not partial.exists(), 'existing file or transfer, refusing download')
    target.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    count = 0
    with partial.open('xb') as out:
        with urllib.request.build_opener(DirectOnly).open(url.geturl(), timeout=40) as src:
            while block := src.read(1024*1024):
                count += len(block)
                require(count <= size, 'asset larger than declared')
                h.update(block)
                out.write(block)
    require(count == size and h.hexdigest() == sha, 'download verification failed, retained .partial')
    require(not target.exists(), 'destination changed during transfer')
    partial.rename(target)


def prepare(manifest, register=False, download=False):
    doc = json.loads(manifest.read_bytes())
    require(doc['format'] == 1 and doc['terrain'] == 'AW3D30 v3.2', 'unsupported manifest')
    base = manifest.resolve().parent
    if register:
        require(not base.is_relative_to(HERE.parent), 'writable inputs must be external')
        require(not (base/'manifest.json').exists(), 'existing manifest')
    paths = set()
    pending = []
    for item in doc['files'].values():
        p = within(base, item['path'])
        require(p not in paths and p != manifest.resolve(), 'use one entry per asset')
        paths.add(p)
        if register and not item.get('sha256'):
            item['sha256'] = digest(p)
        require(re.fullmatch('[0-9a-f]{64}', item['sha256']), 'bad SHA-256')
        if not p.exists() and download:
            require(not p.with_name(p.name+'.partial').exists(), 'transfer already started')
            pending.append((item, p))
        else:
            checked(p, item['sha256'])
    if pending:
        require(not base.is_relative_to(HERE.parent), 'writable inputs must be external')
    for item, p in pending:
        fetch(item, p)
    if register:
        with (base/'manifest.json').open('x', encoding='utf8', newline='\n') as f:
            json.dump(doc, f, indent=2, ensure_ascii=False)
            f.write('\n')
    return len(paths), len(pending)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--register', action='store_true', help='hash local inputs and create manifest.json')
    group.add_argument('--fetch-missing', action='store_true', help='only for authorized public direct URLs')
    args = parser.parse_args()
    total, new = prepare(args.manifest, args.register, args.fetch_missing)
    print('verified', total, 'downloaded', new)
