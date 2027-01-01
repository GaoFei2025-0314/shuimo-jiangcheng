"""湖北工业大学图书馆 · 七层馆舍与两座采光庭院。

Register the four cornices of the Tripo scan to OSM 475046228 and the
oblique photographs. The scan fills in both courts and absorbs a lamp
above the north wing. Use the roof plan to separate the four reading
blocks, and the south view for the five ranks of shaded glazing. Heights,
connecting galleries and the north entrance are photographic estimates.
"""
from math import pi

from mathutils import Matrix

from gardens import Assembly, flight, rails, slab
from hankou_facades import Front, Repeat
from industrial import ground
from mesh import placement

REFERENCE = (Matrix.Translation((0, 0, 36.014)) @ Matrix.Rotation(-pi / 2, 4, "Z")
             @ Matrix.Diagonal((92.1, 145.39, 117.95, 1))
             @ Matrix.Translation((.068, -.0151, -.1112)))
DIRECTION = (.573, -1, .388)
SUN = (-.642, .867, -.928)
EXPOSURE = -.137
DETAILS = (
    ("glass", "南门 · 挑出的玻璃方厅", (0, -31.046, 17.827), (.091, -1, .089), 57.721),
    ("cornice", "阅览室 · 转角横窗与石材挑檐", (42.16, -35.664, 23.105), (.724, -1, .298), 37.784),
    ("courts", "屋顶 · 天井与两侧连廊", (0, 1.162, 21.34), (-.211, -.414, 1), 105.439),
)
SIGNS = (-1, 1)
GAP = 11.226
MODULE = 5.134
BOTTOM = 9.829
TOP = BOTTOM + 5*MODULE
CX, CY = 30.613, 23.677
WIDTH, DEPTH = 38.774, 27.235
LANDING = 5.268


def reading(web):
    """A single linked room stack. Local south and west facades wrap the corner."""
    wing = Repeat("阅览翼")
    stone = wing.part("石材幕墙", "jhGranite")
    nose = wing.part("水平檐带", "paleGranite")
    glass = wing.part("横窗", "tvGlass")
    steel = wing.part("玻璃压条", "bridgeSteel")
    dark = wing.part("遮阳板", "jhWindow")
    door = wing.part("入口", "deepGlass")
    trim = wing.part("窗边", "granite")
    a, b = WIDTH/2, DEPTH/2
    slab(stone, .073, .103, WIDTH-.668, DEPTH-.648, .028, BOTTOM+.439)
    slab(trim, .098, .124, WIDTH-.617, DEPTH-.617, .011, 1.287)
    slab(glass, 0, 0, WIDTH, DEPTH, BOTTOM-.338, TOP-.279)
    slab(stone, a-.371, 0, .852, DEPTH+1.164, BOTTOM-.513, TOP+.278)
    for s in SIGNS:
        slab(steel, a-.783, s*(b+.112), .133, .219, BOTTOM-.328, TOP-.068)
    # The inner end frame is solid. The outer corner remains transparent.
    slab(stone, a-.738, 0, 1.74, DEPTH+.091, 1.17, BOTTOM+.202)
    for level in range(6):
        height = BOTTOM+MODULE*level
        slab(nose, -.407, 0, WIDTH+.987, DEPTH+1.286, height-.442, height+.515)
        if not web:
            slab(trim, -.392, 0, WIDTH+1.024, DEPTH+1.34, height-.449, height-.356)
    slab(trim, -.418, 0, WIDTH+.578, DEPTH+.899, TOP+.471, TOP+.586)
    slab(steel, 2.371, 3.573, 24.44, 2.612, TOP+.54, TOP+.781)
    if not web:
        slab(trim, 12.438, 5.35, 6.872, 6.411, TOP+.537, TOP+1.393)
        slab(nose, 12.438, 5.35, 7.111, 6.622, TOP+1.361, TOP+1.603)
        for i in range(5):
            slab(dark, -6.617+i*1.649, 3.783, 1.437, 1.224, TOP+.716, TOP+1.131)
    corners = ((-a, -b), (a, -b), (a, b), (-a, b))
    for k in (0, 1, 2, 3):
        face = Front(corners[k], corners[(k+1) % 4])
        if k != 1:
            n = 3 if k != 3 else 2
            for i in range(n):
                span = face.width/(n+1)
                face.box(door, (i+1)*span, 6.816, span*.76, .392, 4.461, -.262)
                if not web:
                    for j in (-2, -1, 0, 1, 2):
                        face.box(steel, (i+1)*span+j*span*.138, 6.88, .084, .165, 4.393, -.017)
            face.box(door, face.width*.5, 2.91, face.width*.805, .401, 1.96, -.269)
            if web:
                for i in range(5):
                    face.box(dark, face.width*.5, BOTTOM+MODULE*(i+.56), face.width-.094, .197, .213, .072)
                continue
            for i in range(5):
                for j in range(1, 6):
                    z = BOTTOM+MODULE*i+.5+j*.692
                    offset = -.447 if k == 0 else .447 if k == 2 else 0
                    face.box(dark, face.width*.5+offset, z, face.width+.17-2*abs(offset), .232, .109+.002*k, .109)
            panels = round(face.width/1.194)
            for j in range(panels):
                face.box(steel, face.width*(j+.22)/panels, 22.648, .079, .154, 25.895, .042)
        elif not web:
            for j in range(18):
                face.box(trim, (j+.5)*face.width/18, 22.756, .035, .106, 25.62, .212)
        if not web:
            for j in range(1, 6):
                z = BOTTOM+MODULE*j
                face.box(steel, face.width*.5, z+.377, face.width-.037, 1.433, .046+.003*k, .002)
    return wing


