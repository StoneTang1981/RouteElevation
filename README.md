# RouteElevation

Compute an elevation profile, ascent, descent, horizontal distance and 3D distance from a WGS84 route and verified JAXA AW3D30 v3.2 terrain. The C++17 engine runs offline without Qt, Python or a GPU. The host supplies terrain and weights.

[Native and WebAssembly SDK](prebuilt/README.md) · [C++ integration](docs/integration.md) · [Accuracy report](docs/accuracy.md) · [Offline dashboard](docs/comparison.html) · [CSV](docs/comparison.csv) · [Research and training](research/README.md)

**Start training on Windows x64** with `.\train.cmd` from the repository root. It sets up local dependencies and runs both training stages on synthetic routes. For a real RouteKit library, use `.\train.cmd train --library "D:\RouteData"`. See the [training guide](research/README.md#quick-start) or [中文指南](research/README.zh-CN.md).

## Choose a model

Start with [324C](models/324C.e15), a single model (134,012 bytes). On 467 regular routes it averaged **15.03 m** of error. The [324B ensemble](models/324B.e15) combines 30 models and had a lower 90th percentile error, especially on short routes. Both share a long-route correction and produced identical profiles on the 39 regular long routes.

| Metric | PCS | Adaptive | 1.0 | B (30) | C (1) | Zepp | 2bulu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Regular P90 | 18.60% | 13.22% | 9.47% | **6.72%** | 7.16% | 20.42% | 23.93% |
| Short P90 | 21.32% | 14.78% | 10.64% | **8.88%** | 10.07% | 21.06% | 24.21% |
| Medium P90 | 16.24% | 12.08% | 8.58% | 6.27% | **5.96%** | 17.57% | 20.95% |
| Long P90 | 13.16% | 7.91% | 3.64% | **3.52%** | **3.52%** | 13.53% | 13.43% |
| Regular mean error (m) | 48.87 | 30.45 | 17.37 | 15.12 | **15.03** | 51.15 | 61.72 |
| Long mean error (m) | 206.03 | 116.87 | 37.52 | **34.59** | **34.59** | 188.24 | 177.75 |
| Low relief (m/km) | 2.41 | 2.67 | **0.53** | 0.72 | 0.72 | 3.90 | 5.30 |

The first five methods use terrain. The last two replay app-specific rules on GPX elevations. The [report](docs/accuracy.md) explains the different inputs, the family weighting and the limits of this development sample. Download the [interactive dashboard](docs/comparison.html) and open it locally to explore all groups.

## Build and test

Use CMake 3.16 or later and a C++17 compiler. Python 3.9 or later adds the fourth test, a standard-library GPX round trip.

~~~sh
cmake -S . -B ../RouteElevation-build -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Release
cmake --build ../RouteElevation-build --config Release --parallel
cmake -E chdir ../RouteElevation-build ctest -C Release --output-on-failure
~~~

To verify only the model files, run `cmake -P tests/verify_models.cmake`. When used as a subproject, link `elevation15::core`. The engine ID is `1.5.0-research.BC` and the weight format is `1.0.0`.

## Evaluate one segment

~~~cpp
#include "elevation15.hpp"

// Supply a verified seekable stream, one continuous segment and raw terrain samples.
elevation15::Profile calculate(std::istream& verified,
                               const elevation15::Route& vertices,
                               const elevation15::Pixel& pixel,
                               const elevation15::Stop& stop) {
    const auto model = elevation15::Model::read(verified);
    auto segment = elevation15::Segment::fromRoute(vertices, pixel, stop);
    return segment.evaluate(model, stop);
}
~~~

Load the model once for a batch. Keep adjacent vertices within 500 m and split at recording gaps. The pixel callback receives signed global arc-second indices and returns raw metres or NaN. Handle `MissingTerrain` separately from `Cancelled`.

## Repository guide

| Path | Contents |
|---|---|
| [C++](include/elevation15.hpp) and [C](include/route_elevation.h) | Public interfaces |
| [Source](src/elevation15.cpp) | Sampling, the 1.0 prior, inference and profile projection |
| [Prebuilt SDK](prebuilt/README.md) | Android, iOS, Windows, macOS, Linux and WebAssembly, with SHA-256 checksums |
| [Tests](tests) | Integrity, numeric checks and GPX export examples |
| [Research](research/README.md) | Synthetic data, training, replay and experiment records |

This repository contains the engine and SDK. The PCS host, installer, model update service, original routes, terrain tiles and survey inputs are maintained separately.
