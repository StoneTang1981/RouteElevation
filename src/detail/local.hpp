#pragma once
#include "prior.hpp"
namespace terrain {
// Local correction from engine63. Columns remain in the frozen 200-feature order.
Matrix pointFeatures(const Matrix &h, const V &y) {
    const V &a = h[0];
    int n = int(y.size());
    Matrix r, spread;
    for (int j : {1, 5}) {
        V x = h[j] - a, w = h[j + 1] - a, b = h[j + 2] - a, s = h[j + 3] - a;
        V e = hypotV(h[j] - h[j + 1], h[j + 2] - h[j + 3]), skew = hypotV(x + w, b + s);
        V lo = values(n, [&](int i) { return std::min({x[i], w[i], b[i], s[i]}); });
        V hi = values(n, [&](int i) { return std::max({x[i], w[i], b[i], s[i]}); });
        append(spread, {e, skew, skew / (e + 2.), hi - lo});
        append(r, {asinhV(.25 * (x + w + b + s)), asinhV((lo + 3.) / 4.), asinhV((hi - 3.) / 4.),
                   asinhV((skew - 3.) / 3.), asinhV((e - 7.) / 8.)});
    }
    for (auto xp : {&a, &y}) {
        const V &x = *xp;
        V d = edges(x);
        append(r, {asinhV((d - 2.) / 2.), asinhV((x - blur(x, 1.)) / .75)});
        for (double j : {2., 6., 18.}) {
            V m = blur(x, j), high = blur(d, j);
            append(r,
                   {asinhV((x - m) / (j * .85)), asinhV((high - 2.) / 1.5), asinhV((high - edges(m)) / .6)});
        }
    }
    V rough = absV(y - a);
    append(r, {asinhV(a - y), asinhV((edges(a) - edges(y)) / .7)});
    append(spread, {absV(mean4(h, 1) - a), absV(mean4(h, 5) - a), absV(y - blur(y, 2))});
    const double scale[] = {5, 2, .5, 6, 15, 6, .5, 16, .8, 2, .6};
    for (double j : {2., 10., 30.}) {
        append(r, {asinhV((blur(rough, j) - 1.) / .8), asinhV(blur(a - y, j))});
        for (int i = 0; i < 11; ++i)
            r.push_back(asinhV(blur(spread[i], j) / scale[i] - 1.));
    }
    V b = grad(blur(a, 1.));
    for (int j : {1, 5}) {
        V prod(n), mag(n), err(n);
        for (int k = 0; k < 4; ++k) {
            V g = grad(blur(h[j + k], 1.));
            prod = prod + g * b;
            mag = mag + square(g);
            err = err + absV(g - b);
        }
        for (double width : {2., 10.}) {
            V cross = 2. * blur(.25 * prod, width), den = blur(.25 * mag + square(b), width);
            append(r, {cross / (den + .2), asinhV((blur(.25 * err, width) - 1.) / 1.5)});
        }
    }
    ensure(r.size() == 81, "point channels");
    // Python stores exactly these columns as float32 before edge averaging.
    for (auto &col : r)
        col = single(edgeMean(single(col)));
    return r;
}
struct Directions {
    V len, x, y;
};
Directions directions(const Route &p, double eps) {
    int n = int(p.size()) - 1;
    Directions dir{V(n), V(n), V(n)};
    for (int i = 0; i < n; ++i) {
        double x = (p[i + 1].lon - p[i].lon) * (111195. * std::cos(rad * ((p[i + 1].lat + p[i].lat) * .5)));
        double y = (p[i + 1].lat - p[i].lat) * 111195.;
        double d = std::sqrt(x * x + y * y);
        dir.len[i] = d;
        dir.x[i] = x / std::max(eps, d);
        dir.y[i] = y / std::max(eps, d);
    }
    return dir;
}
Matrix stack78(const Route &p, const Matrix &h, const V &y, double km) {
    const V &a = h[0];
    Matrix cols = pointFeatures(h, y);
    auto d = directions(p, 1.e-8);
    cols.push_back((d.len / (km * 1000 / (y.size() - 1)) - 1.) * 5.);
    for (double w : {1., 3., 9.})
        cols.push_back((hypotV(blur(d.x, w), blur(d.y, w)) - 1.) * 5.);
    V g = diff(y), r = diff(a);
    for (int j : {1, 5}) {
        V avg = mean4(h, j);
        for (const V *z : std::array<const V *, 5>{&avg, &h[j], &h[j + 1], &h[j + 2], &h[j + 3]}) {
            V t = diff(*z);
            append(cols, {absV(t) * .45, absV(t - r) * .5, absV(t - g) * .5});
        }
        double k = j == 1 ? 1.5 : 4.5;
        V x = edgeMean(h[j] - h[j + 1]) / k, v = edgeMean(h[j + 2] - h[j + 3]) / k;
        V along = x * d.x + v * d.y, cross = x * d.y - v * d.x;
        append(cols, {absV(along) * .5, absV(cross) * .5, absV(along - g) * .5});
    }
    V m = blur(a, 1.5), smoothY = blur(y, 4.);
    for (const V *z : std::array<const V *, 4>{&y, &a, &m, &smoothY}) {
        V t = diff(*z);
        append(cols,
               {absV(t) * .5, absV(t - r), absV(t - g), absV(t) / (absV(g) + .5), absV(t) / (absV(r) + .5)});
        for (double k : {.9, 4., 14.}) {
            V high = blur(absV(t), k), low = absV(blur(t, k));
            append(cols, {high * .5, high - low, low / (high + .2)});
        }
    }
    ensure(cols.size() == 177, "edge channels");
    for (int j = 81; j < 177; ++j)
        cols[j] = asinhV(cols[j]);
    return cols;
}
Matrix extras78(const Route &p, const V &h, const V &y, double km) {
    auto d = directions(p, 1.e-5);
    double step = km * 1000. / (y.size() - 1);
    V alt = edgeMean(h), dy = diff(y), da = diff(h);
    Matrix a{asinhV(alt / 500.), on(alt, [](double v) { return std::tanh((v - 1500.) / 450.); }),
             on(d.len, [&](double t) { return clip(t / step); })};
    V high = absV(dy - blur(dy, 2.));
    for (double k : {1., 4., 12., 40.}) {
        append(a, {hypotV(blur(d.x, k), blur(d.y, k)), asinhV(absV(blur(da, k))),
                   asinhV(blur(absV(da), k) - blur(absV(dy), k)), asinhV(blur(high, k)),
                   asinhV((alt - blur(alt, k)) / (k + .5))});
    }
    return a;
}
Matrix compressed78(const Matrix &cols, const Matrix &extra, bool rev) {
    int n = int(cols.front().size()), m = (n + 4) / 5;
    Matrix rows(m, V(200));
    for (int j = 0; j < 200; ++j) {
        const auto &x = j < 177 ? cols[j] : extra[j - 177];
        ensure(int(x.size()) == n, "compression length");
        for (int i = 0; i < m; ++i) {
            int end = std::min(n, 5 * i + 5);
            double sum = 0.;
            for (int k = 5 * i; k < end; ++k)
                sum += x[rev && j < 177 ? n - 1 - k : k];
            rows[i][j] = double(float(sum / (end - 5 * i)));
        }
    }
    return rows;
}
V hidden(const V &a, const double *w, const double *b, int size) {
    V layer(size);
    for (double x : a)
        for (int j = 0; j < size; ++j)
            layer[j] += x * (*w++);
    for (int k = 0; k < size; ++k) {
        double t = layer[k] + b[k];
        layer[k] = t / (1. + std::exp(-t));
    }
    return layer;
}
V lowerL(const V &y) {
    V slope = blur(absV(grad(blur(y, 10.))), 10.) * 50.;
    V v = y + fade(int(y.size()), 10.) * (blur(y, 5.) - y) / (1. + power4(slope / 45.));
    return tv(v) < tv(y) ? v : y;
}
V modifyL(const V &y, const V &x, const V &low, const V &high, const V &rate, double km, double factor) {
    int n = int(y.size()) - 1, k = std::max(1, int(std::nearbyint(km)));
    double width = double(n) / k;
    V z = y;
    for (int i = 0; i < k; ++i) {
        int a = int(std::nearbyint(i * width)), b = i + 1 == k ? n : int(std::nearbyint((i + 1) * width));
        if (b - a < 4)
            continue;
        double sum = 0.;
        for (int t = a; t < b; ++t)
            sum += rate[t / 5];
        double amount = ((b - a) * km / n * factor) * (sum / (b - a));
        if (std::abs(amount) < 1.e-9)
            continue;
        V xx = sliceV(x, a, b + 1);
        if (monotone(xx))
            continue;
        V yy = sliceV(y, a, b + 1);
        V target = yy + fade(b - a + 1, 3.) * (sliceV(amount > 0 ? low : high, a, b + 1) - yy);
        double bound = half(target), old = half(yy);
        double goal = amount > 0 ? std::max(bound, old - amount) : std::min({bound, half(xx), old - amount});
        if (std::abs(goal - old) < 1.e-8 || (old - goal) * amount < 0.)
            continue;
        if (goal != bound)
            target = reach(yy, target, 2. * goal);
        std::copy(target.begin(), target.end(), z.begin() + a);
    }
    return z;
}
} // namespace terrain
