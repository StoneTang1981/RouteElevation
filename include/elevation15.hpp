#pragma once

#include <functional>
#include <istream>
#include <memory>
#include <stdexcept>
#include <vector>
#include <utility>

namespace elevation15 {
inline constexpr char version[] = "1.5.0-research.BC";
struct Point {
    double lon, lat;
};
using Route = std::vector<Point>;

// Signed global arcsecond indices. The centre is ((x + .5)/3600, (y + .5)/3600).
// Read validated AW3D30 v3.2 only. Return NaN for missing or masked data.
using Pixel = std::function<double(int x, int y)>;
using Stop = std::function<bool()>;
struct MissingTerrain : std::runtime_error {
    using runtime_error::runtime_error;
};
struct Cancelled : std::runtime_error {
    Cancelled() : runtime_error("cancelled") {}
};

class Model {
  public:
    // The 1.0.0 model pack identifies the inference rule, including the order
    // of the 30 records for B. C is a single refit, with no user-selected fold.
    static Model read(std::istream &input);
    std::size_t count() const noexcept { return values_->size(); }

  private:
    friend class Segment;
    using Values = std::vector<std::vector<double>>;
    explicit Model(std::shared_ptr<const Values> values) : values_(std::move(values)) {}
    std::shared_ptr<const Values> values_;
};

enum class Branch { multiscale322, network280B };
struct Profile {
    std::vector<double> heights;
    double horizontal_m, ascent_m, descent_m, distance3d_m;
    Branch branch;
    double requested_variation_m;
};

// A Segment owns the inputs required to reuse the same DEM pass for several models.
// Split disconnected GPX legs before calling. No DEM or callback is retained.
class Segment {
  public:
    // Original WGS84 vertices, max gap 500 m. Subdivide to <=10 m, then grid at ~20 m.
    static Segment fromRoute(const Route &, const Pixel &, const Stop &stop = {});
    static Segment fromStations(const Route &, double horizontal_m, const Pixel &, const Stop &stop = {});
    Profile evaluate(const Model &, const Stop &stop = {}) const;
    const std::vector<double> &baseline() const;

  private:
    struct Data;
    explicit Segment(std::shared_ptr<const Data> data) : data_(std::move(data)) {}
    std::shared_ptr<const Data> data_;
};
} // namespace elevation15
