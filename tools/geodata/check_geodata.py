#!/usr/bin/env python3
"""核对 src/geodata.gen.js：只看数据本身，不读栅格，因此 output/ 不在时也能跑。

    python3 tools/geodata/check_geodata.py [--file src/geodata.gen.js]

任何一条不过就以非零码退出，并把实际值打出来。
"""
import argparse
import base64
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
O = (114.29694, 30.54694)
M_LON = 111320 * math.cos(math.radians(30.55))
M_LAT = 110900
BBOX = (114.24, 30.50, 114.44, 30.61)
FAILED = []


def check(ok, msg):
    print(('  通过  ' if ok else '  不通过 ') + msg)
    if not ok:
        FAILED.append(msg)


def to_m(lon, lat):
    return (lon - O[0]) * M_LON, (lat - O[1]) * M_LAT


def load(path):
    s = Path(path).read_text(encoding='utf-8')
    i = s.index('const GEO = ')
    return json.loads(s[i + len('const GEO = '):s.rindex(';')])


def ring_area_km2(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = to_m(*pts[i])
        x1, y1 = to_m(*pts[(i + 1) % len(pts)])
        a += x0 * y1 - x1 * y0
    return abs(a) / 2 / 1e6


def segments_cross(p, q, r, s):
    def d(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = d(r, s, p), d(r, s, q), d(p, q, r), d(p, q, s)
    return d1 * d2 < 0 and d3 * d4 < 0


def self_intersects(pts):
    if len(pts) > 1 and pts[0] == pts[-1]:      # 首尾重复的闭合点不算自交
        pts = pts[:-1]
    n = len(pts)
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            if segments_cross(pts[i], pts[(i + 1) % n], pts[j], pts[(j + 1) % n]):
                return True
    return False


def point_in(pts, pt):
    c = False
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[i - 1]
        if (y0 > pt[1]) != (y1 > pt[1]) and pt[0] < (x1 - x0) * (pt[1] - y0) / (y1 - y0) + x0:
            c = not c
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default=str(ROOT / 'src' / 'geodata.gen.js'))
    a = ap.parse_args()
    path = Path(a.file)
    if not path.exists():
        print('没有 %s，先跑 tools/geodata/extract.py' % path)
        return 1
    G = load(path)
    size = len(path.read_bytes()) / 1024
    print('%s：%.1f KB' % (path, size))
    # 龟山、蛇山、洪山、珞珈山、磨山与补收小山均按 30 米取点，并新增三镇低频微地形场。
    check(size <= 75, '体积不超过 75 KB（实际 %.1f）' % size)

    print('河道')
    for nm, key, lo, hi in [('长江', 'yangtze', 300, 1300), ('汉水', 'hanshui', 80, 400)]:
        pts = G[key]
        check(len(pts) >= 40, '%s 中泓线点数 ≥40（实际 %d）' % (nm, len(pts)))
        hw = [p[2] for p in pts]
        mid = [p[2] for p in pts if BBOX[0] <= p[0] <= BBOX[2] and BBOX[1] <= p[1] <= BBOX[3]]
        check(bool(mid), '%s 有落在取景框内的点（实际 %d）' % (nm, len(mid)))
        check(lo <= max(mid, default=0) <= hi, '%s 框内最大半宽在 %d–%d 米（实际 %d）' % (nm, lo, hi, max(mid, default=0)))
        check(min(hw, default=0) >= 80, '%s 半宽不小于 80 米（实际 %d）' % (nm, min(hw, default=0)))
        floor = sum(1 for w in hw if w <= 80)          # 80 米是提取时的下限：成片触底说明那段并不在水上
        check(floor <= 2, '%s 半宽触底（≤80 米）的点不超过 2 个（实际 %d）' % (nm, floor))
        gaps = [math.hypot(*[b - a for a, b in zip(to_m(*pts[i][:2]), to_m(*pts[i + 1][:2]))]) for i in range(len(pts) - 1)]
        check(max(gaps, default=0) <= 900, '%s 相邻点间距不超过 900 米（实际 %d）' % (nm, max(gaps, default=0)))

    print('湖')
    lakes = G['lakes']
    if not lakes:
        check(False, '至少有一个湖（实际 0 个）')
        lakes = [{'name': '', 'pts': []}]
    check(lakes[0]['name'] == '东湖', '第一个湖是东湖（实际 %r）' % lakes[0]['name'])
    names = [L['name'] for L in lakes]
    required_lakes = ['东湖', '沙湖', '月湖', '墨水湖', '南湖', '紫阳湖', '晒湖', '西北湖', '菱角湖', '莲花湖']
    missing_lakes = [nm for nm in required_lakes if nm not in names]
    check(not missing_lakes, '关键城中湖齐全（缺 %s）：%s' % (missing_lakes, names))
    for L in lakes:
        nm = L['name'] or '无名'
        ar = ring_area_km2(L['pts'])
        check(len(L['pts']) >= 6, '%s 轮廓点数 ≥6（实际 %d）' % (nm, len(L['pts'])))
        if nm == '月湖':
            check(len(L['pts']) >= 24, '月湖 轮廓已加密 ≥24（实际 %d）' % len(L['pts']))
        check(ar >= .028, '%s 面积 ≥0.028 km²（实际 %.3f）' % (nm, ar))
        check(not self_intersects(L['pts']), '%s 轮廓不自交' % nm)
    check(24 <= ring_area_km2(lakes[0]['pts']) <= 34, '东湖面积 24–34 km²（实际 %.1f）' % ring_area_km2(lakes[0]['pts']))

    print('东湖舟行椭圆')
    b = G['lakeBoat']
    check(b['rx'] >= 600 and b['rz'] >= 600, '半轴均 ≥600 米（实际 %d×%d）' % (b['rx'], b['rz']))
    ce, cn = to_m(*b['c'])
    outside = 0
    for k in range(72):
        t = k / 72 * 2 * math.pi
        e, n = ce + b['rx'] * math.cos(t), cn + b['rz'] * math.sin(t)
        if not point_in(lakes[0]['pts'], (O[0] + e / M_LON, O[1] + n / M_LAT)):
            outside += 1
    check(outside == 0, '椭圆整圈在东湖里（出界 %d/72）' % outside)

    print('山')
    hills = G['hills']
    named = {h['name']: h for h in hills if h['name']}
    for nm, lo, hi in [('蛇山', 61, 63), ('龟山', 66, 68), ('珞珈山', 94, 97), ('磨山', 94, 96), ('洪山', 20, 64)]:
        check(nm in named, '%s 在列' % nm)
        if nm in named:
            r = named[nm]['relief']
            check(lo <= r <= hi, '%s 起伏 %d–%d 米（实际 %.1f）' % (nm, lo, hi, r))
    for h in hills:
        nm = h['name'] or '无名'
        q = base64.b64decode(h['q'])
        check(len(q) == h['nx'] * h['nz'], '%s 格子长度对得上 nx×nz（%d vs %d）' % (nm, len(q), h['nx'] * h['nz']))
        check(abs(max(q, default=0) * .5 - h["relief"]) < .4, '%s 格子峰值与 relief 一致（%.1f vs %.1f）' % (nm, max(q, default=0) * .5, h['relief']))
        ix = round((h['peak'][0] - h['lon0']) / h['dlon'])
        iz = round((h['peak'][1] - h['lat0']) / h['dlat'])
        on_grid = h['dlon'] > 0 > h['dlat'] and 0 <= ix < h['nx'] and 0 <= iz < h['nz'] and len(q) == h['nx'] * h['nz']
        check(on_grid and q[iz * h['nx'] + ix] == max(q, default=0), '%s 峰顶落在格子最高那一格（ix=%d, iz=%d）' % (nm, ix, iz))
        rim = [q[j * h['nx'] + i] for j in range(h['nz']) for i in range(h['nx'])
               if j in (0, h['nz'] - 1) or i in (0, h['nx'] - 1)] if len(q) == h['nx'] * h['nz'] else []
        check(bool(rim) and max(rim) * .5 <= .5, '%s 格子外圈起伏 ≤0.5 米（实际 %.1f）' % (nm, max(rim, default=0) * .5))
        check(BBOX[0] <= h['peak'][0] <= BBOX[2] and BBOX[1] <= h['peak'][1] <= BBOX[3], '%s 峰顶在取景框内 %s' % (nm, h['peak']))
        if not h['name']:
            check(h['relief'] <= 60, '无名山按距离压低后 ≤60 米（实际 %.1f）' % h['relief'])
    for nm, ref, lim in [('龟山', (114.2748, 30.5579), 500), ('磨山', (114.4124, 30.5510), 900)]:
        if nm in named:
            d = math.hypot(*[b - a for a, b in zip(to_m(*ref), to_m(*named[nm]['peak']))])
            check(d <= lim, '%s 峰顶距参考点 ≤%d 米（实际 %.0f）' % (nm, lim, d))

    print('微地形')
    check('micro' in G, 'GEO.micro 在列')
    if 'micro' in G:
        mc = G['micro']
        mq = base64.b64decode(mc['q'])
        check(len(mq) == mc['nx'] * mc['nz'], '微地形格子长度对得上 nx×nz（%d vs %d）' % (len(mq), mc['nx'] * mc['nz']))
        check(mc['nx'] >= 90 and mc['nz'] >= 60, '微地形维度充足（%d×%d）' % (mc['nx'], mc['nz']))
        check(0 < mc['scale'] <= .1, '微地形量化比例合理（%.3f 米/级）' % mc['scale'])
        peak_m = max(mq, default=0) * mc['scale']
        check(2.5 <= peak_m <= 10.0, '微地形最大起伏在 2.5–10.0 米（实际 %.2f）' % peak_m)
        mrim = [mq[j * mc['nx'] + i] for j in range(mc['nz']) for i in range(mc['nx'])
                if j in (0, mc['nz'] - 1) or i in (0, mc['nx'] - 1)] if len(mq) == mc['nx'] * mc['nz'] else []
        check(bool(mrim) and max(mrim) * mc['scale'] <= .25, '微地形外圈起伏 ≤0.25 米（实际 %.2f）' % (max(mrim, default=0) * mc['scale']))

    print('武汉市域沙盘')
    outline = G.get('outline', [])
    check(len(outline) >= 3, 'GEO.outline 包含市界外环')
    if len(outline) >= 3:
        xs, zs = zip(*outline)
        ratio = (max(xs) - min(xs)) / max(1, max(zs) - min(zs))
        check(.82 < ratio < .89, '东西与南北跨度比接近 0.86（%.3f）' % ratio)
        edges = list(zip(outline, outline[1:] + outline[:1]))
        area = sum(x*v - z*u for (x,z), (u,v) in edges) / 2
        check(5.8e6 < area < 6.2e6, '主外环方向与缩放面积正确（%.0f）' % area)
        check(all(a != b for a, b in edges) and not self_intersects(outline), '市界无零长边和自交')

    print('远山天际线')
    check('horizon' in G, 'GEO.horizon 在列')
    if 'horizon' in G:
        hz = G['horizon']
        hq = base64.b64decode(hz['q'])
        check(hz.get('bins') == 360, '天际线方位分桶为 360（实际 %r）' % (hz.get('bins'),))
        check(len(hz.get('rings', [])) == 3, '天际线环带数为 3（实际 %d）' % len(hz.get('rings', [])))
        check(len(hq) == 3 * 360, '天际线字节长度为 1080（实际 %d）' % len(hq))
        if len(hq) == 3 * 360:
            ne_mean = sum(hq[720:840]) / 120.0
            w_mean = sum(hq[720 + 240:720 + 300]) / 60.0
            check(ne_mean > w_mean + 25.0,
                  '外环东北/东山弧均值大于西侧江汉平原 + 25（%.1f vs %.1f）' % (ne_mean, w_mean))

    print()
    if FAILED:
        print('不通过 %d 条：' % len(FAILED))
        for m in FAILED:
            print('  - ' + m)
        return 1
    print('全部通过')
    return 0


if __name__ == '__main__':
    sys.exit(main())
