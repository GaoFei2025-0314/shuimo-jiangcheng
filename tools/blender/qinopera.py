"""武汉琴台大剧院 · suspended arms, copper keys and the fly tower.

OSM 238806973 fixes the corners and angles of the outer roof arms. Use
the architect's public floor plan and the view from Moon Lake for their
supports and the stage house missing at the back of the Tripo mesh.
Local +X is the Han River side. The broad stair faces the concert hall.
"""
from math import ceil, pi

from civic import _section, _stairs
from gardens import Assembly, loft, rails, slab
from hankou_facades import Front, Repeat, seams, terrain
from industrial import lettering
from mesh import placement
from tower import raised_inscription

REFERENCE = (133.84, -90, (2.46, -51.74, -.72))
DIRECTION = (-.396, -1, .389)
BACKDROP = (.466, .506, .493, 1)
SUN = (-.68, .794, -.871)
EXPOSURE = -.142
DETAILS = (
    ("forecourt", "东广场 · 琴键与双翼", (.36, -61, 25.1), (.024, -1, .182), 146.96),
    ("sleeve", "水袖 · 临湖的悬挑", (-28.32, -69, 17.8), (-.56, -1, .305), 88.4),
)
PODIUM = 6.166
X = 3.706
PITCH = 5.263
PLAZA = [(-62, -104.48), (-48.81, -104.48), (-29.96, -104.41), (-29.96, -82.1),
         (25.29, -82.1), (25.29, -104.61), (61.03, -105.87), (61.53, -66),
         (63.38, -37.91), (67.71, -5.32), (71.15, 24.79), (71.19, 76.49),
         (68.11, 87.31), (62.21, 93.37), (48.02, 98.93), (9.11, 99.61),
         (-45, 99.91), (-54.25, 96.91), (-59.37, 91.11), (-61.44, 84.11),
         (-58.36, 60.81), (-54.31, 51.03), (-53.72, 42.62), (-56.04, 34.11),
         (-62.71, 26.39), (-83.87, 18.11), (-78.41, 4.1), (-66, -30.36),
         (-60.93, -66)]
# Main walls and the oblique glazed stair enclosures of the foyer.
LOBBY = [(-48.84, -25.717), (-35.237, -35.18), (-35.23, -24.23), (-17.67, -34.44),
         (-16.21, -58.115), (23.61, -58.115), (23.71, -52.76), (47.22, -37.26),
         (49.11, -32.04), (44.26, -20.36), (44.26, -.86), (49.01, -1.93),
         (49.01, 13.31), (51.63, 24.66), (47.41, 38.03), (51.57, 75.84),
         (42.98, 76.09), (42.98, 85.37), (23.59, 85.37), (23.59, 89.4),
         (-23.56, 89.4), (-23.56, 85.64), (-41.75, 85.64), (-41.75, 64.71),
         (-39.58, 30.91), (-39.58, 7.88), (-39.58, -5.86)]
ARMS = [
    # x, y and finished elevation at the outer two corners, then the rear pair.
    [(-52.47, -94.09, 27.57), (-41.7, -87.06, 27.51), (-41.68, 49.76, 29.98),
     (-52.82, 49.76, 29.98)],
    [(-37.86, -84.56, 27.44), (-30.15, -79.54, 27.39), (-29.51, 48.31, 29.83),
     (-39.56, 49.76, 29.98)],
    [(-52.82, 49.76, 29.98), (-29.51, 48.31, 29.83), (-33.94, 93.36, 32.94),
     (-63.55, 84.25, 32.29)],
    [(37.32, -103.74, 30.68), (45.24, -106.13, 30.96), (28.63, 49.44, 29.98),
     (20.41, 49.44, 29.81)],
    [(48.11, -106.99, 31.04), (55.44, -109.21, 31.26), (35.04, 49.43, 30.06),
     (31.01, 49.43, 29.98)],
    [(45.24, -106.13, 30.96), (48.11, -106.99, 31.04), (47.64, -102.66, 31.01),
     (44.77, -101.8, 30.91)],
    [(46.2, -41.16, 29.16), (52.22, -37.2, 29.39), (31.4, 47.57, 30.17),
     (26.98, 47.57, 30.11)],
    [(49.42, -27.74, 29.65), (52.56, -25.66, 29.41), (51.25, -18.89, 29.61),
     (44.11, -16.58, 29.7)],
    [(51.25, -18.89, 29.61), (63.55, -22.81, 29.84), (54.67, 49.43, 30.37),
     (41.71, 49.43, 30.22)],
    [(20.41, 49.44, 29.81), (54.67, 49.43, 30.37), (63.17, 109.21, 33.13),
     (37.45, 89.7, 31.96), (20.67, 98.23, 32.64)],
]
# The load-bearing legs splay in both directions.
PIERS = [
    [(-46.79, -89.67), (-40.973, -85.88), (-40.973, -81.62), (-46.79, -85.36)],
    [(-41.186, -86.02), (-36.54, -82.99), (-36.37, -78.51), (-41.186, -81.61)],
    [(40.51, -100.64), (51.031, -103.8), (50.53, -99.27), (40.09, -96.14)],
    [(-53.41, 77.79), (-37.21, 82.44), (-38.13, 88.03), (-54.53, 83.42)],
    [(36.35, 81.61), (53.61, 91.25), (54.21, 96.87), (36.22, 87.63)],
    [(-52.65, 16.65), (-46.07, 16.54), (-46.01, 28.97), (-52.58, 28.97)],
    [(45.04, 21.46), (51.39, 20.73), (51.44, 31.64), (45.07, 31.42)],
    [(49.65, -11.24), (55.01, -12.94), (55.11, -8.52), (49.79, -6.84)],
]


