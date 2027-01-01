"""汉口江滩 · 知音号

120 m bow to stern, 22 m beam. Four deck levels reach the 15 m roof.
The two raked funnels, masts and spars rise above that line. The scan
also includes the boarding pontoon. Register the ship's axis alone.
Local X runs upstream to the bow, and -Y faces the Hankou bank.
"""
from math import atan2, cos, pi, sin, tau

from mathutils import Matrix

from crossings import segment
from gardens import Assembly, loft, rails, slab
from mesh import Part, placement
from tower import raised_inscription
from zhonghua import rounded


REFERENCE = (Matrix.Translation((0, 0, -.355)) @ Matrix.Scale(120, 4)
             @ Matrix.Translation((0, -.183, .115)))
DIRECTION = (.751, -1, .368)
SUN = (-.775, .682, -.883)
EXPOSURE = .045
BACKDROP = (.199, .316, .333, 1)
DETAILS = (
    ("bows", "艏楼 · 船名与起锚机", (42.7, -2.61, 5.09), (.728, -1, .451), 39.5),
    ("promenade", "舷侧 · 连廊与客舱", (1.24, -8.17, 8.539), (-.681, -1, .173), 27.2),
    ("stacks", "艉部 · 双烟囱与拉索", (-27, 0, 15.1), (-.772, -1, .442), 38.4),
)
SIDES = (-1, 1)
# The parallel body continues for over half the ship. A short round transom
# and a much longer curved entry distinguish the two ends in silhouette.
PORT = ((-60, -5.28), (-59.31, -7.73), (-57.5, -9.48), (-54.54, -10.62),
        (-51, -11), (27, -11), (34, -10.73), (40, -10.04), (48, -8.24),
        (53.52, -6.01), (57.18, -3.66), (59.24, -1.58), (60, 0))
HULL = PORT + tuple((x, -y) for x, y in reversed(PORT[:-1]))


def curved(site, key, name, x0, x1, width, r, low, high, web):
    line = [(x+(x0+x1)*.5, y) for x, y in rounded(x1-x0, width, r, web)]
    site.part(name, key).prism(line, low, high)
    return line


def bulwark(part, path, z, height, thickness):
    for a, b in zip(path, path[1:]):
        part.beam((*a, z+height/2), (*b, z+height/2), thickness, height)


def hull(site, web):
    iron = site.part("艏艉 · 铆接船板", "tvScreen")
    cream = site.part("船舷 · 奶白压边", "jhTrim")
    deck = site.part("甲板 · 木面", "brownAshlar")
    loft(iron, [[(x*u, y*v, z) for x, y in HULL] for u, v, z in (
        (.951, .843, -1.718), (.992, .977, .312), (1., 1., 4.169))])
    # Continuous boot topping above the water, not a solid plinth beneath the vessel.
    site.part("船舷 · 水线", "bronze").prism([(x*.9955, y*.991) for x, y in HULL], .315, .481)
    deck.prism([(x*.998, y*.995) for x, y in HULL], 4.096, 4.217)
    bulwark(cream, HULL+HULL[:1], 4.139, .198, .193)
    for s in SIDES:
        fore = [(x, y*s) for x, y in PORT[6:]]
        bulwark(cream, fore, 4.175, .879, .156)
        bulwark(iron, fore, 5.011, .107, .167)
        slab(cream, -17, s*10.971, 67.3, .24, 1.496, 4.071)
        slab(site.part("船舷 · 客舱舱口", "deepGlass"), -17, s*11.11, 66.47, .088, 2.29, 3.39)
        if web:
            for i in range(16):
                slab(cream, -48.55+i*4.19, s*11.162, 2.824, .13, 2.242, 3.47)
        else:
            for i in range(24):
                slab(cream, -49.26+i*2.81, s*11.163, 2.012, .122, 2.22, 3.474)
            for i in range(-14, 9):
                slab(iron, i*3.355, s*10.964, .06, .093, .773, 4.147)
            for x in (21, 25.4, 29.8):
                y = 10.949 if x < 26 else 10.875
                for r, d, key in ((.451, .245, "bronze"), (.341, .279, "tvScreen")):
                    ring = Part("舷窗 · " + key, key)
                    ring.cylinder(0, 0, -.11, d, r, 20)
                    ring.instance([segment((x, s*y, 2.75), (x, s*(y+1), 2.75))])
    if web:
        return
    for s in SIDES:
        # Lay each raised letter tangent to the curved bow, in reading order.
        for i, char in enumerate("知音號"):
            x = 44.28+(i-1)*1.62*s
            name = Part("船名 · "+char, "enamelWhite")
            raised_inscription(name, char, 0, 0, 0, 1.41, .001384, .056)
            angle = atan2(1.8, 8)*s + (pi if s < 0 else 0)
            name.instance([placement((x, s*(-10.04+(x-40)*.225+.034), 3.227), angle)])
    for i in range(-9, 10):
        end = 59.26 - .143*i*i
        slab(iron, (end+41)/2, .84*i, end-41, .017, 4.21, 4.226)


