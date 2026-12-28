# Data and portability

Keep source material outside this checkout. The [frozen manifest](frozen.json) contains relative locations, digests, identifiers, splits and aggregates. Both external input roots are read-only.

## RouteKit library

The [launcher](README.md#quick-start) reads the published library, its staged batches and the referenced originals. For each run, keep the baseline, stage and snapshot digest recorded in `dataset.json`. Generated coordinates, survey heights and source records in `temp/research/datasets/` are local caches. Keep these out of version control.

The current profile groups related routes and checks that training and evaluation stations are more than 5,100 metres apart. At stage 160, 2,645 routes went to training, 72 to evaluation, and 60 were excluded. Of the historical evaluation routes, 665 became training routes. Compare candidates on the same split.

For historical replay, `--profile 1.5` uses stage 158, the [version and survey mapping](preprocessing/cohort15.json) and [frozen definitions](frozen.json). This split reproduces the 685 and 831 training counts and 667 development routes. It predates the current spatial check and does not pass it. See [preprocessing notes in Chinese](preprocessing/README.md).

## Frozen inputs

Only the legacy `--archive` workflow needs the 36 intermediate files listed below. The RouteKit workflow can reconstruct the station arrays from original inputs.

- The route library supplies the baseline inventory and JAXA tiles. Verify the inventory file and each referenced tile. For later material, the loader searches staged batches through 158 in reverse order and checks the expected digest.
- The research archive contains development40, extra44 and extra51, three NPZ files totalling about 142.62 MiB, with geometry and independent survey labels for 1,297 development routes. The other 33 files (about 46.40 MiB) supply splits, extra training inputs and surveys. Preserve the original filenames and Unicode directory layout in the manifest.
- A 667-route replay needs the three development files, the spatial split file numbered 140 and the evaluation tiles. Full training used 92 JAXA tiles, 70 from the first release and 22 from staging. It also rechecked geometry for 26 New Zealand GPX files from batches 120 and 121. Retain both roots and all referenced staged inputs when moving machines.

Load NPZ with pickle disabled. Use only geometry and independent labels. Old predictions, tensors, modules and evaluation caches are excluded. Check sample counts and seven groups of P90, mean absolute error and error per kilometre. If a digest changes, investigate the source version before changing any identifiers.

## Create a dataset

Generate a small example using [demo.py](demo.py). Place your own inputs and outputs in separate directories.

1. Obtain authorized WGS84 GPX files. Record provenance, permission, date, version and digest. Preserve gaps, repeats and direction. Select individual segments starting at 1. Edges must be at most 500 m. New training examples should be at least 1.02 km long.
2. Use [JAXA AW3D30](https://www.eorc.jaxa.jp/ALOS/en/aw3d30/) v3.2, north up with a 3600 × 3600 grid per degree. Include neighbours for offsets, interpolation and texture. Missing cells invalidate experiments.
3. Obtain an independent survey, for example from [IGN](https://geoservices.ign.fr/rgealti), [USGS](https://www.usgs.gov/3d-elevation-program) or [LINZ](https://data.linz.govt.nz/). Check horizontal and vertical references, voids, bridges, tunnels and dates. Keep originals and record reprojection and clipping versions. GPX heights, published race totals and model estimates cannot serve as independent labels.
4. Group overlapping routes, regions and race series before assigning splits. The loader rejects cross-split families, merged groups, duplicate or reversed geometry and training/evaluation station pairs within 5,100 m of each other by chord distance. Check corridors and survey provenance separately. Keep the reserved regions closed.

## Manifest format

Save UTF-8 JSON with `format` 1 and `terrain` set to `AW3D30 v3.2`. Reserve `synthetic` for generated inputs. Preserve the literal category keys used by [the loader](dataset.py).

| Object | Required fields and meaning |
|---|---|
| files | Map IDs to relative path and sha256. Paths must stay inside the manifest directory. |
| tiles | Integer west and south coordinates of the southwest corner, and file ID. |
| routes | Unique nonempty id, gpx and survey file IDs, and a traceable survey_source. |
| Grouping | family controls scoring. group covers merged spatial relationships. Neither may span training and evaluation. |
| Assignment | level uses the exact regular, low-relief or challenge label from the loader. split is train for both stages, second for stage two only, or eval for evaluation. |
| segment | Required for multi-segment GPX. Keep related segments in the same group. |

Supply a north-up WGS84 pixel-area survey GeoTIFF in metres with spacing at most about 20 m, or a UTF-8 CSV with header `distance_m,height_m`. Start at zero and increase at intervals up to 20 m. End within 0.5 m of the segment's horizontal length. Follow its geometry and direction. Resample near 10 m and apply the 80 m reference smoothing once. The 1,297 historical records are already smoothed.

## Verify or register

In your own data directory, place paths, sources and splits in recipe.json. Registration fills missing digests, verifies supplied ones and creates a new sibling manifest exclusively.

~~~powershell
python -B research/prepare.py ../new-cohort/recipe.json --register
python -B research/prepare.py ../new-cohort/manifest.json
~~~

For authorized public HTTPS downloads with trusted digests and exact sizes, add url and bytes per file and explicitly run `prepare.py manifest.json --fetch-missing`. Credentials, signed query parameters and redirects are excluded. Existing files must match. A partial transfer blocks a retry until inspected. Prepare licensed or transformed inputs with their official tools. Keep account details and private track coordinates out of shared manifests.
