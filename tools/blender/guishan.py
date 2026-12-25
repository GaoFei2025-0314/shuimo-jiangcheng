"""Guishan TV Tower. Metres above the summit plaza, entrance towards -Y."""
from math import cos, sin, tau

from mesh import Part, placement

HEIGHT = 221.2
SHAFT_TOP = 183.0
RESTAURANT = 111.5

# Tripo dual-view mesh 55a90e85c4f1. With h = (Z + .5) * HEIGHT,
# measure the 2nd–98th percentile half-spans in +/-1.5 m horizontal slices.
# Keep the taper but discard the fused flange around 90 m and the squashed
# podium. Rescale the mean section to the photographed 10 m / 7.2 m diameters.
SECTIONS = ((33, 4.76, 6.14), (45, 4.50, 5.76), (60, 4.28, 5.30),
            (80, 3.95, 4.52), (100, 3.67, 3.98))


def shaft_profile():
    h0, a, b = SECTIONS[0]
    h1, c, d = SECTIONS[-1]
    for h, rx, ry in SECTIONS:
        t = (rx+ry-c-d)/(a+b-c-d)
        yield 3.60 + 1.40*t, 22.0 + 79.0*(h-h0)/(h1-h0)


def course(sides, start, *bands):
    """Contiguous soffits, reveals and fascias. Each band ends at (radius, height)."""
    for part, radius, z in bands:
        end = (radius, z)
        part.lathe([start, end], sides=sides, cap_bottom=False, cap_top=False)
        start = end


def array(count, offset=0):
    return [placement((0, 0, 0), tau*(i+offset)/count) for i in range(count)]


def podium(web):
    n = 48 if web else 96
    stone = Part('塔座 · 圆形基台', 'stone', smooth_angle=40)
    metal = Part('塔座 · 白色铝板', 'tvWhite', smooth_angle=38)
    glass = Part('塔座 · 机房环窗', 'tvGlass', smooth_angle=38)
    roof = Part('塔座 · 屋顶设备层', 'tvSteel', smooth_angle=38)
    screen = Part('塔座 · 环屏与内壁', 'tvScreen', smooth_angle=38)
    stone.lathe([(15.9, -8), (15.9, .12), (16.05, .12), (16.05, .89)], sides=n)
    course(n, (14.68, .89), (glass, 14.68, 5.23), (roof, 16.57, 5.23),
           (metal, 16.57, 6.65), (metal, 16.24, 6.65), (glass, 16.24, 8.58),
           (metal, 16.63, 8.58), (metal, 16.63, 10.20), (roof, 0, 10.20))
    # The LED band is an open drum on supports, not a lid over the roof.
    course(n, (13.08, 11.90), (screen, 13.08, 21.90), (metal, 12.78, 21.90),
           (screen, 12.78, 11.90), (roof, 13.08, 11.90))
    for i in range(5):
        stone.box((0, -16.12-.248*i, (.86-.156*i)/2), (4.5, .25, .86-.156*i))
    for part in (stone, metal, glass, roof, screen):
        part.finish()
    pier = Part('塔座 · 门廊立柱与屏架', 'tvWhite')
    pier.box((0, -15.48, 3.06), (.40, .68, 4.38))
    pier.box((0, -12.93, 11.09), (.23, .24, 1.86))
    pier.instance(array(24, .5))


def tower_head(web):
    n = 40 if web else 120
    shell = Part('塔楼 · 白色铝板与挑檐', 'tvWhite', smooth_angle=38)
    rim = Part('塔楼 · 暗色托盘与检修平台', 'tvSteel', smooth_angle=38)
    glass = Part('塔楼 · 三道环窗', 'tvGlass', smooth_angle=38)
    lower = Part('塔楼 · 下部值班室与顶层窗带', 'tvGlass', smooth_angle=38)
    course(n, (3.6, 101), (rim, 5.02, 101.5), (shell, 5.02, 102.25),
           (shell, 4.42, 102.25), (shell, 4.42, 104.66), (rim, 5.15, 104.94),
           (shell, 5.15, 105.60), (lower, 5.15, 107.32), (shell, 5.15, 108.44),
           (rim, 8.53, 108.78), (shell, 8.86, RESTAURANT), (glass, 9.15, 113.14),
           (rim, 9.58, 113.14), (shell, 9.58, 113.60), (shell, 9.27, 113.60),
           (shell, 9.27, 114.89), (glass, 9.27, 116.19), (shell, 9.60, 116.19),
           (shell, 9.60, 118.18), (shell, 9.27, 118.18), (glass, 9.27, 119.49),
           (shell, 9.60, 119.49), (shell, 9.60, 121.45), (rim, 6.35, 121.45),
           (lower, 6.35, 123.24), (shell, 6.76, 123.24), (shell, 6.76, 126.7),
           (rim, 7.05, 126.7), (rim, 7.05, 127.05), (shell, 2.86, 127.05))
    # Split the long field of cladding with the narrow lip above each recessed window.
    for z in (116.19, 119.49):
        course(n, (9.60, z), (rim, 9.655, z), (rim, 9.655, z+.072), (rim, 9.60, z+.072))
    for part in (shell, rim, glass, lower):
        part.finish()


