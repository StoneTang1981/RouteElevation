"""Resolve transient research paths relative to this checkout, independent of the caller."""
import os
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMP = ROOT / 'temp'
WORK = TEMP / 'research'
PACKAGES = {name: ROOT/'tools'/name for name in ('base', 'geo', 'ml')}


def destination(path, inputs=()):
    requested = Path(path).absolute()
    real = requested.resolve()
    if requested.is_relative_to(TEMP) and real != requested:
        raise ValueError('use a direct path under temp without redirection')
    if real.is_relative_to(ROOT) and (not real.is_relative_to(TEMP) or real == TEMP):
        raise ValueError('in-project research outputs must be below temp/')
    if any(real.is_relative_to(Path(root).resolve()) for root in inputs):
        raise ValueError('keep outputs separate from inputs')
    return real


def runtime(inputs=()):
    # Process-local only. No changes to user or machine settings.
    folder = destination(WORK / 'runtime', inputs)
    folder.mkdir(parents=True, exist_ok=True)
    for name in ('TEMP', 'TMP', 'TMPDIR'):
        os.environ[name] = str(folder)
    tempfile.tempdir = str(folder)
    os.environ.setdefault('TORCHINDUCTOR_CACHE_DIR', str(folder / 'torchinductor'))


def new_run(path, inputs, action):
    if path is not None:
        out = destination(path, inputs)
        out.mkdir(parents=True, exist_ok=False)
        return out
    parent = destination(WORK / 'runs', inputs)
    parent.mkdir(parents=True, exist_ok=True)
    prefix = datetime.now().strftime('%Y%m%d-%H%M%S-') + action + '-'
    return Path(tempfile.mkdtemp(dir=parent, prefix=prefix))
