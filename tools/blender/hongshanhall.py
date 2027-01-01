"""洪山礼堂 · 洪山路 81 号, south-facing front, metres.

The Tripo portico gives the flare, position of the flag and centre-to-wing
ratio. It includes a temporary festival forecourt and omits the auditorium.
The city footprint and roof imagery fix the rear spread. A 39.3 by 64.27 m
roof grid agrees with the 2,526 m² reinforcement schedule for Hall One.
"""

from math import atan2, cos, pi, sin, tau

from civic import _section, _stairs
from gardens import Assembly, loft, slab
from industrial import copies, ground
from mesh import placement
from tower import raised_inscription

REFERENCE = (100.27, -90, (.34, -64.24, -4.09))
DIRECTION = (.402, -1, .236)
DETAILS = (
    ("bells", "九座编钟窗 · 弧形门楼", (0, -50.65, 23.12), (.132, -1, .067), 46.15),
    ("portal", "虎座双鸟鼓 · 南门藻井", (-4.67, -50.77, 12.43), (-.211, -1, -.068), 23.26),
    ("hall", "一号厅 · 金属拱顶与东西副楼", (-1, 9.6, 20.1), (-.95, .718, .807), 115),
)
BACKDROP = (.726, .721, .673, 1)
SUN = (-.788, .691, -.92)
EXPOSURE = -.283
FRONT = -52.65
WINGS = -44.25
GLASS = -46.774
TOP = 20.19
PLINTH = 1.716
SIDES = (-1, 1)


def disc(part, x, y, z, radius, depth, n):
    p = [(x+radius*cos(i*tau/n), z+radius*sin(i*tau/n)) for i in range(n)]
    _section(part, 0, 0, 0, p, y-depth/2, y+depth/2)


def drum(web):
    """Paired birds hold the round drum above two recumbent tigers."""
    kit = Assembly("洪山礼堂 · 虎座双鸟鼓")
    frame = kit.part("双凤与双虎", "oldOchre")
    brass = kit.part("鼓钉与鸟纹", "bronze")
    shading = kit.part("纹饰阴刻", "ink")
    face = kit.part("鼓心", "wtStone")
    disc(frame, 0, -.057, .271, .508, .155, 15 if web else 36)
    disc(face, 0, -.134, .271, .428, .055, 14 if web else 36)
    neck = [(.044, -.348), (.192, -.171), (.544, .044), (.569, .53),
            (.769, .903), (1.061, 1.007), (.868, .781), (.774, .388),
            (1.005, -.034), (.934, -.274), (.62, -.391), (.323, -.298)]
    tiger = [(.038, -.863), (.222, -.65), (.262, -.427), (.481, -.334),
             (.529, -.565), (.765, -.498), (.898, -.644), (.881, -.824),
             (1.043, -.921), (.874, -1.012), (.634, -.876), (.223, -.981)]
    for s in SIDES:
        for profile in (neck, tiger):
            outline = [(x*s, z) for x, z in profile]
            if s>0:
                outline.reverse()
            _section(frame, 0, 0, 0, outline, -.129, .023)
        if not web:
            disc(brass, s*.738, -.128, .765, .104, .089, 16)
            disc(shading, s*.743, -.173, .784, .035, .037, 10)
            for i in range(4):
                x = (.329+.082*i)*s
                brass.beam((x, -.139, -.131), (x+.123*s, -.143, -.213), .042)
            disc(brass, .731*s, -.144, -.693, .145, .05, 17)
    if not web:
        for i in range(20):
            disc(brass, .37*cos(i*tau/20), -.157, .271+.37*sin(i*tau/20), .021, .044, 9)
        for i in range(8):
            a = tau*i/8
            brass.beam((.049*cos(a), -.164, .271+.049*sin(a)),
                       (.207*cos(a+.33), -.163, .271+.207*sin(a+.33)), .043)
        disc(brass, 0, -.167, .271, .094, .092, 16)
    return kit


def stone_grid(part, a, b, y, low, high):
    """Fine joints over the front elevation leave each portal entirely open."""
    w = (b-a)/max(1, round((b-a)/1.216))
    for j in range(1, round((b-a)/w)):
        slab(part, a+w*j, y, .024, .046, low+.013, high-.013)
    for i in range(1, 48):
        z = PLINTH+.604*i
        if low+.03<z<high-.03:
            part.box(((a+b)/2, y, z), (b-a-.03, .036, .021))


