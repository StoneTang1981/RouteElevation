#include "elevation15.hpp"
#include <cstring>
#include <cstdint>
#include <limits>
#include <array>
#include <algorithm>
#include <cmath>
#include <numeric>
#include <utility>
#include <iterator>

// These private headers define out-of-line functions. Keep them private to this TU.
namespace {
#include "detail/local.hpp"
}
#include "detail/projection.hpp"
#include "detail/network.hpp"

namespace elevation15 {
namespace {
using terrain::ensure;
using terrain::half;
using terrain::Matrix;
using terrain::Surface;
using terrain::V;

void poll(const Stop &stop) {
    if (stop && stop())
        throw Cancelled();
}

std::uint32_t checksum(const unsigned char *b, size_t n) {
    std::uint32_t crc = 0xffffffffu;
    for (size_t i = 0; i < n; ++i) {
        crc ^= b[i];
        for (int k = 0; k < 8; ++k)
            crc = (crc >> 1) ^ ((crc & 1) ? 0xedb88320u : 0u);
    }
    return ~crc;
}

std::uint32_t u32(const unsigned char *b) {
    return b[0] | (std::uint32_t(b[1]) << 8) | (std::uint32_t(b[2]) << 16) | (std::uint32_t(b[3]) << 24);
}

void validate(const Route &route) {
    if (route.size() < 2 || route.size() > size_t(std::numeric_limits<int>::max() / 3))
        throw std::invalid_argument("segment point count");
    for (const auto pt : route)
        if (!std::isfinite(pt.lon) || !std::isfinite(pt.lat) || std::abs(pt.lon) > 180. ||
            std::abs(pt.lat) >= 89.999)
            throw std::invalid_argument("invalid coordinates");
}

// The research freeze keeps two protected regions closed, including kernel support.
void guard(double lon, double lat) {
    if ((lon > 3.35 && lon < 4.65 && lat > 46.45 && lat < 47.8) ||
        (lon > -.75 && lon < 1.2 && lat > 42.35 && lat < 43.65) || lat <= -90. || lat >= 90.)
        throw MissingTerrain("excluded location");
}

double sample(terrain::Point p, const Pixel &pixel) {
    guard(p.lon, p.lat);
    const double u = p.lon * 3600. - .5, v = p.lat * 3600. - .5;
    const int x = int(std::floor(u)), y = int(std::floor(v));
    double sum = 0.;
    for (int j = y; j <= y + 1; ++j)
        for (int i = x; i <= x + 1; ++i) {
            int a = (i + 648000) % 1296000;
            a += a < 0 ? 648000 : -648000;
            guard((a + .5) / 3600., (j + .5) / 3600.);
            const double w = (1. - std::abs(u - i)) * (1. - std::abs(v - j));
            if (w <= 1.e-10)
                continue;
            double h = pixel(a, j);
            if (!std::isfinite(h) || h < -500. || h > 9000.)
                throw MissingTerrain("missing AW3D30 support");
            sum += w * h;
        }
    return sum;
}

terrain::Point shifted(terrain::Point p, double dx, double dy) {
    return {p.lon + dx / (111195. * std::cos(p.lat * terrain::rad)), p.lat + dy / 111195.};
}

Surface surface(const terrain::Route &route, bool legacy, const Pixel &pixel, const Stop &stop) {
    Surface s(int(route.size()));
    const double spacing = legacy ? 30. : 14.;
    if (!legacy)
        s.h.resize(9);
    for (size_t i = 0; i < route.size(); ++i) {
        if ((i & 31u) == 0)
            poll(stop);
        auto center = legacy ? shifted(route[i], -3., 6.) : route[i];
        auto at = [&](double dx, double dy) { return sample(shifted(center, dx, dy), pixel); };
        s.h[0][i] = at(0., 0.);
        int j = 1;
        for (double r : {15., 45., 90.}) {
            if (!legacy && r == 90.)
                break;
            s.h[j++][i] = at(r, 0.);
            s.h[j++][i] = at(-r, 0.);
            s.h[j++][i] = at(0., r);
            s.h[j++][i] = at(0., -r);
        }
        for (int x = -4; x <= 4; ++x)
            for (int y = -4; y <= 4; ++y)
                s.raster[i][40 + x * 9 + y] = x == 0 && y == 0 ? s.h[0][i] : at(x * spacing, y * spacing);
    }
    return s;
}

terrain::Route unwrap(const Route &input) {
    validate(input);
    terrain::Route r;
    r.reserve(input.size());
    double offset = 0.;
    for (size_t i = 0; i < input.size(); ++i) {
        if (i) {
            const double change = input[i].lon - input[i - 1].lon;
            if (change > 180.)
                offset -= 360.;
            if (change < -180.)
                offset += 360.;
        }
        const double lon = input[i].lon + offset;
        if (std::abs(lon) > 720.)
            throw std::invalid_argument("longitude span");
        r.push_back({lon, input[i].lat});
    }
    return r;
}
} // namespace

Model Model::read(std::istream &input) {
    static_assert(sizeof(double) == 8 && std::numeric_limits<double>::is_iec559);
    constexpr size_t bytes = 20 + 8 * detail::parameterCount;
    input.seekg(0, std::ios::end);
    const auto size = input.tellg();
    const bool single = size == std::streamoff(bytes);
    ensure(single || size == std::streamoff(30 * bytes), "model bundle size");
    input.seekg(0);
    auto data = std::make_shared<Values>(single ? 1 : 30);
    std::vector<unsigned char> b(bytes);
    constexpr unsigned seeds[] = {4231, 4321, 4379};
    for (size_t r = 0; r < data->size(); ++r) {
        ensure(bool(input.read(reinterpret_cast<char *>(b.data()), bytes)), "model read");
        ensure(!std::memcmp(b.data(), single ? "E15C0001" : "E15B0001", 8) &&
                   u32(&b[8]) == (single ? 0xffffffffu : unsigned(r / 3)) && u32(&b[12]) == seeds[r % 3],
               "model identity");
        ensure(checksum(b.data(), bytes - 4) == u32(&b[bytes - 4]), "model checksum");
        V &row = (*data)[r];
        row.resize(detail::parameterCount);
        for (size_t i = 0; i < row.size(); ++i) {
            auto *ptr = &b[16 + 8 * i];
            std::uint64_t bits = u32(ptr) | (std::uint64_t(u32(ptr + 4)) << 32);
            std::memcpy(&row[i], &bits, 8);
            ensure(std::isfinite(row[i]), "model parameters");
        }
        (void)detail::Parameters(row);
    }
    return Model(std::move(data));
}

struct Segment::Data {
    terrain::Route p;
    double meters;
    V x, y;
    Matrix h, texture;
    bool protectedBranch;
};

Segment Segment::fromRoute(const Route &raw, const Pixel &pixel, const Stop &stop) {
    poll(stop);
    auto p = unwrap(raw);
    // Match the original GPX preprocessing, including the <=500 m leg guard.
    // Work in unwrapped longitudes so a short date-line crossing remains local.
    double length = 0.;
    terrain::Route dense;
    for (size_t i = 1; i < p.size(); ++i) {
        if ((i & 1023u) == 0)
            poll(stop);
        const double previous = length;
        length += terrain::distance(p[i - 1], p[i]);
        const double leg = length - previous;
        if (!std::isfinite(leg) || leg > 500.)
            throw std::invalid_argument("gap over 500 m");
        if (length > 20000000.)
            throw std::invalid_argument("segment too long");
        const int count = std::max(1, int(std::ceil(leg / 10.)));
        for (int j = 0; j < count; ++j)
            dense.push_back(terrain::between(p[i - 1], p[i], double(j) / count));
    }
    if (length <= 0.)
        throw std::invalid_argument("empty segment");
    dense.push_back(p.back());
    auto [sampled, meters] = terrain::grid(dense);
    Route stations;
    stations.reserve(sampled.size());
    for (auto pt : sampled) {
        if ((stations.size() & 1023u) == 0)
            poll(stop);
        stations.push_back({std::remainder(pt.lon, 360.), pt.lat});
    }
    return fromStations(stations, meters, pixel, stop);
}

Segment Segment::fromStations(const Route &stations, double meters, const Pixel &pixel, const Stop &stop) {
    poll(stop);
    if (!pixel)
        throw MissingTerrain("no raster provider");
    if (!std::isfinite(meters) || meters <= 0. || meters > 20000000. ||
        std::max(1., std::nearbyint(meters / 20.)) + 1. != double(stations.size()))
        throw std::invalid_argument("expected 20 m research grid");
    auto data = std::make_shared<Data>();
    data->p = unwrap(stations);
    data->meters = meters;
    const double km = meters / 1000.;
    {
        auto s = surface(data->p, true, pixel, stop);
        V risk;
        poll(stop);
        data->y = terrain::prior78(data->p, s, km, risk);
        data->x = std::move(s.h.front());
    }
    poll(stop);
    data->protectedBranch = km >= 30. || half(data->y) >= 1000.;
    if (!data->protectedBranch) {
        auto s = surface(data->p, false, pixel, stop);
        Matrix features;
        terrain::texture78(s, features);
        data->texture.assign(std::make_move_iterator(features.begin() + 114),
                             std::make_move_iterator(features.end()));
        data->h = std::move(s.h);
    }
    poll(stop);
    return Segment(std::move(data));
}

const std::vector<double> &Segment::baseline() const {
    return data_->y;
}

Profile Segment::evaluate(const Model &model, const Stop &stop) const {
    poll(stop);
    const auto &d = *data_;
    double goal = 0.;
    if (d.protectedBranch) {
        goal = detail::target322(d.y);
    } else {
        // The sampler, prior, nine heights and texture are shared. Each model
        // uses its own normalization. Project once, after the median.
        V requests;
        requests.reserve(model.count());
        for (const auto &weights : *model.values_) {
            poll(stop);
            double request =
                detail::target280B(d.p, d.h, d.texture, d.meters / 1000., detail::Parameters(weights));
            ensure(std::isfinite(request) && request >= 0., "invalid model result");
            requests.push_back(request);
        }
        goal = terrain::median(std::move(requests));
    }
    ensure(std::isfinite(goal) && goal >= 0., "invalid target");
    poll(stop);
    auto z = detail::project(d.x, d.y, goal);
    ensure(std::abs(d.x.front() - z.front()) < 1.e-6 && std::abs(d.x.back() - z.back()) < 1.e-6 &&
               half(z) <= half(d.x) + 1.e-6,
           "profile bounds");
    double up = 0., down = 0., length = 0.;
    const double step = d.meters / (z.size() - 1);
    for (size_t i = 1; i < z.size(); ++i) {
        double dz = z[i] - z[i - 1];
        up += std::max(0., dz);
        down += std::max(0., -dz);
        length += std::hypot(step, dz);
    }
    ensure(std::isfinite(length) && length >= d.meters - 1.e-6 &&
               std::abs(up - down - z.back() + z.front()) < 1.e-6,
           "profile totals");
    poll(stop);
    return {std::move(z), d.meters, up,
            down,         length,   d.protectedBranch ? Branch::multiscale322 : Branch::network280B,
            goal};
}
} // namespace elevation15