def shaft(web):
    n = 28 if web else 96
    drum = Part('塔筒 · 变截面外筒', 'tvWhite', smooth_angle=40)
    drum.lathe([(5.6, 10.2), *shaft_profile()], sides=n, cap_top=False, cap_bottom=False)
    drum.lathe([(2.86, 127.05), (2.68, 133.8), (2.23, 147.0), (1.86, 182.8),
                (2.15, 182.8), (2.15, SHAFT_TOP)], sides=n, cap_bottom=False)
    drum.finish()
    decks = Part('塔筒 · 两道检修平台', 'tvSteel', smooth_angle=38)
    for z, r, inner in ((133.8, 4.17, 2.67), (147.5, 3.61, 2.2)):
        course(n, (inner, z-.62), (decks, r, z-.21), (decks, r, z), (decks, inner, z))
    decks.finish()


def antenna(web):
    # Use the height difference for the exposed part of the 44.2 m pole.
    n = 12 if web else 48
    white = Part('天线 · 钢桅白段', 'tvWhite', smooth_angle=42)
    red = Part('天线 · 航空标志红段', 'tvRed', smooth_angle=42)
    metal = Part('天线 · 顶端天线平台', 'tvSteel', smooth_angle=40)
    course(n, (.8, SHAFT_TOP), (red, .80, 185), (white, .80, 188),
           (red, .80, 191), (white, .80, 194), (red, .80, 197),
           (white, .80, 200), (red, .80, 203), (white, .80, 206),
           (red, .80, 210), (metal, 1.77, 210.3), (metal, 1.77, 210.6),
           (metal, .48, 210.6), (white, .48, 213.1), (red, .48, 215.8),
           (white, .48, 218.4), (red, .48, 220.6), (red, .09, 220.6),
           (red, .09, HEIGHT), (red, 0, HEIGHT))
    for part in (white, red, metal):
        part.finish()
    arms = Part('天线 · 辐射单元支架', 'tvSteel')
    for z in (206.4, 209.4, 211.55):
        arms.box((0, -1.39, z), (.10, 2.09, .115))
    arms.box((0, -2.4, 207.94), (.27, .17, 4.56))
    arms.box((0, -2.4, 211.61), (.23, .17, 2.48))
    arms.instance(array(4, .18))
    # Flanking panels below the highest platform, visible even in the wide river view.
    bank = Part('天线 · 侧挂振子与横担', 'tvSteel')
    bank.box((0, -1.39, 201.1), (.105, .105, 7.9))
    for z in (197.35, 201.1, 204.85):
        bank.box((0, -1.09, z), (.10, .89, .10))
    bank.instance(array(4, .18))
    for key, heights in [('tvWhite', (198.3, 203.95)), ('tvRed', (200.18, 202.06))]:
        panel = Part('天线 · 侧挂天线板', key)
        for z in heights:
            panel.box((0, -1.47, z), (.4, .17, 1.65))
        panel.instance(array(4, .18))
    if not web:
        collar = Part('天线 · 筒顶安装环与护栏', 'tvSteel', smooth_angle=36)
        for z, r in ((183, 2.21), (210.6, 1.69)):
            for h in (0, .51, .97):
                collar.lathe([(r-.03, z+h), (r+.03, z+h), (r+.03, z+h+.055),
                              (r-.03, z+h+.055), (r-.03, z+h)], sides=48, cap_bottom=False, cap_top=False)
        collar.finish()
        brackets = Part('天线 · 波导支座与立杆', 'tvSteel')
        for z, r in ((183, 2.21), (210.6, 1.69)):
            brackets.box((0, -r, z+.49), (.066, .07, 1.01))
            brackets.beam((0, -r*.74, z-.6), (0, -r, z), .082)
        brackets.instance(array(16))
        stays = Part('天线 · 杆顶放射细杆', 'tvSteel')
        stays.beam((0, 0, HEIGHT-.52), (0, -1.79, HEIGHT-.23), .028)
        stays.instance(array(12))
        feeds = Part('塔筒 · 上部馈线', 'tvSteel')
        for x in (-.24, .24):
            feeds.beam((x, -2.68, 134), (x, -2.26, 147.4), .056)
            feeds.beam((x, -2.26, 147.5), (x, -1.91, 182.8), .056)
        for i in range(8):
            z = 135.0 + i*1.54
            r = 2.68-.45*(z-133.8)/13.2
            feeds.box((0, -r-.22, z), (.56, .5, .092))
            feeds.box((0, -r-.46, z), (.42, .12, .65))
        feeds.instance(array(4, .35))