def shell(site, web, label, low, high, panels=True):
    stone = site.part(label, "tvWhite")
    loft(stone, [low, high])
    if panels:
        reveal = site.part(label + " · 板缝", "granite" if web else "deck")
        for i in range(len(high)):
            face = [low[i-1], low[i], high[i], high[i-1]]
            width = Front(high[i-1][:2], high[i][:2]).width
            rise = max(high[i][2] - low[i][2], high[i-1][2] - low[i-1][2])
            seams(reveal, face, max(1, round(width / (5.7 if web else 2.28))),
                  max(1, round(rise / (4.6 if web else 2.19))), web, width=.091 if web else .029,
                  offset=.028 if web else .009)
            a, b = face[3], face[2]
            if not web:
                reveal.beam((*a[:2], a[2]-.175), (*b[:2], b[2]-.175), .042)


def arms(site, web):
    edges = site.part("飘带 · 滴水线", "granite")
    for i, strip in enumerate(ARMS):
        bottom = [(x, y, z - (3.43 if i in (2, 9) else 2.966)) for x, y, z in strip]
        shell(site, web, "飘带 · 伸臂", bottom, strip)
        for j in range(len(strip)):
            a, b = strip[j-1], strip[j]
            edges.beam((*a[:2], a[2]+.025), (*b[:2], b[2]+.025), .158 if web else .112)
    heads = []
    for i in (0, 1, 5):
        a, b = (ARMS[3][0], ARMS[4][1]) if i == 5 else ARMS[i][:2]
        dx = -.45 if i == 5 else 0
        heads.append([a, b, (b[0]+dx, b[1]+4.228, b[2]-.103), (a[0]+dx, a[1]+4.228, a[2]-.103)])
    heads += [
        [(-58.72, 74.26, 30.23), (-36.21, 81.18, 30.89), (-36.84, 88.06, 31.42), (-60.59, 80.46, 30.71)],
        [(36.49, 81.02, 30.41), (58.68, 97.37, 31.76), (59.73, 104.3, 32.26), (36.6, 87.19, 31.68)],
        [(-52.68, 15.94, 28.18), (-46.28, 15.94, 28.18), (-46.13, 29.37, 28.41), (-52.68, 29.37, 28.41)],
        [(46.17, 18.58, 29.41), (58.318, 17.04, 29.41), (56.66, 34.41, 29.94), (45.18, 34.46, 29.94)],
        [(51.24, -18.89, 29.58), (63.51, -22.81, 29.82), (63.04, -18.55, 29.86), (50.71, -14.55, 29.61)],
    ]
    for i, (foot, head) in enumerate(zip(PIERS, heads)):
        shell(site, web, "飘带 · 分叉斜墩" if i < 3 else "飘带 · 支墩",
              [(x, y, PODIUM-.13) for x, y in foot], head)
    # Infill between the two stems leaves the characteristic V in elevation.
    block = site.part("飘带 · 双肢墩连梁", "tvWhite")
    _section(block, -41.08, -85.93, .578, [(-2.24, PODIUM), (2.94, PODIUM),
             (2.21, PODIUM+4.87), (-1.676, PODIUM+4.87)], -.18, 4.19)
    for x, y, w, d, z in ((-23.49, -61.26, 14.38, 18.62, 24.913), (28.59, -46.2, 11.47, 18.6, 24.78)):
        slab(block, x, y, w, d, z-2.768, z)
    col = Repeat("飘带 · 通高圆柱")
    shaft = col.part("清水混凝土", "tvWhite")
    shaft.cylinder(0, 0, PODIUM-.11, 27.938, .683, 10 if web else 32)
    if not web:
        dark = col.part("分段缝", "granite")
        for joint in range(8):
            dark.cylinder(0, 0, 8.21+joint*2.49, 8.242+joint*2.49, .699, 20)
    for side in (-1, 1):
        for y in (-15, -5.1, 4.8, 14.7, 32.1, 42, 51.9, 61.8, 71.7):
            x = -48.44 if side < 0 else 49.86
            col.poses.append(placement((x, y, 0)))
    col.link()

