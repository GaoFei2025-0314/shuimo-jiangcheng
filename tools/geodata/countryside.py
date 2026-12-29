#!/usr/bin/env python3
"""以武汉市界外框的比例生成沙盘专用的高程、水体、树木与农田栅格。"""
import argparse
import base64
import json
import zlib
from pathlib import Path

import numpy as np
import rasterio as rio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import reproject, Resampling
from rasterio.windows import from_bounds
from scipy import ndimage as nd

from extract import CITY_CENTER, CITY_SCALE, LAKE_BBOX, M_LAT, M_LON, O, ROOT

CACHE = ROOT / 'output' / 'wuhan-countryside'
DATADIR = ROOT / 'output' / 'dem-wuhan'
TILES = ['N30E114', 'N30E111', 'N27E114', 'N27E111']
ESA = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_'
# 与 city_outline 使用相同的等距圆柱投影。行由北向南，列由西向东。
NX, NZ, STEP = 640, 704, 6
X0, Z0 = -1728, -1920
FRAME = from_origin(X0, Z0, STEP, -STEP)
PER_DEG = CITY_SCALE * np.array([M_LON, M_LAT]) / 1000
GEOREF = from_origin(O[0] + (X0 - CITY_CENTER[0]) / PER_DEG[0], O[1] - (Z0 - CITY_CENTER[1]) / PER_DEG[1],
                      STEP / PER_DEG[0], STEP / PER_DEG[1])


def fetch_cover(tag):
    """只取武汉周围的 1/8 预览层，避免下载四个完整的 10 米分幅。"""
    dest = CACHE / (tag + '.tif')
    if dest.exists():
        return
    with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='2'):
        with rio.open('/vsicurl/' + ESA + tag + '_Map.tif') as src:
            x, z, right, top = src.bounds
            w, s, e, n = max(113.66, x), max(29.92, z), min(115.12, right), min(31.40, top)
            nx, nz = round((e-w)*1500), round((n-s)*1500)
            a = src.read(1, window=from_bounds(w, s, e, n, src.transform), out_shape=(nz, nx))
            with rio.open(dest, 'w', driver='GTiff', width=nx, height=nz, crs=src.crs,
                          transform=from_origin(w, n, 1/1500, 1/1500), dtype='uint8',
                          count=1, compress='deflate') as f:
                f.write(a, 1)


def resample(a, transform):
    return reproject(a, np.zeros((NZ, NX), np.float32), src_transform=transform, dst_transform=GEOREF,
                     src_crs='EPSG:4326', dst_crs='EPSG:4326', resampling=Resampling.average)[0]


def water_fields():
    with rio.open(DATADIR / 'wuhan-glo30-water-mask.tif') as ds:
        wbm = ds.read(1)
        # 保留外围河港，移除已在城区建模的长江、汉水主干和城中湖所在的连通域。
        labels, _ = nd.label(wbm == 3, np.ones((3, 3)))
        trunk = labels[ds.index(114.283, 30.552)]
        if not trunk:
            raise ValueError('未识别到长江主槽')
        streams = resample(((labels > 0) & (labels != trunk)).astype('uint8'), ds.transform)
        del labels
        labels, _ = nd.label(wbm == 2, np.ones((3, 3)))
        keep = np.bincount(labels.ravel()) >= 80
        keep[np.unique(labels[from_bounds(*LAKE_BBOX, ds.transform).toslices()])] = False
        keep[0] = False
        lakes = resample(keep[labels].astype('uint8'), ds.transform)
        return lakes, streams


def cover_fields():
    forest, crops = np.zeros((2, NZ, NX), np.float32)
    for tag in TILES:
        with rio.open(CACHE / (tag + '.tif')) as ds:
            classes = ds.read(1)
            forest += resample((classes == 10).astype('uint8'), ds.transform)
            crops += resample((classes == 40).astype('uint8'), ds.transform)
    return forest.clip(0, 1), crops.clip(0, 1)


def smooth(a):
    a = np.clip(a, 0, 1)
    return a*a*(3-2*a)


