#pragma once
#include "context.hpp"
namespace terrain {
// The middle scale is identically the candidate in versions 1.1 and 1.2.
// The two nonzero scales matter in 1.3, where the profile risk is applied.
V firstStage(const Matrix &h, const V &d, const V &a, double taper) {
    const auto &x = h[0];
    int n = int(x.size());
    V b = x + d, mask = 1. / (1. + square(blur(absV(grad(blur(b, 2))), 5) / .95));
    V z = blur(b, 1.) * (1. - mask) + blur(b, 2.6) * mask;
    V y = a + .7 * fade(n, 15) * centerEnds(z - a, 12);
    V v = y - blur(y, 3.);
    z = y + (v / (1. + square(v / 2.5))) * fade(n, 6);
    b = a + (z - a) * taper;
    return restore(x, b, std::min(tv(x), tv(b)));
}
V secondStage(const Matrix &h, const V &a, const V &c, const V &v, double taper) {
    const V &x = h[0];
    int n = int(x.size());
    V y = c + .5 * (v - c);
    V slope = blur(absV(grad(blur(y, 2.5))), 7);
    V t = 1. / (1. + on(slope / 1.8, [](double x) { return x * x * x; }));
    V dt = t * .15 + (1. - t) * (-.2), delta = y - blur(y, 2.8);
    V u = y + dt * delta / (1. + square(delta / 3.));
    V b = a + taper * fade(n, 10) * centerEnds(u - a, 10);
    return restore(x, b, std::min(tv(x), tv(b)));
}
V thirdStage(const Matrix &h, const V &a, const V &b, const V &q, double taper) {
    const V &raw = h[0];
    int n = int(raw.size());
    V z = a + fade(n, 10) * centerEnds(q - a, 10);
    V x = b - blur(b, 2.8), v = z - blur(z, 2.8);
    V agree = on((2. * x * v) / (square(x) + square(v) + 1.), [](double x) { return clip(x); });
    V rough = blur(absV(grad(blur(z, 2.5))), 7.);
    V gate = blur(agree, 1.) / (1. + square(rough / 3.));
    V y = b + .25 * taper * (z - b);
    v = y - blur(y, 2.8);
    V next = y + taper * fade(n, 10) * (.2 * gate - .1 * (1. - gate)) * v / (1. + square(v / 3.));
    return restore(raw, next, std::min(tv(raw), tv(next)));
}
V shapeStage(const Route &p, const Matrix &h, const V &y) {
    const V &x = h.front();
    int n = int(y.size());
    auto [ux, uy] = tangent(p, 1.e-8);
    V bx = grad(ux), by = grad(uy), z = grad(x), s = grad(y);
    Matrix f{x - y, absV(x - y), absV(z), absV(s), z * s, ux * s, uy * s, bx, by, hypotV(bx, by)};
    for (int j : {1, 5}) {
        V a = h[j] - x, b = h[j + 1] - x, c = h[j + 2] - x, d = h[j + 3] - x;
        V gx = (a - b) * .5, gy = (c - d) * .5, g = hypotV(gx, gy);
        V along = gx * ux + gy * uy, across = gx * uy - gy * ux, q = a + b + c + d;
        append(f, {gx, gy, g, absV(along), absV(across), q, absV(q), a + b - c - d, gx * bx + gy * by,
                   grad(along), along * z, along * ux, along * uy});
        for (double r : {3., 15.})
            blurAdd(f, r, {g, q, absV(q), absV(across)});
    }
    for (double r : {1.25, 3., 8., 20.}) {
        f.push_back(blur(y, r) - y);
        blurAdd(f, r, {absV(x - y), absV(s), absV(z)});
    }
    V residual = regression(f, params78::shape, 4.);
    V first = restore(x, y + .25 * (residual - lerp(n, residual[0], residual.back())) * fade(n, 12), tv(y));
    V bend = values(n, [&](int i) { return odd(x, i - 2) + odd(x, i + 2) - 2 * x[i]; });
    V lap = h[5] + h[6] + h[7] + h[8] - 4. * x;
    auto power = [](const V &t) {
        return on(blur(square(t), 6.), [](double x) { return std::sqrt(x + 1.e-9); });
    };
    V a = power(bend), agreement = power(lap - bend) / (a + .01);
    V response = 1. / ((1. + power4(agreement / .38)) * (1. + power4(5. / a)));
    V out = first + fade(n, 6) * response * (blur(x, 1.) - first);
    return restore(x, out, std::min(tv(x), tv(out)));
}
V prior78(const Route &p, const Surface &surface, double km, V &risk) {
    const Matrix &h = surface.h;
    const V &raw = h.front();
    int n = int(raw.size());
    ensure(n >= 2 && int(p.size()) == n && km > 0., "invalid segment");
    risk = V(2, 0.);
    if (monotone(raw))
        return raw;
    V d = baseline(raw, km), a = d, b = d, c = d;
    if (n >= 52) {
        double taper = clip((n - 51) / 50.);
        Matrix f = first42(h);
        V c1 = firstStage(h, regression(f, params78::core), d, taper);
        geometry78(surface, f);
        patch78(surface, f);
        V c2 = secondStage(h, d, c1, blur(raw, 1.05) + blur(regression(f, params78::patch), .85), taper);
        texture78(surface, f);
        b = thirdStage(h, d, c2, blur(raw, 1.05) + blur(regression(f, params78::wide), .85), taper);
        V diff = b - triangle(b, 5), up = b + 1.5 * diff, down = b - .8 * diff;
        a = restore(raw, up, clip(tv(up), tv(b), tv(raw)));
        c = restore(raw, down, std::min(tv(b), tv(down)));
    }
    auto [ux, uy] = tangent(p, 1.e-9);
    V cross = absV((h[5] - h[6]) * uy - (h[7] - h[8]) * ux) / 90.;
    const double signal[] = {mean(cross / (1. + square(grad(raw) / 1.5))),
                             mean(absV(raw - blur(raw, 1.25))) / 20.};
    const auto *w = params78::weight;
    for (int j = 0; j < 2; ++j)
        risk[j] = clip(1.05 * clip((signal[j] - w[2 + j]) / (w[4 + j] - w[2 + j])));
    double va = half(a), vb = half(b), vc = half(c), extra = vb - half(d);
    double step = clip(w[0] * extra + w[1] * (va - vc), .5 * (vc - vb), .5 * (va - vb));
    double product = risk[0] * risk[1];
    double amount = std::max(std::min(0., step) + std::max(0., step) * (1. - std::max(risk[0], risk[1])) -
                                 product * std::max(extra, 0.),
                             std::min({-extra, step, 0.}));
    amount = clip(amount, std::min({vc - vb, -extra, 0.}), std::max(0., va - vb));
    amount = clip(amount, .5 * std::abs(raw.back() - raw[0]) - vb, half(raw) - vb);
    const V &edge = amount > 0 ? a : (amount < vc - vb || (product > 0. && amount >= -extra)) ? d : c;
    double target = 2. * (vb + amount);
    V z =
        std::abs(amount) < 1.e-9 ? b : (std::abs(tv(edge) - target) < 1.e-8 ? edge : reach(b, edge, target));
    ensure(std::abs(tv(z) - target) < 1.e-6, "base variation");
    return n < 52 ? z : shapeStage(p, h, z);
}
} // namespace terrain