def foyer(site, web):
    glass = site.part("前厅 · 索网玻璃", "wtGlass")
    cable = site.part("前厅 · 钢索", "deepGlass")
    trim = site.part("前厅 · 白色结构", "tvWhite")
    floor = site.part("前厅 · 展廊与楼面", "bridgeSteel")
    deck = site.part("前厅 · 屋顶", "deck")
    white = site.part("前厅 · 转角墙", "granite")
    deck.prism(LOBBY, 22.37, 22.71)
    post = Repeat("前厅 · 淡色窗梃")
    slab(post.part("陶铝", "paleGranite"), 0, 0, .374, .42, PODIUM, 22.314)
    for i, a in enumerate(LOBBY):
        if i == 4:
            continue
        b = LOBBY[(i+1) % len(LOBBY)]
        f = Front(a, b)
        width = f.width
        n = max(1, round(width / (2.58 if web else 1.71)))
        face = [(*a, PODIUM-.15), (*b, PODIUM-.15), (*b, 22.39), (*a, 22.39)]
        if i in (10, 12, 14, 16, 18, 20, 22):
            white.solid(face, [(0, 1, 2, 3)])
            if not web:
                seams(deck, face, n, 9)
            continue
        glass.solid(face, [(0, 1, 2, 3)])
        seams(cable, face, n, 6 if web else 10, web, width=.115 if web else .057, offset=.045)
        f.box(cable, width/2, PODIUM+.21, width, .309, .462, .068)
        for j in range(0, n, 3 if web else 5):
            post.poses.append(f.place(width*j/n, 0, .115))
        for z in (11.137, 16.47, 22.11):
            if i in (2, 3, 5, 6, 7):
                if not web:
                    f.box(floor, width/2, z, width, .198, .213, .071)
                continue
            f.box(floor, width/2, z, width+.26, 1.148, .826)
            f.box(trim, width/2, z+.083, width+.23, .257, .647, .551)
        if not web and i in (0, 1, 2, 6, 7, 9):
            for j in range(n):
                for k in range(10):
                    p = f.point(j*width/n, PODIUM+1.62*k, .084)
                    cable.box(p, (.147, .102, .13), f.angle)
    post.link()
    # A recessed corner closes the north edge of the glass foyer.
    fin = [(47.11, -37.16), (51.74, -33.85), (49.26, -12.17), (45.03, -14.45)]
    white.prism(fin, PODIUM-.12, 21.11)
    upper = [(51.74, -33.85, 21.11), (49.26, -12.17, 21.11)]
    seams(floor, [(*fin[1], PODIUM), (*fin[2], PODIUM), *reversed(upper)],
          11, 7, web, width=.075 if web else .028, offset=.023)
    slab(trim, -26.48, -43.77, 21.74, 6.432, 10.754, 11.227)
    for x in (-36.44, -29.52, -21.16):
        trim.cylinder(x, -43.771, PODIUM-.108, 22.56, .327, 12)
    # The east foyer is glazed up to the two projecting concrete canopies.
    for a, b in (((-37.51, -54.26), (-16.18, -54.26)), ((-37.51, -29.07), (-37.51, -54.26)),
                 ((-37.51, -29.07), (-20.09, -29.07))):
        face = [(*a, PODIUM), (*b, PODIUM), (*b, 22.71), (*a, 22.71)]
        glass.solid(face, [(0, 1, 2, 3)])
        f = Front(a, b)
        seams(cable, face, round(f.width/2.1), 9, web, width=.116 if web else .068, offset=.075)
        for j in range(3):
            post_position = f.point(f.width*j/3, PODIUM, .111)
            trim.cylinder(*post_position[:2], PODIUM-.24, 22.88, .35, 10)
    slab(deck, -27.03, -40.79, 21.318, 26.986, 22.238, 22.77)
    for s in (-1, 1):
        x = X+s*21.762
        for y in (-51.11, -40.71):
            trim.cylinder(x, y, PODIUM, 22.46, .442, 10 if web else 24)
    # Low rectangular portal opening onto the lake terrace.
    slab(trim, -39.96, -40.118, 5.439, 12.156, 10.636, 11.284)
    for y in (-45.51, -34.83):
        trim.cylinder(-41.951, y, PODIUM, 10.82, .211, 10)
    for i in range(3):
        x = -34.34+i*6.39
        slab(cable, x, -54.47, 4.59, .526, PODIUM, 9.22)
        for k in range(4):
            slab(glass, x+(k-1.5)*1.114, -54.751, 1.026, .143, PODIUM+.164, 9.11)
    for side in (-1, 1):
        for z in (10.52, 15.54):
            x = -41.78 if side < 0 else 46.981
            slab(trim, x, 26.73, 11.74, 100.04, z, z+.597)
            slab(floor, x, 26.73, 11.83, 99.87, z-.138, z+.108)
            if not web:
                x += 5.64 * side
                rails(cable, [(x, -23.1, z+.55), (x, 76.73, z+.55)], width=.064,
                      height=1.184, levels=(.19, .46, .76, .997))
    # The two rear cantilevered rehearsal levels leave an open gallery below.
    slab(white, X, 63.09, 58.24, 50.62, 22.64, 27.61)
    slab(deck, X, 63.09, 58.64, 51.137, 27.609, 27.81)
    for s in (-1,1):
        slab(white, X + 31.04*s, 49.24, 15.748, 65.316, 22.63, 25.473)
        slab(deck, X + 31.04*s, 49.28, 15.844, 65.476, 25.47, 25.667)


