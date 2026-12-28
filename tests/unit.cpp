#include "elevation15.hpp"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iterator>
#include <limits>
#include <sstream>
#include <string>

using namespace elevation15;
namespace {
int checks = 0;
void expect(bool ok, const char *what) {
    if (!ok)
        throw std::runtime_error(what);
    ++checks;
}
template <class Error, class F> void reject(F f, const char *label) {
    try {
        f();
    } catch (const Error &) {
        ++checks;
        return;
    }
    throw std::runtime_error(label);
}
Route line(double meters) {
    const int n = std::max(1, int(std::nearbyint(meters / 20.)));
    Route p;
    for (int i = 0; i <= n; ++i)
        p.push_back({10. + i * meters / (n * 111195.), 0.});
    return p;
}
void tests() {
    std::ifstream input("324C.e15", std::ios::binary);
    std::ifstream pack("324B.e15", std::ios::binary);
    auto ensemble = Model::read(pack);
    expect(ensemble.count() == 30, "30-model bundle");
    auto model = Model::read(input);
    expect(model.count() == 1, "single refit");
    pack.seekg(0);
    std::string contents{std::istreambuf_iterator<char>(pack), {}};
    std::istringstream half(contents.substr(0, contents.size() / 30));
    reject<std::runtime_error>([&] { Model::read(half); }, "B as C");
    contents[contents.size() - 6] ^= 17;
    std::istringstream faulty(contents);
    reject<std::runtime_error>([&] { Model::read(faulty); }, "last model checksum");
    std::istringstream shortFile("E15B");
    reject<std::runtime_error>([&] { Model::read(shortFile); }, "short bundle");
    input.seekg(0);
    std::string blob{std::istreambuf_iterator<char>(input), {}};
    blob.at(100) ^= 1;
    std::istringstream corrupt(blob);
    reject<std::runtime_error>([&] { Model::read(corrupt); }, "corrupt model");
    const Pixel flat = [](int, int) { return 128.; };
    auto run = [&](double meters, const Pixel &pixel) {
        return Segment::fromStations(line(meters), meters, pixel).evaluate(model);
    };
    const auto shortLeg = run(20., flat);
    expect(shortLeg.heights.size() == 2 && shortLeg.ascent_m < 1.e-8 && shortLeg.descent_m < 1.e-8 &&
               std::abs(shortLeg.distance3d_m - 20.) < 1.e-8,
           "short leg");
    expect(run(29999., flat).branch == Branch::network280B, "length below");
    auto border = Segment::fromStations(line(30000.), 30000., flat);
    auto single = border.evaluate(model), multi = border.evaluate(ensemble);
    expect(single.branch == Branch::multiscale322 && multi.heights == single.heights, "length exact");
    expect(run(30001., flat).branch == Branch::multiscale322, "length above");
    // Force exactly 2*V of net ascent on a two-point segment.
    for (double rise : {1998., 2000., 2002.}) {
        Route p{{(36000.5 / 3600.) + 3. / 111195., 0.}, {(36004.5 / 3600.) + 3. / 111195., 0.}};
        auto v =
            Segment::fromStations(p, 20., [&](int x, int) { return x > 36002 ? rise : 0.; }).evaluate(model);
        expect(std::abs(v.ascent_m - rise) < 1.e-8 && v.descent_m == 0., "monotone");
        expect((v.branch == Branch::multiscale322) == (rise >= 2000.), "variation threshold");
    }
    bool east = false, west = false;
    auto seam = Segment::fromRoute({{179.999, 0.}, {-179.999, 0.}}, [&](int x, int) {
                    east |= x > 647900;
                    west |= x < -647900;
                    return 85.;
                }).evaluate(model);
    expect(east && west && seam.horizontal_m > 222. && seam.horizontal_m < 223., "date line");
    const Route track{{10., 0.}, {10.001, 0.}, {10.001, 0.}, {10.002, 0.}};
    auto basic = Segment::fromRoute(track, flat);
    expect(basic.baseline().size() == 12, "repeated point");
    reject<MissingTerrain>([&] { Segment::fromRoute(track, {}); }, "no provider");
    reject<MissingTerrain>([&] { Segment::fromRoute(track, [](int, int) { return -32768.; }); }, "sentinel");
    reject<MissingTerrain>(
        [&] {
            Segment::fromRoute(
                track, [](int x, int) { return x < 36000 ? std::numeric_limits<double>::quiet_NaN() : 1.; });
        },
        "missing neighbor");
    reject<MissingTerrain>([&] { Segment::fromRoute({{4., 47.}, {4.001, 47.}}, flat); }, "reserved");
    reject<std::invalid_argument>([&] { Segment::fromRoute({{1., 0.}, {1., 0.}}, flat); }, "empty");
    reject<std::invalid_argument>([&] { Segment::fromRoute({{0., 0.}, {.5, 0.}}, flat); }, "gap");
    reject<std::invalid_argument>([&] { Segment::fromRoute({{1., NAN}, {1., 0.}}, flat); },
                                  "invalid latitude");
    reject<std::invalid_argument>([&] { Segment::fromStations(track, 20., flat); }, "bad grid");
    int reads = 0;
    reject<Cancelled>(
        [&] {
            Segment::fromRoute(
                track,
                [&](int, int) {
                    ++reads;
                    return 10.;
                },
                [] { return true; });
        },
        "cancel before read");
    expect(reads == 0, "read after cancellation");
    reject<Cancelled>(
        [&] {
            Segment::fromRoute(
                line(5000.),
                [&](int, int) {
                    ++reads;
                    return 10.;
                },
                [&] { return reads > 0; });
        },
        "cancel during read");
    reject<Cancelled>([&] { basic.evaluate(model, [] { return true; }); }, "cancel calculation");
    // No external data or test labels. Exercise non-flat curves and native arc sampling.
    Pixel rolling = [](int x, int y) {
        return double(std::lround(260. + 15. * std::sin(.23 * x) + 7. * std::cos(.18 * y)));
    };
    Route points = line(5000.);
    auto f = Segment::fromRoute(points, rolling).evaluate(model);
    auto prepared = Segment::fromRoute(points, rolling);
    auto avg = prepared.evaluate(ensemble);
    expect(avg.heights != f.heights, "distinct targets");
    int poll = 0;
    reject<Cancelled>([&] { prepared.evaluate(ensemble, [&] { return ++poll == 12; }); }, "cancel ensemble");
    std::reverse(points.begin(), points.end());
    auto b = Segment::fromRoute(points, rolling).evaluate(model);
    expect(f.heights.size() == b.heights.size() && f.ascent_m > 1. && f.distance3d_m > f.horizontal_m &&
               std::abs(f.ascent_m - b.descent_m) < 1.e-5,
           "reverse");
    double maxerr = 0.;
    for (size_t i = 0; i < f.heights.size(); ++i)
        maxerr = std::max(maxerr, std::abs(f.heights[i] - b.heights[f.heights.size() - 1 - i]));
    expect(maxerr < 1.e-5, "reverse profile");
    auto rev = Segment::fromRoute(points, rolling).evaluate(ensemble);
    expect(std::abs(rev.descent_m - avg.ascent_m) < 1.e-5, "reverse ensemble");
}
} // namespace
int main() {
    try {
        tests();
        std::cout << version << ": " << checks << " checks passed\n";
    } catch (const std::exception &e) {
        std::cerr << "after " << checks << " checks: " << e.what() << '\n';
        return 1;
    }
}