def cabins(site, web):
    white = site.part("客舱 · 白漆舱壁", "enamelWhite")
    metal = site.part("客舱 · 立柱", "jhTrim")
    brass = site.part("栏杆 · 黄铜", "bronze")
    windows = site.part("客舱 · 深色舷窗", "jhWindow")
    for floor, z in enumerate((4.21, 7.765, 11.32)):
        start, end = (-56.9, 39.2) if floor != 2 else (-47.32, 38.77)
        room_w = 15.95 if floor < 2 else 15.36
        curved(site, "enamelWhite", "客舱 · 圆角舱壁", start, end, room_w, 3.66, z-.025, z+3.412, web)
        path = curved(site, "jhTrim", "外廊 · 甲板外缘", start-1.52, end+1.41,
                      20.24 if floor < 2 else 17.18, 4.01, z+3.112, z+3.558, web)
        if not web:
            curved(site, "brownAshlar", "外廊 · 木铺面", start-1.392, end+1.31,
                   20.001 if floor < 2 else 16.956, 3.85, z+3.505, z+3.604, web)
        # Rounded band of navigation windows on the top deck, individual
        # cabin windows on the two decks below.
        if floor == 2:
            curved(site, "deepGlass", "驾驶台 · 弧面风挡", 29, end+.063,
                   room_w+.17, 3.69, z+.929, z+2.522, web)
        else:
            for i in range(-3, 4):
                slab(windows, end+.014, i*1.39, .089, 1.04, z+1.168, z+2.379)
        for s in SIDES:
            a, b = start+4.45, end-4.34
            if floor < 2:
                for i in range(15):
                    slab(metal, a+(b-a)*i/14, s*9.835, .132, .13, z-.11, z+3.259)
                if floor == 0:
                    rails(brass, [(a, s*10.536, z-.047), (b, s*10.536, z-.047)],
                          1.023, 5 if web else 1.28, .064, (1,) if web else (.23,.59,1))
            if web:
                slab(windows, (a+b)/2, s*room_w/2, b-a, .133, z+1.101, z+2.382)
                for i in range(16):
                    slab(white, a+(b-a)*i/15, s*(room_w/2+.076), 2.58, .136, z+.991, z+2.474)
            else:
                for i in range(1, 26):
                    x = a+i*(b-a)/26
                    if floor == 2 and x>28.1:
                        continue
                    y = s*room_w/2
                    if i%5 == 2:
                        slab(site.part("客舱 · 柚木门", "qcWood"), x, y, 1.14, .185, z+.02, z+2.357)
                        slab(windows, x, y+s*.113, .788, .063, z+1.13, z+2.17)
                        slab(brass, x+.434, y+s*.126, .083, .113, z+.931, z+1.162)
                    else:
                        slab(metal, x, y, 1.345, .162, z+.999, z+2.397)
                        slab(windows, x, y+s*.088, 1.127, .08, z+1.105, z+2.304)
                        slab(white, x, y+s*.131, 1.23, .047, z+2.043, z+2.104)
                for i in range(10):
                    slab(metal, start+3.91+(end-start-7.82)*i/9, s*(room_w/2+.051),
                         .174, .2, z+.025, z+3.267)
                if floor < 2:
                    for i in (range(-3, 4) if s == 1 else ()):
                        slab(metal, start-.954, i*1.836, .119, .119, z-.129, z+3.228)
                    slab(metal, end+.842, s*4.781, .151, .163, z-.127, z+3.238)
            if floor == 2:
                for i in (range(-3, 4) if s == 1 else ()):
                    slab(metal, end+.095, i*1.333, .125, .127, z+.893, z+2.671)
                slab(metal, end-.91, s*6.701, .195, .195, z+.917, z+2.678)
        outline = [(x*.993, y*.986, z+3.536) for x, y in path]
        if not web:
            rails(brass, outline+outline[:1], 1.049, 1.145, .065, (.19,.496,.735,1))
        else:
            for s in SIDES:
                y = s*(9.99 if floor<2 else 8.467)
                slab(brass, -8., y, 84.2, .147, z+4.398, z+4.572)
                for i in range(-4, 5):
                    slab(brass, -8.+10.34*i, y, .101, .104, z+3.43, z+4.494)
    if not web:
        for i in range(-4, 5):
            slab(metal, -56.904, 1.102*i, .162, .699, 8.883, 10.342)