def keys(site, web):
    # Eight copper folds with seven continuous glass channels. The fly
    # tower is inclined towards the audience and drops again at the rear.
    shell = Repeat("琴键 · 青铜板")
    copper = shell.part("铜板折面", "pineNeedles")
    edge = shell.part("咬边", "steel")
    pane = Repeat("琴弦 · 通长天窗")
    sky = pane.part("灰蓝玻璃", "tvGlass")
    sash = pane.part("暗钢边框", "deepGlass")
    profile = [(-61.97, 26.61), (7.94, 30.84), (12.42, 40.30),
               (45.01, 39.27), (53.31, 29.24), (86.61, 28.52)]
    base = [(-61.44, 21.65), (86.61, 21.65)]
    _section(copper, 0, 0, pi/2, [*base, *reversed(profile)], -1.564, 1.564)
    glass_top = [(-60.116, 25.942)] + [(y, z-.774) for y, z in profile[1:]]
    _section(sky, 0, 0, pi/2, [(-59.89, 21.65), base[1], *reversed(glass_top)], -1.078, 1.078)
    for i, ((y1, z1), (y2, z2)) in enumerate(zip(profile, profile[1:])):
        for side in (-1, 1):
            x = side * 1.512
            edge.beam((x, y1, z1-.105), (x, y2, z2-.105), .114)
        n = ceil((y2-y1)/(4.16 if web else 1.82))
        if not web:
            seams(edge, [(-1.56, y1, z1-.023), (1.56, y1, z1-.023),
                         (1.56, y2, z2-.023), (-1.56, y2, z2-.023)], 2, n,
                  width=.021, offset=.014)
        (u, a), (v, b) = glass_top[i:i+2]
        channels = [(-1.069, u, a), (1.069, u, a), (1.069, v, b), (-1.069, v, b)]
        seams(sash, channels, 1 if web else 2, n, web, width=.156 if web else .087, offset=.04)
    for i in range(8):
        shell.poses.append(placement((X+(i-3.5)*PITCH, 0, 0)))
        if i != 7:
            pane.poses.append(placement((X+(i-3)*PITCH, 0, 0)))
    shell.link()
    pane.link()
    for s in (-1, 1):
        x = X+s*(3.5*PITCH+1.563)
        plate = site.part("台仓 · 侧板", "steel")
        _section(plate, x, 0, pi/2, [*base, *reversed([(y, z-.174) for y, z in profile])], -.161, .162)
        for y, z in ((8.04, 30.82), (12.54, 39.94), (45.02, 39.27), (53.33, 29.17)):
            slab(plate, x, y, .438, .288, 22.55, z)
        if not web:
            for j in range(20):
                slab(plate, x, 12.65+j*1.672, .431, .051, 23.31, 40.136-.051*j)
    for y in (7.93, 53.36):
        slab(site.part("台仓 · 下部铜幕", "steel"), X, y, 39.973, .76, 22.38, 29.41)


