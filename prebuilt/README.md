# Native and WebAssembly SDK

Engine `1.5.0-research.BC` · C ABI 1 · Model format 1.0.0

The library accepts a continuous WGS84 track and terrain pixels. It returns an evenly spaced elevation profile, total ascent and descent, and horizontal and 3D distances. The host supplies terrain and weights. The library makes no network requests and leaves track files untouched.

## Pick a binary

| Platform | Files | Integration |
|---|---|---|
| Android 7.0+ (API 24) | [arm64-v8a](android/arm64-v8a/libroute_elevation.so) · [armeabi-v7a](android/armeabi-v7a/libroute_elevation.so) · [x86_64](android/x86_64/libroute_elevation.so) | Place each library under its ABI in jniLibs. Link with the NDK and provide a JNI bridge for Kotlin or Java. The C++ runtime is statically linked. |
| iOS 13+ | [Device arm64](ios-arm64/libroute_elevation.a) · [Simulator arm64 and x86_64](ios-simulator/libroute_elevation.a) | Choose the archive by SDK even on arm64. Link libc++ and expose the C header to Swift. |
| Windows x64 | [DLL](windows-x64/route_elevation.dll) · [Import library](windows-x64/route_elevation.lib) | Use the MSVC import library or load the four C symbols at runtime. Ship the DLL with the app. |
| macOS 11+ | [Universal library](macos-universal/libroute_elevation.dylib) | Embed in Frameworks, configure @rpath and sign for distribution. Supports arm64 and x86_64. |
| Linux x86_64 | [Shared library](linux-x86_64/libroute_elevation.so) | Built on Ubuntu 24.04. Requires glibc, libstdc++, libgcc and libm. |
| Browser | [WebAssembly](web/route_elevation.wasm) | Requires Wasm exceptions and memory growth. Use a Web Worker for long tracks. |

Load one full file. [C](../models/324C.e15) is the recommended 134,012-byte model. [B](../models/324B.e15) is a 4,020,360-byte ensemble for comparison. Verify the SHA-256 digest before loading. For an update, load the replacement first, switch only on success and release the previous handle after its last user finishes.

## C ABI

See the [C header](../include/route_elevation.h) and [native example](../tests/abi.cpp). Use C linkage. Keep input, callback and output storage valid and disjoint throughout the call.

1. Check that `re_abi()` returns 1. Pass a byte pointer and unsigned 32-bit byte count to `re_load`. A null handle indicates failure. The source bytes may be released after loading.
2. Call `re_run(model, xy, count, sample, context, stats, heights, capacity)`. Use contiguous doubles alternating **longitude, latitude** in degrees. Each segment needs 2–1,000,000 points, absolute latitude below 89.999°, longitude from −180° to 180°, positive length up to 20,000 km and edges no longer than 500 m. Split at true gaps and supply the original geometry.
3. Allocate six doubles for stats. A practical initial capacity for heights is `ceil(horizontal_metres / 20) + 2`. A null heights pointer and zero capacity allow a sizing pass. On −4, use stats[5] and retry. This repeats sampling.
4. A positive return value N gives the number of heights written. Stats contain horizontal length L, ascent, descent, 3D length (in metres), branch and N. Branch 0 uses the multiscale prior when L reaches 30 km or the prior mean of ascent and descent reaches 1,000 m. Branch 1 runs the network. Height i belongs at horizontal distance `L * i / (N - 1)`. Sum segment statistics without bridging gaps.
5. Call `re_release` once per loaded model. Never use the handle again.

| Result | Meaning |
|---|---|
| −1 | Invalid arguments or geometry |
| −2 | Missing terrain or a reserved region |
| −3 | Other computation failure |
| −4 | Insufficient output capacity |

Discard heights on any error. Among negative returns, only −4 provides valid stats.

## Terrain callback

The native callback receives signed 32-bit global arc-second indices x and y and the original context pointer. Return a double synchronously. Keep exceptions inside the callback. Use verified north-up 3600 × 3600 JAXA AW3D30 v3.2 tiles.

~~~text
centre = ((x + 0.5) / 3600, (y + 0.5) / 3600)
west = floor(x / 3600)
south = floor(y / 3600)
column = x - west * 3600
row = 3599 - (y - south * 3600)
~~~

