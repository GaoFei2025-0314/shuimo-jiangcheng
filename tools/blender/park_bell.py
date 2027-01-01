"""黄鹤楼公园 · 千禧吉祥钟。朝主楼的山阶在 -Y，撞钟踏台在 +Y。

The four stone shafts in the Tripo scan give a square .485 by .490 in
scan units. Align their mean pitch to 8 m. The scan loses part of the stair
and includes a branch and visitors. Rebuild the four sides from the west
and east photographs, keeping the 11 m frame above the five risers.

Dimensions and ornament follow 《武汉千年吉祥钟诞生记》 and the park
photographs. The shell, ten relief panels, wave lip and paired dragon
handle are separate. The fine inscription is suggested by cast marks.
"""
from functools import partial
from math import ceil, cos, hypot, pi, sin, tau

from mathutils import Vector

from gardens import Assembly, circular, elevation_prism, loft, slab
from mesh import placement
from roofwork import strip

REFERENCE = (16.39, -90, (-.081, 1.923, -.106))
DIRECTION = (.339, -1, .187)
SUN = (.755, .733, -1)
EXPOSURE = .19
DETAILS = (
    ("casting", "钟身 · 蒲牢与裙边水纹", (0, .15, 3.579), (.385, 1, .081), 9.05),
    ("joinery", "钟架 · 楚式抬梁与漆饰", (-3.56, -3.82, 8.451), (-.72, -1, .295), 10.82),
)
DECK = .70
POST = 4.0
LIP = 1.72
SHOULDER = LIP + 3.421
RIM = 2.85 / 2
LEVELS = ((4, 6.405), (3, 8.325), (2, 10.250))


def turns(unit, count):
    copies = [placement((0, 0, 0), tau * i / count) for i in range(count)]
    return [obj for part in unit.parts.values() for obj in part.instance(copies)]


def tube(part, points, radius, n=8, normal=(0, 1, 0)):
    """Circular sections along a planar path, with optional tapered ends."""
    centres = [Vector(p[:3]) for p in points]
    rings = []
    closed = (centres[0] - centres[-1]).length < 1.e-6
    for i, c in enumerate(centres):
        start = centres[i-1] if i else centres[-2 if closed else 0]
        end = centres[i+1] if i+1 < len(centres) else centres[1 if closed else -1]
        tangent = (end-start).normalized()
        v = tangent.cross(Vector(normal)).normalized()
        u = v.cross(tangent)
        r = points[i][3] if len(points[i]) > 3 else radius
        rings.append([c + (u * cos(tau * j/n) + v * sin(tau * j/n)) * r for j in range(n)])
    loft(part, rings, cap=not closed)


def steps(site, web):
    granite = site.part("石台 · 五级踏步", "granite")
    pale = site.part("踏面与顶坪", "paleGranite")
    for i in range(5):
        d = 13 - .65 * i
        z = DECK * (i + 1) / 5
        if web:
            slab(pale if i == 4 else granite, 0, 0, d, d, z - .14, z)
        elif i < 4:
            slab(granite, 0, 0, d - .024, d - .024, z - .14, z - .032)
            slab(pale, 0, 0, d, d, z - .032, z)
    if web:
        granite.cylinder(0, 0, DECK, DECK + .03, 1.66, 20)
        return
    # Square stone landing with an open circular throat over the resonating dish.
    def ring(radius, z, square=False):
        result = []
        for j in range(64):
            u, v = cos(j*tau/64), sin(j*tau/64)
            r = radius / max(abs(u), abs(v)) if square else radius
            result.append((u*r, v*r, z))
        return result
    loft(pale, [ring(5.20, .56, True), ring(5.20, DECK, True), ring(1.62, DECK),
                ring(1.62, .56), ring(5.20, .56, True)], cap=False)
    bed = site.part("地槽 · 弧形反声面", "chuLacquer")
    # Rise gently over the last riser without cutting through the lower courses.
    bed.lathe([(1.645, .563), (1.645, .728), (1.594, .728),
               *((1.594*i/9, .568 + .151*(i/9)**2) for i in range(9, -1, -1))], sides=64)
    joints = site.part("石台 · 板缝", "wtStone")
    for i in range(5):
        r, z = 6.50 - .325*i, .14*(i+1)
        count = 16-i
        for j in range(1, count):
            a = -r + 2*r*j/count
            for s in (-1, 1):
                stop = r-.331 if i != 4 else (1.646 if abs(a) < 1.646 else 0)
                middle, length = s*(stop+r)*.5, r-stop
                slab(joints, a, middle, .008, length, z-.005, z+.0013)
                slab(joints, middle, a, length, .008, z-.005, z+.0011)


