// Internal implementation of profile66 limits and the 209 constrained projection.
#pragma once
namespace elevation15::detail {
using namespace terrain;

struct Range {
    double low, high;
};
Range offsetBounds(const V &x, const V &y, int i) {
    const int end = std::min(int(x.size()), i + 4);
    auto mm = std::minmax_element(x.begin() + std::max(0, i - 3), x.begin() + end);
    return {clip(*mm.first - y[i], -8., 0.), clip(*mm.second - y[i], 0., 8.)};
}

V finish(const V &raw, V y) {
    double cap = half(raw), v = half(y);
    if (v > cap + 1.e-8) {
        double least = std::abs(raw.front() - raw.back()) * .5;
        double factor = std::max(0., (cap - least) / (v - least));
        for (size_t i = 0; i < raw.size(); ++i) {
            double line = raw.front() + (raw.back() - raw.front()) * (double(i) / (raw.size() - 1));
            y[i] = line + (y[i] - line) * factor;
        }
    }
    y.front() = raw.front();
    y.back() = raw.back();
    ensure(half(y) <= cap + 1.e-6, "first stage variation");
    return y;
}

double target322(const V &y) {
    // The two phases of decimation both include the segment endpoints.
    double d = 0.;
    for (size_t i = 0; i < y.size(); ++i)
        d += std::abs(y[std::min(i + 1, y.size() - 1)] - y[i ? i - 1 : 0]);
    const double v = half(y);
    return v + std::max(0., (v - .25 * d) * .25);
}

V mix(const V &y, const V &low, const V &high, double target) {
    const double old = half(y);
    const auto &to = target < old ? low : high;
    const double gain = half(to) - old;
    if (std::abs(target - old) <= 1.e-10 || std::abs(gain) < 1.e-10)
        return y;
    return y + (to - y) * clip((target - old) / gain);
}

V project(const V &x, const V &y, double target) {
    const int n = int(y.size());
    if (n < 52 || monotone(x) || target == half(y))
        return y;
    V lo = y, hi = y;
    auto flat = [&](int i) { return std::abs(y[i + 1] - y[i]) <= 1.e-7; };
    auto sign = [&](int i) { return int(y[i + 1] > y[i]) - int(y[i + 1] < y[i]); };
    std::vector<int> knots{0};
    for (int i = 1; i < n - 1; ++i) {
        bool fixed = flat(i - 1) || flat(i);
        if (fixed || sign(i - 1) != sign(i))
            knots.push_back(i);
        if (fixed)
            continue;
        auto r = offsetBounds(x, y, i);
        double limit = 8. * clip(std::min(i, n - 1 - i) / 3.);
        lo[i] += std::max(-limit, r.low);
        hi[i] += std::min(limit, r.high);
    }
    knots.push_back(n - 1);

    // Tighten admissible intervals in both directions before moving extrema.
    for (int i = 0; i < n - 1; ++i) {
        if (sign(i) > 0)
            lo[i + 1] = std::max(lo[i + 1], lo[i]);
        else
            hi[i + 1] = std::min(hi[i + 1], hi[i]);
    }
    for (int i = n - 2; i >= 0; --i) {
        if (sign(i) > 0)
            hi[i] = std::min(hi[i], hi[i + 1]);
        else
            lo[i] = std::max(lo[i], lo[i + 1]);
    }
    const int m = int(knots.size());
    V small(m), large(m);
    double fwd = y.front(), back = y.back();
    for (int k = 0; k < m; ++k) {
        const int i = knots[k], j = knots[m - 1 - k];
        fwd = clip(fwd, lo[i], hi[i]);
        back = clip(back, lo[j], hi[j]);
        small[k] += .5 * fwd;
        small[m - 1 - k] += .5 * back;
        const int turn = i == 0 || i == n - 1 ? 0 : sign(i - 1) - sign(i);
        large[k] = turn > 0 ? hi[i] : turn < 0 ? lo[i] : y[i];
    }
    auto interpolateKnots = [&](const V &z) {
        V result(n);
        for (int k = 0; k < m - 1; ++k) {
            const int a = knots[k], b = knots[k + 1];
            result[a] = z[k];
            for (int i = a + 1; i < b; ++i) {
                double t = y[a] == y[b] ? 0. : (y[i] - y[a]) / (y[b] - y[a]);
                result[i] = clip(z[k] + (z[k + 1] - z[k]) * t, lo[i], hi[i]);
            }
        }
        result.back() = z.back();
        return result;
    };
    auto low = interpolateKnots(small), high = interpolateKnots(large);
    if (half(high) > half(x))
        high = mix(y, low, high, half(x));
    auto out = mix(y, low, high, target);
    for (int i = 0; i < n - 1; ++i)
        ensure((out[i + 1] - out[i]) * sign(i) >= -1.e-7, "reversed slope");
    return out;
}
} // namespace elevation15::detail
