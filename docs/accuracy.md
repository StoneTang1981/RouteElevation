# Elevation accuracy

28 December 2026 · [Interactive dashboard](comparison.html) · [CSV](comparison.csv) · [Integration guide](integration.md)

## Survey comparison

The analysis starts with 1,297 development routes. Removing 13 incomplete entries and 617 routes used to train the candidates leaves **667 routes**. There are 467 regular routes (196 under 10 km, 232 from 10 to under 30 km, 39 at least 30 km), 18 low-relief and 182 challenge routes. The team used these routes to select methods. After merging overlapping areas, only two large regular groups remain.

For each route, take the larger absolute error in ascent and descent. Divide it by the mean of surveyed ascent and descent, with a minimum denominator of 1 m, for the relative error. Weight each original family equally and split its weight equally between members within the group. P90 is the first error value at which cumulative weight reaches 90%. Lower is better.

| Metric | PCS | Adaptive | 1.0 | B (30) | C (1) | Zepp | 2bulu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Regular P90 | 18.60% | 13.22% | 9.47% | **6.72%** | 7.16% | 20.42% | 23.93% |
| Short P90 | 21.32% | 14.78% | 10.64% | **8.88%** | 10.07% | 21.06% | 24.21% |
| Medium P90 | 16.24% | 12.08% | 8.58% | 6.27% | **5.96%** | 17.57% | 20.95% |
| Long P90 | 13.16% | 7.91% | 3.64% | **3.52%** | **3.52%** | 13.53% | 13.43% |
| Regular mean error (m) | 48.87 | 30.45 | 17.37 | 15.12 | **15.03** | 51.15 | 61.72 |
| Long mean error (m) | 206.03 | 116.87 | 37.52 | **34.59** | **34.59** | 188.24 | 177.75 |
| Low relief (m/km) | 2.41 | 2.67 | **0.53** | 0.72 | 0.72 | 3.90 | 5.30 |

PCS uses its existing raster pipeline. The adaptive filter uses the 1.0 sampling grid without a network. Version 1.0 (called 1.4 in older reports) adds a shallow network. Both B and C use 1.0 as a prior. The first five methods read JAXA AW3D30 v3.2. Zepp and 2bulu use elevations recorded in the GPX. Their columns describe offline replays of import rules. Differences include both data source and algorithm effects.

### Separating sampling from filtering

At the original PCS spacing of roughly 30 m, regular P90 was 18.60% with the original filter and 19.14% with the adaptive one. With the revised 20 m sampling, the two reached 13.25% and 13.22%. Most of the observed gain came from sampling. The revised sampler offsets the centre 3 m west and 6 m north for the prior.

A separate GPX-only experiment excluded 45 routes with conflicting elevations at the same distance. Among 622 remaining routes, 437 were regular. Raw accumulation, resampling around 20 m and resampling plus adaptive filtering gave 18.18%, 18.02% and 21.43% regular P90 respectively. This subset has a different denominator.

### Geographic coverage

The separate spatially isolated set contains 19 routes, two without GPX elevation. On its 12 regular routes, P90 for PCS, the adaptive filter, 1.0, B and C was respectively 11.76%, 27.52%, 10.88%, 5.95% and 5.06%. Across all 19, mean errors for PCS, 1.0, B and C were 67.11, 22.68, 23.10 and 24.57 m. This small, previously evaluated set cannot establish a stable 6% target. The reserved test regions remain closed.

## 2026 Shenzhen 100 · TORX CHN100

The [race](https://www.letoursports.net/torx-china) announced 98.2 km and 7,026 m ascent. Its [12 stages](https://img.saihuitong.com/4717/richtext/13044845/sht/1a2978461770111.jpg) sum to 7,028 m descent. We used the 96.41 km horizontal geometry of the official GPX without stretching it. This course is outside the survey sample and lacks an independent survey.

| Metric | PCS | Adaptive | 1.0 | B (30) | C (1) | Zepp | 2bulu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ascent (m) | 5656.20 | 6071.64 | 6442.03 | 6456.76 | 6456.76 | 5109.00 | 6487.44 |
| Descent (m) | 5658.76 | 6073.75 | 6444.14 | 6458.87 | 6458.87 | 5113.00 | 6491.44 |
| Ascent difference (m) | -1369.80 | -954.36 | -583.97 | -569.24 | -569.24 | -1917.00 | **-538.56** |
| Descent difference (m) | -1369.24 | -954.25 | -583.86 | -569.13 | -569.13 | -1915.00 | **-536.56** |
| Relative error | 19.49% | 13.58% | 8.31% | 8.10% | 8.10% | 27.28% | **7.66%** |

Signed differences subtract the race figures from each estimate. Relative error divides the larger absolute difference by 7,027 m. Both models use the long-route correction and agree at all 4,822 stations. They add 14.73 m of ascent over 1.0. The 2bulu estimate comes closest to the published ascent on this course.

The first segment of the first track in the 20 December GPX contains 10,993 points matching the KML. The comparison counts this route once.

| Input | SHA-256 |
|---|---|
| GPX | `9e4c73060ca96197006aee4aa7b28649476a0d73d83206487ccbb20f5ce71a41` |
| aw_114_22.tif | `3a267e6fa595e11c3e7c6062adc2dbaa227b85952b6a17e8b87f3385d0e62a1a` |

### GPX replay methods

**Zepp Android 10.12.0-beta (262974).** Keep the later point if both coordinate differences are under 0.000001°. Use single-precision WGS84 ellipsoidal distances. Divide edges longer than 10 m into ceil(distance / 10) parts and interpolate elevations. Start at the first valid height. The threshold is zero below 120 input points, otherwise the point count divided by 240, rounded down and clamped to 12–44. Accumulate a change and reset the reference when the continuous deviation count exceeds the threshold. Returning to the reference resets the count. Leave a trailing subthreshold change out.

On Shenzhen 100, removing nine points and inserting 1,902 produced 12,886 points matching the exported GPX. Threshold 44 triggered 238 changes. The iOS RouteCodec 0.25.0 calculation also gave 5,109 m ascent and 5,113 m descent. Integer truncation in certain Android save paths would change regular P90 from 20.42% to 20.52%. The table uses untruncated values.

**2bulu Android 9.3.0 (1665).** Preserve input spacing. Use raw elevation for the first three points and a seven-point median for full windows. Accumulate changes reaching 3 m and reset the reference. Use 6 m for the final three raw points after the last window centre. The result agrees with the recorded iOS display of 6,487 m to the nearest metre. The Android display and rounding remain unverified.

## Median single-thread time in milliseconds

| Path | PCS | B (30) | C (1) |
| --- | ---: | ---: | ---: |
| Network (540) | 0.20 | 167.13 | 15.61 |
| Guard branch (127) | 0.37 | 22.26 | 22.26 |
| All (667) | 0.22 | 147.93 | 16.45 |

Windows x64, original coordinates, terrain and weights in memory. Each method includes its preparation once. Disk access, GPX parsing, UI and rendering are excluded. No separate timings were recorded for 1.0 or the adaptive filter.

In a Windows x64 Clang 22.1.7 Release replay of all 667 routes, horizontal distance, ascent, descent and 3D distance matched frozen values to within 7.48 × 10⁻⁹ m. This checks implementation consistency. The survey comparison measures accuracy.
