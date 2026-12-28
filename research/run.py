"""Command line for frozen replay, fresh training, 324C continuation and candidate evaluation."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from dataset import HERE, FREEZE, cohort
from lab_paths import TEMP, destination, new_run, runtime
from metrics import scores, verify
from native import Engine, checked, digest, require


def store(out, name, obj):
    text = json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)
    with (out/name).open('x', encoding='utf8', newline='\n') as file:
        file.write(text+'\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=['replay', 'train'])
    ap.add_argument('--bridge', type=Path, required=True, help='research library built from bridge.cpp')
    ap.add_argument('--out', type=Path, help='new run directory (default: temp/research/runs/<unique>)')
    ap.add_argument('--manifest', type=Path, help='new cohort, independent of all historical data')
    ap.add_argument('--dataset', type=Path, help='dataset.json from prepare_dataset.py, with --library')
    ap.add_argument('--library', type=Path, help='RouteKit library root')
    ap.add_argument('--archive', type=Path, help='parent of 1.5.0研究-15')
    ap.add_argument('--start', choices=['scratch', 'C'], default='scratch')
    ap.add_argument('--device', choices=['cpu', 'cuda'], default='cpu')
    ap.add_argument('--epochs', type=int, nargs=2, default=[36, 48])
    ap.add_argument('--lr', type=float)
    ap.add_argument('--candidate', type=Path, help='additional .e15 for replay only')
    ap.add_argument('--short-only', action='store_true',
                    help='also evaluate the candidate below 10 km and frozen C elsewhere')
    ap.add_argument('--independent', action='store_true', help='new cohort without B or C weights')
    args = ap.parse_args(argv)
    training = args.action == 'train'
    if (sum(bool(x) for x in (args.manifest, args.dataset, args.archive)) != 1
            or bool(args.library) == bool(args.manifest)):
        ap.error('supply --manifest, or --library with one of --dataset and --archive')
    if args.independent and (args.archive or args.start != 'scratch'):
        ap.error('--independent requires a new cohort and no warm start')
    if (training and args.candidate) or (not training and args.start != 'scratch'):
        ap.error('use --candidate with replay, --start with train')
    if args.short_only and (args.independent or not (args.candidate or training)):
        ap.error('--short-only needs a candidate and reference C')
    rate = args.lr if args.lr is not None else (.00003 if args.start == 'C' else .001)
    require(min(args.epochs) >= 1 and math.isfinite(rate) and rate > 0, 'invalid training schedule')
    roots = [p for p in (args.library, args.archive) if p]
    if args.manifest or args.dataset:
        roots.append((args.manifest or args.dataset).resolve().parent)
    if args.out is None or destination(args.out, roots).is_relative_to(TEMP):
        runtime(roots)
    engine = Engine(args.bridge)
    try:
        models = {}
        if not args.independent:
            for label, sha in FREEZE['models'].items():
                file = HERE.parent/'models'/f'324{label}.e15'
                models[label] = checked(file, sha).read_bytes()
        if args.candidate:
            models['candidate'] = args.candidate.read_bytes()
        frozen = bool(args.archive)
        if args.dataset:
            from preprocessing.package import load
            routes, tiles, frozen = load(args.dataset, args.library)
            if frozen and args.independent:
                ap.error('1.5 requires the reference models')
            source = digest(args.dataset)
        elif frozen:
            routes, tiles = cohort(args.library, args.archive, training)
            source = digest(HERE/'frozen.json')
        else:
            from fresh import read_manifest
            routes, tiles = read_manifest(args.manifest, engine)
            source = digest(args.manifest)
        test = [r for r in routes if r.role == 'eval']
        train = [r for r in routes if r.role != 'eval']
        require(test and (not training or train), 'empty train or evaluation split')
        out = new_run(args.out, roots, args.action)
        print('output', out, flush=True)
        synthetic = bool(args.manifest) and json.loads(args.manifest.read_bytes()).get('synthetic') is True
        plan = dict(source=source, synthetic=synthetic, frozen=frozen, bridge=digest(args.bridge), action=args.action,
                    short_only=args.short_only,
                    code={p.relative_to(HERE).as_posix(): digest(p)
                          for folder in (HERE, HERE/'preprocessing')
                          for p in sorted(folder.glob('*.py'))},
                    models={k: hashlib.sha256(b).hexdigest() for k, b in models.items()},
                    eval_count=len(test), train_count=len(train))
        if training:
            plan.update(start=args.start, epochs=args.epochs, lr=rate, device=args.device)
        store(out, 'plan.json', plan)
        train_info = None
        if training:
            from train import build
            warm = models.get('C') if args.start == 'C' else None
            candidate, train_info = build(engine, tiles, train, warm, args.epochs, args.device, rate)
            require(candidate != warm, 'no change in candidate parameters')
            models['candidate'] = candidate
            print('trained', train_info['stage1'], train_info['stage2'], flush=True)
        engine.models(models)
        if training:
            with (out/'candidate.e15').open('xb') as f:
                f.write(models['candidate'])
            store(out, 'training.json', train_info)
        # Model identities and parameters are fixed before scoring any evaluation target.
        ids = {k: hashlib.sha256(v).hexdigest() for k, v in models.items()}
        store(out, 'models.json', ids)
        predictions = []
        for j, route in enumerate(test):
            predictions.append(engine.evaluate(route, tiles))
            if (j+1) % 100 == 0:
                print('predictions', j+1, '/', len(test), flush=True)
        labels = engine.tags.copy()
        if args.short_only:
            # Geometry only. Select an entire prediction, never mix ascent and descent.
            import numpy as np
            ix = {name: labels.index(name) for name in ('candidate', 'C')}
            predictions = [np.vstack([p, p[ix['candidate' if r.meters < 10000 else 'C']]])
                           for r, p in zip(test, predictions, strict=True)]
            labels.append('candidate<10km/C')
        results = scores(test, predictions, labels)
        if frozen:
            verify(results, FREEZE['expected'])
        print('P90 (%)', *labels)
        for k, row in results.items():
            print(k, row['n'], *[round(v, 4) for v in row['p90']])
        store(out, 'report.json', dict(split='development' if frozen else ('synthetic' if synthetic else 'new'),
              algorithms=labels, scores=results, model_sha256=ids, tiles=tiles.used,
              frozen_metrics_verified=frozen, plan=digest(out/'plan.json')))
    finally:
        engine.close()
    return out


if __name__ == '__main__':
    main()
