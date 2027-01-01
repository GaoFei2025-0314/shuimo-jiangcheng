"""武汉东湖学院体育馆 · 汤逊湖校区西门与银色金属壳。

Fit the shell and the springing of the Tripo model to the east end and
the cut west elevation of OSM 684104236. Rebuild both stair flights, the
concave entrance and windows lost in the scan. Heights, ribs and reliefs
are approximations from the university's campus photographs, in metres.
"""
from math import asin, cos, pi, sin, sqrt, tau

from mathutils import Matrix

from gardens import Assembly, loft, rails, slab
from hankou_facades import Front, Repeat, terrain
from industrial import ribbon
from mesh import placement
from tower import raised_inscription, upright

RX, RY, RZ = 37.65, 57.438, 18.287
CY = -10.873
FRONT = -46.281
SPRING = 10.574
CUT = asin((FRONT-CY)/RY)
START = pi/2+CUT
DECK = 7.142
SIGNS = (-1, 1)
REFERENCE = (Matrix.Translation((0, CY, 0)) @ Matrix.Rotation(-pi/2, 4, "Z")
             @ Matrix.Diagonal((122.09, 100.06, 105.612, 1))
             @ Matrix.Translation((.029, -.022, .1366)))
DIRECTION = (.753, -1, .455)
SUN = (-.609, .875, -.974)
EXPOSURE = -.192
DETAILS = (
    ("entry", "西入口 · 凹弧门廊与球灯", (0, -54.632, 10.07), (.13, -1, .128), 56.69),
    ("shell", "银色屋面 · 相交的板缝", (0, -4.494, 20.337), (-.391, .684, .772), 104.37),
    ("band", "侧立面 · 环窗与斜撑", (34.34, -5.182, 8.093), (1, .252, .123), 62.496),
)


def steps(a, b, count):
    return [a+(b-a)*i/count for i in range(count+1)]


def point(p, t, inset=0):
    return ((RX-inset)*cos(p)*sin(t), CY+RY*sin(p),
            SPRING+(RZ-inset)*cos(p)*cos(t))


def rim(a, scale=1, z=0):
    return RX*scale*sin(a), CY-RY*scale*cos(a), z


def dome(site, web):
    metal = site.part("屋面 · 铝合金曲板", "paleGranite")
    trim = site.part("屋面 · 檐口与交叉板缝", "bridgeSteel")
    joint = site.part("屋面 · 直立锁边", "granite")
    vent = site.part("屋面 · 高窗", "tvSteel")
    turns = steps(-pi/2, pi/2, 24 if web else 68)
    stations = steps(CUT, pi/2-.008, 28 if web else 82)
    # Two concentric skins keep the fascia thick even at the springing.
    rows = [[*(point(p,t) for t in turns), *(point(p,t,1.073) for t in reversed(turns))]
            for p in stations]
    loft(metal, rows)
    arch = [point(CUT,t,.248) for t in turns]
    for a,b in zip(arch, arch[1:]):
        trim.beam((a[0], FRONT-.02, a[2]), (b[0], FRONT-.02, b[2]), .327, .487)
    # The right and left seams start close together over the west door
    # and drift apart towards the small, truncated east end.
    for s in SIGNS:
        line = [point(p, s*(.129+.704*((p-CUT)/(pi/2-CUT))**2.9), -.054)
                for p in stations]
        ribbon(trim, line, .372, .261)
    ribbon(vent, [point(p, 0, -.012) for p in stations if -.206 < p < .291], 1.539, .176)
    if not web:
        for j in range(1, 82):
            line = [point(stations[j], t, -.006) for t in turns]
            for u,v in zip(line, line[1:]):
                joint.beam(u, v, .057)
        for j in range(1, 68, 4):
            ribbon(joint, [point(p, turns[j], -.012) for p in stations[:-1]], .043, .053)
        for p in stations:
            if -.164 < p < .248:
                x,y,z = point(p,0)
                slab(metal, x, y, 1.468, .163, z-.034, z+.196)


