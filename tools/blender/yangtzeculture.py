"""武汉园博园 · 长江文明馆

Register the perforated screen and entrance canopy visible in the scan.
The complete plan, including the three partially planted roofs, follows
the published 25 + 5 + 25 + 5 + 25 m sequence, roof imagery and OSM
582502277. The museum behind the north bridge is a separate building.
"""
from math import hypot

from gardens import Assembly, flight, loft, slab
from industrial import copies, ribbon
from mesh import placement
from tower import raised_inscription


REFERENCE = (54.55, 90., (-37.5, -64.5, .15))
DIRECTION = (.449, -1, .668)
SUN = (-.563, .689, -1.046)
EXPOSURE = -.087
DETAILS = (
    ("bank", "湖畔 · 玻璃门厅与馆名石", (0, -91, 5.18), (-.473, -1, .135), 42.7),
    ("veil", "遮阳 · 金属编织与张拉膜", (-49.91, -62.7, 10.47), (.692, -1, .334), 36),
    ("courts", "屋顶 · 三列展厅与中轴天窗", (3.1, -8, 11.6), (.191, -1, 1.62), 216),
)
SIDES = (-1, 1)
# South to north. The planted sections lengthen towards the levee.
WINGS = ((-60, 80, 15.22), (-30, 100, 16.69), (0, 120, 18.13))


def weave(web):
    unit = Assembly("遮阳屏 · 一跨")
    pale = unit.part("编织铝片", "tvWhite")
    dark = unit.part("挂件", "tvSteel")
    if web:
        slab(pale, 0, -.143, 9.89, .285, 5.19, 11.931)
        return unit
    # Each sheet occupies one half of its cell. The gaps expose the dark wall.
    for i in range(20):
        x = -4.75 + i*.5
        slab(dark, x, 0, .056, .123, 5.146, 11.903)
        for j in range(10):
            z = 5.209 + j*.658 + .3*(i%2)
            slab(pale, x, -.068, .486, .092, z, z+.318)
    for z in (5.179, 11.865):
        slab(dark, 0, 0, 10.04, .165, z-.064, z+.064)
    return unit


def membrane(web):
    """Ten-metre bays, with the middle of each span lower than its ends."""
    unit = Assembly("天窗 · 张拉遮阳")
    frame = unit.part("桁架", "tvWhite")
    skin = unit.part("张拉膜", "enamelWhite")
    nx, ny = (2, 1) if web else (8, 4)
    for s in SIDES:
        frame.beam((s*4.934, 2.94, .297), (s*4.934, -3.044, 1.478), .127, .161)
    def z(x, y):
        return .221-y*.207+.664*(x/5)**2+.064*(y/3)**2
    # Rig the two long edges to the trusses.
    for y in (-3., 3.):
        path = [(x, y, z(x, y)-.059) for x in (-5 + i*10/nx for i in range(nx+1))]
        ribbon(frame, path, .095, .113)
    if not web:
        for x in (-4.93, 4.93):
            frame.beam((x, 0, -1.41), (x, -2.92, 1.482), .144)
            frame.beam((x, 0, -1.41), (x, 2.936, .293), .144)
    # Closed thin shell, one shared vertex grid on each side.
    layer = [(x, y, z(x,y)) for j in range(ny+1) for y in [j*6/ny-3]
             for x in (-5+i*10/nx for i in range(nx+1))]
    n = len(layer)
    faces = []
    for j in range(ny):
        for i in range(nx):
            q = j*(nx+1)+i
            face = (q, q+1, q+nx+2, q+nx+1)
            faces += [face, tuple(n+v for v in reversed(face))]
    ring = (list(range(nx)) + [i*(nx+1)+nx for i in range(ny)] +
            list(range(n-1,n-1-nx,-1)) + [i*(nx+1) for i in range(ny,0,-1)])
    for a,b in zip(ring, ring[1:]+ring[:1]):
        faces.append((a,n+a,n+b,b))
    skin.solid(layer+[(x,y,h-.067) for x,y,h in layer], faces)
    return unit


