"""武汉洲际酒店与武汉国际会议中心 · 江畔双翼和叠瓣会场

Facing the Yangtze, the hotel looks along -Y. In whiec space the hotel and
conference centre are at (0, 290, 0) with a 180-degree heading. The Tripo
scan resolves the three roof steps but truncates both hotel wings. Their
footprint follows the aerial and OSM ways 651052966, 404526059. Elevations
and club dimensions are from the projects' designers:
https://www.mepm.com.cn/CaseDetail/1177.html
https://design.citic/portal/article/index/id/2618.html
https://design.citic/portal/article/index/id/621.html
"""
from math import atan2, cos, hypot, pi, sin, tau

from gardens import Assembly, loft, slab
from industrial import lettering, ribbon, shell
from mesh import Part, placement
from tower import raised_inscription


# At the conference roof the scan's two outer eaves are .55 units apart,
# with the centre at (+.03, +.03) after rotation. Register at the roof tip.
REFERENCE = (282, -90, (-8.6, 24, -3.7))
DIRECTION = (.18, -1, .231)
DETAILS = (
    ("club", "江景客房 · 星空会所", (0, -117, 80.9), (.243, -1, .249), 109),
    ("petals", "国际会议中心 · 三层叠瓣", (0, 44, 35), (.407, 1, .237), 249),
)
BACKDROP = (.74, .738, .686, 1)
SUN = (-.55, .612, -1)
EXPOSURE = -.243
SIDES = (-1, 1)
GAP = 22.5
END = 207.
PLAZA = 7.


def samples(a, b, n):
    return [a+(b-a)*i/n for i in range(n+1)]


def unit_boxes(name, material, locations):
    box = Part(name, material)
    box.box((0, 0, 0), (1, 1, 1))
    box.instance(locations)


def skyline(r):
    """Level of the silver wave below the rooms and the parapet above them."""
    low = 31.32 + 10.8*cos(pi*r/139) - 3.95*r/END
    t = max(0, (r-GAP)/(END-GAP))
    high = 29.42 + 71.58*(.39*(1-t)+.305*(1+cos(pi*t**1.063)))
    return low, high


def facade(s, r, back=False, podium=False):
    """Asymmetric plan. Cut back the podium below the suspended club."""
    u = r/END
    x = s*r + .046*max(r-GAP, 0)
    front = -149 + (97*u**1.52 if s < 0 else 73*sin(1.76*u)**1.9-5*u**4)
    depth = 37.6 + 47.3*(1-u*u)**3.6
    if back and podium and r < GAP:
        return x, -117.
    if back:
        return x, front+depth-(0 if podium else 11.3-4*u)
    return x, front+(0 if podium else 11.2-3.8*u)


def along(s, r, back, podium):
    a, b = [facade(s, min(END, max(0, r+i)), back, podium) for i in (-.5, .5)]
    return atan2(s*(b[1]-a[1]), s*(b[0]-a[0]))


def section(s, r, z0, z1, *, podium=False, lip=0):
    x, yf = facade(s, r, False, podium)
    _, yb = facade(s, r, True, podium)
    return [(x, y, z) for y, z in ((yf-lip, z0), (yb+lip, z0), (yb+lip, z1), (yf-lip, z1))]


def floor_runs(z, podium):
    """Clip level balconies to the two waves, including the narrow tail."""
    def clearance(r):
        lo, hi = skyline(r)
        return lo-z-.33 if podium else min(hi-z-1.84, z-lo-.35)

    runs = []
    radii = samples(0 if podium else GAP, END, 96)
    start = radii[0] if clearance(radii[0]) >= 0 else None
    for a, b in zip(radii, radii[1:]):
        ca, cb = clearance(a), clearance(b)
        if (ca >= 0) == (cb >= 0):
            continue
        cut = a+(b-a)*ca/(ca-cb)
        if start is None:
            start = cut
        else:
            runs.append((start, cut))
            start = None
    if start is not None:
        runs.append((start, END))
    return [(a, b) for a, b in runs if b-a > 1.22]