def front_piers(site, web, reliefs):
    granite = site.part("南门 · 石柱与横梁", "jhTrim")
    reveals = site.part("南门 · 石套", "jhGranite")
    seams = site.part("南门 · 分格缝", "paleGranite")
    # The return walls are 5.88 m deep. Recess the curtain wall to the
    # rear of the coffered porch, including both narrower pedestrian entries.
    slab(granite, 0, (GLASS-26.98)/2, 33.5, -26.98-GLASS, .027, TOP)
    path = []
    for a, b, bottom in (
            (-16.75, -12.46, .048), (-12.46, -8.89, 10.973),
            (-8.89, -5.463, .048), (-5.463, 5.463, 14.382),
            (5.463, 8.89, .048), (8.89, 12.46, 10.973), (12.46, 16.75, .048)):
        path.extend(((a, bottom), (b, bottom)))
        if not web:
            stone_grid(seams, a, b, FRONT, bottom, TOP)
    _section(granite, 0, 0, 0, [*path, (16.75, TOP), (-16.75, TOP)], FRONT, GLASS+.013)
    for x, width, lintel in ((-10.675, 3.57, 10.973), (10.675, 3.57, 10.973),
                             (0, 10.926, 14.382)):
        reveals.box((x, FRONT-.027, lintel+.068), (width+.265, .211, .142))
        for s in SIDES:
            slab(reveals, x+s*(width/2+.05), FRONT-.018, .104, .155, PLINTH-.05, lintel+.133)
        screen(site, x, width, lintel, web)
    for s in SIDES:
        reliefs.append(placement((s*10.675, FRONT, 12.841), scale=(1.046, 1, 1.046)))
    text = site.part("门楼 · 洪山礼堂", "bronze")
    text.local_frame = "micro"
    raised_inscription(text, "洪山礼堂"[::-1], 0, FRONT-.014, 16.549, 2.549, .00216,
                       .009 if web else .127, face_only=web)

    if not web:
        # Nine squares across are distinguishable in the 2025 entrance views.
        coffer = Assembly("洪山礼堂 · 南门藻井")
        band = coffer.part("方格", "wtSash")
        soffit = coffer.part("井心", "paleGranite")
        lamp = coffer.part("筒灯", "enamelWhite")
        band.box((0, 0, -.046), (1.171, 1.068, .135))
        soffit.box((0, 0, -.121), (.971, .876, .092))
        for s in SIDES:
            band.box((s*.382, 0, -.166), (.027, .711, .032))
            band.box((0, s*.351, -.166), (.779, .027, .032))
        lamp.cylinder(0, 0, -.234, -.161, .102, 12)
        copies(coffer, [placement((i*1.184, -51.69+j*1.071, 14.384))
                         for i in range(-4, 5) for j in range(5)])


def screen(site, x, width, lintel, web):
    pane = site.part("南门 · 中空玻璃", "tvGlass")
    frame = site.part("南门 · 铝合金门框", "paleGranite")
    dark = site.part("南门 · 分格与电子屏", "deepGlass")
    slab(pane, x, GLASS-.072, width+.034, .195, PLINTH-.074, lintel+.122)
    n = 9 if not x else 3
    step = width/n
    for i in range(n+1):
        u = x-width/2+step*i
        strong = i%3 == 0
        if strong or not web:
            slab(frame if strong else dark, u, GLASS-.214,
                 .15 if strong else .058, .182, PLINTH-.106, lintel+.04)
        slab(frame, u, GLASS-.294, .071, .146, PLINTH-.047, 4.326)
        if i and not web:
            slab(frame, u-.148, GLASS-.268, .049, .254, 2.313, 3.151)
    for z in (4.289, 5.474, 7.86, 9.91, 12.04):
        if z<lintel:
            frame.box((x, GLASS-.213, z), (width+.025, .142, .093))
    if not x:
        dark.box((0, GLASS-.358, 5.064), (10.883, .154, 1.208))
        emblem(site, web)


def star(part, x, y, z, r, a, depth):
    path = [(x+d*cos(a+i*pi/5), z+d*sin(a+i*pi/5))
            for i in range(10) for d in (r*(.382 if i%2 else 1),)]
    _section(part, 0, 0, 0, path, y-depth/2, y+depth/2)