def galleries(site, web):
    green = site.part("屋顶 · 植被", "pineNeedles")
    coping = site.part("屋脊 · 挡水边", "paleGranite")
    glass = site.part("采光廊 · 玻璃", "tvGlass")
    wall = site.part("展厅 · 陶板", "brownAshlar")
    column = site.part("檐廊 · 白柱", "enamelWhite")
    frame = site.part("天窗 · 桁架", "tvWhite")
    screens, sails = [], []
    for y, w, h in WINGS:
        for s in SIDES:
            x, width = s*(w+20)/2, w-20
            slab(wall, x, y+12.5, width, 25, .02, h-.31)
            slab(glass, x, y-2.35, width, 5, .07, h-1.29)
            slab(coping, x, y+12.5, width+.54, 25.5, h-.415, h+.064)
            slab(green, x, y+12.5, width-.56, 24.66, h+.02, h+.225)
            if not web:
                # Drainage channels subdivide the green roof into transverse beds.
                for u in range(25,w,10):
                    slab(coping,s*u,y+12.5,.553,24.93,h+.193,h+.25)
                    slab(coping,s*u,y+12.5,.196,25.05,h+.236,h+.327)
                for z in (4.71,9.73,h-1.6):
                    slab(coping,x,y-4.891,width,.262,z,z+.221)
                for j in range(1,round(width/2)):
                    slab(frame, s*(20+j*2), y-4.91, .103, .164, .15,h-1.3)
            for u in range(20,w+1,10):
                column.cylinder(s*u, y-6.71, .012, h+.754, .389, 8 if web else 16)
                frame.beam((s*u,y-6.71,h-.7), (s*u,y+1.9,h-.71), .267)
                if not web:
                    frame.beam((s*u,y-6.71,h-1.593), (s*u,y-3.95,h+.271), .221)
                    slab(frame,s*u,y-7.04,.193,.724,4.88,12.221)
            # Outermost bays stop as bare trusses at the corners.
            for u in range(25,w,10):
                screens.append(placement((s*u, y-7.299, .28)))
                if u < w-11:
                    sails.append(placement((s*u, y-6.711, h+.554)))
                else:
                    for v in (-2.5, 2.5):
                        slab(frame, s*u, y-6.71+v, 10.15, .181, h+.13, h+.33)
                    for t in (-4.935,4.93):
                        slab(frame, s*u+t, y-6.71, .175, 5.816, h+.09, h+.396)
            if not web:
                for i in range(12):
                    slab(coping,s*w,y+.849+2.106*i,.314,.213,.051,h-.323)
                for z in (3.76, 7.87):
                    slab(coping,s*w,y+12.5,.277,24.99,z,z+.109)
        slab(glass, 0, y+12.5, 40.32, 25, .069, h-2.2)
    copies(weave(web), screens)
    copies(membrane(web), sails)
    slab(wall, 0, 35.72, 239.65, 21.69, .031, 12.876)
    slab(coping, 0, 35.72, 240, 22.034, 12.812, 13.207)
    slab(green, 0, 35.72, 238.36, 20.19, 13.18, 13.348)
    slab(glass, 0, 51.76, 53.22, 32.373, .05, 13.631)
    slab(coping, 0, 51.76, 54.9, 32.99, 13.542, 13.998)
    if not web:
        for i in range(-11, 12):
            slab(frame, i*9.76, 45.96, .538, 1.5, .056, 12.946)
        for i in range(14):
            slab(coping, 0, 47+i*1.5, 48.7, .189, 13.976, 14.094)


def atrium(site, web):
    ribs = site.part("中庭 · 白钢拱架", "tvWhite")
    rim = site.part("中庭 · 银色框", "tvSteel")
    glass = site.part("中庭 · 顶窗", "tvGlass")
    slab(glass, 0, -14, 35.41, 104, .017, 15.833)
    for s in SIDES:
        slab(rim,s*19.45,-12,3.1,108.55,.12,17.671)
        slab(ribs,s*19.51,-12,3.22,108.76,17.62,17.895)
    for i in range(3):
        y=-47.93+30*i
        slab(rim,0,y,35.931,28.816,15.68,17.044)
        slab(glass,0,y,30.59,26.55,17.016,17.188)
        for s in SIDES:
            slab(ribs, s*14.87, y, .762, 27.18, 17.07, 17.395)
            slab(ribs, 0, y+s*13.38, 30.01, .659, 17.095, 17.392)
        for j in range(1,10 if not web else 4):
            slab(ribs, 0, y-13.46+j*(2.697 if not web else 6.732),
                 30.353,.202,17.04,17.378)
        if not web:
            for j in range(1,18):
                slab(ribs, -14.82+j*1.645, y, .087, 27.12, 17.146, 17.268)
    for y in (-63,-33,-3,27):
        slab(ribs, 0,y,39.46,2.022,16.414,17.867)
        if not web:
            for x in (-12, -4, 4, 12):
                slab(rim, x,y,5.761,1.169,17.831,18.146)