def column(unit, web):
    shaft = unit.part("四柱 · 石面圆柱", "paleGranite")
    foot = unit.part("石鼓与柱头", "stone")
    neck = unit.part("短柱 · 承梁", "jhRed")
    x, y = POST, -POST
    n = 10 if web else 48
    if web:
        circular(shaft, x, y, [(.81, DECK), (.81, .94), (.589, 1.046),
                                (.589, 5.294), (.681, 5.325), (.681, 5.545)], n)
    else:
        foot.smooth_angle = shaft.smooth_angle = 29
        circular(foot, x, y, [(.831, DECK), (.86, .747), (.871, .809), (.855, .876),
                               (.804, .940), (.68, .99), (.607, 1.015), (.605, 1.142)], n)
        circular(foot, x, y, [(.592, 5.271), (.672, 5.304), (.682, 5.329), (.682, 5.53),
                               (.657, 5.545)], n)
        gap = unit.part("石柱 · 接缝", "wtStone")
        gap.cylinder(x, y, 1.134, 5.304, .578, n)
        for i in range(5):
            z = 1.142 + i * .828
            circular(shaft, x, y, [(.589, z), (.605, z+.017), (.605, z+.808), (.588, z+.821)], n)
        lamps = unit.part("檐下 · 柱头投光灯", "tvSteel")
        lamps.cylinder(x, y, 5.53, 5.586, .644, 32)
        for i in range(12):
            a = i*tau/12
            lamps.box((x + .646*cos(a), y + .646*sin(a), 5.561), (.084, .132, .065), a)
    neck.cylinder(x, y, 5.538, 6.149, .327, n)


def cast_strip(part, rows, bed, *, closed=False):
    # The long edges and both returns form a shallow relief. Keep the
    # backs just inside the bronze or lacquer, following the local profile.
    loft(part, [[a, b, bed(b), bed(a)] for a, b in rows], cap=not closed)


def stroke(part, uv, width, surface, *, bed=None, step=None):
    """Lay a narrow mitred strip on a lacquer beam or the bell's curved surface."""
    edges = []
    for (x, z), (u, h) in zip(uv, uv[1:]):
        length = hypot(u-x, h-z)
        edges.append(((z-h)/length, (u-x)/length))
    closed = uv[0] == uv[-1]
    rows = []
    for i, (x, z) in enumerate(uv):
        a = edges[i-1] if i or closed else edges[0]
        b = edges[i] if i < len(edges) else edges[0 if closed else -1]
        f = .5*width / max(.52, 1+a[0]*b[0]+a[1]*b[1])
        dx, dz = f*(a[0]+b[0]), f*(a[1]+b[1])
        # Subdivide long horizontal runs before projection. A single chord
        # across the round bell would disappear under the casting.
        ends = ((x+dx, z+dz), (x-dx, z-dz))
        if step and i:
            n = ceil(abs(x-uv[i-1][0])/step)
            for j in range(1, n):
                rows.append([surface(u+(v-u)*j/n, w+(q-w)*j/n)
                             for (u,w), (v,q) in zip(previous, ends)])
        rows.append([surface(*p) for p in ends])
        previous = ends
    if bed:
        cast_strip(part, rows, bed, closed=closed)
    else:
        strip(part, rows)


def beam_profile(a, h, fine, inset=0):
    """Upturned wing ends with a short rising soffit over the bell."""
    span = a + 2.39 - inset
    lower = [(0, h+inset), (span-.564, h+inset)]
    if a == POST:
        lower[:1] = [(0, h+.170+inset), (1.327, h+.170+inset), (1.54, h+.129+inset),
                     (1.669, h+inset)]
    if fine:
        for j in range(1, 6):
            b = j*pi/10
            lower.append((span-.564+.564*sin(b), h+inset+.55*(1-cos(b))))
    else:
        lower.append((span, h+inset+.431))
    upper = [(span, h+1.450-inset), (span-.86, h+1.045-inset), (span-1.03, h+1.011-inset)]
    if a == POST:
        upper += [(2.152, h+1.011-inset), (2.012, h+1.133-inset), (1.866, h+1.168-inset)]
    half = lower + upper
    return half + [(-x,z) for x,z in reversed(half[1:])]


