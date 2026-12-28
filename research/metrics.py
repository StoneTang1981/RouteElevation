"""Family-balanced metrics. Exact CDF cutoffs avoid tie errors at P90."""
from collections import Counter
from fractions import Fraction
import numpy as np
from native import require


def percentile(x, weights):
    running = Fraction(0)
    for i in np.argsort(x, kind='stable'):
        running += weights[i]
        if running >= Fraction(9, 10):
            return float(x[i])
    raise ValueError('invalid percentile weights')


def scores(rows, predictions, labels):
    truth = np.asarray([r.truth() for r in rows])
    km = np.asarray([r.meters / 1000 for r in rows])
    family = np.array([r.family for r in rows])
    level = np.array([r.level for r in rows])
    out = np.asarray(predictions)
    require(out.shape == (len(rows), len(labels), 2) and np.isfinite(out).all(), 'bad predictions')
    err = np.abs(out-truth[:, None, :]).max(2)
    rate = 100*err/np.maximum(1., truth.mean(1))[:, None]
    regular = level == '常规'
    result = {}
    for name, mask in [('全部', km > 0), ('常规', regular), ('短', regular & (km < 10)),
                       ('中', regular & (km >= 10) & (km < 30)), ('长', regular & (km >= 30)),
                       ('低起伏', level == '低'), ('挑战', level == '挑战'),
                       ('大累计', truth.mean(1) >= 1000)]:
        if not mask.any():
            continue
        g = family[mask]
        counts = Counter(g)
        weights = [Fraction(1, len(counts)*counts[k]) for k in g]
        w = np.asarray(weights, dtype=float)
        result[name] = {
            'n': len(g), 'families': len(counts),
            'p90': [percentile(col, weights) for col in rate[mask].T],
            'm': (w @ err[mask]).tolist(),
            'per_km': (w @ (err[mask] / km[mask, None])).tolist(),
            'over6': (rate[mask] > 6).sum(0).tolist(),
        }
    return result


def verify(result, expected):
    for name, row in expected.items():
        require(result[name]['n'] == row['n'], 'cohort mismatch: '+name)
        for field in ('p90', 'm', 'per_km'):
            np.testing.assert_allclose(result[name][field][:3], row[field], atol=1e-5, rtol=0,
                                       err_msg=f'{name} {field}')