def podium_grid(radii):
    # Reserve at least half the aluminium trim width either side of the
    # two close jambs, so the mitred inner corner cannot fold back on itself.
    if radii[0] == 0 and radii[-1] > GAP:
        return sorted([r for r in radii if abs(r-GAP) > 1.14]+[GAP-.24, GAP])
    return radii


def wave_hotel(web):
    hotel = Assembly("洲际酒店 · 江面双翼")
    glass = hotel.part("裙楼幕墙", "wtGlass")
    windows = hotel.part("客房落地窗", "deepGlass")
    silver = hotel.part("铝板封边", "tvWhite")
    roof = hotel.part("屋面", "granite")
    trim = hotel.part("幕墙腰线", "tvSteel")
    rail = hotel.part("阳台扶手", "tvSteel")
    panes = hotel.part("阳台玻璃", "tvGlass")
    balcony, piers, mullions, infill = [], [], [], []
    for s in SIDES:
        for podium in (False, True):
            radii = podium_grid(samples(0 if podium else GAP, END, 18 if web else 104))
            if s < 0:
                radii.reverse()
            body, deck = [], []
            for r in radii:
                lo, hi = skyline(r)
                z0, z1 = (PLAZA-.15, lo) if podium else (lo-.8, hi)
                body.append(section(s, r, z0, z1-.58, podium=podium))
                deck.append(section(s, r, z1-.62, z1-.21, podium=podium, lip=1.9))
            loft(glass if podium else windows, body)
            loft(roof, deck)
            for back in (False, True):
                out = 1 if back else -1
                edge = []
                for r in radii:
                    x, y = facade(s, r, back, podium)
                    z = skyline(r)[0 if podium else 1]
                    edge.append((x, y+out*1.75, z-.714))
                ribbon(silver, edge, 1.41, 1.428 if not podium else 1.69)
                if not web:
                    ribbon(trim, [(x, y+.65*out, z+.457) for x, y, z in edge], .17, .17)
                    ribbon(silver, [(x, y+.62*out, z-.363) for x, y, z in edge], .26, .16)
                count = (27 if web else 112) if podium else 36
                for r in samples(0 if podium else GAP, END, count):
                    if r == 0 and s < 0:
                        continue
                    x, y = facade(s, r, back, podium)
                    angle = along(s, r, back, podium)
                    lo, hi = skyline(r)
                    if podium:
                        mullions.append(placement((x, y+out*.18, (lo+PLAZA)/2-.3),
                            angle, (.235 if web else .118, .51, lo-PLAZA-.6)))
                    else:
                        width = .68 if r != GAP else 1.22
                        piers.append(placement((x, y+.875*out, (lo+hi)/2-.515),
                            angle, (width, 2.68, hi-lo-1.06)))
                        if not web and r > GAP:
                            infill.append(placement((x-2.43*s, y-2.43*s*sin(angle)+out*.18,
                                          (lo+hi)/2-.3), angle, (.139, .41, hi-lo-.66)))
                floors = [13.8, 20.1, 26.4, 32.7, 38.4] if podium else samples(19.93, 97.28, 20)
                for z in floors:
                    for a, b in floor_runs(z, podium):
                        path = []
                        steps = samples(a, b, max(2, round((b-a)/(21 if web else 4.9))))
                        for r in podium_grid(steps) if back else steps:
                            x, y = facade(s, r, back, podium)
                            path.append((x, y+out*(.15 if podium else .92), z))
                        if podium:
                            ribbon(trim, path, 1.27 if web else .85, 1.12)
                            if not web:
                                ribbon(silver, [(x, y+out*.39, z+.58) for x, y, z in path], .21, .124)
                        elif web:
                            for (x, y, _), (u, v, _) in zip(path, path[1:]):
                                balcony.append(placement(((x+u)/2, (y+v)/2, z), atan2(v-y, u-x),
                                    (hypot(u-x, v-y)+1.24, 2.62, .99)))
                        else:
                            ribbon(silver, path, 2.61, .662)
                            ribbon(panes, [(x, y+out*1.06, z+.81) for x, y, z in path], .119, .98)
                            ribbon(rail, [(x, y+out*1.061, z+1.33) for x, y, z in path], .19, .116)
        # Turn the glazed walls into the atrium, leaving the middle open.
        x, yf = facade(s, GAP)
        _, yb = facade(s, GAP, True)
        for z in samples(43, 97.3, 14):
            slab(trim, x-s*.1, (yf+yb)/2, .44, yb-yf+.13, z, z+.24)
        slab(silver, x-s*.49, (yf+yb)/2, 1.31, yb-yf+4, 99.67, 101.)
        if not web:
            for y in samples(yf, yb, 23):
                slab(trim, x-s*.19, y, .37, .18, 40, 100)
            # Roof grilles follow the wave instead of stepping through it.
            rows = samples(GAP+3.5, END-5, 77)
            for t in samples(.064, .936, 23):
                path = []
                for r in rows:
                    x, yf = facade(s, r)
                    _, yb = facade(s, r, True)
                    path.append((x, yf+(yb-yf)*t, skyline(r)[1]-.142))
                ribbon(trim, path, .18, .122)
            for r in rows:
                x, yf = facade(s, r)
                _, yb = facade(s, r, True)
                hi = skyline(r)[1]
                slab(trim, x, (yf+yb)/2, .157, yb-yf, hi-.27, hi-.058)
    unit_boxes("客房 · 横向挑板", "tvWhite", balcony)
    unit_boxes("客房 · 阳台隔断", "tvWhite", piers)
    unit_boxes("裙楼 · 幕墙竖框", "tvSteel", mullions)
    unit_boxes("客房 · 窗梃", "tvSteel", infill)
    hotel.finish()