def lacquer(unit, a, h, web):
    """Folded cloud and diamond patterns drawn to the exposed clear span."""
    dark = unit.part("梁面 · 夔纹与回纹", "qcScreen")
    first_v, first_f = len(dark.vertices), len(dark.faces)
    depth = a + .23
    def field(u, v):
        return (u, -depth-.005, h+v)
    def backing(p):
        return (p[0], p[1]+.034, p[2])
    pattern = stroke if web else partial(stroke, bed=backing)
    left = a-.912
    start = .374
    band = .656 if a == POST else .515
    for s in (-1, 1):
        pattern(dark, [(0, band+.28), (.317*s, band), (0, band-.28)],
               .06 if web else .042, field)
        if web:
            pattern(dark, [(s*(a+1.013), .637), (s*(a+1.491), .281),
                          (s*(a+2.147), .749), (s*(a+1.718), .825),
                          (s*(a+1.385), .617)], .072, field)
            pattern(dark, [(s*.332, band), (s*(left*.57), band+.267),
                          (s*(left-.082), band-.015), (s*(left*.67), band-.247),
                          (s*(left*.51), band-.075)], .072, field)
    if web:
        return
    for s in (-1, 1):
        for d in (-1, 1):
            for sz in (.176, .102):
                pattern(dark, [(0, band+d*sz), (s*sz, band), (s*.072, band-d*.035)], .027, field)
        # The longest beam has an arch below the centre panel. Shorten and
        # lower the repeat beyond that step, retaining a clean lacquer margin.
        for origin, end, ctr in ([(start, 1.708, band), (1.829, left, .518)]
                                 if a == POST else [(start, left, band)]):
            repeat = 2 if end-origin > 1.49 else 1
            pitch = (end-origin)/repeat
            for i in range(repeat):
                for flip in (-1, 1):
                    mid = origin + pitch*(i+.5)
                    def run(pts, width=.029):
                        pattern(dark, [(s*(mid+pitch*x), ctr+flip*y) for x,y in pts], width, field)
                    run([(-.49,.015), (-.245,.232), (-.153,.17), (-.168,.112), (-.25,.104),
                         (-.301,.16), (-.418,.336), (-.268,.371)])
                    run([(-.14,.038), (-.047,.192), (-.16,.313), (-.054,.372), (.078,.218),
                         (.18,.279), (.267,.37), (.427,.36)])
                    run([(-.072,.025), (-.038,.094), (.106,.09), (.161,.016), (.292,.075),
                         (.184,.164), (.248,.222), (.427,.065), (.327,.012)])
                    run([(-.484,.048), (-.35,.119), (-.291,.056), (-.214,.042)], .025)
        for shift in (0, .09):
            pattern(dark, [(s*(a+1.007), .575+shift), (s*(a+1.278), .353+shift),
                          (s*(a+1.564), .255+shift), (s*(a+1.999), .486+shift),
                          (s*(a+2.154), .73+shift)], .031, field)
        for flip in (-1, 1):
            pattern(dark, [(s*(a+1.357), .654), (s*(a+1.541), .638+flip*.19),
                          (s*(a+1.849), .685), (s*(a+1.657), .621-flip*.094)], .034, field)
            pattern(dark, [(s*(a+1.637), .625), (s*(a+1.773), .632+flip*.104),
                          (s*(a+1.954), .683+flip*.13), (s*(a+2.016), .719+flip*.046),
                          (s*(a+1.961), .73)], .029, field)
            pattern(dark, [(s*(a+1.067), .542), (s*(a+1.266), .615+flip*.162),
                          (s*(a+1.399), .602), (s*(a+1.289), .637-flip*.063)], .031, field)
        pattern(dark, [(s*(a+1.044), .838), (s*(a+1.321), .856),
                      (s*(a+1.72), .924), (s*(a+2.15), 1.128), (s*(a+2.048), .982)], .034, field)
        # Chevrons on the narrow nose are also visible from the next side.
        def endgrain(u, v):
            return (s*(a+2.399), -a+s*u, h+v)
        nose = unit.part("梁头 · 朱漆", "jhRed")
        nose.box((s*(a+2.386), -a, h+1.0005), (.016, .34, .831))
        def into_nose(p):
            return (p[0]-s*.015, p[1], p[2])
        tips = unit.part("梁头 · 菱纹", "qcScreen")
        for z in (.784, 1.177):
            stroke(tips, [(-.155,z), (0,z+.163), (.155,z), (0,z-.164), (-.155,z)], .037, endgrain, bed=into_nose)
            stroke(tips, [(-.076,z), (0,z+.074), (.076,z)], .029, endgrain, bed=into_nose)
    # The returning beams expose their inside faces through the open tiers.
    dark.solid([(x,-2*a-y,z) for x,y,z in dark.vertices[first_v:]],
               [tuple(i-first_v for i in reversed(f)) for f in dark.faces[first_f:]])