def portals(site, web):
    bronze = site.part("东门 · 青铜板", "pineNeedles")
    metal = site.part("东门 · 索网与收口", "deepGlass")
    recess = site.part("东门 · 门洞暗部", "plaqueInk")
    glass = site.part("东门 · 玻璃", "tvGlass")
    high = 10.26
    slab(recess, X, -54.24, 24.19, 3.52, PODIUM-.12, high+.118)
    slab(metal, X, -58.99, 24.3, 6.26, high-.162, high+.22)
    door = Repeat("东门 · 大堂门扇")
    blue = door.part("玻璃", "deepGlass")
    trim = door.part("门框", "tvSteel")
    slab(blue, 0, -.107, 1.137, .156, PODIUM+.067, high-.17)
    for x in (-.618, .618):
        slab(trim, x, -.171, .068, .111, PODIUM, high)
    slab(trim, 0, -.179, 1.287, .124, high-1.193, high-1.092)
    if not web:
        gold = door.part("拉手", "bronze")
        slab(gold, .452, -.331, .056, .085, PODIUM+.823, PODIUM+1.654)
        for z in (PODIUM + .89, PODIUM + 1.59):
            gold.box((.452, -.235, z), (.042, .152, .042))
    for i in range(-8, 9):
        door.poses.append(placement((X+i*1.257, -56.1, 0)))
    door.link()
    for j in range(8):
        x = X+(j-3.5)*PITCH
        foot = PODIUM if j in (0, 1, 6, 7) else high
        # A slight lean of the head is visible in the lake elevation.
        left, right = x-1.563, x+1.563
        bottom = -59.80 - (foot-PODIUM)*.106
        top = -61.44
        low = [(left, bottom, foot), (right, bottom, foot),
               (right, -54.77, foot), (left, -54.77, foot)]
        cap = [(left, top, 21.65), (right, top, 21.65),
               (right, -54.77, 21.65), (left, -54.77, 21.65)]
        loft(bronze, [low, cap])
        if not web:
            seams(metal, [low[0], low[1], cap[1], cap[0]], 2, 10, width=.025, offset=.011)
        if j == 7:
            continue
        z = PODIUM if j in (0, 6) else high
        face = [(right, -58.94, z), (left+PITCH, -58.94, z),
                (left+PITCH, -59.89, 21.65), (right, -59.89, 21.65)]
        glass.solid(face, [(0, 1, 2, 3)])
        seams(metal, face, 1, 7, web, width=.148, offset=.048)
        for z2 in (10.46, 18.43, 25.2):
            slab(site.part("东门 · 中空板", "steel"), x+PITCH/2, -59.22-(z2-10.46)*.065,
                 2.166, .307, z2-.218, z2+.316)


