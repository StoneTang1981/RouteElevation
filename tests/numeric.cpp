#include "elevation15.hpp"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <limits>
#include <string>
#include <stdexcept>

int main(int argc, char **argv) {
    const bool profiles = argc == 4 && std::string(argv[3]) == "--profiles";
    if (argc != 3 && !profiles)
        return 2;
    try {
        using namespace elevation15;
        Route points;
        for (int i = 0; i <= 20; ++i)
            points.push_back({(36900 + 9 * i) / 3600., (72900 + 3 * i) / 3600.});
        const Pixel pixel = [](int x, int y) -> double {
            if (x < 36860 || x >= 37120 || y < 72860 || y >= 73000)
                throw std::runtime_error("unexpected cell");
            return 200 + 3 * std::abs(x % 34 - 17) + 2 * std::abs(y % 18 - 9) + (x + y) % 5;
        };
        const auto forward = Segment::fromRoute(points, pixel);
        std::reverse(points.begin(), points.end());
        const auto backward = Segment::fromRoute(points, pixel);
        auto check = [](double a, double b) {
            if (!(std::abs(a - b) < 1e-5))
                throw std::runtime_error("value mismatch");
        };
        for (int i = 1; i <= 2; ++i) {
            std::ifstream file(argv[i], std::ios::binary);
            const auto model = Model::read(file);
            const auto f = forward.evaluate(model);
            const auto r = backward.evaluate(model);
            if (model.count() != (i == 1 ? 1u : 30u) || f.branch != Branch::network280B ||
                r.branch != f.branch || f.heights.size() != 278 || r.heights.size() != 278)
                throw std::runtime_error("wrong model, branch or stations");
            check(f.horizontal_m, 5535.28415569);
            check(f.ascent_m, i == 1 ? 205.95263174 : 218.54820489);
            check(f.descent_m, i == 1 ? 232.35080360 : 244.94637675);
            check(f.distance3d_m, i == 1 ? 5554.88875356 : 5556.90462828);
            check(f.heights[139], i == 1 ? 248.55660739 : 249.79656836);
            check(r.ascent_m, f.descent_m);
            check(r.descent_m, f.ascent_m);
            for (size_t j = 0; j < f.heights.size(); ++j)
                check(f.heights[j], r.heights[f.heights.size() - 1 - j]);
            if (profiles) {
                std::cout << std::setprecision(std::numeric_limits<double>::max_digits10);
                for (const auto *p : {&f, &r}) {
                    std::cout << model.count() << ' ' << p->ascent_m << ' ' << p->descent_m;
                    for (double h : p->heights)
                        std::cout << ' ' << h;
                    std::cout << '\n';
                }
            } else {
                std::cout << model.count() << " OK\n";
            }
        }
        return 0;
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
