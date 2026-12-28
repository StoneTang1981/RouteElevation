"""Set up the project, then run a demo or train from a local RouteKit library."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('action', nargs='?', default='demo',
                        choices=('demo', 'setup', 'test', 'prepare', 'train', 'replay'))
    parser.add_argument('--library', type=Path, help='RouteKit root, defaults to ROUTE_DATA')
    parser.add_argument('--dataset', type=Path, help='reuse an existing dataset.json')
    parser.add_argument('--profile', choices=('current', '1.5'), help='new dataset only, default current')
    parser.add_argument('--device', choices=('cpu', 'cuda'), default='cpu')
    parser.add_argument('--start', choices=('C', 'scratch'), help='train only, default C')
    parser.add_argument('--epochs', type=int, nargs=2, help='train/demo only, default 1 1')
    bridge_args = parser.add_mutually_exclusive_group()
    bridge_args.add_argument('--bridge', type=Path, help='explicit trusted research library')
    bridge_args.add_argument('--rebuild', action='store_true', help='compile from source with CXX')
    args = parser.parse_args()
    action = args.action
    real = action in ('train', 'prepare', 'replay')
    if not real and (args.library or args.dataset or args.profile):
        parser.error('use train, prepare or replay for real data')
    if args.dataset and (args.profile or action == 'prepare'):
        parser.error('choose an existing dataset or generate a new one')
    if args.start and action != 'train':
        parser.error('--start requires train')
    if args.epochs and (action not in ('train', 'demo') or min(args.epochs) < 1):
        parser.error('use two positive epoch counts for train or demo')
    if (not (3, 12) <= sys.version_info[:2] <= (3, 14)
            or sys.version_info[:3] == (3, 14, 1) or sys.maxsize < 2**32):
        parser.error('this launcher requires 64-bit Python 3.12 to 3.14, excluding 3.14.1')
    inputs = []
    if real:
        library = args.library or os.environ.get('ROUTE_DATA')
        if not library or not (Path(library)/'数据/SHA256SUMS.txt').is_file():
            parser.error('provide --library <RouteKit root> or set ROUTE_DATA')
        inputs.append(Path(library).resolve())
        if args.dataset:
            inputs.append(args.dataset.resolve(strict=True).parent)
    from lab_paths import ROOT, WORK, runtime, destination
    if any(ROOT.is_relative_to(p) or (ROOT/'tools').is_relative_to(p) for p in inputs):
        parser.error('keep the input roots separate from the project and tools')
    runtime(inputs)
    for name, folder in [('TORCH_HOME', 'torch'), ('CUDA_CACHE_PATH', 'cuda-cache')]:
        os.environ[name] = str(destination(WORK/'runtime'/folder))
    from bootstrap.bridge import bridge
    dll = args.bridge.resolve(strict=True) if args.bridge else bridge(args.rebuild)
    from bootstrap.packages import prepare
    prepare(args.device, geo=not args.dataset, ml=action not in ('replay', 'prepare'))
    from native import Engine
    Engine(dll).close()
    common = ['--bridge', str(dll)]
    if action == 'setup':
        print('Ready', dll)
        return
    if real:
        common += ['--library', str(inputs[0])]
        dataset = args.dataset
        if not dataset:
            import prepare_dataset
            dataset = prepare_dataset.main(common + ['--profile', args.profile or 'current'])
        if action == 'prepare':
            return
        common += ['--dataset', str(dataset)]
    else:
        from demo import generate
        from prepare import prepare as check
        folder = Path(tempfile.mkdtemp(dir=destination(WORK/'runtime'), prefix='demo-'))/'input'
        generate(folder)
        manifest = folder/'manifest.json'
        check(manifest)
        common += ['--manifest', str(manifest)]
        if action == 'test':
            import runpy
            sys.argv = ['tests.py', *common]
            runpy.run_path(str(HERE/'tests.py'), run_name='__main__')
            return
        common += ['--independent']
        print('Synthetic practice data only.')
    import run
    if action == 'replay':
        out = run.main(['replay', *common])
    else:
        start = 'scratch' if action == 'demo' else args.start or 'C'
        out = run.main(['train', *common, '--start', start, '--device', args.device,
                        '--epochs', *map(str, args.epochs or [1, 1])])
    print('Report', out/'report.json')


if __name__ == '__main__':
    if not (sys.flags.isolated and sys.flags.no_site):
        sys.exit(subprocess.call([sys.executable, '-I', '-B', '-S', '-u', '-X', 'utf8', str(Path(__file__).resolve()),
                                  *sys.argv[1:]]))
    sys.path.insert(0, str(HERE))
    if sys.platform == 'win32':
        import ctypes
        ctypes.windll.kernel32.SetErrorMode(0x8003)
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(f'{exc.cmd[0]} failed, exit code {exc.returncode}')
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        sys.exit(str(exc))