def emblem(site, web):
    red = site.part("门厅 · 朱底", "jhRed")
    gilt = site.part("门厅 · 金徽", "plaqueGold")
    y, z = GLASS-.331, 10.321
    disc(gilt, 0, y, z, .409, .15, 14 if web else 36)
    disc(red, 0, y-.084, z, .349, .041, 14 if web else 36)
    red.box((0, y-.075, z-.32), (.539, .091, .157))
    if web:
        return
    for j in range(-2, 3):
        star(gilt, j*.095, y-.108, z+.189-.02*j*j, .072 if j==0 else .031, pi/2, .032)
    for h, w in ((-.118, .455), (-.018, .307), (.029, .184)):
        gilt.box((0, y-.114, z+h), (w, .037, .037))
    gilt.box((0, y-.109, z-.063), (.226, .043, .137))
    for i in range(11):
        a = pi*(i-5)/13
        gilt.box((.31*sin(a), y-.107, z-.311*cos(a)), (.046, .032, .054))


def gate_roof(site, web):
    stone = site.part("九孔门楼 · 钟窗墙", "jhTrim")
    glass = site.part("编钟窗 · 暗玻璃", "jhDial")
    band = site.part("九孔门楼 · 窗侧", "jhGranite")
    # Bell openings have a wide skirt, shoulders, a short handle and a
    # recessed glass plane. The solid stair-step reveals cast their own shade.
    slab(stone, 0, -39.553, 27.83, 25.218, TOP-.082, 22.717)
    steps = ((TOP, 21.69, .612), (21.69, 22.031, .409), (22.031, 22.597, .128))
    half = [(-r, z) for bottom, top, r in steps for z in (bottom, top)]
    bell = [*half, *((-u, z) for u, z in reversed(half))]
    wall = [(-13.915, TOP)]
    for i in range(-4, 5):
        x = 2.497*i
        wall.extend((x+u, z) for u, z in bell)
        _section(glass, x, 0, 0, list(reversed(bell)), -52.21, -52.138)
        if not web:
            for base, h, radius in steps:
                for s in SIDES:
                    slab(band, x+s*(radius+.023), -52.435, .074, .41, base, h)
    wall.extend(((13.915, TOP), (13.915, 22.669), (-13.915, 22.669)))
    _section(stone, 0, 0, 0, wall, -52.627, -52.155)
    fascia = site.part("门楼 · 反曲石檐", "jhTrim")
    cap = site.part("门楼 · 披水", "paleGranite")
    n = 12 if web else 36
    ridge = [(16.06*(1-2*i/n), 26.081+1.244*(1-2*i/n)**2) for i in range(n+1)]
    _section(fascia, 0, 0, 0, [(-14.895, 22.581), (14.895, 22.581), *ridge], -52.712, -26.78)
    _section(cap, 0, 0, 0, [*reversed(ridge), *((x, z+.1) for x, z in ridge)], -52.827, -26.64)
    if not web:
        joints = site.part("曲檐 · 板缝", "paleGranite")
        for j in range(-12, 13):
            x = j*1.219
            h = 26.081+1.244*(x/16.06)**2
            slab(joints, x, -52.71, .028, .042, 22.604, h)
            joints.box((x, -39.69, h+.094), (.10, 25.96, .068))
        for j in range(1, 8):
            z = 22.581+.588*j
            w = 14.836+.243*(z-22.581)
            a = max(0, (z-26.04)/1.244)**.5*16.06
            if a:
                for s in SIDES:
                    joints.box((s*(a+w)/2, -52.71, z), (w-a, .04, .029))
            else:
                joints.box((0, -52.71, z), (2*w, .04, .029))
    dome = site.part("门楼 · 顶部圆盔", "jhGranite")
    dome.lathe([(3.017*cos(pi*i/20), 25.81+2.916*sin(pi*i/20)) for i in range(11)],
               center=(0, -49.08, 0), sides=16 if web else 44)
    pole = site.part("升旗杆", "bridgeSteel")
    pole.cylinder(0, -49.08, 28.17, 35.567, .069, 10)
    pole.cylinder(0, -49.08, 28.296, 29.02, .176, 12)
    flag(site, web)


def flag(site, web):
    silk = site.part("门楼 · 国旗", "jhRed")
    gold = site.part("门楼 · 五星", "plaqueGold")
    length = 2.244
    n = 8 if web else 24
    rings = []
    for i in range(n+1):
        t = i/n
        x = .04+length*t
        f = max(0, 2*t-1)
        y = -49.08+.185*sin(f*6.71)*f
        h = 35.36+f*(.151*cos(4*f)-.325)
        rings.append([(x, y+v, h-d) for v, d in
                      ((-.016, 0), (-.016, length*2/3), (.016, length*2/3), (.016, 0))])
    loft(silk, rings)
    for x, y in ((5, 5), (10, 2), (12, 4), (12, 7), (10, 9)):
        a = pi/2 if x==5 else atan2(y-5, 5-x)
        star(gold, .04+length*x/30, -49.08, 35.36-length*y/30,
             length*(.1 if x==5 else 1/30), a, .063)


