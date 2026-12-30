"""晴川饭店 · 龟山东麓的临江客房楼

Align the guest-room stack, not the large slab that Tripo made of the
riverfront. The tower and two-storey podium are separate mapped polygons.
The 24 levels use the architect's transfer floor, suites and sky restaurant.
Published heights vary from 86.6 to 88.6 m. Adopt the former up to the sign.
"""
from math import hypot, pi

from mathutils import Matrix

from crossings import repeat
from gardens import Assembly, flight, rails, slab
from industrial import lettering
from mesh import placement


CX, CY = -26.62, 3.04
REFERENCE = (Matrix.Translation((CX, CY, 86.6)) @ Matrix.Rotation(-pi/2, 4, 'Z')
             @ Matrix.Scale(139.8, 4) @ Matrix.Translation((-.224, -.002, -.40167)))
DIRECTION = (.56, -1, .42)
SUN = (-.82, .84, -1.06)
EXPOSURE = -.13
DETAILS = (
    ("suites", "临江套房 · 折角窗带", (CX+11.05, CY-6.5, 65.7), (.76, -1, .278), 37.6),
    ("lounge", "观景餐厅 · 屋顶灯箱", (CX, CY, 77.89), (-.25, -1, .139), 51),
    ("garden", "裙楼 · 退台与屋顶花园", (18, -7, 7.35), (.41, -1, .68), 73.2),
)
SIDES = (-1, 1)
PODIUM = ((-50.81, -13.54), (-21.52, -13.54), (-21.52, -24.43),
          (51.34, -24.43), (51.34, 11.75), (37.05, 43.44), (-5.42, 24.65),
          (-50.81, 24.65))
ROOMS = ((-16.49, -12.0), (16.49, -12.), (16.49, -8.28), (20.77, -8.28),
         (20.77, 9.97), (16.37, 9.97), (16.37, 11.76), (-16.37, 11.76),
         (-16.37, 9.97), (-20.77, 9.97), (-20.77, -8.28), (-16.49, -8.28))


def edge(a, b, z):
    x, y = a
    return (x, y, z), (*b, z)


