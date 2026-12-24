#!/usr/bin/env python3
"""Build the searched-zones layers shown on the Canonical data page.

  python3 scripts/build_searched_zones.py                 # rebuild zones.js from the published files
  python3 scripts/build_searched_zones.py --deep-tow F    # also re-rasterise the deep-tow mask from the
                                                          # Geoscience Australia L0 coverage layer (GeoJSON)
Nothing here is a model result. The layers are published survey coverage, plus one band that only
restates a published description of the 2018 search and is labelled as unverified.
"""
import json, sys, os, hashlib
from shapely.geometry import LineString, Polygon, box, mapping, shape
import shapely
import pyproj
D = 'data/searched-zones'
W, E, S, N, RES = 85.0, 96.0, -40.2, -32.7, 0.005          # mask grid: 0.005 degrees, about 0.5 km
if '--deep-tow' in sys.argv:
    from PIL import Image, ImageDraw
    src = sys.argv[sys.argv.index('--deep-tow') + 1]
    g = shape(json.load(open(src))['features'][0]['geometry'])
    nx, ny = round((E - W) / RES), round((N - S) / RES)
    im = Image.new('L', (nx, ny), 0); dr = ImageDraw.Draw(im)
    px = lambda c: [((x - W) / RES, (N - y) / RES) for x, y, *_ in c]
    polys = list(getattr(g, 'geoms', [g]))
    for p in polys: dr.polygon(px(p.exterior.coords), fill=255)
    for p in polys:
        for h in p.interiors:
            if len(h.coords) >= 3: dr.polygon(px(h.coords), fill=0)
    rgba = Image.new('RGBA', (nx, ny), (40, 70, 150, 0)); rgba.putalpha(im)
    rgba.save(D + '/deep_tow_mask.png')
    print('mask', nx, ny, 'cells with data:', sum(1 for v in im.tobytes() if v))
# reported 2018 band: 22 nautical miles either side of the 40,000 ft arc, 25 S to 36 S (description only)
arc = [p for p in json.load(open('data/arc7.json'))['lonlat'] if p[0] > 80 and -46 < p[1] < -14]
laea = pyproj.Transformer.from_crs('EPSG:4326', '+proj=laea +lat_0=-33 +lon_0=94 +datum=WGS84', always_xy=True)
back = pyproj.Transformer.from_crs('+proj=laea +lat_0=-33 +lon_0=94 +datum=WGS84', 'EPSG:4326', always_xy=True)
tf = lambda g, t: shapely.transform(g, lambda a: __import__('numpy').column_stack(t.transform(a[:, 0], a[:, 1])))
line = tf(LineString(arc), laea)
band = tf(line.buffer(22 * 1852.0, cap_style='flat'), back).intersection(box(80, -36, 110, -25))
parts = lambda f: [r(q.exterior.coords) for q in (lambda g: getattr(g, 'geoms', [g]))(shape(json.load(open(D + '/' + f))['features'][0]['geometry']))]
r = lambda c: [[round(x, 4), round(y, 4)] for x, y, *_ in c]
TR = json.load(open(D + '/tracker_outlines.json'))['outlines']
out = dict(
    built='23 December 2026', mask=dict(src=D + '/deep_tow_mask.png', w=W, e=E, s=S, n=N, res=RES),
    arc=[[round(a, 3), round(b, 3)] for a, b in arc], band2018=r(band.exterior.coords),
    dhj=parts('dong_hai_jiu_101.geojson'), gp=parts('go_phoenix.geojson'),
    t18=TR['OI2018']['lonlat'], t25=[TR['OI2025A']['lonlat'], TR['OI2025B']['lonlat']])   # third-party outlines, unchanged
open(D + '/zones.js', 'w').write('window.MH370_ZONES=' + json.dumps(out, separators=(',', ':')) + ';')
print('zones.js', os.path.getsize(D + '/zones.js'), 'bytes; band points', len(out['band2018']), 'arc points', len(arc), 'DHJ parts', len(out['dhj']), 'Go Phoenix parts', len(out['gp']))
