#!/usr/bin/env python3
"""按三镇原比例烘焙 OSM 道路、绿地与 WorldCover / GLO-30 地表。首次加 --fetch。"""
import argparse
import base64
import json
import struct
import zlib

import numpy as np
import rasterio as rio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import reproject, Resampling
from scipy import ndimage as nd
from skimage.measure import approximate_polygon

from countryside import CACHE, DATADIR, fetch_cover
from extract import ROOT, M_LAT, M_LON, O
from osm import fetch

OSM = ROOT / 'output/urban-osm'
QUERIES = {
    'roads': ('[out:json][timeout:150];way[highway~"^(motorway|trunk|primary|secondary|tertiary)$"]'
              '[tunnel!~"^(yes|building_passage)$"](30.442,114.154,30.69,114.484);out geom qt;'),
    'lanes': ('[out:json][timeout:160];(way[highway~"^(unclassified|residential|living_street|pedestrian|'
              'primary_link|secondary_link|trunk_link)$"][tunnel!~"^(yes|building_passage)$"]'
              '(30.476,114.204,30.638,114.453);way[leisure~"^(park|garden|nature_reserve)$"]'
              '(30.449,114.17,30.671,114.474);way[natural~"^(wood|wetland|scrub)$"]'
              '(30.449,114.17,30.671,114.474););out geom qt;')
}
RANK = {'motorway': 3, 'trunk': 3, 'primary': 2, 'secondary': 2, 'tertiary': 1,
        'trunk_link': 1, 'primary_link': 1, 'secondary_link': 1}
# 场景中 1 单位为 13 米。格网北起，纹理左上角对应西北角。
X, Z, NX, NZ, STEP = -1024, -1248, 576, 544, 4
FRAME = from_origin(O[0] + X*13/M_LON, O[1] - Z*13/M_LAT, STEP*13/M_LON, STEP*13/M_LAT)


def source(key, allow_fetch):
    path = OSM / f'{key}.json'
    if allow_fetch and not path.exists():
        OSM.mkdir(exist_ok=True, parents=True)
        raw = fetch(QUERIES[key])
        if raw.get('remark') or not raw.get('elements'):
            raise ValueError(f'Overpass {key}: {raw.get("remark", "empty result")}')
        path.write_text(json.dumps(raw, separators=(',', ':')), encoding='utf8')
    if not path.exists():
        raise FileNotFoundError(f'缺少 {path}，请先运行 tools/geodata/urban.py --fetch')
    data = json.loads(path.read_text(encoding='utf8'))
    if data.get('remark') or not data.get('elements'):
        raise ValueError(f'{path}: incomplete result')
    return data['elements']


def vectors(elements):
    """道路按原折线简化。每条记录存等级、是否桥梁、顶点数和 1/4 场景单位的有符号坐标增量。"""
    roads, parks = bytearray(), []
    count = 0
    for way in sorted(elements, key=lambda e: e['id']):
        tags = way['tags']
        ll = np.array([(p['lon'], p['lat']) for p in way.get('geometry', []) if p])
        if len(ll) < 2:
            continue
        if 'highway' not in tags:
            if len(ll) > 3 and np.array_equal(ll[0], ll[-1]):
                parks.append(({'type': 'Polygon', 'coordinates': [ll.tolist()]},
                              100 if tags.get('natural') == 'wood' else 68))
            continue
        if tags.get('area') == 'yes' or tags.get('tunnel') not in (None, 'no'):
            continue
        rank = RANK.get(tags['highway'], 0)
        bridge = tags.get('bridge') not in (None, 'no')
        xy = (ll - O) * [M_LON/13, -M_LAT/13]
        xy = approximate_polygon(xy, tolerance=.55 if rank else .72)
        q = np.rint(xy * 4).astype(np.int32)
        q = q[np.r_[True, np.any(np.diff(q, axis=0), axis=1)]]
        if len(q) < 2:
            continue
        delta = np.diff(q, axis=0, prepend=[[0, 0]])
        if np.abs(delta).max() > 32767:
            raise ValueError(f'OSM {way["id"]} out of range')
        roads.extend(struct.pack('<HH', rank | (4 if bridge else 0), len(q)))
        roads.extend(delta.astype('<i2').tobytes())
        count += 1
    print(f'{count} 条道路，{len(parks)} 片绿地')
    return roads, parks


def grid(path, method):
    dest = np.zeros((NZ, NX), np.float32)
    with rio.open(path) as ds:
        reproject(rio.band(ds, 1), dest, dst_transform=FRAME, dst_crs='EPSG:4326', resampling=method)
    return dest


def surface(parks):
    classes = grid(CACHE / 'N30E114.tif', Resampling.nearest)
    canopy = np.select([classes == 10, classes == 20, classes == 30, classes == 90, classes == 40],
                       [1., .7, .33, .53, .16], default=0.)
    park = rasterize(sorted(parks, key=lambda p: p[1]), out_shape=(NZ,NX), transform=FRAME) / 100
    water = grid(DATADIR / 'wuhan-glo30-water-mask.tif', Resampling.nearest) >= 2
    trees = nd.gaussian_filter(np.maximum(park, canopy) * ~water, 1.1)
    blocks = nd.gaussian_filter((classes == 50) * (1-park) * ~water, 1.25)
    # DSM 会量到楼顶。取街坊低分位后只输出坡向明暗，不据它给地面额外增高。
    dem = grid(DATADIR / 'wuhan-glo30-elevation.tif', Resampling.average)
    foot = nd.gaussian_filter(nd.percentile_filter(dem, 18, size=5), 2.2)
    south, east = np.gradient(foot)
    slope = .5 - .14 * (east*.84 + south*.54) * (1-.76*blocks)
    wet = nd.gaussian_filter(water.astype(float), .9)
    fields = np.stack([slope, trees, blocks, wet])
    return (np.rint(15*fields.clip(0,1))*17).astype('uint8')


def pack(buf):
    return base64.b64encode(zlib.compress(buf, 9)).decode('ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='下载缺少的 OSM 与 WorldCover 缓存')
    args = parser.parse_args()
    if args.fetch:
        CACHE.mkdir(parents=True, exist_ok=True)
        fetch_cover('N30E114')
    elements = source('roads', args.fetch) + source('lanes', args.fetch)
    roads, parks = vectors({way['id']: way for way in elements}.values())
    data = dict(x=X, z=Z, step=STEP, width=NX, height=NZ,
                data=pack(surface(parks).tobytes()), roads=pack(roads))
    file = ROOT / 'src/urban.gen.js'
    file.write_text('  /* tools/geodata/urban.py · © OpenStreetMap contributors (ODbL), '
                    'ESA WorldCover 2021, Copernicus GLO-30 */\n'
                    '  const URBAN = ' + json.dumps(data, separators=(',', ':')) + ';\n', encoding='utf8')
    print(file.name, file.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