def entrance(web):
    lobby = Assembly("江畔 · 酒店门厅")
    glass = lobby.part("弧顶玻璃雨棚", "patina")
    ribs = lobby.part("雨棚龙骨", "tvSteel")
    trim = lobby.part("门楣", "tvWhite")
    door = lobby.part("门斗", "deepGlass")
    bronze = lobby.part("铜门框", "bronze")
    slab(door, 0, -149, 28.44, 3.8, 6.99, 13.3)
    slab(bronze, 0, -150.92, 28.96, .64, 12.87, 13.62)
    for x in (-14.08, -1.75, 1.75, 14.08):
        slab(bronze, x, -150.92, .49, .63, 6.92, 13.1)
    arc = [(x, 16.89-9.47*(x/33.16)**2) for x in samples(-33.16, 33.16, 12 if web else 38)]
    shell(glass, [[(x, y, z) for x, z in arc] for y in (-168, -145.1)], .286)
    for y in samples(-168, -145.1, 1 if web else 6):
        ribbon(ribs, [(x, y, z+.06) for x, z in arc], .39, .56)
    for x, z in arc:
        slab(ribs, x, -156.55, .194, 22.9, z-.31, z+.24)
    if not web:
        for x in samples(-13.6, 13.6, 16):
            slab(trim, x, -150.89, .114, .225, 7, 14.1)
        slab(trim, 17.7, -169.43, 19.31, 1.43, 7, 7.55)
        lettering(trim, "INTERCONTINENTAL WUHAN", 17.7, -169.71, 8.03, 18.98, 1.04, .215)
        for s in SIDES:
            for j in range(3):
                x = s*(31.7+5.6*j)
                slab(bronze, x, -165.3, 5.02, 2.62, 7, 8.23)
                slab(lobby.part("绿篱", "pineNeedles"), x, -165.3, 5.19, 2.8, 8, 9.05)
    # A round skylight sits in the sunken court behind the curved facade.
    n = 16 if web else 64
    trim.cylinder(0, -91.3, 6.97, 7.52, 17.8, n)
    glass.lathe([(17.15, 7.42), (16.77, 8.13), (7.21, 10.29)],
                center=(0, -91.3, 0), sides=n)
    if not web:
        for i in range(32):
            a = tau*i/32
            ribs.beam((17*cos(a), -91.3+17*sin(a), 8.03),
                      (7*cos(a), -91.3+7*sin(a), 10.42), .23)
        for x in samples(-20, 20, 7):
            level = skyline(abs(x))[0]
            slab(ribs, x, -131.1, .099, 28.5, level-.79, level-.123)
    lobby.finish()