def podium(site, web):
    base = site.part("东广场 · 台基", "granite")
    seat = site.part("东广场 · 花岗石踏步", "jhGranite")
    trim = site.part("东广场 · 石材压顶", "paleGranite")
    nose = site.part("东广场 · 止滑收边", "wtStone")
    bay = site.part("东广场 · 架空层", "deepGlass")
    cable = site.part("东广场 · 扶手与嵌缝", "tvSteel")
    deck = site.part("东广场 · 铺地", "paleGranite")
    base.prism(PLAZA, .02, PODIUM-.723)
    deck.prism(PLAZA, PODIUM-.724, PODIUM)
    east_steps = 21 if web else 38
    _stairs(seat, -2.335, -82.09, 55.13, PODIUM, 18.61, east_steps)
    for j in range(east_steps):
        z = PODIUM*(j+1)/east_steps
        y = -100.7+18.61*j/east_steps
        slab(nose, -2.335, y+.041, 55.02, .149 if j%4 == 0 else .057, z-.026, z+.012)
    for sign in (-1, 1):
        x = -2.335 + sign*27.635
        trim.beam((x, -100.684, .395), (x, -82.041, PODIUM+.362), .483, .844)
        if not web:
            rails(cable, [(x, -100.684, .716), (x, -82.041, PODIUM+.789)], width=.074,
                  height=.85, pitch=1.4, levels=(.34, .98))
    serial = Repeat("沿江 · 通廊圆柱")
    serial.part("清水混凝土", "tvWhite").cylinder(0, 0, .05, PODIUM-.65, .486, 8 if web else 20)
    for i in range(len(PLAZA)):
        left, right = PLAZA[i], PLAZA[(i+1) % len(PLAZA)]
        if i in (2, 3, 4, 26):
            continue
        f = Front(left, right)
        u = f.width
        f.box(trim, u/2, PODIUM-.627, u+.127, .283, .378, .047)
        if 6 <= i <= 22 or i == 27:
            f.box(bay, u/2, 2.527, u, .297, 4.977, .121)
            count = max(1, round(u / 7.35))
            for j in range(count):
                serial.poses.append(f.place(u*j/count, 0, .451))
            f.box(trim, u/2, PODIUM-.568, u+.745, 1.516, 1.103, .574)
        if web:
            for z in (PODIUM+.284, PODIUM+.984):
                f.box(cable, u/2, z, u, .13, .117)
            count = ceil(u/2.33)
            for j in range(count):
                x = u*j/count
                cable.solid([f.point(x-.061, PODIUM), f.point(x+.061, PODIUM),
                             f.point(x+.061, PODIUM+1.049), f.point(x-.061, PODIUM+1.049)],
                            [(0, 1, 2, 3)])
        else:
            rails(cable, [f.point(0, PODIUM, -.139), f.point(u, PODIUM, -.139)],
                  width=.063, height=1.153, pitch=1.81, levels=(.296, .641, .942))
            corners = [f.point(0, .096), f.point(u, .096), f.point(u, PODIUM-.72), f.point(0, PODIUM-.72)]
            seams(cable, corners, max(1, round(u/1.75)), 3, width=.018)
    serial.link()
    # Two ticket windows in the plinth at the foot of the eastern steps.
    for x, w in ((-39.49, 7.52), (-32.72, 3.58)):
        # Keep both shopfronts flush while the podium behind them turns.
        slab(bay, x, -104.56, w, .318, .361, 4.143)
        for h in (.399, 1.311, 2.123, 3.041, 4.101):
            slab(trim, x, -104.714, w, .146, h, h+.081)
        for s in (-1, 1):
            slab(trim, x+s*w/2, -104.599, .163, .42, .176, 4.196)
    if not web:
        letters = site.part("东广场 · 售票厅标识", "jhTrim")
        # Level the mounting strip against the slight splay of the stone facade.
        slab(base, -39.58, -104.468, 5.65, .138, 4.48, 5.407)
        raised_inscription(letters, "售票厅"[::-1], 0, -104.579, 4.96, .931, .000681, .126, center_x=-40.812)
        lettering(letters, "T I C K E T", -38.126, -104.563, 4.837, 1.875, .328, .103)
        for k in range(1, 27):
            slab(base, k*2.041-29.96, -73.57, .018, 16.913, PODIUM-.04, PODIUM+.017)
        for k in range(9):
            slab(base, -2.34, -80.688+k*1.912, 55.251, .022, PODIUM-.04, PODIUM+.021)
    # Moon Lake entrance on the oblique southern edge.
    face = Front(PLAZA[26], PLAZA[27])
    n = 20 if web else 38
    for i in range(n):
        z = PODIUM*(i+1)/n
        face.box(seat, face.width/2, z/2, face.width, 15.47/n+.022, z, 15.47*(1-(i+.5)/n))
        face.box(nose, face.width/2, z, face.width, .084, .031, 15.47*(1-i/n)-.036)
    for x in (0, face.width):
        trim.beam(face.point(x, .24, 15.47), face.point(x, PODIUM+.27), .469, .614)


def build(web=False):
    site = Assembly("琴台大剧院")
    terrain("琴台 · 大剧院广场", [(-62.4, -106.446), (62.81, -106.446), (73.18, 29.47),
                               (73.31, 80.21), (64.34, 94.78), (48.13, 100),
                               (-45.26, 101.27), (-64.46, 92.61), (-62.68, 24.114),
                               (-84.73, 18.76), (-94.09, -1.547), (-81.244, -36.83), (-63.47, -70.38)])
    podium(site, web)
    foyer(site, web)
    keys(site, web)
    portals(site, web)
    arms(site, web)
    return site.finish()