def mullions(label, count, bands, web):
    frames = Part(label, 'tvWhite')
    for r0, z0, r1, z1 in bands:
        if web:
            frames.solid([(-.055, -r0-.04, z0), (.055, -r0-.04, z0),
                          (.055, -r1-.04, z1), (-.055, -r1-.04, z1)], [(0, 1, 2, 3)])
        else:
            frames.beam((0, -r0, z0), (0, -r1, z1), .085, .165)
    frames.instance(array(count))


def railings(web):
    rim = Part('平台 · 安全护栏', 'tvSteel', smooth_angle=38)
    posts = Part('平台 · 栏杆立柱', 'tvSteel')
    for r, z in ((4.95, 102.25), (9.51, 121.45), (4.11, 133.8), (3.54, 147.5)):
        if web:
            rim.lathe([(r, z+.89), (r, z+1)], sides=32, cap_top=False, cap_bottom=False)
            posts.solid([(-.05, -r, z), (.05, -r, z), (.05, -r, z+1), (-.05, -r, z+1)],
                        [(0, 1, 2, 3)])
        else:
            for h in (.37, .69, .97):
                rim.lathe([(r-.02, z+h), (r+.02, z+h), (r+.02, z+h+.035),
                           (r-.02, z+h+.035), (r-.02, z+h)], sides=96, cap_top=False, cap_bottom=False)
            posts.box((0, -r, z+.49), (.055, .06, .98))
    rim.finish()
    posts.instance(array(24 if web else 48))


def equipment(web):
    panels = Part('塔筒 · 发射天线阵列', 'tvSteel')
    for i in range(10):
        z = 150 + 3.35*i
        r = 2.23 - .37*(z-147)/35.8
        panels.box((0, -r-.28, z), (.13, .76, .13))
        panels.box((0, -r-.59, z), (.37, .14, .79))
    panels.beam((0, -2.36, 147.5), (0, -1.99, 182.8), .10)
    panels.instance(array(4, .35))
    hangers = Part('塔楼 · 下挂拉杆与探照灯', 'tvSteel')
    hangers.box((0, -5.83, 105.4), (.06, .06, 6.36))
    hangers.box((0, -5.18, 102.33), (.20, 1.65, .17))
    hangers.box((0, -5.8, 102.57), (.35, .29, .36))
    hangers.instance(array(8, .5))
    cabinets = Part('塔座 · 通信机柜', 'tvWhite')
    cabinets.box((0, -14.14, 10.77), (.81, .62, 1.14))
    cabinets.instance(array(12, .25))
    door = Part('塔座 · 入口与窗槛', 'tvWhite')
    for x in (-1.12, 1.12):
        door.box((x, -14.64, 2.33), (.10, .17, 2.92))
    door.box((0, -14.68, 3.78), (2.35, .18, .10))
    door.box((0, -14.72, 2.33), (.08, .08, 2.92))
    for x in (-.17, .17):
        door.box((x, -14.8, 2.03), (.044, .18, .58))
    door.finish()
    portal = Part('塔座 · 双扇深色门', 'tvScreen')
    portal.box((0, -14.69, 2.31), (2.12, .06, 2.84))
    portal.finish()
    if web:
        dish = Part('塔座 · 天线与支座', 'tvWhite')
        outline = [(.54*cos(tau*i/8), -14.38+.3*sin(tau*i/8), 11.15+.45*sin(tau*i/8))
                   for i in range(8)]
        dish.solid(outline, [tuple(range(8))])
        dish.box((0, -14.46, 10.65), (.10, .10, .9))
        dish.instance(array(8))
        return
    dish = Part('塔座 · 卫星接收天线', 'tvWhite', smooth_angle=38)
    dish.lathe([(0, 0), (.30, .05), (.54, .17), (.53, .19), (.30, .08), (0, .03)], sides=24)
    # Tilt the normal outwards and keep the mounting post vertical.
    dish.vertices = [(x, -14.28+.6*y-.8*z, 11.02+.8*y+.6*z) for x, y, z in dish.vertices]
    dish.cylinder(0, -14.28, 10.2, 11.02, .065)
    dish.instance(array(8))
    lattice = Part('天线 · 桅杆外框与斜撑', 'tvSteel')
    for z, r, length in ((183, .90, 27), (210.6, .54, 10)):
        lattice.box((0, -r, z+length/2), (.055, .055, length))
        for i in range(length):
            lattice.beam((0, -r, z+i), (r*.707, -r*.707, z+i+1), .026)
            lattice.beam((0, -r, z+i), (r*.707, -r*.707, z+i), .032)
    lattice.instance(array(8))


