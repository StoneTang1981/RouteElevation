// Research-only translation unit. Build on its own, never link it into the SDK.
#include "../src/elevation15.cpp"
#include <sstream>
#include <string>

#ifdef _WIN32
#define LAB extern "C" __declspec(dllexport)
#else
#define LAB extern "C" __attribute__((visibility("default")))
#endif

namespace {
using namespace elevation15;
using terrain::Matrix;
using terrain::V;
using Read = const std::int32_t *(*)(int, int);
using Models = std::vector<Model>;

template <class F> const char *checked(F run) {
    static thread_local std::string message;
    try {
        run();
        return nullptr;
    } catch (const std::exception &e) {
        message = e.what();
        return message.c_str();
    } catch (...) {
        return "unknown research error";
    }
}

Pixel raster(Read read) {
    return [=, tx = 999, ty = 999, tile = static_cast<const std::int32_t *>(nullptr)]
           (int x, int y) mutable -> double {
        int a = (x < 0 ? x - 3599 : x) / 3600;
        int b = (y < 0 ? y - 3599 : y) / 3600;
        if (a != tx || b != ty) {
            tile = read(a, b);
            tx = a;
            ty = b;
            if (!tile) throw MissingTerrain("missing tile");
        }
        return tile[(3599 - (y - b * 3600)) * 3600 + x - a * 3600];
    };
}

Route points(int n, const double *xy) {
    Route r;
    for (int i = 0; i < n; ++i) r.push_back({xy[2*i], xy[2*i+1]});
    validate(r);
    return r;
}

void totals(const V &y, double *out) {
    double change = (y.back() - y.front()) / 2;
    out[0] = terrain::half(y) + change;
    out[1] = terrain::half(y) - change;
}
} // namespace

LAB const char *lab_load(Models **out, int count, const char **bytes, const int *sizes) {
    return checked([&] {
        auto m = std::make_unique<Models>();
        for (int i = 0; i < count; ++i) {
            std::istringstream input(std::string(bytes[i], sizes[i]));
            m->push_back(Model::read(input));
        }
        *out = m.release();
    });
}
LAB void lab_free(Models *m) { delete m; }

// Match fromRoute's densification. Preserve the 10 m reference grid, including both endpoints.
LAB const char *lab_grid(int n, const double *xy, int capacity, double *out, int *count, double *meters) {
    return checked([&] {
        auto p = unwrap(points(n, xy));
        terrain::Route dense;
        double length = 0.;
        for (int i = 1; i < n; ++i) {
            const double prev = length;
            length += terrain::distance(p[i-1], p[i]);
            auto leg = length - prev;
            if (!(leg <= 500. && length <= 20000000.)) throw std::invalid_argument("gap or length");
            int pieces = std::max(1, int(std::ceil(leg / 10.)));
            for (int k = 0; k < pieces; ++k)
                dense.push_back(terrain::between(p[i-1], p[i], double(k) / pieces));
        }
        dense.push_back(p.back());
        auto d = terrain::arc(dense);
        *meters = d.back();
        if (*meters < 20.) throw std::invalid_argument("segment shorter than 20 m");
        int steps = 2 * int(std::nearbyint(*meters / 20.));
        *count = steps + 1;
        if (!capacity) return;
        if (capacity < *count) throw std::invalid_argument("grid size");
        for (int i = 0; i <= steps; ++i) {
            auto v = i == steps ? dense.back() : terrain::interpolate(dense, d, i * (*meters / steps));
            double lon = std::remainder(v.lon, 360.);
            guard(lon, v.lat);
            out[2*i] = lon;
            out[2*i+1] = v.lat;
        }
    });
}

LAB const char *lab_eval(int n, const double *xy, double meters, Read read,
                         const Models *models, double *out) {
    return checked([&] {
        auto segment = Segment::fromStations(points(n, xy), meters, raster(read));
        totals(segment.baseline(), out);
        for (const auto &model : *models) {
            auto result = segment.evaluate(model);
            out += 2;
            out[0] = result.ascent_m;
            out[1] = result.descent_m;
        }
    });
}

// Columns are the nine heights, raw 49 textures, preliminary profile and offset bounds.
LAB const char *lab_fields(int n, const double *xy, Read read, double *out) {
    return checked([&] {
        auto p = unwrap(points(n, xy));
        auto s = surface(p, false, raster(read), {});
        Matrix tex;
        terrain::texture78(s, tex);
        terrain::ensure(tex.size() == 163, "texture dimensions");
        const V &x = s.h[0];
        const auto y = n < 53 ? x : detail::finish(x, terrain::triangle(x, 5));
        for (int i = 0; i < n; ++i) {
            for (auto &col : s.h) *out++ = col[i];
            for (int k = 114; k < 163; ++k) *out++ = double(float(tex[k][i]));
            auto bounds = detail::offsetBounds(x, y, i);
            *out++ = y[i];
            *out++ = bounds.low;
            *out++ = bounds.high;
        }
    });
}

LAB const char *lab_local(int n, const double *xy, double meters, const double *fields,
                          const double *params, double *profile, double *out) {
    return checked([&] {
        auto p = unwrap(points(n, xy));
        Matrix h(9, V(n)), tex(49, V(n));
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < 9; ++j) h[j][i] = fields[i*61+j];
            for (int j = 0; j < 49; ++j) tex[j][i] = fields[i*61+9+j];
        }
        V weights(params, params + detail::parameterCount);
        auto y = detail::initialProfile(p, h, tex, detail::Parameters(weights));
        std::copy(y.begin(), y.end(), profile);
        auto a = terrain::stack78(p, h, y, meters / 1000.);
        auto b = terrain::extras78(p, h[0], y, meters / 1000.);
        for (auto &row : terrain::compressed78(a, b, false))
            out = std::copy(row.begin(), row.end(), out);
    });
}