def belt(site, web):
    shell = site.part("环廊 · 金属裙边", "granite")
    steel = site.part("环廊 · 细肋", "bridgeSteel")
    glass = site.part("环廊 · 水平玻璃窗", "tvGlass")
    shadow = site.part("环廊 · 首层基座", "deepGlass")
    frame = site.part("环廊 · 窗梃", "tvSteel")
    pier = site.part("环廊 · 斜向支承", "paleGranite")
    angles = steps(START, tau-START, 48 if web else 144)
    profile = ((.916, .077), (.951, .571), (.979, 4.587),
               (.99, 5.148), (1., 8.642), (1., SPRING+.056))
    def course(r, z):
        points = [rim(a,r,z) for a in angles]
        x, y, _ = points[0]
        points[0], points[-1] = (x,y+.064,z), (-x,y+.064,z)
        # Keep the raised foyer clear where the belt meets the west cut.
        points.extend([(-x+.526,y+2.633,z), (x-.526,y+2.633,z)])
        return points

    loft(shell, [course(r,z) for r,z in profile])
    loft(shadow, [[rim(a, r, z) for a in angles] for r,z in ((.949, .01), (.962, 1.163))])
    for z, scale in ((4.651,.981), (SPRING-.084, 1.001)):
        ribbon(steel, [rim(a, scale, z) for a in angles], .223, .161)
    for s in SIGNS:
        def side(a):
            return a if s>0 else tau-a
        for start, end, z, h, r in ((START+.151, 2.255, 7.519, 2.88, 1.001),
                                    (2.94, pi+.001, 7.533, 2.855, 1.002),
                                    (START+.183, 2.49, .951, 3.349, .977)):
            count = int((end-start)*(17 if web else 43))+1
            arc = steps(start, end, count)
            for i, (a,b) in enumerate(zip(arc, arc[1:])):
                face = Front(rim(side(a), r)[:2], rim(side(b), r)[:2])
                face.box(glass, face.width/2, z+h/2, face.width+.053, .433, h, .026*s)
                if not web or i%2==0:
                    face.box(frame, .008, z+h/2, .101, .28, h+.091, .231*s)
                if not web:
                    for dz in (.153, h*.586, h-.136):
                        face.box(frame, face.width/2, z+dz, face.width+.087, .128, .071, .255*s)
        for a in (1.272, 2.086):
            face = Front(rim(side(a-.082), .976)[:2], rim(side(a+.082), .976)[:2])
            for sign in SIGNS:
                u = face.width/2 + sign*3.286
                pier.beam(face.point(u, .187, .24*s), face.point(u, 4.955, 1.543*s), .813, 2.173)
            face.box(pier, face.width/2, 4.523, 7.87, 2.633, .361, 1.029*s)
            face.box(shadow, face.width/2, 1.824, 3.166, .841, 3.553, .547*s)
    if not web:
        for a in angles[1:-1]:
            for (r0, z0), (r1, z1) in zip(profile[2:], profile[3:]):
                steel.beam(rim(a, r0, z0-.012), rim(a, r1, z1-.019), .074)


