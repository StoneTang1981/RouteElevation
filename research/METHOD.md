# Estimating total ascent and descent

[Training](README.md) · [Experiments](ROADMAP.md) · [Historical sources](history/README.md)

Noisy heights overstate cumulative ascent. Excessive smoothing erases crests, valleys and switchbacks. Compare methods on the same horizontal geometry with JAXA AW3D30 v3.2 and an independent survey. Separate sampling effects from profile processing and accumulation.

Let V be half the sum of absolute changes between consecutive heights. For fixed endpoints with net change Δ, ascent is V + Δ/2 and descent is V − Δ/2. The engine predicts variation and projects it onto a feasible profile. It derives both totals and 3D length from those same stations. This keeps ascent minus descent consistent with the endpoint difference.

## Early experiments

The [24 December 2026 study](history/early-03.md#早期首轮试验离线试验记录md) tested fixed filters and terrain-dependent weighting across 41 routes on JAXA and NASADEM. It held out one event at a time and shifted sampling locations by half a step. The report also references 518 earlier predictions. [Later experiments](history/early-02.md) used independent surveys to assess segments and complete routes. The historical 1.4 baseline is called 1.0 here.

[Study 322](history/s322-00.md) estimated variation lost through sampling using a quadratic approximation at smooth turns. [Study 324](history/s324-00.md) joined this long-route correction and the ordinary neural prediction in a single profile calculation. Changes to the C++ computation require rebuilding the bridge. Compatible weights and Python training objectives can change independently.

## Engine 1.5

1. [Subdivide each continuous segment](../src/elevation15.cpp) into edges of at most 10 m, then sample at roughly 20 m intervals. Bilinearly interpolate four terrain pixels at their centres. Do not feed GPX heights into the network. Reject missing samples and reserved areas.
2. The 1.0 prior, called 1.4 in older studies, combines adaptive filtering with a shallow network. Its sampler shifts 3 m west and 6 m north. The new network samples the original centre.
3. For regular inputs, [stage one](../src/detail/local.hpp) samples the centre and four directions at 15 and 45 m. Combine 16 basic and 49 texture features. A 20-unit hidden representation uses bidirectional residual updates at offsets of 1, 2, 4, 8 and 16 stations. Bound station corrections using extrema, endpoints and variation constraints.
4. [Stage two](../src/detail/network.hpp) pools profile, terrain and direction into 200 features per five edges. A 32-unit layer includes context over 4 and 16 blocks on both sides. A 24-unit layer predicts local corrections. The first output controls variation adjustment per kilometre. Combine forward and reverse results to obtain the target V.
5. B uses ten folds and three seeds. Take the median of 30 requested variations and project once. C was trained independently on the union of eligible samples with seed 4231.
6. For segments at least 30 km long or with prior V at least 1,000 m, both use correction 322. Retain endpoints and compute half-variation at alternate stations for both starting phases. With V₂ the mean of those two values, request `V + max(0, V − V₂) / 4`. The quadratic approximation may miss switchbacks, bridges, tunnels and terrain detail absent from the raster.
7. [Projection](../src/detail/projection.hpp) preserves endpoints, slope directions, flats and variation limits. Score the final profile. Training the network alone leaves the protected branch unchanged.

## Lessons from earlier experiments

| Studies | Observation |
|---|---|
| [105](history/s105-00.md), [106](history/s106-00.md), [115](history/s115-00.md) | Extra depth produced mixed results across seeds. Local absolute error moved from 2.5604 to 2.5564 m. Check whole-route performance before adding layers. |
| [163](history/s163-00.md) | 146 more survey routes from Hong Kong, Austria and New Zealand represented only seven families. |
| [275](history/s275-00.md), [280](history/s280-00.md) | Comparing both directions of vertical change in roughly 500 m blocks exposed local errors that cancel over a route. |
| [296](history/s296-00.md), [322](history/s322-00.md), [324](history/s324-00.md) | Large absolute errors on long routes motivated correction based on spacing and a single projected profile. |
| [361](history/s361-00.md), [362](history/s362-00.md) | Three seeds improved on a comparable baseline. Version 1.5 was frozen for study. The 6% target remains open. |
| [364](history/s364-00.md), [365](history/s365-00.md) | B led on regular P90. C had slightly lower mean error in metres and lower inference cost. |

## Training and scoring

[Training](train.py) retains the deployment architecture, normalization layout, seed and C format. Stage one combines whole-route, approximately 500 m block and edge losses. Stage two uses production stage-one profiles to fit local variation error and an auxiliary 3D length target. Production C++ applies the final constraints and scores the output.

The two stages contain 7,441 and 8,810 trainable values. With 498 normalization values, the container stores 16,749 doubles, input dimensions first and biases last. Check length, magic, seed and CRC. Continuing from C preserves its normalization with a fresh optimizer. Starting from scratch does not guarantee a byte-identical historical model. B stays fixed.

See the [sample definitions and scores](../docs/accuracy.md). Recompute weights per group. Count routes exceeding 6% separately from weighted P90. Large-variation evaluation groups use survey totals. The protected inference path uses only geometry and prior elevation. Historical results on 782 regular or 1,284 shared development routes use different cohorts.
