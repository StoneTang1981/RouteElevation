"""Reference GPX 1.1 round trip on the in-memory profiles from numeric.cpp."""
import math
from bisect import bisect_left
from decimal import Decimal
from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET


def decimal(value):
    if not math.isfinite(value):
        raise ValueError("non-finite GPX value")
    return format(Decimal(repr(value)), "f")


def roundtrip(segments):
    root = ET.Element("gpx", xmlns="http://www.topografix.com/GPX/1/1",
                      version="1.1", creator="RouteElevation test")
    track = ET.SubElement(root, "trk")
    for data in segments:
        segment = ET.SubElement(track, "trkseg")
        for lon, lat, height in data:
            point = ET.SubElement(segment, "trkpt", lat=decimal(lat), lon=decimal(lon))
            if height is not None:
                ET.SubElement(point, "ele").text = decimal(height)
    xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    restored = []
    up = down = 0.0
    for segment in ET.fromstring(xml).findall(".//{*}trkseg"):
        previous = None
        points = []
        for point in segment.findall("{*}trkpt"):
            text = point.findtext("{*}ele")
            height = float(text) if text is not None else None
            points.append((float(point.get("lon")), float(point.get("lat")), height))
            if previous is not None and height is not None:
                up += max(height - previous, 0.0)
                down += max(previous - height, 0.0)
            previous = height
        restored.append(points)
    if restored != segments:
        raise ValueError("GPX values or segment boundaries changed")
    return up, down


def interpolate(distances, values, s):
    i = bisect_left(distances, s)
    if distances[i] == s:
        return values[i]
    fraction = (s - distances[i-1]) / (distances[i] - distances[i-1])
    return values[i-1] + fraction * (values[i] - values[i-1])


def verify(count, reverse, up, down, heights):
    points = [((36900 + 9*i) / 3600, (72900 + 3*i) / 3600) for i in range(21)]
    if reverse:
        points.reverse()
    arc = [0.0]
    for a, b in zip(points, points[1:]):
        x, y, u, v = map(math.radians, (*a, *b))
        q = math.sin((v-y)/2)**2 + math.sin((u-x)/2)**2 * math.cos(y) * math.cos(v)
        arc.append(arc[-1] + 12742000 * math.asin(math.sqrt(q)))
    if len(heights) != 278:
        raise ValueError("unexpected station count")
    stations = [arc[-1]*j/277 for j in range(277)] + [arc[-1]]
    merged = sorted(set(arc).union(stations))
    if len(merged) != 297:
        raise ValueError("lost original point or calibrated station")
    lon, lat = zip(*points)

    def sample(distances):
        return [(interpolate(arc, lon, s), interpolate(arc, lat, s),
                 interpolate(stations, heights, s)) for s in distances]

    sparse = roundtrip([sample(arc)])
    saved = roundtrip([sample(merged)])
    delta = max(abs(saved[0]-up), abs(saved[1]-down))
    if delta >= 1e-8 or min(abs(sparse[0]-up), abs(sparse[1]-down)) < 40:
        raise ValueError("failed to preserve the full profile or distinguish sparse export")
    print(f"models={count} reverse={reverse} points={len(merged)} max_delta={delta:.3g} m")


def main():
    models = Path(__file__).resolve().parents[1] / "models"
    result = subprocess.run([sys.argv[1], "324C.e15", "324B.e15", "--profiles"],
                            cwd=models, check=True, stdout=subprocess.PIPE, text=True)
    rows = result.stdout.splitlines()
    if len(rows) != 4:
        raise ValueError("expected four native profiles")
    for i, row in enumerate(rows):
        count, up, down, *heights = map(float, row.split())
        if count != (1 if i < 2 else 30):
            raise ValueError("unexpected model count")
        verify(int(count), bool(i % 2), up, down, heights)
    # Neither a real zero elevation nor a missing observation is a segment boundary.
    pieces = [[(0., 1., h) for h in (-5., 0., None, 55., 50.)],
              [(1., 1., h) for h in (200., 203.)]]
    if roundtrip(pieces) != (8., 5.):
        raise ValueError("bridged a missing elevation or a track segment")


if __name__ == "__main__":
    main()
