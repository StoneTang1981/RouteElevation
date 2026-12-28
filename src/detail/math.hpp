// Native CPU geometry, constants and 1-D numerical kernels, v1.0.0.
#pragma once
#include "prior_weights.hpp"
#include <numeric>
#include <functional>
#include <limits>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <utility>
#include <vector>
namespace terrain {
using std::size_t;
constexpr double rad = 0.017453292519943295769;
struct Point {
    double lon, lat;
};
using Route = std::vector<Point>;
using Heights = std::vector<double>;
double distance(Point a, Point b) {
    const double dx = std::sin((b.lon * rad - a.lon * rad) * .5),
                 dy = std::sin((b.lat * rad - a.lat * rad) * .5);
    return 12742000. * std::asin(std::sqrt(std::clamp(
                           dy * dy + std::cos(a.lat * rad) * std::cos(b.lat * rad) * dx * dx, 0., 1.)));
}
Point between(Point a, Point b, double t) {
    return {a.lon + t * (b.lon - a.lon), a.lat + t * (b.lat - a.lat)};
}
std::vector<double> arc(const Route &xy) {
    if (xy.size() < 2)
        throw std::runtime_error("short segment");
    std::vector<double> d(xy.size(), 0.);
    for (size_t i = 1; i < xy.size(); ++i)
        d[i] = d[i - 1] + distance(xy[i - 1], xy[i]);
    if (!std::isfinite(d.back()) || d.back() <= 0)
        throw std::runtime_error("empty segment");
    return d;
}
Point interpolate(const Route &p, const Heights &d, double at) {
    if (at >= d.back())
        return p.back();
    if (at <= 0.)
        return p.front();
    auto i = static_cast<size_t>(std::upper_bound(d.begin(), d.end(), at) - d.begin());
    return between(p[i - 1], p[i], (at - d[i - 1]) / (d[i] - d[i - 1]));
}
std::pair<Route, double> grid(const Route &p) {
    auto d = arc(p);
    double length = d.back();
    size_t n = std::max<size_t>(1, static_cast<size_t>(std::nearbyint(length / 20.)));
    Route q(n + 1);
    double step = length / n;
    for (size_t i = 0; i <= n; ++i)
        q[i] = interpolate(p, d, i * step);
    q.back() = p.back();
    return {q, length};
}
double half(const Heights &y) {
    double sum = 0;
    for (size_t j = 1; j < y.size(); ++j)
        sum += std::abs(y[j] - y[j - 1]);
    return .5 * sum;
}
double silu(double x) {
    return x / (1 + std::exp(std::clamp(-x, -80., 80.)));
}

using V = Heights;
using Matrix = std::vector<V>; // series of channels, each with one value per station
constexpr double sq(double x) {
    return x * x;
}
double clip(double x, double lo = 0., double hi = 1.) {
    return std::min(hi, std::max(lo, x));
}
static void ensure(bool x, const char *message) {
    if (!x)
        throw std::runtime_error(message);
}
template <class F> V values(int n, F f) {
    V x(n);
    for (int i = 0; i < n; ++i)
        x[i] = f(i);
    return x;
}
template <class F> V on(const V &x, F f) {
    return values(int(x.size()), [&](int i) { return f(x[i]); });
}
template <class F> V both(const V &x, const V &y, F f) {
    ensure(x.size() == y.size(), "shape mismatch");
    return values(int(x.size()), [&](int i) { return f(x[i], y[i]); });
}
inline V operator+(const V &a, const V &b) {
    return both(a, b, [](double x, double y) { return x + y; });
}
inline V operator+(const V &a, double b) {
    return on(a, [&](double x) { return x + b; });
}
inline V operator+(double a, const V &b) {
    return on(b, [&](double y) { return a + y; });
}
inline V operator-(const V &a, const V &b) {
    return both(a, b, [](double x, double y) { return x - y; });
}
inline V operator-(const V &a, double b) {
    return on(a, [&](double x) { return x - b; });
}
inline V operator-(double a, const V &b) {
    return on(b, [&](double y) { return a - y; });
}
inline V operator*(const V &a, const V &b) {
    return both(a, b, [](double x, double y) { return x * y; });
}
inline V operator*(const V &a, double b) {
    return on(a, [&](double x) { return x * b; });
}
inline V operator*(double a, const V &b) {
    return on(b, [&](double y) { return a * y; });
}
inline V operator/(const V &a, const V &b) {
    return both(a, b, [](double x, double y) { return x / y; });
}
inline V operator/(const V &a, double b) {
    return on(a, [&](double x) { return x / b; });
}
inline V operator/(double a, const V &b) {
    return on(b, [&](double y) { return a / y; });
}
V absV(const V &v) {
    return on(v, [](double t) { return std::abs(t); });
}
V hypotV(const V &v, const V &w) {
    return both(v, w, [](double a, double b) { return std::hypot(a, b); });
}
V square(const V &v) {
    return on(v, sq);
}
V power4(const V &v) {
    return on(v, [](double t) { return sq(sq(t)); });
}
V asinhV(const V &v) {
    return on(v, [](double t) { return std::asinh(t); });
}
V single(const V &v) {
    return on(v, [](double t) { return double(float(t)); });
}
V reverse(const V &v) {
    return V(v.rbegin(), v.rend());
}
V sliceV(const V &v, int a, int b) {
    return V(v.begin() + a, v.begin() + b);
}
V edgeMean(const V &v) {
    return values(int(v.size()) - 1, [&](int i) { return (v[i] + v[i + 1]) * .5; });
}
V diff(const V &v) {
    return values(int(v.size()) - 1, [&](int i) { return v[i + 1] - v[i]; });
}
V grad(const V &v) {
    int n = int(v.size());
    ensure(n >= 2, "short gradient");
    return values(n, [&](int i) {
        return i == 0 ? v[1] - v[0] : i == n - 1 ? v[n - 1] - v[n - 2] : .5 * (v[i + 1] - v[i - 1]);
    });
}
V fade(int n, double width) {
    return values(n, [&](int i) { return std::min(1., std::min(i, n - 1 - i) / width); });
}
V lerp(int n, double a, double b) {
    double w = (b - a) / (n - 1);
    return values(n, [&](int i) { return i == n - 1 ? b : a + i * w; });
}
double mean(const V &v) {
    return std::accumulate(v.begin(), v.end(), 0.) / v.size();
}
double median(V v) {
    std::sort(v.begin(), v.end());
    return .5 * (v[v.size() / 2] + v[(v.size() - 1) / 2]);
}
bool monotone(const V &v) {
    return std::is_sorted(v.begin(), v.end()) || std::is_sorted(v.rbegin(), v.rend());
}
double tv(const V &y) {
    return 2. * half(y);
}
V centerEnds(const V &v, int width) {
    int n = int(v.size());
    return v - lerp(n, median(sliceV(v, 0, width)), median(sliceV(v, n - width, n)));
}
// SciPy's reflect mode repeats the edge pixel. Triangular smoothing uses
// NumPy's odd reflection about the edge value, which is a different boundary.
V blur(const V &y, double sigma) {
    int n = int(y.size()), r = int(4 * sigma + .5);
    V w = values(r + 1, [&](int i) { return std::exp((-.5 / (sigma * sigma)) * i * i); });
    double sum = w[0];
    for (int i = 1; i <= r; ++i)
        sum += 2. * w[i];
    for (auto &t : w)
        t /= sum;
    V p(n + 2 * r);
    std::copy(y.begin(), y.end(), p.begin() + r);
    for (int i = 0; i < r; ++i) {
        int k = i % (2 * n);
        if (k >= n)
            k = 2 * n - 1 - k;
        p[r - 1 - i] = y[k];
        p[r + n + i] = y[n - 1 - k];
    }
    V out(n);
    for (int i = 0; i < n; ++i)
        out[i] = w[0] * p[r + i];
    for (int k = r; k > 0; --k)
        for (int i = 0; i < n; ++i)
            out[i] += w[k] * (p[r + i - k] + p[r + i + k]);
    return out;
}
double odd(const V &y, int i) {
    int n = int(y.size());
    return i < 0 ? 2 * y[0] - y[-i] : i >= n ? 2 * y.back() - y[2 * n - 2 - i] : y[i];
}
V triangle(const V &y, int width) {
    int n = int(y.size());
    if (n < width)
        return y;
    int r = width / 2;
    V z(n);
    for (int i = 1; i < n - 1; ++i) {
        double t = 0.;
        for (int k = -r; k <= r; ++k)
            t += odd(y, i + k) * (r + 1 - std::abs(k));
        z[i] = t / sq(r + 1.);
    }
    z.front() = y.front();
    z.back() = y.back();
    return z;
}
V edges(const V &y) {
    V a = absV(diff(y));
    int n = int(y.size());
    return values(n, [&](int i) { return .5 * (a[std::max(0, i - 1)] + a[std::min(n - 2, i)]); });
}
V diffuse(V a, V t) {
    int n = int(a.size());
    if (n < 3)
        return a;
    t = t * .5;
    t.front() = t.back() = 0.;
    // Two implicit diffusion passes with Dirichlet ends. The diagonally
    // dominant system needs no pivoting and reuses its triangular factors.
    V pivot(n), lower(n);
    pivot[0] = 1.;
    for (int i = 1; i < n; ++i) {
        lower[i] = -t[i] / pivot[i - 1];
        pivot[i] = 1 + 2 * t[i] + lower[i] * t[i - 1];
    }
    for (int j = 0; j < 2; ++j) {
        for (int i = 1; i < n; ++i)
            a[i] -= lower[i] * a[i - 1];
        for (int i = n - 2; i >= 0; --i)
            a[i] = (a[i] + t[i] * a[i + 1]) / pivot[i];
    }
    return a;
}
// Total variation is convex along a line segment. A sign-changing bracket
// suffices, even when the target lies on an initially descending branch.
V reach(const V &a, const V &b, double target) {
    double fa = tv(a) - target, fb = tv(b) - target;
    if (std::abs(fa) < 1.e-10)
        return a;
    if (std::abs(fb) < 1.e-10)
        return b;
    ensure(fa * fb <= 0, "unbracketed variation");
    V d = b - a;
    double lo = 0., hi = 1.;
    for (int k = 0; k < 53; ++k) {
        double t = .5 * (lo + hi);
        double s = 0., last = a[0] + t * d[0];
        for (size_t i = 1; i < a.size(); ++i) {
            double v = a[i] + t * d[i];
            s += std::abs(last - v);
            last = v;
        }
        if ((s > target) == (fa > 0))
            lo = t;
        else
            hi = t;
    }
    V z = a + d * (.5 * (lo + hi));
    ensure(std::abs(tv(z) - target) < 1.e-6, "unreachable variation");
    return z;
}
V restore(const V &raw, V z, double target) {
    double err = tv(z) - target;
    if (std::abs(err) < 1.e-8)
        return z;
    int n = int(z.size());
    V q = blur(z, 6.);
    q = q + lerp(n, z[0] - q[0], z.back() - q.back());
    if (err < 0)
        q = 2 * z - q;
    if (std::abs(tv(q) - target) < 1.e-8)
        return q;
    if ((tv(q) - target) * err > 0) {
        z = std::move(q);
        q = err > 0 ? lerp(n, raw[0], raw.back()) : raw;
    }
    if (std::abs(tv(q) - target) < 1.e-8)
        return q;
    return reach(z, q, target);
}
V baseline(const V &raw, double km) {
    int n = int(raw.size());
    V t9 = triangle(raw, 9), t21 = triangle(raw, 21);
    double d = tv(t9) / (2 * km), u = n < 21 ? 0. : clip((30. - d) / 25.);
    double broad = u * u * (3. - 2. * u), fine = n < 21 ? 0. : .35 * clip((d - 30.) / 15.);
    double goal = fine * tv(triangle(raw, 7)) + (1 - fine - broad) * tv(t9) + broad * tv(t21);
    goal = std::max(goal, std::abs(raw.back() - raw.front()));
    V s = blur(5 * edges(triangle(raw, 11)), 6.);
    V flat = 1. / (1. + power4(s / 3.)), steep = 1. / (1. + power4(s / 8.));
    V rates = 4. * flat + (1. - flat) * (.5 * (1. - steep));
    V y = .5 * t9 + .5 * diffuse(triangle(raw, 3), rates);
    if (std::abs(tv(y) - goal) < 1.e-8)
        return y;
    V v;
    if (tv(y) > goal)
        v = tv(t21) > goal ? lerp(n, raw[0], raw.back()) : t21;
    else {
        v = triangle(raw, 5);
        if (tv(v) < goal)
            v = raw;
    }
    if (std::abs(tv(v) - goal) < 1.e-8)
        return v;
    return reach(y, v, goal);
}
std::pair<V, V> tangent(const Route &p, double eps) {
    int n = int(p.size());
    V a = grad(values(n, [&](int i) { return p[i].lon; })),
      b = grad(values(n, [&](int i) { return p[i].lat; }));
    for (int i = 0; i < n; ++i) {
        a[i] *= std::cos(rad * p[i].lat);
        a[i] *= 111195.;
        b[i] *= 111195.;
        double w = std::max(eps, std::hypot(a[i], b[i]));
        a[i] /= w;
        b[i] /= w;
    }
    return {a, b};
}
void append(Matrix &m, std::initializer_list<V> cols) {
    m.insert(m.end(), cols);
}
void blurAdd(Matrix &m, double w, std::initializer_list<V> cols) {
    for (auto &a : cols)
        m.push_back(blur(a, w));
}
} // namespace terrain