def wing_windows(web, tall, poses):
    frame = Assembly("洪山礼堂 · 侧翼" + ("高窗" if tall else "下窗"))
    glass = frame.part("玻璃", "jhDial")
    rail = frame.part("铝合金夹框", "paleGranite")
    rebate = frame.part("花岗岩窗套", "jhGranite")
    line = frame.part("细分格", "deepGlass")
    height = 14.58 if tall else 10.62
    slab(glass, 0, .208, 2.54, .12, 1.026, height+.067)
    for s in SIDES:
        slab(rebate, s*1.281, .083, .153, .394, 1.003, height+.197)
        slab(rail, s*1.172, .109, .091, .167, 1.08, height+.019)
    slab(rail, 0, .142, .074, .142, 1.08, height)
    for z in (1.021, height+.073):
        rebate.box((0, .045, z), (2.714, .415, .176))
    for z in ([1.339, 5.244, 6.013, height-.217] + ([10.02, 10.783] if tall else [])):
        rail.box((0, .082, z), (2.447, .137, .081))
    if not web:
        for z in ([2.224, 3.684, 5.661, 7.397, 8.815]+([10.446, 12.065, 13.44] if tall else [])):
            line.box((0, .144, z), (2.441, .106, .041))
        for j in (-1, 1):
            for x in (.084, .217):
                slab(line, x*j, .145, .03, .054, 1.173, height-.14)
            for z in (1.539, height-.44):
                rail.box((j*.628, .129, z), (1.04, .055, .032))
    copies(frame, poses)


def wings(site, web, reliefs):
    wall = site.part("东西侧翼 · 石材", "jhTrim")
    trim = site.part("侧翼 · 压顶", "paleGranite")
    roofing = site.part("侧翼 · 内排水屋面", "deck")
    joints = site.part("侧翼 · 石板缝", "paleGranite")
    placements = {False: [], True: []}
    for s in SIDES:
        back = -27.21
        center = s*31.92
        slab(wall, center, (WINGS+back+.245)/2, 31.24, back-WINGS-.245, .031, 17.932)
        slab(roofing, center, -35.546, 30.908, 15.63, 17.85, 17.961)
        slab(trim, center, back-.225, 31.146, .55, 17.913, 18.031)
        slab(wall, s*47.22, -35.63, .656, 16.82, 17.904, 19.603)
        slab(trim, s*47.22, -35.645, .718, 16.926, 19.592, 19.691)
        # Each of the two returns has four short bays facing the stair and
        # three tall bays nearest the street corner.
        x0 = 16.458
        slab(wall, s*32.003, WINGS+.146, 31.09, .292, .054, 1.08)
        jambs = [(x0, 1.074)]
        for j in range(7):
            tall = j>=4
            x, top = 19.312+3.735*j, 14.58 if tall else 10.62
            m = x-1.244
            jambs.extend(((m, 1.074), (m, top), (x+1.244, top), (x+1.244, 1.074)))
            if not web:
                stone_grid(joints, s*(x0 if s==1 else m), s*(m if s==1 else x0),
                           WINGS, .14, 17.84)
                stone_grid(joints, s*x-1.244, s*x+1.244, WINGS, top, 17.84)
            placements[tall].append(placement((x*s, WINGS, 0)))
            reliefs.append(placement((s*x, WINGS, top+1.186), scale=(.629, .811, .662)))
            x0 = x+1.244
        jambs.extend(((47.548, 1.074), (47.548, 17.852), (16.458, 17.852)))
        _section(wall, 0, 0, 0, [(x*s, z) for x, z in (jambs if s>0 else reversed(jambs))],
                 WINGS, WINGS+.292)
        if not web:
            stone_grid(joints, s*(x0 if s==1 else 47.548), s*(47.548 if s==1 else x0),
                       WINGS, .141, 17.84)
        path = [(16.516, 17.821), (47.547, 17.821), (47.547, 19.633), (27, 19.633),
                (19.55, 18.079), (16.516, 18.079)]
        _section(wall, 0, 0, 0, [(x*s, z) for x, z in (path if s>0 else reversed(path))],
                 WINGS, WINGS+.491)
        trim.box((s*37.23, WINGS+.221, 19.642), (20.694, .613, .144))
        trim.beam((s*19.424, WINGS+.221, 18.057), (s*27, WINGS+.221, 19.641), .613, .136)
        if not web:
            for i in range(13):
                trim.box((s*(17.73+2.32*i), -35.298, 17.957), (.064, 15.16, .04))
    for tall, poses in placements.items():
        wing_windows(web, tall, poses)
    copies(drum(web), reliefs)