def frame(site, unit, web):
    edge = unit.part("卷端 · 黑漆压边", "qcScreen")
    face = unit.part("三重顶 · 朱漆抬梁", "jhRed")
    bronze = unit.part("金箍", "qcGilt")
    seats = unit.part("承梁方斗", "chuLacquer")
    hub = site.part("十字梁 · 中心承座", "chuLacquer")
    if not web:
        seats.bevel = (.012, 1)
        chevrons = unit.part("金箍 · 朱漆山纹", "chuLacquer")
    for a, h in LEVELS:
        profile = beam_profile(a, h, not web)
        if web:
            elevation_prism(face, profile, -a-.211, -a+.211)
            for s in (-1, 1):
                stroke(edge, [(s*(a+.901), h+.966), (s*(a+1.451), h+.966),
                              (s*(a+2.335), h+1.378), (s*(a+2.335), h+.467),
                              (s*(a+1.78), h+.05)], .088, lambda x, z: (x,-a-.218,z))
        else:
            elevation_prism(edge, profile, -a-.209, -a+.209)
            inset = beam_profile(a, h, True, .078)
            elevation_prism(face, inset, -a-.23, -a+.23)
            for s in (-1, 1):
                for j in range(5):
                    z = h+.156+j*.17
                    f = lambda u,v: (u, -a-.251, v)
                    for t in (-1, 1):
                        u = s*(a+t*.758)
                        stroke(chevrons, [(u-.092,z), (u,z+.067), (u+.092,z)], .014, f,
                               bed=lambda p: (p[0], p[1]+.009, p[2]))
        lacquer(unit, a, h, web)
        # A single corner per side. The next rotated copy carries the other one.
        for s in (-1, 1):
            for t in (-1, 1):
                x = s*(a+t*.757)
                if web:
                    bronze.solid([(x+u, -a-.229, h+v) for u,v in
                                  ((-.14,0),(.14,0),(.14,1.01),(-.14,1.01))], [(0,1,2,3)])
                else:
                    slab(bronze, x, -a, .28, .494, h-.015, h+1.028)
        slab(face, a, -a, .997, .997, h-.078, h+1.054)
        slab(seats, a, -a, .816, .816, h-.316, h-.064)
        if a != POST:
            slab(face, a, -a, .621, .621, h-1.255, h-.273)
        # Meet the four diagonal girders at a single central bearing.
        width, depth = (.519, .784) if a == POST else (.317, .534)
        seats.beam((a, -a, h+.476), (width*.393, -width*.393, h+.476), width, depth)
        hub.box((0, 0, h+.476), (width*1.21, width*1.21, depth+.052), pi/4)


def skylight(unit, web):
    ribs = unit.part("采光顶 · 放射肋", "jhRed")
    cover = unit.part("采光顶 · 玻璃钢", "tvWhite")
    y = POST-.203
    loft(cover, [[(-y,-y,6.573+dz), (y,-y,6.573+dz), (0,0,7.108+dz)]
                 for dz in (0,.018)])
    if not web:
        for i in range(-4,5):
            x = y*i/5
            ribs.beam((x, -y, 6.562), (.316*x, y*-.316, 6.935), .052, .073)
        for f in (.316,.662):
            ribs.beam((-y*f, -y*f, 7.096-.535*f), (y*f, -y*f, 7.096-.535*f), .062,.083)

def polar(a, r, z):
    return (r*sin(a), -r*cos(a), z)


def lip_wave(a):
    return .091*(1-cos(8*a))


# (radius, height above mouth, amplitude of the scallops)
CASTING = ((RIM, 0, 1), (RIM-.018, .081, .93), (1.314, .433, .22),
           (1.255, .711, 0), (1.151, 1.658, 0), (1.076, 3.088, 0),
           (1.059, 3.21, 0), (1.005, 3.302, 0), (.87, 3.375, 0), (.476, 3.421, 0))