def terrace(site, web):
    stone = site.part("裙楼 · 柱网", "paleGranite")
    face = site.part("裙楼 · 砂岩腰线", "jhGranite")
    glass = site.part("裙楼 · 长窗", "wtGlass")
    slab_color = site.part("裙楼 · 铺地", "deck")
    glass.prism(PODIUM, .093, 8.89)
    for z, top in [(-.388, .421), (3.49, 4.58), (7.69, 9.21)]:
        face.prism([(x*1.012, y*1.026) for x, y in PODIUM], z, top)
    slab_color.prism(PODIUM, 9.177, 9.288)
    railing = site.part("屋顶花园 · 扶手", "tvSteel")
    for i, a in enumerate(PODIUM):
        b = PODIUM[(i+1) % len(PODIUM)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = hypot(dx, dy)
        n = round(length / 5.82)
        for j in range(n):
            slab(stone, a[0]+dx*j/n, a[1]+dy*j/n, .62, .62, .295, 8.32)
            if not web:
                for t in (.25, .5, .75):
                    slab(stone, a[0]+dx*(j+t)/n, a[1]+dy*(j+t)/n, .14, .14, .315, 8.4)
        if not web:
            rails(railing, edge(a, b, 9.259), 1.056, 1.26, .071, (.21, .65, 1))
    if not web:
        # Slender frames behind the heavy column grid, with a glazed transom.
        trim = site.part("裙楼 · 窗上亮子", "steel")
        for a, b in zip(PODIUM, PODIUM[1:]+PODIUM[:1]):
            for z in (2.96, 7.11):
                trim.beam(*edge(a, b, z), .099)
        for x, y, w, d in ((14.9, .52, 36, .47), (4.52, 15.44, 17., .47),
                           (31, 21.62, 9.14, .47), (23.4, 6.22, .47, 11.8)):
            slab(stone, x, y, w, d, 9.26, 9.638)
        for i in range(3):
            x = 4.94 + i*6.42
            for j in range(15):
                slab(slab_color, x+j*.363, 7.41, .331, 6.42, 9.278, 9.342)
        for i in range(9):
            x = 16.0 + i*1.2
            slab(stone, x, -24.65, .12, .44, .336, 3.67)
        steel_frame = site.part("临江门廊 · 平挑檐", "tvWhite")
        slab(steel_frame, 21.25, -25.39, 15.19, 2.48, 3.55, 3.878)
        for x in (14.4, 28.1):
            slab(steel_frame, x, -26.04, .279, .279, .05, 3.79)
    # The driveway and low canopy run along the uphill side.
    slab(face, -26., 29., 28., 9.22, 4.57, 5.41)
    for i in (-1, 1):
        for x in (-36.5, -15.5):
            stone.cylinder(x, 29.35+i*2.74, .0, 4.698, .359, 12)
    flight(stone, 26, -26.38, 14.2, 2.16, -.04, .414, 3)
    for x in (19, 26, 33):
        slab(face, x, -24.88, .54, .54, .012, 4.43)
    # Cooling-tower screens, covered walk and long beds on the river terrace.
    slab(site.part("冷却塔 · 百叶后衬", "steel"), 44.41, -.92, 10.28, 29, 9.21, 13.58)
    slab(face, 44.41, -.92, 10.56, 29.26, 13.51, 13.81)
    for s in SIDES:
        for j in range(5 if web else 17):
            slab(face, 39.33 + j*10.16/(4 if web else 16), -.92+s*14.52,
                 .227, .38, 9.27, 13.56)
        for j in range(10 if web else 43):
            slab(face, 44.41+s*5.14, -15.30+j*28.76/(9 if web else 42),
                 .38, .213, 9.272, 13.68)
    for x, y, w, d in ((10, -20.4, 53, 1.83), (35.6, -2.15, 2.58, 31), (15, 12., 18, 3.93)):
        slab(stone, x, y, w, d, 9.267, 9.93)
        slab(site.part("屋顶花园 · 植槽", "pineNeedles"), x, y, w-.41, d-.37, 9.879, 10.37)
    canopy = site.part("屋顶花园 · 亭廊", "tvWhite")
    slab(canopy, 13.1, -8.28, 36.12, 6.59, 12.34, 12.67)
    for s in SIDES:
        for i in range(9):
            slab(canopy, -4.2+i*4.27, -8.28+s*2.61, .217, .217, 9.274, 12.45)
    if not web:
        for i in range(28):
            slab(canopy, -4.42+i*1.295, -8.28, .12, 6.78, 12.61, 12.83)


def storey(step, count, z, web):
    """Share one stepped strip of glazing across equal-height storeys."""
    unit = Assembly("客房带 " + str(count))
    belt = unit.part("水平挑板 · 淡砂色面砖", "jhTrim")
    glazing = unit.part("横窗 · 江面反光", "wtGlass")
    sill = unit.part("窗下 · 阴线", "steel")
    mullions = unit.part("铝合金 · 分格", "tvSteel")
    recess = [(x*.964, y*.947) for x, y in ROOMS]
    glazing.prism(recess, .080, step-.517)
    belt.prism(ROOMS, step-1.163, step+.172)
    sill.prism([(x*.981, y*.98) for x, y in ROOMS], step-1.249, step-1.14)
    if not web:
        for a, b in zip(recess, recess[1:]+recess[:1]):
            dx, dy = b[0]-a[0], b[1]-a[1]
            n = max(1, round(hypot(dx, dy) / 1.514))
            for i in range(n):
                w = .129 if i%2 == 0 else .065
                slab(mullions, a[0]+dx*i/n, a[1]+dy*i/n, w, w, .089, step-1.177)
            mullions.beam(*edge(a, b, step-1.67), .061)
        for s in SIDES:
            slab(belt, 0, (-11.39 if s < 0 else 11.16), 31.88, .27, .115, .37)
            slab(sill, s*18.5, -7.89, 3.19, .062, .127, .338)
    repeat(unit, [placement((CX, CY, z+i*step)) for i in range(count)])
    return z + count*step


def lantern(site, web, level):
    glass = site.part("观景餐厅 · 玻璃幕墙", "jhWindow")
    screen = site.part("楼阁 · 天际线", "enamelWhite")
    steel = site.part("屋顶 · 框架", "steel")
    slab(glass, CX, CY, 32.4, 21.68, level+.08, 72.65)
    slab(screen, CX, CY, 33.55, 22.74, 71.77, 75.32)
    for s in SIDES:
        slab(glass, CX+s*18.07, CY+.93, 4.352, 16.52, level+.055, 72.87)
        slab(screen, CX+s*18.15, CY+.93, 5.18, 18.21, 71.38, 73.29)
        if not web:
            for i in range(-9, 10):
                slab(steel, CX+1.738*i, CY+s*10.836, .142, .141, level, 71.91)
            for i in range(-5, 6):
                slab(steel, CX+s*20.24, CY+.93+i*1.56, .13, .144, level, 71.88)
            rails(steel, [(CX+s*20.6, CY-8.08, 73.26), (CX+s*20.6, CY+9.95, 73.26)],
                  1., 1.15, .064, (.5, 1))
    for w, d, z0, z1, part in ((23.72, 17.91, 75.25, 77.73, glass),
                               (24.61, 18.77, 77.14, 78.89, screen),
                               (18.39, 13.5, 78.74, 81.42, glass),
                               (21.51, 16.6, 81.03, 86.535, screen)):
        slab(part, CX, CY, w, d, z0, z1)
    for s in SIDES:
        for i in (-1, 1):
            slab(steel, CX+s*11.32, CY+i*8.5, .52, .58, 75.28, 77.46)
    # Lettering is reconstructed as separate solids, not baked into the wall.
    for s in SIDES:
        slab(steel, CX, CY, 21.6, 16.72, 83.707+s*2.75, 83.85+s*2.75)
    if not web:
        glassbars = site.part("高层 · 窗槛与压边", "tvSteel")
        for s in SIDES:
            for y, z, w, bottom, end in ((10.84, 70.90, 32.4, level+.09, 71.92),
                                         (8.949, 76.69, 23.72, 75.31, 77.3),
                                         (6.75, 80.56, 18.39, 78.78, 81.25)):
                slab(glassbars, CX, CY+s*y, w, .115, z, z+.092)
                for j in range(-6, 7):
                    slab(glassbars, CX+j*w/13, CY+s*y, .091, .105, bottom, end)
            for n in range(1, 15):
                slab(steel, CX+16.7*(n/7.5-1), CY+s*11.374, .037, .065, 71.81, 75.3)
            for z in (81.92, 85.71):
                slab(steel, CX, CY+s*8.302, 21.45, .058, z, z+.025)
        for i in range(-5, 6):
            slab(steel, CX+i*2.111, CY-8.293, .043, .034, 81.14, 86.5)
        sign = site.part("楼顶 · 绿色店招", "qcPaint")
        slab(sign, CX-6.601, CY-8.373, 3.81, .192, 81.88, 85.67)
        lettering(screen, "H", CX-6.6, CY-8.493, 83.78, 2.36, 2.96, .114)
        lettering(sign, "Holiday Inn", CX+2.34, CY-8.37, 83.78, 12.34, 2.08, .211)
    else:
        slab(site.part("楼顶 · 绿色店招", "qcPaint"), CX-6.6, CY-8.373, 3.81, .192, 81.88, 85.67)


def build(web=False):
    site = Assembly("晴川饭店")
    terrace(site, web)
    transfer = site.part("设备层 · 露柱", "paleGranite")
    slab(site.part("设备层 · 后退机房", "tvSteel"), CX, CY, 31.36, 17.8, 9.232, 12.82)
    for side in SIDES:
        for i in range(-4, 5):
            slab(transfer, CX+4.61*i, CY+side*(10.89 if abs(i)<4 else 7.27),
                 .784, .85, 9.22, 12.17)
    transfer.prism([(CX+x, CY+y) for x, y in ROOMS], 11.954, 12.828)
    level = storey(3.052, 16, 12.68, web)
    level = storey(3.4795, 2, level, web)
    lantern(site, web, level)
    return site.finish()