def west(site, web):
    glass = site.part("西立面 · 内凹玻璃墙", "wtGlass")
    metal = site.part("西立面 · 弧形收边", "bridgeSteel")
    window = site.part("西立面 · 肋片", "tvSteel")
    door = site.part("西立面 · 看台入口", "deepGlass")
    y = FRONT+1.938
    p = asin((y-CY)/RY)
    half = (RX-.428)*cos(p)
    rz = (RZ-.418)*cos(p)
    curve = [(half*sin(a), SPRING+rz*cos(a)) for a in steps(-pi/2, pi/2, 30 if web else 72)]
    upright(glass, 0, [(-half, DECK-.136), (half, DECK-.136), *reversed(curve)], y, y+.419)
    for j in range(-14, 15):
        x = j*2.079
        h = SPRING+rz*sqrt(1-(x/half)**2)
        slab(window, x, y-.088, .129, .251, DECK-.024, h)
    for k in range(1, 8):
        z = DECK+k*2.146
        width = 2*half*sqrt(1-(max(0,z-SPRING)/rz)**2)
        slab(metal, 0, y-.121, width, .142, z-.084, z+.076)
    for j in range(-4, 5):
        slab(door, j*2.018, y-.198, 1.842, .393, DECK+.038, 10.866)
    slab(metal, 0, y-.825, 19.911, 2.137, 10.84, 11.332)
    # The ends turn out towards the two stair landings.
    for s in SIGNS:
        ring = [(s*x, v) for x,v in ((13.983,-44.242),(13.983,-53.19),(21.123,-53.19),
                                      (28.689,-49.056),(28.689,-44.011))]
        glass.prism(ring, 1.453, DECK-.141)
        metal.prism([(x*1.003,v-.081) for x,v in ring], 1.283, 2.32)
        for a,b in zip(ring,ring[1:]):
            face = Front(a,b)
            n = int(face.width/1.419)+1
            for j in range(n):
                face.box(window, j*face.width/n, 4.32, .109, .259, 4.964)
            face.box(metal, face.width/2, 5.033, face.width+.117, .181, .177)
        slab(metal, s*21.151, -45.248, 13.87, 3.681, .023, 6.944)


def bow(x):
    return -56.482-.01412*x*x


def stairs(site, web):
    stone = site.part("平台 · 石材踏步", "paleGranite")
    white = site.part("平台 · 楼面", "tvWhite")
    trim = site.part("平台 · 挡水与压顶", "granite")
    steel = site.part("平台 · 不锈钢栏杆", "tvSteel")
    apron = [(x, bow(x)) for x in steps(-13.93,13.93,16)]
    apron.extend([(13.932,-53.613),(21.217,-53.613),(29.467,-49.093),
                  (29.467,-43.828),(-29.467,-43.828),(-29.467,-49.093),
                  (-21.217,-53.613),(-13.932,-53.613)])
    stone.prism(apron, DECK-.785, DECK)
    white.prism([(x*.999, y+.057) for x,y in apron], DECK-.076, DECK+.078)
    for s in SIGNS:
        support = [(s*u, v) for u,v in ((12.641, -58.406),(14.271,-58.406),
                                         (14.271,-45.642),(12.641,-45.642))]
        trim.prism(support, .06, DECK-.089)
        # Two parallel flights with a generous mid-landing. A thin inclined
        # beam follows the underside of each tread, leaving the sides open.
        for x0,x1,z0,z1 in ((13.849, 22.766, DECK+.071, 3.746),
                            (25.645, 34.973, 3.746, .164)):
            n = 11 if web else 22
            for j in range(n):
                x = x0+(x1-x0)*(j+.5)/n
                z = z0+(z1-z0)*j/n
                slab(stone, s*x, -57.516, (x1-x0)/n+.018, 8.363, max(.04, z-.776), z)
            for row in SIGNS:
                y = -57.516+row*4.133
                a,b = (x0*s,y,z0), (x1*s,y,z1)
                trim.beam(a,(b[0], b[1], max(.378, b[2])),.414,.681)
        slab(stone, s*24.201, -57.516, 2.971, 8.374, 2.963, 3.742)
        for row in SIGNS:
            y = -57.516+row*4.133
            slab(trim, s*24.201, y, 3.24, .406, 3.265, 4.051)
            slab(trim, s*24.201, -57.516+row*3.418, .861, .831, .069, 3.563)
            if not web:
                path = [(s*x,y,z+.198) for x,z in ((13.849, DECK+.071), (22.766, 3.746),
                                                     (25.645, 3.746), (34.973, .164))]
                rails(steel, path, height=1.064, width=.062, pitch=.98, levels=(.34,.62,.968))
        if not web:
            rails(steel, [(s*x,y+.084,DECK+.022) for x,y in apron[17:21]], width=.072, pitch=.922)
    if not web:
        for i in range(-7,8):
            x = 1.71*i
            y = bow(x)
            slab(trim, x, (y-44.411)/2, .041, -44.411-y, DECK+.059, DECK+.093)