def relief_radius(z, wave=0):
    for (u, h, below), (v, k, above) in zip(CASTING, CASTING[1:]):
        a, b = h+below*wave, k+above*wave
        if z <= b:
            return u + (v-u)*(z-a)/(b-a)
    return .476


def bronze_bell(site, web):
    body = site.part("青铜 · 裙边钟体", "ink")
    body.smooth_angle = 45
    n = 32 if web else 160
    outer = tuple(CASTING[i] for i in (0, 3, 4, 6, 9)) if web else CASTING
    inside = ((.476, 3.287, 0), (.951, 3.163, 0), (1.039, 1.673, 0),
              (1.125, .712, 0), (1.312, 0, 1))
    rings = [[polar(tau*j/n, r, LIP+z+amp*lip_wave(tau*j/n))
              for j in range(n)] for r,z,amp in outer+inside+outer[:1]]
    loft(body, rings, cap=False)
    body.cylinder(0, 0, SHOULDER-.123, SHOULDER, .484, 16 if web else 64)
    trim = site.part("钟腰 · 梅花纹饰带", "qcSlate")
    for h in ((.714,1.669) if web else (.662, .694, .724, 1.621, 1.804, 3.118, 3.164)):
        r = relief_radius(h)
        if web:
            circular(trim, 0, 0, [(r+.022,LIP+h-.023), (r+.02,LIP+h+.023)], 24)
        else:
            circular(trim, 0, 0, [(r-.013,LIP+h-.012), (r+.010,LIP+h-.011),
                                  (r+.012,LIP+h+.004), (r+.004,LIP+h+.013),
                                  (r-.014,LIP+h+.013)], 96)
    # Contact patches are polished at the striker's height. The opposite
    # medallion faces the main tower and retains the dark surface patina.
    for s in (-1,1):
        plate = site.part("撞击面" if s == 1 else "背面圆徽", "bronze" if s == 1 else "shadow")
        tube(plate, [(0,s*1.245,LIP+.378,.24), (0,s*1.361,LIP+.415,.225),
                     (0,s*1.390,LIP+.424,.147)], 0, 10 if web else 32, (1,0,0))
    if not web:
        ornament(site)


