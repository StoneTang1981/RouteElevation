"""Use the checked-in research bridge while its C++ inputs are unchanged."""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

from lab_paths import ROOT, WORK, destination

HERE = ROOT/'research'
SYSTEM = platform.system().lower()
ARCH = platform.machine().lower().replace('amd64', 'x86_64')
TARGET = f'{SYSTEM}-{ARCH}'
NAME = 'elevation_lab' + {'win32': '.dll', 'darwin': '.dylib'}.get(sys.platform, '.so')
FLAGS = ['-std=c++17', '-O3', '-ffp-contract=off', '-shared']
if SYSTEM == 'windows':
    FLAGS += ['-static', '-s', '-Wl,--no-insert-timestamp']
else:
    FLAGS += ['-fPIC']


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def source_hash():
    sources = [HERE/'bridge.cpp', ROOT/'src/elevation15.cpp', ROOT/'include/elevation15.hpp',
               *(ROOT/'src/detail').glob('*.hpp')]
    digest = hashlib.sha256()
    for path in sorted(sources):
        digest.update(path.relative_to(ROOT).as_posix().encode() + b'\0')
        digest.update(path.read_bytes().replace(b'\r\n', b'\n') + b'\0')
    return digest.hexdigest()


def matching(folder, source):
    manifest = folder/'bridge.json'
    if not manifest.is_file():
        return None
    doc = json.loads(manifest.read_bytes())
    if doc['source'] != source or doc['target'] != TARGET or doc['flags'] != FLAGS:
        return None
    path = folder/NAME
    if not path.exists():
        return None
    if path.resolve() != path or sha(path) != doc['sha256']:
        raise ValueError(f'Bridge integrity check failed: {path}')
    return path


def bridge(rebuild=False):
    source = source_hash()
    cache = destination(WORK/'build'/TARGET/source)
    if not rebuild:
        for folder in (HERE/'prebuilt'/TARGET, cache):
            found = matching(folder, source)
            if found:
                print('Verified bridge', found)
                return found
    cxx = os.environ.get('CXX')
    config = ROOT/'tools/compiler/cxx.txt'
    if not cxx and config.is_file():
        cxx = config.read_text(encoding='utf-8-sig').strip()
    if not cxx:
        local = ROOT/'tools/compiler/bin/g++.exe'
        cxx = str(local) if local.is_file() else shutil.which('g++') or shutil.which('clang++')
    if not cxx or not shutil.which(cxx):
        raise RuntimeError('No matching research bridge. Set CXX to a C++17 g++ or clang++ '
                           'executable (LLVM-MinGW on Windows), or supply --bridge.')
    cache.parent.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(dir=cache.parent, prefix='build-'))
    path = folder/NAME
    print('Building bridge with', cxx)
    subprocess.run([cxx, *FLAGS, '-Iinclude', 'research/bridge.cpp', '-o', str(path)],
                   cwd=ROOT, check=True)
    version = subprocess.check_output([cxx, '--version'], text=True).splitlines()[0]
    doc = dict(target=TARGET, source=source, sha256=sha(path), flags=FLAGS, compiler=version)
    (folder/'bridge.json').write_text(json.dumps(doc, indent=2)+'\n', encoding='utf8')
    if not cache.exists():
        folder.rename(cache)
        return cache/NAME
    return path