def colonnade(site, web):
    wall = site.part("弧廊 · 挂板", "paleGranite")
    veneer = site.part("弧廊 · 石材分缝", "granite")
    relief = site.part("弧廊 · 浮雕", "tvWhite")
    glass = site.part("弧廊 · 弧形幕墙", "tvGlass")
    dark = site.part("弧廊 · 金属窗梃", "deepGlass")
    case = site.part("弧廊 · 雨篷", "tvSteel")
    sign = site.part("弧廊 · 蓝色馆名", "cobalt")
    bay = Repeat("西门 · 灯柱")
    pier = bay.part("石柱", "paleGranite")
    base = bay.part("束带", "granite")
    light = bay.part("乳白圆灯", "enamelWhite")
    slab(pier,0,0,.794,.862,.037,10.88)
    for z in (.119, 5.088, 9.742, 10.268, 10.791):
        slab(base,0,0,.998,1.023,z,z+.204)
    light.lathe([(.197,10.907),(.423,11.076),(.543,11.407),(.528,11.683),
                 (.33,11.922),(.132,12.019)], sides=8 if web else 18)
    xs = steps(-25.286,25.286,9)
    for x in xs:
        bay.poses.append(placement((x,bow(x),0)))
    bay.link()
    for i,(x0,x1) in enumerate(zip(xs,xs[1:])):
        face = Front((x0,bow(x0)), (x1,bow(x1)))
        w = face.width
        face.box(wall,w/2,9.213,w+.119,.71,1.407)
        if i in (2,6):
            face.box(wall,w/2,4.241,w+.067,.674,8.393)
            if not web:
                for k in range(1,11):
                    face.box(veneer,w/2,k*.755,w,.089,.047,.338)
                for a in range(3):
                    path = [face.point(w*(.163+.672*t),1.159+a*1.562+3.264*t+.436*sin(2*pi*t),
                                       .394) for t in steps(0,1,17)]
                    ribbon(relief,path,.172,.253)
        if 3<=i<=5:
            face.box(glass,w/2,4.346,w+.034,.286,8.466,-.151)
            face.box(wall,w/2,4.597,w+.051,.753,1.168)
            for k in range(1,6):
                face.box(dark,k*w/6,4.31,.068,.143,8.365,.028)
            for z in (.827, 3.363, 5.926, 8.283):
                face.box(dark,w/2,z,w,.146,.087,.064)
        if not web:
            rails(case,[face.point(.379,9.841),face.point(w-.379,9.841)],
                  height=.766, width=.061, pitch=.579, levels=(.316,.69))
    slab(case,0,-57.972,9.034,3.556,4.207,4.435)
    slab(glass,0,-58.112,8.68,3.571,4.417,4.513)
    for s in SIGNS:
        for x in (2.789, 4.117):
            case.beam((x*s,-56.47,6.37), (x*s,-59.425,4.426), .078)
        slab(dark,s*2.78,-56.551,.091,.438,9.816,11.647)
    for x,ch in zip((-5.42,0,5.42),"体育馆"):
        y = bow(x)
        slab(case,x,y,.183,.262,9.829,11.927)
        slab(case,x,y-.059,2.138,.191,10.901,11.169)
        raised_inscription(sign,ch,0,y-.172,11.171,0,.00211,.118,center_x=x,face_only=web)


def build(web=False):
    boundary = [(x,y) for x,y,z in (rim(a,1.012) for a in steps(START,tau-START,64))]
    boundary.extend([(-35.614,-53.044),(-35.614,-66.312),(35.614,-66.312),(35.614,-53.044)])
    terrain("东湖学院体育馆 · 地坪", boundary, z=.112)
    site = Assembly("武汉东湖学院体育馆")
    dome(site, web)
    belt(site, web)
    west(site, web)
    stairs(site, web)
    colonnade(site, web)
    site.finish()
