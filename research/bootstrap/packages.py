"""Resolve pinned project packages without writing to an interpreter's site-packages."""
import hashlib
import importlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

from lab_paths import PACKAGES, ROOT, WORK, destination

VERSIONS = json.loads(Path(__file__).with_name('versions.json').read_bytes())


def compatible(path, pins):
    if not path.is_dir():
        return False
    actual = {d.name.lower().replace('_', '-'): d
              for d in importlib.metadata.distributions(path=[str(path)])}
    for name, version in pins.items():
        dist = actual.get(name)
        if not dist:
            return False
        module = {'pillow': 'PIL', 'typing-extensions': 'typing_extensions'}.get(name, name)
        if not (path/module/'__init__.py').is_file() and not (path/(module+'.py')).is_file():
            return False
        tag = f'cp{sys.version_info.major}{sys.version_info.minor}'
        wheel = dist.read_text('WHEEL') or ''
        if 'Tag: cp' in wheel and '-abi3-' not in wheel and f'Tag: {tag}-' not in wheel:
            return False
        if name == 'torch' and version.endswith('+cpu'):
            # An installed CUDA build of the same version also supports CPU.
            if dist.version == version.split('+')[0]+'+cu128':
                continue
        if dist.version != version:
            return False
    return True


def install(name, pins, folder):
    stage = Path(tempfile.mkdtemp(dir=destination(WORK/'runtime'), prefix=name+'-'))
    cmd = [sys.executable, '-I', '-B', '-m', 'pip', '--isolated', '--disable-pip-version-check',
           'install', '--no-cache-dir', '--no-compile', '--only-binary=:all:', '--no-input',
           '--target', str(stage)]
    wheels = os.environ.get('ROUTE_WHEELS')
    if wheels:
        cmd += ['--no-index', '--find-links', str(Path(wheels).resolve(strict=True))]
    else:
        cmd += ['--index-url', 'https://pypi.org/simple']
        if '+' in pins.get('torch', ''):
            variant = pins['torch'].split('+')[1]
            cmd += ['--extra-index-url', 'https://download.pytorch.org/whl/'+variant]
    if name == 'geo':
        # Its numpy and certifi dependencies are pinned and installed by base.
        cmd.append('--no-deps')
    print('Installing', name, 'into', folder, flush=True)
    subprocess.run(cmd + [f'{k}=={v}' for k, v in pins.items()], check=True)
    if not compatible(stage, pins):
        raise RuntimeError(f'Incomplete installation in {stage}')
    folder.parent.mkdir(parents=True, exist_ok=True)
    if folder.exists() or folder.resolve() != folder or not folder.is_relative_to(ROOT/'tools'):
        raise ValueError(f'Installation destination changed: {folder}')
    stage.rename(folder)


def activate(name, device):
    pins = VERSIONS[name].copy()
    if name == 'ml' and sys.platform != 'darwin' and platform.machine().lower() in ('amd64', 'x86_64'):
        pins['torch'] += '+cu128' if device == 'cuda' else '+cpu'
    elif device == 'cuda' and name == 'ml':
        raise ValueError('Automatic CUDA 12.8 installation requires x64 Windows or Linux')
    folder = PACKAGES[name]
    if folder.resolve() != folder:
        raise ValueError(f'Redirected tools directory: {folder}')
    if folder.exists() and not compatible(folder, pins):
        tag = hashlib.sha256(json.dumps(pins, sort_keys=True).encode()).hexdigest()[:12]
        folder = ROOT/'tools/managed'/sys.implementation.cache_tag/f'{name}-{tag}'
    if folder.resolve() != folder:
        raise ValueError(f'Redirected tools directory: {folder}')
    if not folder.exists():
        install(name, pins, folder)
    elif not compatible(folder, pins):
        raise ValueError(f'Incomplete managed environment: {folder}')
    PACKAGES[name] = folder
    sys.path.insert(0, str(folder))
    importlib.invalidate_caches()
    print('Using', name, folder)


def prepare(device, *, geo, ml):
    activate('base', device)
    import numpy, scipy.spatial, PIL.Image
    if geo:
        activate('geo', device)
        from preprocessing.projected import imagecodecs, transformer
        if not imagecodecs.LERC.available:
            raise RuntimeError('Missing LERC decoder')
        transformer(2154)
    if ml:
        activate('ml', device)
        from train import torch
        print('PyTorch', torch.__version__, 'device', device)
        if device == 'cuda' and not torch.cuda.is_available():
            raise RuntimeError('CUDA unavailable. Check the NVIDIA driver or use --device cpu.')
        torch.ones(1, device=device).sum().item()
