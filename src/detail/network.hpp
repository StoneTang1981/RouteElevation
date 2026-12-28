// 280B CPU inference. The on-disk order is input-major, with biases after weights.
#pragma once
namespace elevation15::detail {
using namespace terrain;
constexpr size_t parameterCount = 16749;
struct Layer {
    const double *w, *b;
    Layer(const double *&p, int ni, int no) : w(p), b(p + ni * no) { p = b + no; }

    template <size_t In> std::array<double, 20> encode(const std::array<double, In> &in) const {
        std::array<double, 20> out{};
        const double *weight = w;
        for (double x : in)
            for (double &v : out)
                v += x * *weight++;
        for (int k = 0; k < 20; ++k)
            out[k] = silu(out[k] + b[k]);
        return out;
    }
};
struct Parameters {
    const double *textureMean, *textureSd, *mean, *sd;
    std::vector<Layer> first, second;
    explicit Parameters(const V &data) {
        ensure(data.size() == parameterCount, "wrong parameter count");
        const auto *p = data.data();
        textureMean = p;
        p += 49;
        textureSd = p;
        p += 49;
        first.emplace_back(p, 65, 20);
        for (int i = 0; i < 5; ++i)
            first.emplace_back(p, 60, 20);
        first.emplace_back(p, 20, 1);
        mean = p;
        p += 200;
        sd = p;
        p += 200;
        second.emplace_back(p, 200, 32);
        second.emplace_back(p, 96, 24);
        second.emplace_back(p, 24, 2);
        ensure(p == data.data() + data.size(), "model layout");
        for (int j = 0; j < 49; ++j)
            ensure(textureSd[j] > 0., "texture scale");
        for (int j = 0; j < 200; ++j)
            ensure(sd[j] >= .07, "local scale");
    }
};

V initialProfile(const terrain::Route &p, const Matrix &h, const Matrix &texture, const Parameters &weights) {
    const V &x = h[0];
    const int n = int(x.size());
    if (n < 52 || monotone(x))
        return x;
    V y = n < 53 ? x : finish(x, triangle(x, 5));
    using Row = std::array<double, 20>;
    std::vector<Row> current(n), next(n);
    for (int i = 0; i < n; ++i) {
        std::array<double, 65> a{};
        const auto l = p[std::max(0, i - 3)], r = p[std::min(n - 1, i + 3)];
        double dx = (r.lon - l.lon) * std::cos(rad * p[i].lat), dy = r.lat - l.lat;
        double length = std::max(1.e-10, std::sqrt(dx * dx + dy * dy));
        a[0] = std::asinh(x[i] / 1000.);
        for (int j = 1; j < 9; ++j)
            a[j] = std::asinh((h[j][i] - x[i]) / (j <= 4 ? 4. : 10.));
        a[9] = std::asinh((x[std::max(0, i - 1)] - x[i]) / 3.);
        a[10] = std::asinh((x[std::min(n - 1, i + 1)] - x[i]) / 3.);
        a[11] = dx / length;
        a[12] = dy / length;
        a[13] = std::asinh((y[i] - x[i]) / 3.);
        a[14] = std::asinh((y[std::max(0, i - 1)] - y[i]) / 3.);
        a[15] = std::asinh((y[std::min(n - 1, i + 1)] - y[i]) / 3.);
        // Both round trips through binary32 are part of the frozen input format.
        for (int j = 0; j < 49; ++j) {
            const double v = double(float(texture[j][i]));
            a[16 + j] = clip((v - weights.textureMean[j]) / weights.textureSd[j], -5., 5.) / std::sqrt(3.);
        }
        for (auto &v : a)
            v = double(float(v));
        auto b = a;
        std::swap(b[9], b[10]);
        std::swap(b[14], b[15]);
        b[11] *= -1.;
        b[12] *= -1.;
        auto f = weights.first[0].encode(a), g = weights.first[0].encode(b);
        for (int k = 0; k < 20; ++k)
            current[i][k] = .5 * (f[k] + g[k]);
    }
    // Each direction has its own activation. Fuse only after the residual update.
    for (int layer = 0; layer < 5; ++layer) {
        const int d = 1 << layer;
        for (int i = 0; i < n; ++i) {
            std::array<double, 60> input{};
            const Row &left = current[i < d ? i : i - d];
            const Row &right = current[i + d >= n ? i : i + d];
            std::copy(left.begin(), left.end(), input.begin());
            std::copy(current[i].begin(), current[i].end(), input.begin() + 20);
            std::copy(right.begin(), right.end(), input.begin() + 40);
            auto f = weights.first[layer + 1].encode(input);
            std::swap_ranges(input.begin(), input.begin() + 20, input.begin() + 40);
            auto g = weights.first[layer + 1].encode(input);
            for (int k = 0; k < 20; ++k) {
                double z = current[i][k];
                next[i][k] = .5 * ((z + .7 * f[k]) + (z + .7 * g[k]));
            }
        }
        current.swap(next);
    }
    const auto &out = weights.first.back();
    for (int i = 0; i < n; ++i) {
        const double v = std::inner_product(current[i].begin(), current[i].end(), out.w, 0.) + out.b[0];
        auto r = offsetBounds(x, y, i);
        double fade = clip(std::min(i, n - 1 - i) / 3.);
        y[i] += clip(8. * std::tanh(.25 * v) * fade, r.low, r.high);
    }
    return finish(x, std::move(y));
}

V localRates(Matrix rows, const Parameters &m) {
    const int n = int(rows.size());
    const auto &net = m.second;
    Matrix sum(n + 1, V(32));
    for (int i = 0; i < n; ++i) {
        auto &a = rows[i];
        for (int k = 0; k < 200; ++k)
            a[k] = clip((a[k] - m.mean[k]) / m.sd[k], -5., 5.);
        a = hidden(a, net[0].w, net[0].b, 32);
        sum[i + 1] = sum[i] + a;
    }
    V rates(n);
    for (int i = 0; i < n; ++i) {
        auto &a = rows[i];
        for (int radius : {4, 16}) {
            int l = std::max(0, i - radius), r = std::min(n, i + radius + 1);
            for (int k = 0; k < 32; ++k)
                a.push_back((sum[r][k] - sum[l][k]) / (r - l));
        }
        auto z = hidden(a, net[1].w, net[1].b, 24);
        double v = 0.;
        for (int k = 0; k < 24; ++k)
            v += z[k] * net[2].w[2 * k];
        rates[i] = 10. * (v + net[2].b[0]);
    }
    return rates;
}

double target280B(const terrain::Route &p, const Matrix &h, const Matrix &texture, double km,
                  const Parameters &params) {
    const V &x = h.front();
    if (x.size() < 52 || monotone(x))
        return half(x);
    const V y = initialProfile(p, h, texture, params);
    Matrix cols = stack78(p, h, y, km);
    V low = lowerL(y), high = 2. * y - blur(y, 3.);
    const double factor = 1. / (1. + std::pow(half(y) / km / 65., 8)) / (1. + std::pow(km / 80., 8));
    auto forward = localRates(compressed78(cols, extras78(p, x, y, km), false), params);
    V left = modifyL(y, x, low, high, forward, km, factor);
    V ry = reverse(y), rx = reverse(x);
    terrain::Route rp(p.rbegin(), p.rend());
    auto backward = localRates(compressed78(cols, extras78(rp, rx, ry, km), true), params);
    V right = modifyL(ry, rx, reverse(low), reverse(high), backward, km, factor);
    const double corrected = half(.5 * (left + reverse(right)));
    return corrected > half(x) + 1.e-6 ? half(y) : corrected;
}
} // namespace elevation15::detail