def auditorium(site, web):
    shell = site.part("一号厅 · 台口与观众厅", "jhGranite")
    plaster = site.part("两侧 · 水刷石", "paleGranite")
    cap = site.part("铝镁锰板 · 边肋", "tvWhite")
    cladding = site.part("一号厅 · 弧顶", "tvWhite")
    decking = site.part("副楼屋面", "deck")
    # The rear stage block steps twice on its west return.
    plan = [(-25.78, -27.354), (24.71, -27.354), (24.71, 13.452), (34.737, 13.452),
            (34.737, 48.397), (22.36, 48.397), (22.36, 52.65), (-22.378, 52.65),
            (-22.378, 49.68), (-30.55, 49.68), (-30.55, 44.577),
            (-34.876, 44.577), (-34.876, 13.412), (-25.78, 13.412)]
    plaster.prism(plan, .042, 14.629)
    # Return the sheet-metal roof edge behind the surrounding coping.
    decking.prism([(x*1.001, y*1.001) for x, y in plan], 14.592, 14.707)
    for p, q in zip(plan, plan[1:]+plan[:1]):
        cap.beam((*p, 14.839), (*q, 14.839), .371, .432)
    slab(shell, 0, 13.755, 39.3, 64.27, 14.53, 23.521)
    slab(plaster, 0, -22.563, 38.83, 8.603, 14.54, 18.604)
    slab(decking, 0, -22.563, 38.91, 8.693, 18.564, 18.726)
    # A lowered southern bay runs across the hall before the long vault.
    n = 12 if web else 42
    arch = [(-5.88+51.785*i/n, 25.354+4.636*sin(pi*i/n)) for i in range(n+1)]
    profile = [(-18.38, 23.456), (45.905, 23.456), *reversed(arch),
               (-6.233, 24.279), (-18.38, 24.068)]
    _section(shell, 0, 0, pi/2, profile, -19.599, 19.599)
    roof = [(-18.439, 24.06), (-6.233, 24.271), *arch[:-1], (45.964, arch[-1][1])]

    def strip(height, overhang):
        # Fold the edge ribs over the sheet ends. Stop the standing seams
        # inside this drip edge so they do not share a vertical end face.
        curve = [(roof[0][0]-overhang, roof[0][1]), *roof[1:-1],
                 (roof[-1][0]+overhang, roof[-1][1])]
        return ([(y, z+height-.223) for y, z in curve]
                + [(y, z+height) for y, z in reversed(curve)])

    _section(cladding, 0, 0, pi/2, strip(.022, 0), -19.666, 19.666)
    for s in SIDES:
        _section(cap, s*19.348, 0, pi/2, strip(.081, .042), -.494, .494)
        wing_end = 47.64 if s>0 else 44.04
        slab(plaster, s*25.49, wing_end-3.21, 7.87, 6.42, 14.642, 15.29)
        slab(decking, s*25.49, wing_end-3.21, 8.12, 6.55, 15.271, 15.426)
    if not web:
        joints = site.part("金属屋面 · 立边咬合缝", "bridgeSteel")
        joint_path = strip(.045, -.041)
        for i in range(-17, 18):
            _section(joints, i*1.064, 0, pi/2, joint_path, -.028, .028)
        for y, z in (roof[0], roof[2], roof[-1]):
            cap.box((0, y, z+.024), (39.55, .347, .193))
        for s in SIDES:
            for k in range(6):
                slab(cap, s*25.43, 21.37+k*1.43, 4.267, .352, 14.671, 15.089)
                slab(decking, s*25.43, 21.74+k*1.43, 4.461, .565, 14.687, 14.859)
            for i in range(18):
                x = s*19.65
                y = -16.812+3.572*i
                slab(plaster, x, y, .207, .26, 14.628, 23.423)
            for z in (16.187, 20.039, 23.381):
                shell.box((s*19.651, 13.755, z), (.351, 64.27, .328))