def funnels(site, web):
    white = site.part("烟囱 · 基座", "jhTrim")
    rail = site.part("烟囱 · 拉索", "steel")
    for x in (-36.31, -19.63):
        slab(white, x, 0, 7.21, 6.33, 14.79, 15.37)
        for z0, z1, r, material in ((15.22,15.91,2.49,"tvScreen"), (15.85,20.316,2.123,"ochre"),
                                      (20.265,22.69,2.156,"tvScreen")):
            # Offset successive circular sections for a slight aft rake.
            loft(site.part("烟囱 · 筒身", material),
                 [[(x+cos(i*tau/n)*r-.112*(z-15.32), sin(i*tau/n)*r, z)
                   for i in range(n)] for n in (12 if web else 32,) for z in (z0,z1)])
        if web:
            continue
        for i in range(6):
            c, s = cos(tau*i/6), sin(tau*i/6)
            rail.beam((x+1.976*c-.514, 1.976*s, 20.037),
                      (x+6.54*c, 6.54*s, 14.79), .044)
        for h in (16.35, 17.32, 18.29, 19.26, 20.21, 22.574):
            key = "oldOchre" if h<20.22 else "ink"
            site.part("烟囱 · 包箍", key).cylinder(x-.112*(h-15.32), 0, h, h+.061, 2.18, 32)
    # Two slender, stayed signal masts. Keep the centre of the open roof clear.
    for x, top in ((-44.21, 23.61), (32.74, 20.2)):
        white.cylinder(x, 0, 14.751, top, .157 if web else .097, 8)
        if not web:
            for s in SIDES:
                rail.beam((x, 0, top-.54), (x+s*2.8, s*4.41, 14.852), .038)
                slab(white, x, s*1.282, .09, 2.655, top-1.28, top-1.19)
    if not web:
        for s in SIDES:
            for i in range(8):
                x = -10 + 5.512*i
                slab(rail, x, s*7.553, .099, .098, 14.798, 16.839)
                rail.beam((x, s*7.555, 16.727), (x+.492, s*7.555, 16.92), .093)
                slab(white, x+.441, s*7.555, .387, .234, 16.83, 17.074)


def safety_gear(site):
    # The red-and-white lifebuoys hang seaward of the brass promenade rail.
    for s in SIDES:
        for x in (-36, -11, 14, 29):
            for z, y in ((4.787, 10.557), (8.353, 9.997)):
                for j in range(20):
                    color = "jhTrim" if j % 5 == 0 else "redPantile"
                    part = site.part("外廊 · 救生圈", color)
                    points = [(x+.372*cos(i*tau/20), s*y, z+.372*sin(i*tau/20))
                              for i in (j, j+1)]
                    part.beam(*points, .149)
    # Lights and short davits at the aft edge, visible from both banks.
    white = site.part("艉部 · 甲板灯", "enamelWhite")
    for s in SIDES:
        for i in range(5):
            x, y = -52.55+i*4.81, s*8.97
            slab(white, x, y, .093, .11, 11.272, 13.162)
            white.beam((x, y, 13.111), (x, y+s*.447, 13.414), .091)
            white.cylinder(x, y+s*.38, 13.275, 13.538, .148, 8)


def windlass(site, web):
    iron = site.part("锚机 · 卷筒", "ink")
    for s in SIDES:
        for x in (43.5, 49.7):
            for t in SIDES:
                iron.cylinder(x+.317*t, s*(6.37 if x<46 else 4.136), 4.16, 4.768, .21, 8)
                iron.cylinder(x+.317*t, s*(6.37 if x<46 else 4.136), 4.735, 4.861, .278, 8)
        slab(iron, 46.1, s*1.62, 2.36, 2.62, 4.191, 4.525)
        for t in SIDES:
            slab(iron, 46.1, s*1.62+t*.743, .819, .157, 4.421, 5.329)
        axle = Part("锚机 · 绞盘", "tvScreen")
        axle.lathe([(.46, 0), (.464,.218), (.286,.238), (.286,1.62),
                    (.464,1.641), (.464,1.88)], sides=12)
        axle.instance([segment((46.1, s*1.62-.94, 5.13), (46.1, s*1.62+.94, 5.13), 1.88)])
        if not web:
            iron.beam((46.151, s*1.624, 4.926), (51.89, s*3.416, 4.255), .169)
            iron.cylinder(51.89, s*3.416, 4.159, 4.339, .367, 18)
            for x in (48.37, 54.55):
                y = (8.04 if x < 50 else 5.324)*s
                for r, d, key in ((.272,.166,"oldOchre"), (.221,.206,"tvScreen")):
                    rim = Part("艏缆孔 · "+key, key)
                    rim.cylinder(0, 0, -.202, d, r, 16)
                    rim.instance([segment((x,y,4.654), (x+.38,y+s*.925,4.654))])
    if not web:
        slab(iron, 55.72, 0, .131, .143, 4.119, 6.225)


def build(web=False):
    site = Assembly("知音号")
    hull(site, web)
    cabins(site, web)
    funnels(site, web)
    windlass(site, web)
    if not web:
        safety_gear(site)
    return site.finish()
