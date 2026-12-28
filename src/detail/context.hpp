#pragma once
#include "math.hpp"
namespace terrain {
using Patch = std::array<double, 81>;
struct Surface {
    Matrix h;
    std::vector<Patch> raster;
    explicit Surface(int n) : h(13, V(n)), raster(n) {}
};
template <int N> struct Stats {
    double avg = 0, sd = 0, hi = 0, lo = 0, m3 = 0, ma = 0;
    explicit Stats(const std::array<double, N> &a) {
        hi = lo = a.front();
        for (auto x : a) {
            avg += x;
            ma += std::abs(x);
            hi = std::max(x, hi);
            lo = std::min(x, lo);
        }
        ma /= N;
        avg /= N;
        for (auto x : a) {
            double d = x - avg;
            sd += d * d;
            m3 += d * d * d;
        }
        sd = std::sqrt(sd / N);
        m3 /= N * (1. + sd) * (1. + sd) * (1. + sd);
    }
};
V mean4(const Matrix &h, int j) {
    return .25 * (h[j] + h[j + 1] + h[j + 2] + h[j + 3]);
}
// Retain separate near and far profiles even where the raster windows overlap.
Matrix first42(const Matrix &h) {
    const V &y = h[0];
    V x = (h[1] - h[2]) * .5, v = (h[3] - h[4]) * .5, r = mean4(h, 1) - y;
    V g = hypotV(x, v), s = absV(grad(y));
    Matrix f{x, v, g, r, s, blur(y, 2) - y, blur(y, 5) - y};
    for (double j : {2., 8.})
        blurAdd(f, j, {x, v, g, r, s, absV(r), absV(y - blur(y, 1.3))});
    blurAdd(f, 24, {g, absV(r), s});
    for (int j : {5, 9}) {
        V a = h[j] - y, b = h[j + 1] - y, c = h[j + 2] - y, d = h[j + 3] - y;
        V z = hypotV(a - b, c - d) * .5, w = (a + b + c + d) * .25, t = absV(a + b - c - d);
        append(f, {a - b, c - d, w, z, t});
        blurAdd(f, 5, {w, z, absV(w), t});
    }
    ensure(f.size() == 42, "core input");
    return f;
}
void geometry78(const Surface &s, Matrix &f) {
    const auto &h = s.h;
    const V &y = h.front();
    V x = h[1] - h[2], v = h[3] - h[4], gradY = grad(y), curv = grad(gradY), r = blur(y, 1.05) - y;
    V rough = hypotV(x, v) - 1.5 * absV(gradY);
    append(f, {curv, r, absV(r), absV(curv), absV(x) + absV(v), rough,
               on(y, [](double a) { return std::min(a, 3200.); })});
    int n = int(y.size());
    for (int j : {1, 5, 9}) {
        size_t start = f.size();
        f.resize(start + 5, V(n));
        for (int i = 0; i < n; ++i) {
            std::array<double, 4> a{};
            for (int k = 0; k < 4; ++k)
                a[k] = h[j + k][i] - y[i];
            Stats<4> t(a);
            f[start][i] = t.lo;
            f[start + 1][i] = t.hi;
            f[start + 2][i] = t.ma;
            f[start + 3][i] =
                .25 * (std::min(a[0], 0.) + std::min(a[1], 0.) + std::min(a[2], 0.) + std::min(a[3], 0.));
            f[start + 4][i] = t.sd;
        }
    }
    for (double j : {3., 15.})
        blurAdd(f, j,
                {absV(curv), absV(r), rough, absV(x - blur(x, 2)), absV(v - blur(v, 2)), absV(y - blur(y, 5)),
                 absV(grad(blur(y, 3)))});
    ensure(f.size() == 78, "shape channels");
}
// 5 by 5 center, in the same east-major order used by the frozen model.
void patch78(const Surface &s, Matrix &f) {
    int n = int(s.raster.size());
    f.resize(114, V(n));
    for (int i = 0; i < n; ++i) {
        const auto &a = s.raster[i];
        std::array<double, 25> v{}, u{};
        double ax = 0., ay = 0.;
        for (int j = 0; j < 25; ++j) {
            int x = j / 5 - 2, y = j % 5 - 2;
            v[j] = a[40 + 9 * x + y] - a[40];
            ax += x * v[j];
            ay += y * v[j];
        }
        ax /= 50.;
        ay /= 50.;
        std::array<double, 20> dx{}, dy{};
        std::array<double, 30> r{};
        for (int j = 0; j < 25; ++j)
            u[j] = v[j] - (j / 5 - 2) * ax - (j % 5 - 2) * ay;
        for (int j = 0; j < 20; ++j) {
            int k = j / 4 * 5 + j % 4;
            dx[j] = v[j + 5] - v[j];
            dy[j] = v[k + 1] - v[k];
        }
        for (int j = 0; j < 15; ++j) {
            int k = j / 3 * 4 + j % 3;
            r[j] = dx[j + 5] - dx[j];
            r[j + 15] = dy[k + 1] - dy[k];
        }
        Stats<25> q(u);
        Stats<30> t(r);
        int row = 78;
        for (auto x : {q.lo, q.hi, q.avg, q.sd, q.ma, t.ma, t.sd, std::max(t.hi, -t.lo), std::hypot(ax, ay),
                       Stats<20>(dx).sd, Stats<20>(dy).sd})
            f[row++][i] = x;
        row += 9;
        for (int k : {1, 3, 5, 6, 7, 8, 9, 11, 13, 15, 16, 17, 18, 19, 21, 23})
            f[row++][i] = u[k];
    }
    for (int j = 0; j < 9; ++j)
        f[89 + j] = blur(f[78 + j], 6.);
}
// Quadratic least-squares residual, Laplacian, and shape statistics on
// the full 9 by 9 grid. The fixed pseudoinverse is exported as constants.
void texture78(const Surface &s, Matrix &f) {
    int n = int(s.raster.size());
    f.resize(163, V(n));
    V signedW(n);
    for (int i = 0; i < n; ++i) {
        const Patch &a = s.raster[i];
        Patch plane{}, res{};
        std::array<double, 6> c{};
        for (int k = 0; k < 6; ++k)
            for (int j = 0; j < 81; ++j)
                c[k] += params78::reg[k * 81 + j] * (a[j] - a[40]);
        double pos = 0., neg = 0.;
        for (int j = 0; j < 81; ++j) {
            int x = j / 9 - 4, y = j % 9 - 4;
            plane[j] = a[j] - a[40] - (c[1] * x + c[2] * y);
            res[j] = a[j] - a[40] - (c[0] + c[1] * x + c[2] * y + c[3] * x * y + c[4] * x * x + c[5] * y * y);
            pos += (res[j] > 2.);
            neg += (res[j] < -2.);
        }
        std::array<double, 49> lap{}, mag{};
        double center = 0.;
        for (int j = 0; j < 49; ++j) {
            int x = j / 7 + 1, y = j % 7 + 1, k = x * 9 + y;
            lap[j] = (plane[k + 9] - plane[k]) - (plane[k] - plane[k - 9]) +
                     ((plane[k + 1] - plane[k]) - (plane[k] - plane[k - 1]));
            mag[j] = std::abs(lap[j]);
            if (x >= 3 && x <= 5 && y >= 3 && y <= 5)
                center += mag[j];
        }
        Stats<81> t(res), p(plane);
        Stats<49> a1(lap), a2(mag);
        double amp = std::hypot(c[1], c[2]), curv = std::hypot(c[4] - c[5], c[3]), w = c[4] + c[5];
        int row = 114;
        for (auto v : {c[0], amp, w, curv, c[1], c[2], std::abs(w), p.avg, p.sd})
            f[row++][i] = v;
        auto add = [&](const auto &b) {
            for (auto x : {b.sd, b.hi, b.lo, b.m3})
                f[row++][i] = x;
        };
        add(t);
        add(p);
        add(a1);
        add(a2);
        for (auto x : {a2.avg, center / 9., a2.avg / (1. + amp), res[40] / (1. + t.sd), pos / 81., neg / 81.})
            f[row++][i] = x;
        ensure(row == 145, "texture channels");
    }
    int next = 145;
    for (double width : {3., 14.}) {
        for (int k : {0, 2, 1, 3, 6, 9, 25, 21})
            f[next++] = blur(f[114 + k], width);
        f[next++] = blur(absV(f[114]), width);
    }
    ensure(next == 163, "wide channels");
}
template <size_t N> V regression(const Matrix &f, const params78::Tanh (&bundle)[N], double limit = 5.) {
    int n = int(f.front().size());
    V total(n), z(n);
    double v[22];
    for (const auto &net : bundle) {
        ensure(net.ni == int(f.size()) && net.no <= 22, "network shape");
        for (int i = 0; i < n; ++i) {
            std::fill(v, v + net.no, 0.);
            for (int j = 0; j < net.ni; ++j) {
                double x = clip((f[j][i] - net.mu[j]) / net.sd[j], -limit, limit);
                const double *row = net.w + j * net.no;
                for (int k = 0; k < net.no; ++k)
                    v[k] += x * row[k];
            }
            double b = 0.;
            for (int k = 0; k < net.no; ++k)
                b += std::tanh(v[k] + net.w[net.ni * net.no + k]) * net.v[k];
            z[i] = b;
        }
        total = total + (net.blur > 0. ? blur(z, net.blur) : z);
    }
    return total / double(N);
}
} // namespace terrain