def glass_hall(site, web):
    dark = site.part("门厅 · 落地窗", "deepGlass")
    steel = site.part("门厅 · 玻璃肋", "bridgeSteel")
    clear = site.part("门厅 · 蓝玻璃", "tvGlass")
    cap = site.part("中庭 · 铝板", "wtSash")
    stone = site.part("中庭 · 侧框", "paleGranite")
    slab(dark, 0, .943, GAP*2+.183, 57.293, .032, 33.11)
    slab(cap, 0, .959, GAP*2+.266, 57.864, 33.064, 33.485)
    slab(stone, 0, -27.407, GAP*2+.653, 5.912, .056, LANDING-.066)
    slab(dark, 0, -29.388, GAP*2+.198, 3.14, LANDING-.173, 10.842)
    slab(steel, 0, -30.973, GAP*2+.281, 1.68, 10.576, 11.074)
    slab(clear, 0, -29.292, 16.915, 9.941, 10.974, 32.862)
    slab(cap, 0, -29.317, 17.11, 10.023, 32.783, 33.047)
    slab(steel, 0, -32.581, 17.236, 3.649, 10.82, 11.177)
    for s in SIGNS:
        slab(clear, s*9.997, -28.444, 3.012, 5.276, 10.831, 31.73)
        slab(steel, s*10.098, -31.144, 2.669, .231, 10.719, 11.118)
        for j in range(9):
            z = 11.102+j*2.57
            slab(steel, s*9.982, -31.053, 2.942, .238, z-.088, z+.073)
    for j in range(12):
        x = (j-5.5)*1.532
        slab(steel, x, -34.249, .102, .189, 11.025, 33.019)
        slab(steel, x, -30.964, .13, .242, LANDING-.043, 10.823)
    for j in range(12):
        z = 11.1+j*1.973
        slab(steel, 0, -34.373, 16.937, .161, z-.071, z+.072)
    if not web:
        for j in range(3):
            slab(steel, 0, -30.974, GAP*2+.121, .251, 6.518+1.442*j, 6.631+1.442*j)
        for j in range(4):
            x = (j-1.5)*3.063
            slab(cap, x, -31.052, 2.933, .224, LANDING, 8.318)
            slab(dark, x, -31.161, 2.695, .216, LANDING-.021, 8.11)
            slab(steel, x, -31.266, .126, .202, LANDING-.028, 8.187)
        for j in range(6):
            slab(steel, 0, 29.648, GAP*2-.21, .231, 5.167+5.41*j, 5.441+5.41*j)
    # The light strip and roof plant are visible between the open courts.
    slab(stone, 0, 3.713, 16.22, 16.473, 33.454, 34.115)
    slab(dark, 0, 3.72, 14.683, 14.906, 34.072, 34.228)
    for i in range(7):
        slab(cap, (i-3)*2.452, 3.715, .144, 15.517, 34.099, 34.484)
        slab(cap, 0, 3.73+(i-3)*2.503, 15.416, .176, 34.107, 34.538)