def ornament(site):
    """Compress the fine bronze relief into ripples, framed scenes and casting marks."""
    high = site.part("钟裙 · 双江水纹", "qcSlate")
    relief = site.part("钟腹 · 十景浮雕", "shadow")
    glint = site.part("浮雕 · 城堞与月轮", "qcSlate")
    script = site.part("铭文 · 刻痕示意", "shadow")

    def behind(p):
        x, y, z = p
        shrink = 1-.022/hypot(x,y)
        return (x*shrink, y*shrink, z)
    cast = partial(stroke, bed=behind, step=.065)

    def project(a, z, outset=.009):
        return polar(a, relief_radius(z)+outset, LIP+z)
    for j in range(5):
        rows = []
        for k in range(401):
            q = tau*k/400
            base = .069 + .051*j + .98*lip_wave(q) + .035*(1-cos(32*q+j*.18))
            r = relief_radius(base, lip_wave(q))+.011
            rows.append([polar(q,r,LIP+base+.016), polar(q,r+.004,LIP+base)])
        cast_strip(high, rows, behind, closed=True)
    # Circumferential bands follow the taper. Ten panels separated by short
    # ribs preserve the cadence of the city relief without inventing captions.
    for k in range(10):
        centre = (k+.5)*tau/10

        def pane(x, z):
            return project(centre + x/1.182, 1.177+z)
        for j in range(2):
            x = .349 - .019*j
            z = .421 - .021*j
            cast(relief, [(-x,-z),(x,-z),(x,z),(-x,z),(-x,-z)], .012, pane)
            r = .199-j*.024
            cast(glint, [(r*cos(i*tau/28),r*sin(i*tau/28)) for i in range(29)], .009, pane)
        for s in (-1,1):
            for j in range(3):
                z = s*(.244+.048*j)
                cast(relief, [(-.314+i*.0314, z+.013*sin(i*1.08+k+j*.9)) for i in range(21)],
                       .012, pane)
            cast(relief, [(s*.305,-.15),(s*.226,-.044),(s*.25,.034),
                            (s*.307,.058),(s*.323,.14),(s*.259,.121)], .014, pane)
        # The medallions distinguish a gate, a span, a wheel and a tower.
        if k%4 == 2:
            for i in range(8):
                a = tau*i/8
                cast(glint, [(.036*cos(a),.036*sin(a)),(.136*cos(a),.136*sin(a))], .015, pane)
        elif k%4 == 1:
            cast(glint, [(-.135,-.01),(-.076,.041),(0,.07),(.076,.041),(.135,-.01)], .016, pane)
            cast(glint, [(-.135,-.022),(.135,-.022)], .013, pane)
            for s in (-1,1):
                cast(glint, [(s*.061,.034),(s*.061,-.103)], .019, pane)
        else:
            for j in range(2 if k%4 == 0 else 3):
                w, z = .128-.022*j, -.049+.063*j
                cast(glint, [(-w,z+.014),(-w*.76,z),(.76*w,z),(w,z+.014)], .015, pane)
                for s in (-1,1):
                    cast(glint, [(s*.64*w,z),(s*.64*w,z-.061)], .012, pane)
            cast(glint, [(-.122,-.107),(.122,-.107)], .013, pane)
    for i in range(40):
        a = i*tau/40
        cast(high, [(a+.059*cos(t),1.71+.074*sin(t))
                      for t in (j*tau/10 for j in range(11))], .009, project)
        for j in range(5):
            t = j*tau/5
            cast(high, [(a+.015*cos(t),1.71+.014*sin(t)),
                          (a+.039*cos(t),1.71+.046*sin(t))], .015, project)
    for i in range(78):
        # At this scale only the rhythm of the vertical inscription is legible.
        a = i*tau/78
        for j in range(16):
            z = 1.902+j*.074
            bias = .008*sin(i*43+j)
            cast(script, [(a-.016,z+.013),(a+.014,z+.013+bias)], .009, project)
            cast(script, [(a+bias,z+.019),(a-bias,z-.021)], .009, project)
            cast(script, [(a-.014,z-.011-bias),(a+.015,z-.013)], .007, project)


def handle(site, web):
    dragon = site.part("蒲牢 · 对首夔龙", "ink")
    link = site.part("钟钮 · 吊耳", "qcScreen")
    stud = site.part("轴销", "bronze")
    dragon.smooth_angle = 54
    for s in (-1,1):
        profile = ((.579, .006,.104), (.568,.158,.116), (.434,.248,.102),
                   (.298,.263,.093), (.262,.486,.091), (.214,.67,.089), (0,.744,.085))
        curve = [(s*x,0,SHOULDER+z,r) for x,z,r in profile]
        tube(dragon, curve[::2] if web else curve, 0, 6 if web else 14)
        if not web:
            tube(dragon, [(s*.257,0,SHOULDER+.461,.092), (s*.375,0,SHOULDER+.416,.118),
                          (s*.491,0,SHOULDER+.33,.107), (s*.539,0,SHOULDER+.304,.099)], 0, 14)
            for v in (-1,1):
                points = [(.434,.354,.049),(.506,.459,.027),(.62,.469,.013)]
                tube(dragon, [(s*x,v*.058,SHOULDER+z,r) for x,z,r in points], 0)
                points = [(.51,.296,.062),(.638,.265,.053),(.702,.153,.042),
                          (.765,.119,.032),(.822,.156,.018),(.817,.225,.008)]
                tube(dragon, [(s*x,v*.062,SHOULDER+z,r) for x,z,r in points], 0)
                tube(stud, [(s*.425,v*.099,SHOULDER+.365), (s*.425,v*.128,SHOULDER+.365)],
                     .027, 10, (1,0,0))
                curve = []
                for j in range(19):
                    t = j*pi/12
                    r = .144-.0054*j
                    curve.append((s*(.381+r*cos(t)),v*.066,SHOULDER+.15+r*sin(t)))
                tube(dragon, curve, .029)
            circular(dragon, s*.55, 0, [(.18,SHOULDER-.037),(.165,SHOULDER+.018),
                                         (.121,SHOULDER+.045)], 16)
    # The suspension runs across the dragon loop along the other axis.
    for sign in (-1,1):
        slab(link, 0, sign*.159, .181, .079, SHOULDER+.451, 6.186)
    tube(link, [(0,-.207,SHOULDER+.576), (0,.207,SHOULDER+.576)], .109,
         6 if web else 18, (1,0,0))
    tube(stud, [(0,-.223,6.02), (0,.223,6.02)], .062, 7 if web else 16, (1,0,0))
    slab(link, 0, 0, .18, .231, 5.964, 6.594)


