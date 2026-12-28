#define RE_BUILD
#include "route_elevation.h"
#include "elevation15.hpp"
#include <algorithm>
#include <sstream>

#ifdef __EMSCRIPTEN__
extern "C" __attribute__((import_module("env"), import_name("re_sample")))
double re_sample(int32_t, int32_t, void *);
#endif

using namespace elevation15;
uint32_t re_abi() { return 1; }

void *re_load(const uint8_t *weights, uint32_t bytes) {
    if (!weights || (bytes != 134012 && bytes != 4020360))
        return nullptr;
    try {
        std::istringstream stream(std::string(reinterpret_cast<const char *>(weights), bytes),
                                  std::ios::in | std::ios::binary);
        return new Model(Model::read(stream));
    } catch (...) {
        return nullptr;
    }
}

void re_release(void *model) { delete static_cast<Model *>(model); }

int32_t re_run(const void *model, const double *lon_lat, uint32_t points,
               re_sample_fn sample, void *context, double *stats,
               double *heights, uint32_t capacity) {
    if (!model || !lon_lat || points < 2 || points > 1000000 || !stats ||
        (!heights && capacity))
        return -1;
#ifdef __EMSCRIPTEN__
    if (sample) return -1;
    sample = re_sample;
#else
    if (!sample) return -1;
#endif
    try {
        Route r;
        r.reserve(points);
        for (uint32_t i = 0; i < points; ++i)
            r.push_back({lon_lat[2 * i], lon_lat[2 * i + 1]});
        auto profile = Segment::fromRoute(r, [=](int x, int y) {
            return sample(x, y, context);
        }).evaluate(*static_cast<const Model *>(model));
        const auto n = profile.heights.size();
        stats[0] = profile.horizontal_m;
        stats[1] = profile.ascent_m;
        stats[2] = profile.descent_m;
        stats[3] = profile.distance3d_m;
        stats[4] = profile.branch == Branch::network280B ? 1 : 0;
        stats[5] = static_cast<double>(n);
        if (capacity < n) return -4;
        std::copy(profile.heights.begin(), profile.heights.end(), heights);
        return static_cast<int32_t>(n);
    } catch (const MissingTerrain &) {
        return -2;
    } catch (const std::invalid_argument &) {
        return -1;
    } catch (...) {
        return -3;
    }
}
