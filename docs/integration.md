# Integrating RouteElevation into PCS

This guide describes host responsibilities. The SDK ships separately from PCS. Use [C](../models/324C.e15) by default, [B](../models/324B.e15) for comparative tests and the original PCS implementation for existing compatibility paths. Keep 1.0 embedded as the prior. Pure filtering is a research comparison.

## Load and validate

~~~cmake
add_subdirectory("${ROUTE_ELEVATION_SOURCE_DIR}" "${CMAKE_CURRENT_BINARY_DIR}/route-elevation")
target_link_libraries(device_tools_desktop PRIVATE elevation15::core)
~~~

Pin one verified, read-only model per job. Validate the source, format, expected mode and [full SHA-256](../prebuilt/README.md#sha-256) before activation. C uses magic `E15C0001` and one parameter set. B uses `E15B0001` and 30 sets. The CRC checks for corruption. Reject invalid updates and retain the previous verified model.

~~~cpp
auto model = elevation15::Model::read(checkedStream);
if (model.count() != expectedCount) throw std::runtime_error("unexpected model mode");
auto segment = elevation15::Segment::fromRoute(vertices, pixel, stop);
auto profile = segment.evaluate(model, stop);
~~~

Load once and reuse the model across segments. Pass original WGS84 longitude and latitude in route order, split at actual gaps. Use at least two vertices, positive length and edges of 500 m or less. Reserve `fromStations` for exact replays. The engine subdivides edges at 10 m or less and constructs stations at approximately 20 m. B and C both select `multiscale322` at 30 km or a prior mean climb and descent of 1,000 m. Otherwise they select `network280B`.

## Terrain and profile

Prefer the editor's validated map root, then registered destinations in order. Use the existing tile verifier and AW3D30 v3.2 reader with `map-library/elevation/aw3d30-v3.2/aw_<lon>_<lat>.tif` and the companion .sha256. Read signed raw pixels according to the [callback contract](../prebuilt/README.md#terrain-callback). The engine handles interpolation and filtering. Keep a per-job tile cache. Distinguish a damaged tile from an absent one.

In the shared route elevation layer, check that `horizontal_m` matches the segment length L. With offset S and N heights, place station i at `S + L*i/(N-1)`. Preserve segment indices and use horizontal distance for chainage. Keep 3D distance available separately. Use the final heights to calculate grades, totals and interval statistics. The requested variation precedes projection and may differ from the result.

Coordinate the editor, library, sorting, detail views, task host and CLI on a single algorithm and geometry snapshot. Reject stale callbacks. Keep watch preview, DAT encoding and original file observations on their established paths. Preserve offline operation where the host requires it.

On `MissingTerrain` or an unavailable model, record the reason and use the host's fallback for the affected track. Preserve genuine gaps, zeroes and negative elevations. Keep reserved regions closed. Avoid mixing partial network results into fallback statistics. Reject invalid inputs according to the host contract. On `Cancelled` or a stop request, cancel immediately. Check ownership, revision and cancellation again before publication. A comparison run that fell back cannot count as a model result.

## Export GPX without losing extrema

For normal export, work on a snapshot of each selected track. Merge every calibrated station with the original vertices by ordered horizontal distance within each continuous segment. Keep bends, anchors, timestamps, waypoints, supported extensions and coincident events. Use the shortest longitude difference across the antimeridian. Preserve repeated coordinates on separate laps.

At a coincident station use its calibrated elevation. Interpolate extra vertices only between valid stations in the same continuous interval. Retain available file observations on fallback sections. Leave missing heights absent. Never bridge gaps or invent timestamps. Recompute control, via and edge indices after inserting points. In GPX 1.1 write `<ele>` in metres before `<time>`, using round-trip decimal precision without exponent notation.

Apply this at the ordinary export boundary before encoding. Avoid changes to stored geometry, time estimation, watch output or edit history. A cached total alone cannot recreate the profile. An explicit `--original` export returns the archived bytes unchanged.

Read the exported elevations independently, summing positive and negative adjacent changes separately within each valid interval. The [reference test](../tests/gpx_roundtrip.py) produced these ascent and descent values in metres.

| Model | Full profile | Original vertices only | Full GPX readback |
|---|---:|---:|---:|
| C | 205.952632 / 232.350804 | 156.565149 / 182.963320 | 205.952632 / 232.350804 |
| B | 218.548205 / 244.946377 | 165.305567 / 191.703739 | 218.548205 / 244.946377 |

## Caching, updates and acceptance

Version the algorithm, ABI, weight package and cache rule separately. Key entries by geometry, elevation inputs, model digest, source order, sampling rule and every required cell, including missing and higher-priority neighbours. Recheck dependencies before saving. Skip persistence when the snapshot cannot be verified. Preserve unrelated tiles and routes on rollback. In-flight jobs cannot overwrite results of a newer generation.

Run the [numeric reference](../tests/numeric.cpp) and [SDK self-check](../prebuilt/README.md#reference-calculation) through the target adapter. Expect 278 heights on branch 1, absolute tolerance 0.00001 m. Reversal should reverse heights and swap ascent and descent. Confirm C → B → C, a failed update, newly available neighbours, missing terrain, multiple tracks, repeated export, cancellation, overwrite conflicts and byte-identical original export. The SDK checks alone do not establish acceptance of a PCS build.