def club(web):
    """Offset alternate rings for the triangular panels of the suspended club."""
    ballroom = Assembly("空中连体 · 星空会所")
    glazed = ballroom.part("三角玻璃", "tvGlass")
    shade = ballroom.part("下缘遮阳层", "deepGlass")
    frame = ballroom.part("钢网壳", "tvSteel")
    crown = ballroom.part("屋顶包铝", "tvWhite")
    n = 20 if web else 56
    profile = ((.36,75.1), (.69,76.5), (.91,79.15), (1,82.8), (1,86.34),
               (.944,89.89), (.824,92.72), (.686,94.58), (.556,95.74))

    def ring(r, z, shift):
        angles = [(j+shift)*tau/n for j in range(n)]
        return [(22.5*r*cos(a), -116.2+20*r*sin(a), z) for a in angles]

    rings = [ring(r, z, .5*(i%2)) for i, (r, z) in enumerate(profile)]
    for start, end, part in ((0, 3, shade), (3, 6, glazed), (6, 8, crown)):
        faces = [tuple(reversed(range(n)))]
        for i in range(start, end):
            a, b = rings[i], rings[i+1]
            for j in range(n):
                first, second = j, (j+1)%n
                u, v = first+(i-start)*n, second+(i-start)*n
                p, q = u+n, v+n
                faces.extend(((u,v,q),(u,q,p)) if i%2 else ((u,v,p),(v,q,p)))
                if not web:
                    frame.beam(a[first], b[first], .078)
                    frame.beam(a[first], b[(first+(-1 if i%2==0 else 1))%n], .078)
                    frame.beam(a[first], a[second], .093)
        faces.append(tuple(range((end-start)*n, (end-start+1)*n)))
        part.solid([p for ring in rings[start:end+1] for p in ring], faces)
    loft(frame, [rings[-1], ring(.563, 95.91, 0)])
    loft(glazed, [ring(.548, 95.91, 0), ring(.53, 96., 0)])
    for s in SIDES:
        for y in (-123.21, -109.19):
            for dy in (-4.51, 4.51):
                frame.beam((s*22.6, y, 69.2), (s*16.8, y+dy, 78.92), .87, .74)
            slab(frame, s*21.95, y, 1.41, 1.53, 68.73, 80)
    ballroom.finish()


# Each of the three pairs of silver canopies overlaps its neighbour. The
# edges close together towards the plaza and splay into the hotel approach.
PETALS = ((0, .548, 0), (.454, .835, 16.54), (.746, 1, 32.45))


def plan(t):
    axis = 144-209*t
    wave = sin(.875*pi*t)**.92
    slit = 6.95+9.93*wave
    width = 18.5+56.4*sin(.958*pi*t)**1.02
    crown = 10.27+54.7*wave+6.69*t
    return axis, wave, slit, width, crown


def petal_point(t, blade, q, side, dz=0):
    """t runs from the conference plaza to the shared hotel lobby."""
    y, wave, slit, width, crown = plan(t)
    start, end, step = PETALS[blade]
    u = start+(end-start)*q
    x = slit+(width-slit)*u
    h = crown-step*wave+wave*(1.89*q+.51*sin(pi*q))
    return side*x, y, h+dz


