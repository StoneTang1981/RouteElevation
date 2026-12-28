#include "route_elevation.h"
#include <cmath>
#include <fstream>
#include <iterator>
#include <vector>
#include <cstdio>
static double sample(int x, int y, void *) {
    return 200 + 3 * std::abs(x % 34 - 17) + 2 * std::abs(y % 18 - 9) + (x + y) % 5;
}
int main() {
    if (re_abi() != 1) return 1;
    double xy[42], s[6], h[278];
    for (int i = 0; i <= 20; ++i) {
        xy[2*i] = (36900 + 9*i) / 3600.;
        xy[2*i+1] = (72900 + 3*i) / 3600.;
    }
    for (bool b : {false, true}) {
        std::ifstream file(b ? "models/324B.e15" : "models/324C.e15", std::ios::binary);
        std::vector<uint8_t> w((std::istreambuf_iterator<char>(file)), {});
        if (w.empty()) return 2;
        auto m = re_load(w.data(), static_cast<uint32_t>(w.size()));
        w[0] ^= 1;
        if (!m || re_load(w.data(), static_cast<uint32_t>(w.size()))) return 3;
        if (re_run(m, xy, 21, sample, nullptr, s, nullptr, 0) != -4 || s[5] != 278) return 4;
        if (re_run(m, xy, 21, sample, nullptr, s, h, 278) != 278) return 5;
        std::printf("n=%.0f horizontal=%.9f up=%.9f down=%.9f 3d=%.9f h139=%.9f\n",
                    s[5],s[0],s[1],s[2],s[3],h[139]);
        const double ref[] = {5535.28415569,b?218.54820489:205.95263174,
            b?244.94637675:232.35080360,b?5556.90462828:5554.88875356,1.,278.};
        for(int i=0;i<6;++i) if(!(std::abs(s[i]-ref[i]) < 1e-5)) return 6;
        if (!(std::abs(h[139]-(b?249.79656836:248.55660739)) < 1e-5)) return 7;
        if (re_run(m, xy, 21, [](int,int,void*) -> double {return NAN;}, nullptr, s,h,278) != -2) return 8;
        re_release(m);
    }
}