def returns(site, web):
    # Upper strip windows in the side galleries and the deeper rear stair
    # block. The photographs do not resolve the individual rear sash pattern.
    glazing = Assembly("洪山礼堂 · 副楼")
    ledge = glazing.part("金属窗套", "jhGranite")
    glass = glazing.part("窗玻璃", "wtGlass")
    mullion = glazing.part("分格", "jhWindow")
    if web:
        slab(glass, 0, -.04, 2.039, .197, 0, 2.56)
    else:
        slab(ledge, 0, .015, 2.276, .183, -.132, 2.674)
        slab(glass, 0, -.095, 2.039, .09, 0, 2.56)
        slab(mullion, 0, -.146, .077, .124, 0, 2.583)
        mullion.box((0, -.148, 1.874), (2.131, .096, .076))
        ledge.box((0, -.099, -.071), (2.429, .301, .147))
    windows = []
    strips = site.part("副楼 · 外墙压带", "jhTrim")
    for s in SIDES:
        for wall, stations, levels in (
                (47.545, (-39.24, -35.22, -31.2), [4.48, 11.54]),
                (24.71 if s==1 else 25.78, [-23.57+4.082*i for i in range(9)], [1.87, 6.04, 10.36]),
                (34.737 if s==1 else 34.876, [16.79+4.015*i for i in range(7)], [2.27, 6.42, 10.64])):
            for y in stations:
                for z in levels:
                    if abs(y+7.24)<6.03 and z<3:
                        continue
                    windows.append(placement((s*wall, y, z), s*pi/2))
            for z in (1.021, 5.457, 9.69, 13.939):
                strips.box((s*wall, (stations[0]+stations[-1])/2, z),
                           (.252, stations[-1]-stations[0]+4, .169))
        for x in (27.72, 31.95, 36.23, 40.62, 44.49):
            for z in (2.113, 7.12, 12.001):
                windows.append(placement((s*x, -27.21, z), pi))
        for x in (24.51, 28.52):
            for z in (2.27, 6.42, 10.64):
                windows.append(placement((s*x, 48.397 if s==1 else 49.68, z), pi))
        for i in range(5):
            for z in (2.27, 6.42, 10.64):
                windows.append(placement((s*(2.145+4.04*i), 52.65, z), pi))
    copies(glazing, windows)
    # Stair and sheltered entrance on the west side of the audience chamber.
    gate = site.part("西门 · 挑棚与踏步", "jhGranite")
    pane = site.part("西门 · 落地窗", "tvGlass")
    for s in SIDES:
        x = 24.71 if s>0 else 25.78
        slab(pane, s*x, -7.212, .315, 10.732, 1.03, 5.23)
        slab(gate, s*(x+1.715), -7.212, 3.54, 12.171, 5.2, 5.557)
        for i in range(-4, 5):
            slab(gate, s*(x+.153), -7.212+i*1.289, .132, .164, 1.11, 5.28)
        for i in range(7):
            slab(gate, s*(x+3.694-.539*i), -7.212, .631, 11.164, .039, .136+.153*i)


def forecourt(site, web):
    pavement = site.part("花岗岩 · 门前台阶", "paleGranite")
    edge = site.part("台明 · 分缝", "deck")
    planting = site.part("门前 · 花池", "pineNeedles")
    slab(pavement, 0, -49.873, 34.04, 6.878, .048, PLINTH)
    rise = PLINTH-.043
    _stairs(pavement, 0, -53.183, 39.93, rise, 5.357, 11, .031)
    for s in SIDES:
        slab(pavement, s*32.11, -45.1, 30.55, 1.96, .034, .718)
        slab(pavement, s*32.82, -49.653, 21.77, 6.92, .038, .446)
        slab(planting, s*32.82, -49.653, 21.46, 6.534, .391, .817)
        if not web:
            for j in range(13):
                planting.prism([(s*32.82+x, -49.565+y) for x, y in
                                ((-10.242+j*1.538, -2.64), (-8.743+j*1.538, -2.64),
                                 (-8.743+j*1.538, 2.64), (-10.242+j*1.538, 2.64))],
                                .788, .973+.111*sin(j))
    if not web:
        for j in range(11):
            edge.box((0, -58.54+j*5.357/11+.042, .031+(j+1)*rise/11),
                     (39.91, .063, .021))


def build(web=False):
    ground("洪山礼堂 · 红线内铺地", 103.9, 117.24, y=-3.84, level=.094, material="granite")
    site = Assembly("洪山礼堂")
    crests = []
    front_piers(site, web, crests)
    gate_roof(site, web)
    wings(site, web, crests)
    auditorium(site, web)
    returns(site, web)
    forecourt(site, web)
    site.finish()
