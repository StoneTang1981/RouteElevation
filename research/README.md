# Training and replay

[Method](METHOD.md) · [Data guide](DATA.md) · [Results and next experiments](ROADMAP.md) · [Archive index](history/README.md)

## Quick start

[中文指南](README.zh-CN.md) · [Pinned dependencies](bootstrap/versions.json) · [Data preparation](DATA.md#routekit-library)

From the repository root on Windows x64, choose one command.

~~~powershell
.\train.cmd
.\train.cmd setup
.\train.cmd test
.\train.cmd train --library "D:\RouteData"
~~~

With no arguments the launcher trains on synthetic data. Use `setup` to check dependencies or `test` for the regression suite. With a real library, `train` builds a fresh dataset and continues from 324C for one epoch per stage. Use `--start scratch`, `--epochs 36 48` or `--device cuda` to override those defaults. The lower-level `run.py` commands below have their own defaults.

To compare candidates on the same split, set `ROUTE_DATA` to the library root and run `.\train.cmd prepare` once. Pass the resulting `dataset.json` to `.\train.cmd train --dataset <path>` and `.\train.cmd replay --dataset <path>`. Use `prepare --profile 1.5` for historical comparisons. Keep the library available for terrain tiles.

Windows uses a compatible 64-bit Python 3.12–3.14 with pip (excluding 3.14.1), or downloads a verified local Python and pip. Missing packages come from PyPI and the official PyTorch index. Installs stay under `tools/`. For offline installation set `ROUTE_WHEELS` to a local wheel directory. If Python is missing, include `python-3.14.3-embed-amd64.zip` and `pip-26.0.1-py3-none-any.whl` there.

The launcher checks the Windows x64 [prebuilt bridge](prebuilt/windows-x86_64/bridge.json) against the C++ sources and library digest. A change to the native engine triggers a local build under `temp/research/build/`. Set `CXX` to a C++17 compiler executable (LLVM-MinGW on Windows) or put its path in `tools/compiler/cxx.txt`. Other platforms can use `python -B research/start.py` with a compatible Python, pip, compiler and binary packages.

## Manual workflow

| Available inputs | Start here |
|---|---|
| A fresh checkout | Train both stages from random initialization with four synthetic routes. |
| Your own routes and independent surveys | Prepare a separate manifest and compare the candidate with C. |
| A RouteKit library | Use [prepare_dataset.py](prepare_dataset.py) and pass `--library` and `--dataset` to [run.py](run.py). |
| The frozen 1.5 inputs | Replay the 667 development routes and continue training C with the registered 685 and 831 routes. |

The research bridge is separate from the production SDK. By default [lab_paths.py](lab_paths.py) creates a unique run directory under `temp/research/runs/`. The examples use fixed names to make the next command easy to run. For a repeat, supply a new name or omit `--out`. An explicit output path must be new, separate from the inputs and either outside the checkout or under `temp/`. The build, synthetic data and process-local temporary files use the build, practice and runtime subdirectories of `temp/research/` respectively. Reuse existing practice data by skipping the demo generation command. Training, replay and tests run offline.

## Build the bridge

From the repository root, use Python 3.11+, a C++17 compiler, CMake and Ninja. Install PyTorch for your platform before the remaining requirements. CPU is the default. These examples use PowerShell.

~~~powershell
python -m pip install -r research/requirements.txt
$work = Join-Path (Get-Location).Path 'temp/research'
cmake -S research -B "$work/build" -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build "$work/build"
$bridge = (Get-ChildItem -LiteralPath "$work/build" -File | Where-Object Name -Match '^(lib)?elevation_lab\.(dll|dylib|so)$').FullName
~~~

On Windows with a configured MinGW toolchain you can alternatively build the same bridge directly. Keep its runtime libraries on PATH.

~~~powershell
[void][System.IO.Directory]::CreateDirectory($work)
$bridge = Join-Path $work 'elevation_lab.dll'
g++ -std=c++17 -O3 -ffp-contract=off -shared -Iinclude research/bridge.cpp -o $bridge
~~~

On macOS or Linux, use the CMake build and point the bridge argument at the resulting shared library. Python loads it through ctypes. Use a trusted build from the same source revision.

## Run a self-contained experiment

~~~powershell
python -B research/demo.py
$manifest = "$work/practice/manifest.json"
python -B research/prepare.py $manifest
python -B research/run.py train --manifest $manifest --bridge $bridge --independent --epochs 2 2 --out "$work/runs/cold-01"
python -B research/run.py replay --manifest $manifest --bridge $bridge --independent --candidate "$work/runs/cold-01/candidate.e15" --out "$work/runs/readback-01"
python -B research/tests.py --bridge $bridge --manifest $manifest
~~~

The demo generates a synthetic tile, four artificial routes and an independent analytic reference. Stage one trains on two routes, stage two adds a third, and the fourth checks readback. Tests cover spatial separation, missing terrain, reserved areas, corrupt models, download protection, weighting and numerical consistency.

The `--independent` option skips loading B and C. The built-in prior and projection constraints remain active. Omit it to compare the prior, B, C and a candidate. Synthetic scores only test the pipeline. For actual research, replace the example with [your manifest](DATA.md).

## Replay or continue training

The following commands use the legacy archive. The quick start above rebuilds the same historical split from a RouteKit library with `--profile 1.5`.

Set `$env:ROUTE_DATA` to the read-only route library and `$env:ELEVATION_ARCHIVE` to the read-only study archive. See [frozen inputs](DATA.md#frozen-inputs). Replay needs the evaluation subset. Training needs the full set.

~~~powershell
$inputs = @('--bridge', $bridge, '--library', $env:ROUTE_DATA, '--archive', $env:ELEVATION_ARCHIVE)
python -B research/run.py replay @inputs --out "$work/runs/replay-01"
python -B research/run.py train @inputs --start C --epochs 1 1 --lr 0.00003 --short-only --out "$work/runs/follow-01"
python -B research/run.py replay @inputs --candidate "$work/runs/follow-01/candidate.e15" --short-only --out "$work/runs/check-01"
~~~

Training already includes a replay. Use the individual replay commands for a baseline or a separate readback. Frozen scores for 1.0, B and C must agree within 0.00001.

| Option | Effect |
|---|---|
| `--start C` | Load both stages and normalization from 324C. Start a fresh optimizer at a default learning rate of 0.00003. |
| `--start scratch` | Default. Initialize both stages randomly, estimate normalization per training set and use 0.001 by default. |
| `--epochs N M` | Default 36 and 48. For a quick check, set both to 1. |
| `--device cpu` | Default. CUDA requires a compatible PyTorch installation. |
| `--short-only` | Add an experimental column that uses the candidate below 10 km and frozen C elsewhere. |
| `--candidate` | Replay an external .e15 file without replacing the deployed models. |

## Verify completion

Require exit code 0 and a completed report. Frozen replay must also set `frozen_metrics_verified` to true. Candidate export can finish before evaluation.

| Output | Contents |
|---|---|
| plan.json | Plan, code and input digests, bridge, counts and parameters |
| training.json | Sample counts, losses, device, seed and PyTorch version |
| candidate.e15 | 134,012-byte model readable by the production C++ engine |
| models.json | SHA-256 digests of the models loaded |
| report.json | Column order, group metrics, tile digests and verification state |

Record the hypothesis, split, schedule and controls in advance. Retain failed results. Keep raw inputs, individual predictions, new weights and build outputs outside version control.

[Preparation](prepare.py) · [New datasets](fresh.py) · [Frozen datasets](dataset.py) · [C++ bridge](bridge.cpp) · [Python bindings](native.py) · [Training](train.py) · [Metrics](metrics.py) · [Runner](run.py) · [Tests](tests.py) · [Demo](demo.py)