def entrance(site, web):
    """Glazed entrance pavilion. A shallow notch faces the pond."""
    white = site.part("门厅 · 细柱与檩条", "tvWhite")
    steel = site.part("门厅 · 窗框", "steel")
    glass = site.part("门厅 · 玻璃", "wtGlass")
    bamboo = site.part("门厅 · 竹遮阳", "stone")
    front = [(-36.3,-65.5),(-36.3,-74.4),(-20.44,-94.11),
             (-9.35,-94.11),(0,-92.32),(9.35,-94.11),
             (20.44,-94.11),(36.3,-74.4),(36.3,-65.5)]
    glass.prism(front,.143,12.463)
    cover = [(-42.5,-63.39), (-42.5,-72.1),(-21.75,-99.31),
             (21.75,-99.31),(42.5,-72.1),(42.5,-63.39)]
    site.part("门厅 · 双层屋盖", "tvGlass").prism(cover,13.625,13.855)
    beam = site.part("门厅 · 三角桁架", "enamelWhite")
    for a,b in zip(front,front[1:]):
        n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/(4.65 if web else 1.629)))
        for i in range(n):
            x,y=[u+(v-u)*i/n for u,v in zip(a,b)]
            slab(steel,x,y,.166,.188,.085,12.568)
        if not web:
            for z in (3.343, 6.811, 10.274, 12.361):
                steel.beam((*a,z),(*b,z),.117)
    for a,b in zip(cover,cover[1:]+cover[:1]):
        n = max(1, round(hypot(b[0]-a[0],b[1]-a[1])/3))
        for z in (11.583,13.782):
            beam.beam((*a,z),(*b,z),.231)
        for i in range(n):
            p=[u+(v-u)*i/n for u,v in zip(a,b)]
            beam.beam((*p,11.486),(*p,13.878),.167)
            if not web:
                q=[u+(v-u)*(i+1)/n for u,v in zip(a,b)]
                beam.beam((*p,11.54),(*q,13.831),.149)
    for i in range(-3,4):
        x = 6.711*i
        white.cylinder(x,-97.11,.021,13.796,.315,12)
    for s in SIDES:
        for i in range(4):
            white.cylinder(s*(24.34+i*5.138),-93.114+i*6.734,.056,13.792,.357,12)
    for i in range(1,13 if web else 37):
        y = -99.22+i*(2.94 if web else .978)
        w = min(41.85, 21.324+(y+99.26)*.771)
        top = 13.846 if i%3 else 13.926
        slab(bamboo if i%3 else beam,0,y,2*w,.291 if web else .237,13.745,top+.103)
        if not web and i%3==0:
            slab(beam,0,y,2*w,.208,12.231,12.794)
            for s in SIDES:
                beam.beam((s*w,y,12.537),(s*w,y,13.851),.106)
    for i in range(-3,4):
        slab(white, i*2.652,-94.77,.173,.372,.125,3.66)
        for j in (-1,1):
            slab(glass, i*2.652+j*.643,-94.77,1.22,.251,.269,3.171)
    slab(steel, 0,-94.916,19.483,6.305,3.233,3.817)
    slab(white,0,-95.,19.599,6.591,3.779,3.911)
    if not web:
        for s in SIDES:
            flight(white, 38.11*s,-80.9,3.081,13.91,.136,6.181,38)
            slab(steel,38.11*s,-66.0,3.24,2.307,5.885,6.181)
            slab(steel,38.11*s,-64.917,2.16,.311,6.17,9.216)
            for x in (36.59*s,39.63*s):
                for j in range(8):
                    slab(white,x,-80.676+j*1.947,.081,.081,.247+j*.843,1.327+j*.843)
                white.beam((x,-80.7,1.309),(x,-67,7.228),.083)
                white.beam((x,-67.09,7.221),(x,-64.808,7.221),.082)


def forecourt(site, web):
    ground = site.part("广场 · 石铺地", "granite")
    footprint = [(-121,-11),(-103,-11),(-103,-41),(-83,-41),
                 (-83,-70),(-47,-70),(-25,-104),(25,-104),
                 (47,-70),(83,-70),(83,-41),(103,-41),(103,-11),
                 (121,-11),(121,47.12),(29,47.12),(29,68.7),
                 (-29,68.7),(-29,47.12),(-121,47.12)]
    ground.prism(footprint,-.312,.206)
    flight(ground, 0,-106.21,38.02,2.41,-.084,.204,3)
    slab(site.part("题石 · 植槽","pineNeedles"),0,-103.138,10.673,1.316,.174,.486)
    tablet = site.part("题石 · 天然石","jhGranite")
    loft(tablet, [[(x,y,z) for x,y in ps] for z,ps in (
        (.406,[(-3.314,-103.58),(3.21,-103.58),(3.42,-102.70),(-3.242,-102.63)]),
        (1.737,[(-3.16,-103.58),(3.314,-103.58),(3.12,-102.872),(-2.906,-102.71)]),
        (1.819,[(-2.626,-103.492),(2.84,-103.492),(2.97,-102.928),(-2.846,-102.789)]))])
    if not web:
        raised_inscription(site.part("题石 · 長江文明館","jhRed"), "長江文明館"[::-1],
                           0,-103.591,1.111,.654,.000509,.031)


def build(web=False):
    site = Assembly("长江文明馆")
    forecourt(site, web)
    galleries(site, web)
    atrium(site, web)
    entrance(site, web)
    return site.finish()
