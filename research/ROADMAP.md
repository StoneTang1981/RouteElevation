# Continuing from 1.5.0

[Reproduction commands](README.md) · [Method](METHOD.md) · [Archive](history/README.md)

## First continuation run · 28 December 2026

**Keep C as the default and B as the ensemble comparison.** The candidate improved short-route P90 but increased regular P90 and short-route mean error. Restricting the candidate to routes under 10 km also increased regular P90.

The two training stages used 685 and 831 routes, with a separate development comparison on 667 routes. The run started with C and its normalization. It used seed 4231, CPU, AdamW, learning rate 0.00003 and one epoch per stage. The short-only switch was an exploratory test introduced after inspecting the all-route run.

| Metric | 1.0 | B | C | Candidate | Candidate under 10 km, C elsewhere |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regular P90 | 9.47% | 6.72% | 7.16% | 7.46% | 7.40% |
| Short P90 | 10.64% | 8.88% | 10.07% | 9.09% | 9.09% |
| Medium P90 | 8.58% | 6.27% | 5.96% | 6.34% | 5.96% |
| Long P90 | 3.64% | 3.52% | 3.52% | 3.52% | 3.52% |
| Challenge P90 | 4.16% | 3.81% | 3.90% | 4.20% | 4.20% |
| Regular mean (m) | 17.37 | 15.12 | 15.03 | 15.39 | 15.19 |
| Short mean (m) | 13.37 | 11.30 | 11.20 | 11.51 | 11.51 |
| Long mean (m) | 37.52 | 34.59 | 34.59 | 34.59 | 34.59 |
| Low relief (m/km) | 0.53 | 0.72 | 0.72 | 0.75 | 0.72 |
| Regular above 6% | 84 | 62 | 60 | 60 | 57 |

The switch removed three regular routes above 6% but shifted the weighted ordering near the 90th percentile. Averaging the three length-specific percentiles cannot recover the regular P90.

## Recorded checks

- Windows x64, Python 3.14.3, NumPy 2.4.3, SciPy 1.18.1, Pillow 12.1.1 and PyTorch 2.11.0+cu128 on one CPU thread. Clang 22.1.7 compiled the C++17 bridge at O3 with floating-point contraction disabled.
- Maximum difference in ascent or descent across 667 routes for 1.0, B and C was at most 7.48 × 10⁻⁹ m against frozen results. Recomputed texture means and scales for 49 features at 792,434 stations differed by less than 10⁻¹².
- Two input locations produced identical 134,012-byte candidates and switch scores. Candidate SHA-256 was `f6292340e8f526b1cea9ee09712d2a1fbc72895c124ab928cdf0bbf65513463a`. Other hardware or math libraries may differ.
- A synthetic two-epoch run per stage without B or C produced the same summary on independent readback. It is excluded from the table.
- This experiment did not retrain B, run a full 36 + 48 epochs, open the reserved areas, reacquire online inputs or validate GPU training or other operating systems.

## Next experiments

1. Study absolute long-route error in branch 322. Compare the two phases at 20 and 40 m. Stratify by terrain, sustained slopes, switchbacks and structures. Predefine one correction using only runtime inputs. Report mean and P90 metres, large-variation error, percentage P90, reversal consistency and constraint failures.
2. Hold out geographic groups within training. Compare signed ascent and descent error before and after projection. Change either the loss or sampling weights in one experiment. Avoid tuning thresholds on the 667 routes.
3. Freeze the hypothesis, features, parameters and metrics before testing independent new regions. Record failures, output digests, scope and decisions. Keep deployed models and tags unchanged during research.