def galleries(site, web):
    stone = site.part("连廊 · 立柱", "jhGranite")
    dark = site.part("连廊 · 落地玻璃", "deepGlass")
    lip = site.part("连廊 · 雨篷", "paleGranite")
    bar = site.part("连廊 · 龙骨", "bridgeSteel")
    for x, width in ((-37.527, 8.421), (39.345, 11.944)):
        slab(dark, x, 0, width, 22.611, .037, 32.521)
        for j in range(7):
            z = 4.965+4.569*j
            slab(lip, x, 0, width+1.126, 21.808, z-.331, z+.237)
        for s in SIGNS:
            slab(stone, x+s*(width*.5-.58), 1.25, 1.238, 1.218, .018, 32.403)
            if not web:
                for j in range(11):
                    slab(bar, x+s*width*.5, (j-5)*1.841, .293, .12, 1.133, 32.573)
    for s in SIGNS:
        slab(lip, s*23.047, .541, 23.948, 22.357, .01, .283)
        for i in range(6):
            z = 5.089+5.131*i
            slab(bar, s*11.236, .541, .309, 20.761, z-.377, z+.176)


def stairs(site, web):
    stone = site.part("南阶 · 石材", "jhGranite")
    tread = site.part("南阶 · 踏步", "granite")
    wall = site.part("南阶 · 挡墙", "wtStone")
    rail = site.part("南阶 · 玻璃栏杆", "wtGlass")
    steel = site.part("南阶 · 扶手", "wtSash")
    slab(stone, 0, -36.672, 90.312, 11.675, .018, LANDING-.105)
    slab(tread, 0, -38.828, 90.624, 7.812, LANDING-.137, LANDING)
    slab(tread, 0, -32.869, 22.688, 4.496, LANDING-.169, LANDING+.008)
    flight(tread, 0, -54.553, 74.712, 11.923, .023, LANDING+.01, 11 if web else 33)
    slab(wall, 0, 35.913, 24.215, 13.624, .018, 1.283)
    if not web:
        edge = site.part("南阶 · 防滑条", "wtStone")
        for i in range(33):
            z = .023+(LANDING-.013)*(i+1)/33
            slab(edge, 0, -54.536+i*11.923/33, 74.659, .108, z-.058, z+.004)
    for s in SIGNS:
        x = s*37.583
        site.part("南阶 · 斜坡", "jhGranite").beam((x, -54.738, .364), (x, -42.536, LANDING+.198), .593)
        for i in range(9):
            h = LANDING*(i+1)/9
            slab(wall, x, -54.526+(i+.5)*1.346, .544, 1.346, .027, h*.946)
        slab(rail, 45.078*s, -39.876, .244, 5.827, LANDING-.076, LANDING+1.065)
        slab(rail, 41.028*s, -42.58, 8.336, .227, LANDING-.077, LANDING+1.069)
        if not web:
            rails(steel, [(37.206*s, -42.63, 5.227), (45.067*s, -42.63, 5.227),
                          (45.067*s, -36.966, 5.227)], 1.173, 1.376, .092, (1,))


def build(web=False):
    ground("湖工大 · 石材广场", 105.182, 99.18, y=-6.426)
    site = Assembly("湖北工业大学图书馆")
    stack = reading(web)
    stack.poses = [placement((s*CX, t*CY, 0), pi if s > 0 else 0)
                   for s in SIGNS for t in SIGNS]
    stack.link()
    glass_hall(site, web)
    galleries(site, web)
    stairs(site, web)
    site.finish()