def guard(site, web):
    rail = site.part("围护 · 环栏", "chuLacquer")
    n = 20 if web else 48
    radius = 1.807
    for j in range(n):
        a = tau*j/n
        x,y,z = polar(a,radius,DECK)
        if web:
            slab(rail, x, y, .045, .045, z, 1.633)
        else:
            rail.cylinder(x, y, z, 1.639, .031 if j%6 == 0 else .017, 8)
    for z, r in ((1.625,.052),) if web else ((.79,.032),(1.619,.057)):
        points = [polar(tau*j/n, radius,z) for j in range(n+1)]
        tube(rail, points, r, 4 if web else 10, (0,0,1))
    stair = site.part("击钟台 · 红毡", "jhRed")
    for j in range(3):
        a, b = 1.852, 5.136-.303*j
        slab(stair, 0, (a+b)/2, 2.781+.006*j, b-a, DECK+j*.136, DECK+(j+1)*.136)
    if not web:
        runner = site.part("撞木下 · 立席", "vermilion")
        slab(runner, 0, 3.691, 1.74, 1.376, 1.108, 1.121)


def striker(site, web):
    wood = site.part("钟杵 · 包红", "jhRed")
    knot = site.part("缚结", "chuLacquer")
    links = site.part("悬索", "qcScreen")
    z = LIP+.435
    wood.smooth_angle = 40
    tube(wood, [(0,y,z) for y in (1.514,3.669)], .159, 10 if web else 32, (1,0,0))
    for y in (1.69,3.562):
        tube(knot, [(0,y-.068,z), (0,y+.068,z)], .183, 8 if web else 24, (1,0,0))
        slab(links, 0, y, .984, .093, 6.399, 6.882 if y < 3 else 6.625)
        for side in (-1,1):
            start = Vector((side*.117,y,z+.091))
            end = Vector((side*.422,y,6.425))
            if web:
                links.beam(start, end, .026)
            else:
                # Alternate link planes on the two independent slings.
                axis = (end - start).normalized()
                across = axis.cross(Vector((0,1,0)))
                for j in range(42):
                    center = start.lerp(end, (j+.5)/42)
                    normal = Vector((0,1,0)) if j%2 else across
                    u = axis.cross(normal)
                    line = [center + axis*(.054*cos(a)) + u*(.021*sin(a))
                            for a in (k*tau/10 for k in range(11))]
                    tube(links, line, .0075, 5, normal)
            tube(wood, [(side*.115,y,z+.082,.049), (side*.225,y,z-.087,.051),
                        (side*.257,y-.079,z-.427,.032), (side*.164,y-.141,z-.63,.044)],
                 0, 4 if web else 10)
    if not web:
        tube(wood, [(0,y,z,r) for y,r in ((1.429,.081), (1.455,.147), (1.535,.18), (1.588,.156))],
             0, 30, (1,0,0))
        tube(wood, [(0,3.653,z,.173), (0,3.706,z,.145), (0,3.737,z,.084)], 0, 32, (1,0,0))


def build(web=False):
    main = Assembly("千禧吉祥钟")
    side = Assembly("钟亭 / 一面")
    steps(main, web)
    column(side, web)
    frame(main, side, web)
    skylight(side, web)
    bronze_bell(main, web)
    handle(main, web)
    guard(main, web)
    striker(main, web)
    objects = main.finish() + turns(side, 4)
    if not web:
        # Give the cast bronze a soft sheen without changing the map palette.
        finish = {}
        for obj in objects:
            key = obj["ink_material"]
            if key not in ("ink", "bronze", "jhRed", "tvWhite"):
                continue
            if key not in finish:
                paint = obj.data.materials[0].copy()
                finish[key] = paint
                effect = paint.node_tree.nodes["Principled BSDF"]
                if key in ("ink", "bronze"):
                    effect.inputs["Metallic"].default_value = .39
                    effect.inputs["Roughness"].default_value = .49
                elif key == "jhRed":
                    effect.inputs["Roughness"].default_value = .51
                else:
                    effect.inputs["Alpha"].default_value = .62
            obj.data.materials[0] = finish[key]
    return objects
