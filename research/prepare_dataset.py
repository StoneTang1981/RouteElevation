"""Build a dataset directly from a local RouteKit library, without historical caches."""
import argparse
from datetime import datetime
from pathlib import Path
import tempfile

from dataset import FREEZE
from lab_paths import WORK, destination, runtime
from native import Engine
from preprocessing.build import build
from preprocessing.library import Library
from preprocessing.package import save
from preprocessing.split import registry, version_hash


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--bridge', type=Path, required=True)
    parser.add_argument('--profile', choices=['current', '1.5'], default='current')
    parser.add_argument('--stage', type=int, help='inclusive RouteKit overlay number, 0 for published only')
    parser.add_argument('--validation-fraction', type=float, help='target for current, default 0.2')
    parser.add_argument('--out', type=Path, help='new directory, default temp/research/datasets/<unique>')
    args = parser.parse_args(argv)
    frozen = args.profile == '1.5'
    if frozen and (args.validation_fraction is not None or args.stage is not None):
        parser.error('1.5 has a fixed stage and split')
    fraction = .2 if args.validation_fraction is None else args.validation_fraction
    if not 0 < fraction < 1:
        parser.error('validation fraction must be between 0 and 1')
    inputs = [args.library]
    runtime(inputs)
    lib = Library(args.library, FREEZE['snapshot'] if frozen else args.stage)
    if args.out:
        folder = destination(args.out, inputs)
        folder.mkdir(parents=True, exist_ok=False)
    else:
        parent = destination(WORK/'datasets', inputs)
        parent.mkdir(parents=True, exist_ok=True)
        prefix = datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+args.profile+'-'
        folder = Path(tempfile.mkdtemp(dir=parent, prefix=prefix))
    print('output', folder, 'stage', lib.stage, flush=True)
    engine = Engine(args.bridge)
    try:
        options = dict(frozen=frozen, fraction=fraction)
        rows, tiles, evidence = build(lib, engine, **options)
        doc = save(folder, lib, rows, tiles, evidence, **options)
        print('dataset', folder/'dataset.json', doc['counts'], flush=True)
        if not frozen:
            groups = {r.group for r in rows if r.role == 'eval'}
            actual = doc['counts']['evaluation']/len(rows)
            print(f'validation: {actual:.2%} in {len(groups)} groups (target {fraction:.2%})')
            hold = {key for key, row in registry()[1].items() if row[3] == 'eval'}
            overlap = sum(r.role != 'eval' and version_hash(r.key) in hold for r in rows)
            if overlap:
                print(f'Warning: training includes {overlap} historical evaluation versions. '
                      'Use --profile 1.5 for historical comparisons.')
    finally:
        engine.close()
    return folder/'dataset.json'


if __name__ == '__main__':
    main()