def studio_detail():
    ribs = Part('塔楼 · 竖缝铝板与压条', 'tvWhite')
    bolts = Part('塔楼 · 面板固定件', 'tvSteel')
    for a, b, lo, hi in ((8.53, 8.86, 108.78, RESTAURANT), (9.27, 9.27, 113.6, 114.89),
                         (9.6, 9.6, 116.19, 118.18), (9.6, 9.6, 119.49, 121.45),
                         (6.76, 6.76, 123.24, 126.7)):
        ribs.beam((0, -a, lo), (0, -b, hi), .058, .079)
        for t in (.12, .88):
            bolts.box((0, -a-(b-a)*t-.041, lo+(hi-lo)*t), (.046, .024, .065))
    ribs.instance(array(120))
    bolts.instance(array(120))
    seam = Part('塔筒 · 铝板竖缝', 'tvSteel')
    joints = Part('塔筒 · 水平接缝', 'tvSteel', smooth_angle=35)
    profile = [(5.6, 10.2), *shaft_profile()]
    for (a, lo), (b, hi) in zip(profile, profile[1:]):
        seam.beam((0, -a, lo), (0, -b, hi), .014, .021)
        for z in range(11, 101, 2):
            if lo <= z < hi:
                r = a+(b-a)*(z-lo)/(hi-lo)+.006
                joints.lathe([(r, z), (r, z+.018)], sides=96, cap_bottom=False, cap_top=False)
    seam.instance(array(48))
    joints.finish()
    framing = Part('塔座 · 环屏钢骨架', 'tvSteel')
    framing.box((0, -12.72, 16.9), (.08, .14, 10))
    for h in (12.0, 14.4, 16.9, 19.4, 21.78):
        framing.beam((0, -12.71, h), (12.71*sin(tau/48), -12.71*cos(tau/48), h), .07)
    framing.instance(array(48))
    panels = Part('塔座 · 屏幕拼缝', 'tvScreen')
    panels.box((0, -13.08, 16.9), (.047, .053, 9.98))
    panels.instance(array(48))


def build(*, web=False):
    podium(web)
    shaft(web)
    tower_head(web)
    antenna(web)
    mullions('塔座 · 窗框', 48, [(14.68, .89, 14.68, 5.23), (16.24, 6.65, 16.24, 8.58)], web)
    mullions('塔楼 · 三层通窗竖梃', 40, [(8.86, RESTAURANT, 9.15, 113.14),
             (9.27, 114.89, 9.27, 116.19), (9.27, 118.18, 9.27, 119.49)], web)
    mullions('塔楼 · 上下层窗框', 24, [(5.15, 105.60, 5.15, 107.32),
             (6.35, 121.45, 6.35, 123.24)], web)
    railings(web)
    equipment(web)
    if not web:
        studio_detail()