def meeting_shell(site, web):
    cover = site.part("叠瓣金属屋面", "tvWhite")
    lower = site.part("檐下银板", "paleGranite")
    edge = site.part("檐口", "tvSteel")
    glazing = site.part("通高天窗", "tvGlass")
    folds = site.part("板缝", "granite")
    ts = samples(1, 0, 14 if web else 58)
    for side in SIDES:
        for i in range(3):
            qs = samples(0, 1, 1 if web else 6)
            if side < 0:
                qs.reverse()
            shell(cover, [[petal_point(t, i, q, side) for q in qs] for t in ts], 2.39)
            # Drop each exposed rim to the next blade. A recessed dark
            # stripe remains immediately below the cantilever.
            band = []
            for t in ts:
                x, y, z = petal_point(t, i, .947, side)
                f = plan(t)[1]
                w = .82*side
                step = PETALS[i+1][2]-PETALS[i][2] if i < 2 else 1.28
                h = 2.12+step*f
                band.append([(x, y, z-.24), (x, y, z-h), (x-w, y, z-h), (x-w, y, z-.24)])
            loft(lower, band if side > 0 else band[::-1])
            ribbon(edge, [petal_point(t, i, 1, side, -.023) for t in ts],
                   .381 if web else .282, .41)
            if not web:
                if i < 2:
                    for t in samples(.097, .936, 61):
                        x, y, z = petal_point(t, i, .947, side)
                        slab(edge, x, y, .14, .122, z-step*plan(t)[1]-2, z-2.05)
                for q in samples(0, 1, (8, 5, 4)[i]):
                    ribbon(folds, [petal_point(t, i, q, side, .054) for t in ts], .073, .086)
                for t in samples(.014, .986, 47):
                    ribbon(folds, [petal_point(t, i, q, side, .043) for q in qs], .071, .067)
    # Two sloping planes meet along the middle blue ridge. Keep the opening
    # above the entrance to frame the glazed wall in the forecourt view.
    ts = samples(1, .266, 12 if web else 46)
    def lantern(t, q):
        y, wave, slit, _, crown = plan(t)
        return slit*q, y, crown-.33-4.78*wave*(1-abs(q))

    shell(glazing, [[lantern(t, q) for q in (-1, 0, 1)] for t in ts], 1.38)
    ribbon(edge, [lantern(ts[-1], q) for q in (-1, 0, 1)], 1.05, 1.24)
    if not web:
        for q in samples(-1, 1, 8):
            ribbon(edge, [lantern(t, q) for t in ts], .158)
        for t in ts:
            ribbon(edge, [lantern(t, q) for q in (-1, 0, 1)], .148)


def planter(x):
    return 149.31 - .016*x*x


def forecourt_sign(site, shrubs):
    """Stand the lettering on a curved trellis inside the forecourt hedge."""
    rack = site.part("题名背架", "tvSteel")
    letters = site.part("会场题名", "tvWhite")
    hedge = []
    for x in samples(-19, 19, 46):
        taper = max(0., (abs(x)-14.1)/4.9)**2
        y = planter(x) + 2.63 - .74*taper
        z = 12.52 - 1.92*taper + .074*sin(2.16*x) + .036*cos(3.41*x)
        hedge.append([(x, y-3.99, 8.066), (x, y, 8.066), (x, y, z-.43),
                      (x, y-.39, z), (x, y-3.48, z), (x, y-3.99, z-.43)])
    loft(shrubs, hedge)
    for s in SIDES:
        for x, setback, radius in ((15.48, 2.46, 1.27), (18.21, 1.93, 1.56), (21.22, .88, 1.37)):
            shrubs.lathe([(.63, 8.094), (radius, 9.18), (.84*radius, 10.02), (.34, 9.21+radius)],
                         (s*x, planter(x)+setback, 0.), 9)
    for z in (9.68, 10.44, 11.28):
        rails = []
        for x in samples(-13.94, 13.94, 32):
            y = planter(x) + 2.606
            rails.append([(x, y-.166, z-.078), (x, y, z-.078),
                          (x, y, z+.078), (x, y-.166, z+.078)])
        loft(rack, rails)
    # Each character stays planar on a tangent to the bed. The uprights are
    # set into the stone, with the top rail behind the detached brush strokes.
    title, pitch = "武汉国际会议中心", 3.51
    for i, char in enumerate(title):
        centre = ((len(title)-1)/2 - i)*pitch
        slab(rack, centre, planter(centre)+2.391, .134, .26, 7.986, 11.48)
        glyph = Part("字", "tvWhite")
        raised_inscription(glyph, char, 2, -.11, 10.33, pitch, .00308, .11)
        letters.solid([(centre+x, planter(centre)+2.52-.032*centre*x+y, z)
                       for x, y, z in glyph.vertices], glyph.faces)