For (−1, −1) select tile (−1, −1), column 3599, row 0. Return raw whole metres, preserving zero and negative heights. Return NaN for missing or masked pixels and values outside [−500, 9000]. Cache neighbouring tiles for interpolation. Samples inside either reserved rectangle return −2 (longitude 3.35 to 4.65, latitude 46.45 to 47.8, or longitude −0.75 to 1.2, latitude 42.35 to 43.65).

## WebAssembly

Read the module and weights as binary. Serve the module as `application/wasm`. Supply these imports, get the exported memory, then call `_initialize()` once. See the [executable example](../tests/abi.mjs).

| Module | Import | Implementation |
|---|---|---|
| env | re_sample(x, y, context) | Return metres as a Number. Pass 0 as argument four of re_run and a 32-bit context ID as argument five. |
| env | emscripten_notify_memory_growth(index) | Return void. Recreate views after growth. |
| wasi_snapshot_preview1 | environ_sizes_get(count, size) | Write a little-endian 32-bit zero to each address and return 0. |
| wasi_snapshot_preview1 | environ_get(environ, buffer) | Return 0 for an empty environment. |
| wasi_snapshot_preview1 | proc_exit(status) | Stop the instance and report failure. |

Pointers are 32-bit byte offsets in the same instance. Check each exported malloc result. Reserve 16 bytes per vertex, 48 for stats and 8 per output height. Use Uint8Array for weights and Float64Array for coordinates and results. Recreate views after malloc, re_load and re_run. Copy results out before calling free on each buffer. Release the model with re_release only.

## Reference calculation

For i = 0 through 20, use longitude (36900 + 9i) / 3600 and latitude (72900 + 3i) / 3600. Return `200 + 3*abs(x%34 - 17) + 2*abs(y%18 - 9) + (x+y)%5`. Expect 278 stations on branch 1. Absolute tolerance is 0.00001 m.

| Model | Horizontal | Ascent | Descent | 3D | Height at index 139 |
|---|---:|---:|---:|---:|---:|
| C | 5535.28415569 | 205.95263174 | 232.35080360 | 5554.88875356 | 248.55660739 |
| B | 5535.28415569 | 218.54820489 | 244.94637675 | 5556.90462828 | 249.79656836 |

## SHA-256

Paths are relative to this directory.

~~~text
d2715882ba1e1f0a86cc27e4407ae9f6a649267748e22c3aee37afd423755845  android/arm64-v8a/libroute_elevation.so
244a9a2c0bd06f763a35c8fd7d01a3ae5eeaa51d913fe2a2ba53709ddbf66e24  android/armeabi-v7a/libroute_elevation.so
558cf4ea2b0be67bdebe1a565c382e4302c110b7aa0e96f68413fb8afcdfe64d  android/x86_64/libroute_elevation.so
3931613d6c177c73647e6922ccacd918b5b40949d271c9a60626f2626ededd7e  ios-arm64/libroute_elevation.a
56a7159ac6c9bda827b559fe55793b92d9d3ca6d55d9470d036ad5fb2832d29c  ios-simulator/libroute_elevation.a
af9e7f4df072c12a017a516ea5b76fc2a7916746cd8e502ea1bf63f3a1577b07  linux-x86_64/libroute_elevation.so
b7b193712d2a0fb2f580d8c5196499ecb9bf94cf0d05268335d2dabd0ec9f573  macos-universal/libroute_elevation.dylib
49f8d6c9bf20141ffb54e973850b352ac2e823403c4773a71f29dc56879fa77d  ../models/324B.e15
2da43c3c44be4417a67c0418901ab946a410f300218756a4ea6a52baf8f8c730  ../models/324C.e15
fe7140a2cf59c5248f1e8a4e6b4f16ce6ed47f088a3366b69bc254cced3137fc  web/route_elevation.wasm
9ab044be36915c8339d3f386faf50113e7ba05da090178a6a5f922c9e0f93bc9  windows-x64/route_elevation.dll
dd5b0c2b757eaac1e571d76a81b235c8aa0cae06e77fac70bf04949000603bf0  windows-x64/route_elevation.lib
~~~
