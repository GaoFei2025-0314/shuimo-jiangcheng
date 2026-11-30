"""Fetch raw OpenStreetMap elements (Overpass) for the three core districts.

Usage: python3 tools/geodata/osm.py [--refresh] [--only KEY]
Writes output/osm/<key>.json (Overpass `elements`, out geom tags). 不入库。
"""
from pathlib import Path
import argparse, json, time, urllib.error, urllib.parse, urllib.request

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'output' / 'osm'
ENDPOINTS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
USER_AGENT = 'shuimo-jiangcheng-geodata'

# (west, south, east, north)
AREAS = {
    'hankou': (114.278, 30.571, 114.300, 30.590),
    'wuchang': (114.290, 30.538, 114.312, 30.562),
    'hanyang': (114.247, 30.540, 114.272, 30.562),
}


def overpass_query(bbox):
    west, south, east, north = bbox
    box = f'({south},{west},{north},{east})'  # Overpass order: south,west,north,east
    return (
        '[out:json][timeout:180];\n(\n'
        f'  way[highway~"^(primary|secondary|tertiary|residential|unclassified|living_street|pedestrian)$"]{box};\n'
        f'  way[building]{box};\n'
        f'  way[landuse~"^(residential|commercial|industrial)$"]{box};\n'
        f'  way[amenity~"^(school|hospital|university|place_of_worship)$"]{box};\n'
        f'  way[leisure=park]{box};\n'
        f'  way[place=square]{box};\n'
        ');\nout geom tags;'
    )


def _tags(el):
    return el.get('tags') or {}


def validate(payload, area):
    if payload.get('remark'):
        raise ValueError(f'{area}: overpass remark: {payload["remark"]}')
    elements = payload.get('elements') or []
    if not elements:
        raise ValueError(f'{area}: no elements returned')
    roads = sum(1 for e in elements if 'highway' in _tags(e))
    buildings = sum(1 for e in elements if 'building' in _tags(e))
    if roads == 0:
        raise ValueError(f'{area}: no highways in payload')
    if buildings == 0:
        raise ValueError(f'{area}: no buildings in payload (partial result)')
    return payload


def post(endpoint, query):
    data = urllib.parse.urlencode({'data': query}).encode()
    request = urllib.request.Request(endpoint, data=data, headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(request, timeout=240) as response:
        return json.loads(response.read().decode('utf-8'))


def fetch(query):
    # 429/502/503/504: back off 30s then 90s, retrying on the mirror
    waits = [30, 90]
    endpoint = ENDPOINTS[0]
    for attempt in range(len(waits) + 1):
        try:
            return post(endpoint, query)
        except urllib.error.HTTPError as err:
            if err.code not in (429, 502, 503, 504) or attempt == len(waits):
                raise
            print(f'  HTTP {err.code}, waiting {waits[attempt]}s then using mirror', flush=True)
            time.sleep(waits[attempt])
            endpoint = ENDPOINTS[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--only', choices=sorted(AREAS))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for key, bbox in AREAS.items():
        if args.only and key != args.only:
            continue
        dest = OUT / f'{key}.json'
        if dest.exists() and not args.refresh:
            print(f'{key}: exists, skipped (use --refresh)')
            continue
        payload = validate(fetch(overpass_query(bbox)), key)
        elements = payload['elements']
        dest.write_text(json.dumps(elements, ensure_ascii=False), encoding='utf-8')
        ways = sum(1 for e in elements if 'highway' in _tags(e))
        buildings = sum(1 for e in elements if 'building' in _tags(e))
        print(f'{key}: {ways} ways, {buildings} buildings', flush=True)


if __name__ == '__main__':
    main()