def meeting_hall(web):
    site = Assembly("会议中心 · 叠瓣主厅")
    meeting_shell(site, web)
    glass = site.part("弧形幕墙", "tvGlass")
    shadow = site.part("中庭", "deepGlass")
    stone = site.part("斜撑", "paleGranite")
    frame = site.part("玻璃竖框", "tvSteel")
    high_step, low_step = PETALS[1][2], PETALS[2][2]

    def profile(t):
        y, f, _, w, z = plan(t)
        # Where the wings taper into the bridge, keep the setbacks in order.
        shoulder = min(w*.805, w-7.52)
        upper = min(w*.716, shoulder-.22)
        half = [(w-11, PLAZA), (w-7.3, z-low_step*f-2.4),
                (shoulder, z-low_step*f-2.4), (upper, z-high_step*f-2.04),
                (w*.49, z-3.4*f-2.06)]
        return [(-x, y, h) for x, h in half]+[(0, y, z-5.2*f-1.4)]+[
                (x, y, h) for x, h in reversed(half)]

    ts = samples(1, .282, 17 if web else 72)
    loft(glass, [profile(t) for t in ts])
    poses = []
    for s in SIDES:
        # The project description gives 23–29 m for the inclined supports.
        # Follow the lower blade where there is sufficient clear height.
        for t in samples(.348, .88, 11 if web else 27):
            y, f, _, w, z = plan(t)
            x, h = w-3.4, z-(low_step-1.89)*f-3.14
            stone.beam((s*(x-4.35-2.1*f), y, PLAZA), (s*x, y, h), 1.32 if web else 1.055)
            if not web:
                for offset in (-.0058, .0058):
                    a, b, _, d, c = plan(t+offset)
                    frame.beam((s*(d-9.64), a, PLAZA), (s*(d-5.19), a, c-low_step*b-1.92), .32)
        for t in samples(.284, .951, 18 if web else 68):
            y, f, _, w, z = plan(t)
            frame.beam((s*(w-10.9), y, PLAZA), (s*(w-7.2), y, z-low_step*f-2.32), .239)
        for i in ((0,) if web else range(3)):
            line = [profile(t)[i+1] for t in ts]
            ribbon(frame, [(s*abs(x), y, z-.08) for x, y, z in line], .59, .45)
    # The folded shell narrows to a glazed connector in the hotel atrium.
    slab(glass, 0, -62.83, 45.2, 11.84, PLAZA-.12, 33.64)
    slab(glass, 0, -63.8, 35.1, 4.84, 33.57, 36.66)
    slab(stone, 0, -67.88, 45.22, 3.94, 31.65, 33.67)
    if not web:
        for x in samples(-22, 22, 14):
            slab(frame, x, -68.82, .18, .47, 7, 32.28)
        for h in (13, 19, 25):
            slab(stone, 0, -68.85, 45.22, .62, h, h+.57)
    y, f, _, w, z = plan(ts[-1])
    slab(shadow, 0, y+.21, 31.65, .74, 7, z-6.44)
    # Stop the entrance grid at the folded soffit. A straight elevation
    # would cut through the intermediate pair of canopies.
    head = profile(ts[-1])[4:9]
    def curtain_top(x):
        for (a, _, lo), (b, _, hi) in zip(head, head[1:]):
            if abs(x) <= b:
                return lo+(hi-lo)*(abs(x)-a)/(b-a)-.46
        return head[-1][2]-.46

    for x in samples(-w+12, w-12, 23 if web else 44):
        h = curtain_top(x)
        poses.append(placement((x, y+.16, (h+PLAZA)/2), 0, (.26, .96, h-PLAZA)))
    unit_boxes("会议中心 · 入口幕墙分格", "tvSteel", poses)
    for h in (12.8, 21.6, 30.4):
        reach = max(x for x in samples(0, w-11, 64) if curtain_top(x) > h+.55)
        slab(frame, 0, y+.31, 2*reach, 1.12, h, h+.36)
    slab(stone, 0, y+2.5, 48, 7, 13.1, 13.95)
    if not web:
        for x in samples(-21.6, 21.6, 12):
            slab(stone, x, y+.98, .214, .614, 7, 13.19)
    # The sign sits on the low curved plinth where all six shells meet.
    base = site.part("圆形花池", "granite")
    shrubs = site.part("灌木", "pineNeedles")
    pit = [(x, planter(x), 7.56) for x in samples(-27, 27, 10 if web else 24)]
    ribbon(base, pit, 6.61, 1.21)
    ribbon(shrubs, [(x, y, 8.58) for x, y, _ in pit], 4.98 if web else 4.31, 1.)
    if not web:
        forecourt_sign(site, shrubs)
    site.finish()


