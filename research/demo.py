"""Generate a tiny deterministic practice cohort, never a source of accuracy claims."""
from pathlib import Path
import argparse
import json
import numpy as np
from PIL import Image, TiffImagePlugin

from lab_paths import WORK, destination, runtime
from native import digest


def generate(base):
    base = destination(base)
    base.mkdir(parents=True, exist_ok=False)
    files, routes = {}, []

    def register(path):
        files[path.name] = {'path': path.name, 'sha256': digest(path)}
        return path.name

    # Synthetic one-degree pixel-area grid, with an analytic terrain below the sampled surface.
    meta = TiffImagePlugin.ImageFileDirectory_v2()
    meta[33550] = (1/3600, 1/3600, 0.)
    meta[33922] = (0., 0., 0., 10., 1., 0.)
    meta[34735] = (1, 1, 0, 2, 1025, 0, 1, 1, 2048, 0, 1, 4326)
    x = (np.arange(3600)+.5)/3600
    y = 1-x
    terrain = np.round(320+30*np.sin(780*y)+3*np.sin(4100*y))[:, None].astype('int32')
    tile = base/'example.tif'
    Image.fromarray(terrain+np.round(10*np.sin(40*x)).astype('int32')[None, :]).save(
        tile, compression='tiff_deflate', tiffinfo=meta)
    register(tile)
    for i, role in enumerate(('train', 'train', 'second', 'eval')):
        lon, lat = 10.15+.17*i, .24+.1*i
        gpx = base/f'case{i}.gpx'
        points = ''.join(f'<trkpt lon="{lon}" lat="{v}"><ele>-1</ele></trkpt>'
                         for v in np.linspace(lat, lat+.05, 51))
        gpx.write_text(f'<gpx version="1.1"><trk><trkseg>{points}</trkseg></trk></gpx>', encoding='utf8')
        ground = base/f'survey{i}.csv'
        distance = np.linspace(0, 6371000*np.deg2rad(.05), 1001)
        z = 320 + 30*np.sin(780*(lat+np.rad2deg(distance/6371000))) + 10*np.sin(40*(lon-10))
        np.savetxt(ground, np.column_stack((distance, z)), delimiter=',',
                   header='distance_m,height_m', comments='')
        routes.append(dict(id=str(i), group=str(i), family=str(i), level='常规', split=role,
                           gpx=register(gpx), survey=register(ground), survey_source='analytic fixture'))
    doc = dict(format=1, terrain='AW3D30 v3.2', synthetic=True, files=files, routes=routes,
               tiles=[dict(west=10, south=0, file=tile.name)])
    (base/'manifest.json').write_text(json.dumps(doc, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path, nargs='?', default=WORK / 'practice')
    directory = p.parse_args().directory
    if destination(directory).is_relative_to(WORK):
        runtime()
    generate(directory)
    print('manifest', directory.resolve() / 'manifest.json')