def build(geo):
    def polygon(points):
        return {'type': 'Polygon', 'coordinates': [points]}

    def town_points(points):
        return (np.array(points)[:, :2] - O) * [M_LON/13, -M_LAT/13]

    def raster(shapes):
        return rasterize(shapes, out_shape=(NZ, NX), transform=FRAME, dtype='uint8', skip_invalid=False)

    city = raster([(polygon(geo['outline']), 1)])
    to_edge = nd.distance_transform_edt(city) * STEP
    # 为现有两江、湖岸、楼群及磨山留白。仅在细模与市界之间铺设郊野。
    lakes = raster([(polygon(town_points(lake['pts']).tolist()), 1) for lake in geo['lakes']])
    z, x = np.mgrid[:NZ, :NX]
    x, z = X0 + STEP*(x+.5), Z0 + STEP*(z+.5)
    buffer = np.minimum(np.hypot(x + 10, (z+28)*1.08)-490,
                        np.hypot((x-660)*.85, z+18)-390)
    buffer = np.minimum(buffer, nd.distance_transform_edt(1-lakes)*STEP - 38)
    river_clearance = np.full_like(x, np.inf)
    for key in ('yangtze', 'hanshui'):
        course = geo[key]
        path = raster([({'type': 'LineString', 'coordinates': town_points(course).tolist()}, 1)])
        d = nd.distance_transform_edt(1-path)
        # 每条河的半宽取样点不等距，以最近中泓点的实测宽度保护岸边。
        bank = np.zeros_like(x)
        for (u, v), (_, _, width) in zip(town_points(course), course):
            j, i = round((v-Z0)/STEP-.5), round((u-X0)/STEP-.5)
            if 0 <= i < NX and 0 <= j < NZ:
                bank[j, i] = width / 13
        closest = nd.distance_transform_edt(bank == 0, return_distances=False, return_indices=True)
        river_clearance = np.minimum(river_clearance, d*STEP - bank[tuple(closest)])

    with rio.open(DATADIR / 'wuhan-glo30-elevation.tif') as ds:
        dem = resample(rio.band(ds, 1), ds.transform)
    woods, fields = cover_fields()
    pool, stream = water_fields()
    # 在约 226 米的格距上对狭水道保留连续墨线，岸界保持缓变。
    # 支流可比湖岸更靠近大江，在跨比例的接缝处柔和收笔。
    lakes = nd.gaussian_filter(pool, .60)*1.15 * smooth((river_clearance-22)/44)
    streams = nd.gaussian_filter(stream, .54)*2.6 * smooth((river_clearance-8)/18)
    wet = np.clip(np.maximum(lakes, streams), 0, 1) * smooth(buffer / 44)
    fade = smooth((np.minimum(buffer, river_clearance-22)+5)/125)
    # 降低楼群与林冠的地表噪声，放大真实山体竖向尺度。外沿与湖岸均落回台面。
    rise = np.maximum(0, nd.gaussian_filter(dem, 1.05) - 45)
    relief = np.sqrt(rise) * smooth(rise/38) * fade * smooth((to_edge-34)/90)
    # 山网每三格取一个顶点。让有水的像元周围两格都落平，三角面插值不侵入水面。
    relief *= 1 - smooth(nd.maximum_filter(wet, 5) / .5)
    layer = np.stack([np.minimum(255, relief*10.5), wet*255,
                      nd.gaussian_filter(woods, .72)*fade*255,
                      nd.gaussian_filter(fields, .65)*fade*255])
    layer[:, city == 0] = 0
    return np.rint(layer).astype(np.uint8)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch-cover', action='store_true', help='首次生成时裁取 ESA WorldCover 2021 分幅')
    args = parser.parse_args()
    if args.fetch_cover:
        CACHE.mkdir(exist_ok=True, parents=True)
        for tag in TILES:
            fetch_cover(tag)
    source = (ROOT / 'src/geodata.gen.js').read_text(encoding='utf-8')
    data = build(json.loads(source.split('const GEO = ')[1].rstrip(';\n')))
    packed = dict(width=NX, height=NZ, x=X0, z=Z0, step=STEP,
                  data=base64.b64encode(zlib.compress(data.tobytes(), 9)).decode('ascii'))
    out = ROOT / 'src/countryside.gen.js'
    out.write_text('  /* tools/geodata/countryside.py · 武汉市域沙盘 · 由原始栅格生成，勿手改。 */\n'
                   '  const COUNTRYSIDE = ' + json.dumps(packed, separators=(',', ':')) + ';\n', encoding='utf-8')
    print(out.name, out.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