def apron(web):
    # Leave the two rear shoulders for the sloping gardens of A6 and B6.
    half = [(38, 152.91), (67, 128.94), (96, 80.94), (111, 7.94),
            (209, 2.83), (220.4, -12), (224, -142), (214, -173), (160, -188)]
    plot = [(0, 152.91), *half, (47, -193), (-47, -193),
            *((-x, y) for x, y in reversed(half))]
    skirt = Part("国际会议中心 · 连续台基", "stone")
    skirt.prism(plot, -10, .082)
    skirt.finish()["terrain_skirt"] = True
    site = Assembly("酒店 · 落客广场")
    wall = site.part("车库", "deck")
    plaza = site.part("步道", "paleGranite")
    shaded = site.part("架空层", "deepGlass")
    lawn = site.part("草坪", "pineNeedles")
    street = site.part("落客环路", "granite")
    lip = site.part("路缘石", "tvWhite")
    wall.prism([(x*.985, y*(.892 if y < -163 else .978)) for x, y in plot], .021, 6.41)
    shaded.prism([(x*.987, y*(.901 if y < -163 else .973)) for x, y in plot[7:-6]], .041, 6.39)
    plaza.prism(plot, 6.36, PLAZA)
    columns = []
    for s in SIDES:
        for i in range(13):
            x = 7.41*(2*i+1)
            y = -190.8+max(0, x-47)*.046+max(0, x-160)*.248
            columns.append(placement((s*x,y,3.24), 0, (1.25,1.18,6.34)))
    unit_boxes("临江平台 · 车道支柱", "paleGranite", columns)
    ribbon(lip, [(x, y, 7.037) for x, y in plot[8:-7]], .64, 1.21)
    side = [(35, -176), (82, -160), (145, -134), (202, -126)]
    ribbon(street, [(x, y, 7.015) for x, y in [*((-x, y) for x, y in reversed(side)),
                                             (0, -177), *side]], 12.52, .156)
    for s in SIDES:
        lawn.prism([(s*x, y) for x, y in ((86, -30), (86, 83), (96, 66),
                                         (107, 4), (183, 2), (183, -20))], 6.93, 7.23)
        lawn.prism([(s*x, y) for x, y in ((55,-153), (155,-114), (193,-114),
                                         (193,-104), (137,-104), (67,-139))], 6.92, 7.27)
        if not web:
            for d in (-1, 1):
                path = [(s*x, y-6.48*d, 7.074) for x, y in side]
                ribbon(lip, path, .24, .181)
            for i in range(9):
                x = s*(85+9*i)
                y = -135+3.52*i
                wall.cylinder(x, y, 6.98, 9.26, .29, 7)
                lawn.lathe([(1.72,8.31), (3.17,9.64), (.95,12.62)], center=(x,y,0), sides=9)
    return site.finish()


def build(web=False):
    apron(web)
    wave_hotel(web)
    club(web)
    entrance(web)
    return meeting_hall(web)
