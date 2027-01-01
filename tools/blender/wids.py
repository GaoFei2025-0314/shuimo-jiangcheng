"""武汉设计工程学院图书馆 · 汤逊湖校区，西北向主入口。

The cross plan follows way 1319026004. Register the long and short
ridges of the second Tripo scan separately. Its lateral axis is mirrored
to put the tower on the side seen in the school's reverse panorama.
The eaves, ridge and spire heights are estimated by fitting the oblique
photograph to the footprint, not architectural survey data. Units are m.
"""
from math import cos, pi, sin, sqrt, tau

from mathutils import Matrix

from civic import _section
from gardens import Assembly, loft, rails, slab
from hankou_facades import Front, Repeat, terrain
from mesh import placement
from tower import raised_inscription, upright

HALF = 15.782
WING = 29.544
CROSS = 3.719
ARM = 14.817
FRONT, REAR = -38.433, 38.616
ENTRY = 5.806
EAVE, PEAK = 22.521, 32.771
TOWER = (-23.477, 22.278)
CORNICE = 46.76
SPIRE = 61.34
SIDES = (-1, 1)
REFERENCE = (Matrix.Translation((0, CROSS, 0)) @ Matrix.Diagonal((126., -147., 144., 1))
             @ Matrix.Translation((-.045, .128, .21321)))
DIRECTION = (-.811, -1, .369)
SUN = (.669, .729, -1)
DETAILS = (
    ("portal", "西北门 · 尖券与花窗", (0, -38.045, 15.31), (-.175, -1, .117), 51.663),
    ("spire", "后翼 · 砖塔与攒尖顶", (-22.64, 22.533, 40.441), (-.91, .669, .271), 65.893),
    ("cross", "十字坡屋面 · 高窗与交脊", (.131, 1.24, 23.713), (.447, -.611, 1), 91.924),
)


def head(x, r, z, h, n):
    """Two tangent-to-jamb circular segments meeting in one vertex."""
    radius = (r*r+h*h)/(2*r)
    return [(x+u, z+sqrt(max(0.,radius*radius-(abs(u)+radius-r)**2)))
            for u in (i*r/n for i in range(-n,n+1))]


def arch(part, x, sill, spring, half, rise, size, y, depth, web):
    count = 4 if web else 10
    outline = [(x-half-size,sill),(x-half,sill), *head(x,half,spring,rise,count),
               (x+half,sill),(x+half+size,sill),
               *reversed(head(x,half+size,spring,rise+size*1.263,count))]
    _section(part, 0, 0, 0, outline, y, y+depth)


def lancet(name, w, h, rise, web, *, trim=.164, frame="jhTrim", lead=0):
    bay = Repeat(name)
    stone = bay.part("尖券",frame)
    glass = bay.part("深色窗", "deepGlass")
    bar = bay.part("分格", "wtSash")
    side, spring = w/2, h-rise
    opening = [(-side,0), (side,0), *reversed(head(0,side,spring,rise,4 if web else 10))]
    _section(glass, 0, 0, 0, opening, -.091, .112)
    arch(stone, 0, -.03, spring, side-.039, rise, trim, -.262, .371, web)
    slab(stone, 0, -.111, w+2*trim+.062, .669, -.224, .056)
    if lead:
        for j in range(1,lead):
            slab(bar, w*(j/lead-.5), -.098, .086, .127, .032, spring+.057)
    if not web:
        for i in range(1,1+int(spring/1.196)):
            z = i*1.196
            slab(bar, 0, -.125, w-.023, .093, z-.033, z+.034)
        slab(bar, 0, -.116, w-.055, .137, spring-.082, spring+.038)
    return bay


def rose(name, radius, web, spokes=12):
    rose = Repeat(name)
    stone = rose.part("石线脚", "jhTrim")
    glass = rose.part("圆形花窗", "deepGlass")
    trace = rose.part("放射窗棂", "tvSteel")
    count = 20 if web else 48

    def disk(r):
        return [(r*cos(i*tau/count),r*sin(i*tau/count)) for i in range(count)]

    _section(stone, 0, 0, 0, disk(radius+.203), -.112, .126)
    _section(glass, 0, 0, 0, disk(radius), -.154, .046)
    if not web or radius>1.6:
        _section(trace, 0, 0, 0, disk(radius*.184), -.235, -.133)
        for i in range(spokes):
            a = i*tau/spokes
            trace.beam((radius*.157*cos(a),-.179,radius*.157*sin(a)),
                       (radius*cos(a),-.179,radius*sin(a)), .079)
        if not web:
            for k in (.579,.899):
                ring = disk(radius*k)
                for (x,z),(u,v) in zip(ring,ring[1:]+ring[:1]):
                    trace.beam((x,-.183,z),(u,-.183,v),.075)
    return rose


def footing(site, web):
    stone = site.part("台阶 · 石材", "paleGranite")
    seam = site.part("台阶 · 踏步边缘", "wtStone")
    ring = [(-21.796,-54.227),(21.796,-54.227),(21.796,-39.083),(16.824,-38.471),
            (16.824,-11.828),(30.47,-11.828),(30.47,19.473),(16.735,19.473),
            (16.735,40.822),(-16.714,40.822),(-16.714,27.862),(-28.934,27.862),
            (-28.934,19.566),(-30.574,19.566),(-30.574,-11.826),(-16.83,-11.826),
            (-16.83,-38.486),(-21.796,-39.083)]
    terrain("图书馆 · 十字形台基", ring, z=.084)
    for y, run, z, end, half, low, n in ((-53.61,8.184,.057,3.615,21.185,14.367,22),
                                        (-45.01,6.761,3.614,ENTRY,11.201,4.918,14)):
        for i in range(n):
            r = run/n
            u = half + (low-half)*i/n
            h = z+(end-z)*(i+1)/n
            # A square landing follows each narrowing flight. Its corners
            # step back on both flanks as well as on the centre line.
            slab(stone, 0, y+(run+i*r)/2+.051, u*2, run-i*r+.132, z-.01, h)
            if not web:
                slab(seam, 0, y+i*r-.009, 2*u-.089, .039, h-.039, h+.018)
    slab(stone, 0, -41.724, 28.827, 7.744, .048, 3.622)
    slab(stone, 0, -35.437, 10.369, 6.462, 3.587, ENTRY+.006)
    slab(stone, 0, -33.312, 25.894, 10.408, .037, 3.618)


def portal(site, web):
    brick = site.part("山墙 · 红砖", "firedBrick")
    frame = site.part("山墙 · 浅色券口", "jhTrim")
    trim = site.part("山墙 · 线脚", "paleGranite")
    wall = site.part("门廊 · 深砖", "wtTrim")
    door = site.part("门廊 · 大门玻璃", "deepGlass")
    lobby = site.part("门廊 · 立柱", "jhGranite")
    gold = site.part("山墙 · 馆名", "bronze")
    slab(wall, 0, -30.236, 2*HALF-.016, 3.005, .047, EAVE+.038)
    slab(door, 0, -31.841, 23.768, .338, ENTRY-.043, 19.649)
    for i in range(-7,8):
        slab(lobby, i*1.553, -32.038, .159, .219, ENTRY-.035, 19.78)
    for h in (10.194,14.719,19.204):
        slab(lobby, 0, -32.19, 23.956, .623, h, h+.411)
    for s in SIDES:
        slab(brick, s*13.55, -34.687, 4.464, 7.493, .018, EAVE)
        slab(frame, s*13.59, -34.983, 4.682, 7.248, .032, 2.493)
        slab(brick, s*4.574, -37.926, 1.364, 1.025, 3.58, 22.618)
        slab(brick, s*8.167, -37.899, .66, 1.071, 3.554, 21.753)
        slab(frame, s*8.167, -38.48, .441, .612, 3.617, 20.094)
        slab(brick, s*8.218, -38.002, 6.084, .881, 2.689, 3.769)
        for z in (8.461,13.695):
            slab(trim, s*8.17, -36.261, 6.573, 3.863, z, z+.128)
            if not web:
                rails(trim, [(s*5.51,-38.023,z+.095),(s*10.884,-38.023,z+.095)],
                      height=1.127, width=.093, pitch=.39)
    # Keep the arches open through the first bay. The glazing is set back.
    for x, r, spring, rise in ((0,3.921,17.34,5.096),(-8.192,3.022,19.14,4.286),
                              (8.192,3.022,19.14,4.286)):
        curve = head(x,r,spring,rise, 5 if web else 13)
        outline = [*curve, (x+r,25.631), (x-r,25.631)]
        _section(brick, 0, 0, 0, outline, FRONT-.017, FRONT+1.176)
        arch(frame,x,3.593,spring,r,rise,.391,FRONT-.297,.804,web)
    crown = [(x,z) for x,z in head(0,3.879,17.34,5.06,8 if web else 16)]
    _section(door,0,0,0,list(reversed(crown)),FRONT-.072,FRONT+.525)
    slab(frame,0,FRONT-.095,8.184,.478,16.981,17.407)
    for s in SIDES:
        for j in SIDES:
            x = 8.192*s+j*1.522
            arch(frame,x,3.611,17.918,1.258,1.988,.273,FRONT-.232,.567,web)
        slab(brick,8.192*s,FRONT+.416,5.641,.844,19.661,23.769)
    disk = rose("正门 · 中心花窗", 2.793, web, 16)
    disk.poses.append(placement((0,FRONT-.063,25.992)))
    disk.link()
    small = rose("正门 · 圆窗", 1.012, web, 8)
    for s in SIDES:
        small.poses.extend([placement((s*4.438,FRONT-.057,25.332)),
                            placement((s*8.186,FRONT-.057,21.414))])
    small.link()
    raised_inscription(gold, "图书馆", 0, FRONT-.032, 11.327, 1.73, .001493, .086,
                       vertical=True, center_x=-13.31, face_only=web)


def nave(site, web):
    masonry = site.part("藏书楼 · 砖墙", "firedBrick")
    stone = site.part("藏书楼 · 石墙脚", "jhGranite")
    rib = site.part("藏书楼 · 砖壁柱", "wtTrim")
    lintel = site.part("藏书楼 · 浅色层带", "jhTrim")
    tile = site.part("藏书楼 · 局部平屋面", "wtStone")
    slab(masonry, 0, (REAR-30.275)/2, 2*HALF, REAR+30.275, .028, EAVE)
    slab(masonry, 0, CROSS, 2*WING, 2*ARM, .034, EAVE-.027)
    slab(stone, 0, (REAR-31.396)/2, 2*HALF+.29, REAR+31.668, .023, 2.398)
    slab(stone, 0, CROSS, 2*WING+.273, 2*ARM+.304, .037, 2.367)
    low = lancet("藏书楼 · 首层券窗", 2.519, 8.677, 1.91, web, trim=.297, lead=3)
    high = lancet("藏书楼 · 高侧窗", 1.234, 4.258, 1.067, web, lead=1)
    side = lancet("藏书楼 · 侧厅高窗", 2.81, 10.359, 2.424, web, trim=.31, lead=3)
    upper = lancet("藏书楼 · 侧厅连券", 2.66, 4.379, 1.77, web, trim=.241, lead=2)
    rear = lancet("藏书楼 · 后门", 6.483, 9.437, 4.285, web, trim=.466, lead=6)
    wheel = rose("藏书楼 · 山墙圆窗", 1.741, web)
    for s in SIDES:
        # Facades face out, including the inside corners of the cross.
        north = Front((s*HALF,FRONT if s>0 else CROSS-ARM),(s*HALF,CROSS-ARM if s>0 else FRONT))
        end = Front((s*WING,CROSS-s*ARM),(s*WING,CROSS+s*ARM))
        turn = Front((16.04*s, CROSS-ARM), (WING*s, CROSS-ARM))
        south = Front((s*HALF,CROSS+ARM if s>0 else REAR),(s*HALF,REAR if s>0 else CROSS+ARM))
        for wall, n in ((north,4), (end,6), (south,3)):
            w = wall.width/n
            wall.box(lintel, wall.width/2, 15.563, wall.width+.112,.326,.172,.011)
            wall.box(rib, wall.width/2, 21.753, wall.width+.17,.361,.644,.106)
            for i in range(n+1):
                pos = max(.313, min(wall.width-.313,i*w))
                wall.box(rib,pos,11.676,.84,1.161,21.478,.262)
                wall.box(stone,pos,1.203,1.076,1.36,2.286,.304)
                for z in (4.984,15.614,18.825):
                    wall.box(lintel,pos,z,1.034,1.33,.181,.268)
            for i in range(n):
                x = (i+.5)*w
                if wall is end:
                    side.poses.append(wall.place(x,3.939))
                    upper.poses.append(wall.place(x,16.227))
                    wall.box(lintel,x,15.746,w-.491,.673,.411,.244)
                else:
                    if wall is north and (i if s>0 else n-1-i)==0:
                        tall = lancet("藏书楼 · 门侧长窗", 3.079,15.764,2.68,web,trim=.309,lead=3)
                        tall.poses = [wall.place(x,3.492)]
                        tall.link()
                        for z in (6.435,10.349):
                            wall.box(stone,x,z,3.285,.511,.277,.299)
                    else:
                        low.poses.append(wall.place(x,4.263))
                        for dx in (-.941,.941):
                            high.poses.append(wall.place(x+dx,16.357))
            if not web:
                for i in range(n*5):
                    wall.box(lintel,(i+.5)*w/5,21.194,.339,.587,.576,.142)
        wheel.poses.append(end.place(ARM,25.518,.086))
        for k in (3.265,9.454):
            low.poses.append(turn.place(k,4.232,0,scale=(1,1,1)) if s>0
                             else placement((-(HALF+k),CROSS-ARM,4.232)))
            for dx in (-.896,.896):
                high.poses.append(placement((s*(HALF+k)+dx,CROSS-ARM,16.413)))
        slab(masonry,s*19.332,-14.038,7.275,6.139,1.015,13.713)
        slab(tile,s*19.364,-14.104,7.614,6.422,13.624,14.149)
        slab(stone,s*19.383,-14.311,7.684,6.444,.047,2.461)
        low.poses.append(placement((s*19.372,-17.111,3.615)))
        if not web:
            path = [(s*15.793,-17.214,14.106),(s*23.044,-17.214,14.106),
                    (s*23.044,-11.123,14.106)]
            rails(lintel,path,height=1.121,width=.088,pitch=.516)
    for s in SIDES:
        for x in (6.196,11.823):
            low.poses.append(placement((s*x,REAR,3.763),pi))
        for x in (2.095,4.233,6.227,8.324,10.444,12.563):
            high.poses.append(placement((s*x,REAR,16.215),pi))
    rear.poses.append(placement((0,REAR+.141,.386),pi))
    wheel.poses.append(placement((0,REAR+.04,25.793),pi))
    for bay in (low,high,side,upper,rear,wheel):
        bay.link()


def ridges(site, web):
    brick = site.part("交脊 · 砖山墙", "firedBrick")
    slate = site.part("交脊 · 暖灰色瓦", "wtStone")
    light = site.part("交脊 · 封檐石", "jhTrim")
    hip = site.part("交脊 · 瓦垄", "weatheredAshlar")
    steel = site.part("交脊 · 天窗压条", "bridgeSteel")
    pane = site.part("交脊 · 天窗玻璃", "tvGlass")
    for axis in (0,1):
        mid, half, lo, hi, top = ((0,HALF,FRONT+.009,REAR-.017,PEAK),
                                  (CROSS,ARM,-WING-.025,WING+.025,PEAK-.203))[axis]
        start = EAVE-.138
        rise = top-start
        gable = [(mid-half,start-.117),(mid+half,start-.117),(mid,top)]
        upright(brick, axis, gable, lo, hi)
        shape = [(mid-half-.27,start-.303),(mid,top-.143),(mid+half+.27,start-.303),
                 (mid+half+.27,start+.163),(mid,top+.372),(mid-half-.27,start+.163)]
        upright(slate, axis, shape, lo-.044, hi+.044)
        edge = [(mid-half-.296,start-.783),(mid,top-.316),(mid+half+.296,start-.783),
                (mid+half+.296,start+.211),(mid,top+.447),(mid-half-.296,start+.211)]
        for p in (lo-.215, hi-.064):
            upright(light,axis,edge,p,p+.298)
        def roof_point(u, v, z):
            return (u,v,z) if axis==0 else (-v,u,z)
        hip.beam(roof_point(mid,lo,top+.373),roof_point(mid,hi,top+.373),.253)
        for s in SIDES:
            def span(part, v, width, a, b, lift, thick):
                def vertex(d):
                    return mid+s*d, top+.363-d*(rise+.209)/(half+.271)+lift
                corners = [vertex(a), vertex(b)]
                upright(part,axis,[*corners,*[(x,z-thick) for x,z in reversed(corners)]],
                        v-width/2,v+width/2)
            positions = ([-32.344,-30.449,-26.164,-24.269,-19.984,-18.089,-13.804,-11.909,
                          23.219,25.114,30.091,31.986] if not axis
                         else [-24.589,-22.711,-19.546,-17.668,17.668,19.546,22.711,24.589])
            for station in positions:
                span(steel,station,1.57,5.44,13.799,.122,.218)
                span(pane,station,1.321,5.682,13.553,.187,.129)
                if not web:
                    for d in (7.895,10.251,12.586):
                        span(steel,station,1.522,d,d+.113,.24,.229)
            if not web:
                for i in range(1,22):
                    d = (half+.234)*i/22
                    span(hip,(lo+hi)/2,hi-lo-.264,d,d+.061,.021,.042)
    # Short lantern over the crossing has a flat cap and paired lancets.
    slab(brick,0,CROSS,8.171,8.269,29.157,37.316)
    slab(light,0,CROSS,8.628,8.687,37.103,37.524)
    slab(slate,0,CROSS,8.072,8.028,37.488,37.612)
    lantern = lancet("交脊 · 小方塔",1.716,3.164,1.191,web,trim=.234,lead=2)
    for j in range(4):
        for sign in SIDES:
            a = j*pi/2
            lantern.poses.append(placement((sign*1.259*cos(a)+4.155*sin(a),
                                            CROSS-4.155*cos(a)+sign*1.259*sin(a),33.076),a))
    lantern.link()


def tower(site, web):
    x, y = TOWER
    brick = site.part("方塔 · 砖身", "firedBrick")
    wall = site.part("方塔 · 扶壁", "wtTrim")
    stone = site.part("方塔 · 束带", "jhTrim")
    slate = site.part("方塔 · 四坡尖顶", "brownAshlar")
    gold = site.part("方塔 · 金属脊", "bronze")
    glass = site.part("方塔 · 横向气窗", "deepGlass")
    slab(brick, x, y, 8.044, 8.044, .041, CORNICE)
    slab(stone, x, y, 8.664, 8.664, .026, 2.582)
    slab(brick, x, 18.639, 8.017, 2.042, .043, 21.884)
    shaft = lancet("方塔 · 长窗",1.182,19.232,1.711,web,trim=.156,lead=1)
    belfry = lancet("方塔 · 双联券窗",1.419,3.877,1.424,web,trim=.291,lead=2)
    for dx in SIDES:
        for dy in SIDES:
            slab(wall,x+dx*3.631,y+dy*3.631,1.022,1.022,.053,46.176)
    for j in range(4):
        a = j*pi/2
        for sign in SIDES:
            px = x+4.041*sin(a)+sign*1.263*cos(a)
            py = y-4.041*cos(a)+sign*1.263*sin(a)
            shaft.poses.append(placement((px,py,10.806),a))
            for z in (31.942,36.599,41.323):
                belfry.poses.append(placement((px,py,z),a))
        glass.box((x+4.073*sin(a),y-4.073*cos(a),45.766),(4.409,.232,.611),a)
    shaft.link()
    belfry.link()
    for h in (9.807, 30.826, 36.279, 40.971, 46.234):
        slab(stone,x,y,8.487,8.482,h,h+.233)
    slab(wall,x,y,9.153,9.151,46.371,46.899)
    slab(stone,x,y,9.424,9.426,46.783,47.039)

    def square(w,z):
        return [(x+u*w, y+v*w, z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]

    base = square(4.176,47.014)
    apex = square(.146,SPIRE-.42)
    loft(slate,[base,apex])
    gold.cylinder(x,y,SPIRE-.521,SPIRE,.119,8)
    for i in range(4):
        for j in range(2 if web else 6):
            def point(ring):
                return tuple(p+(q-p)*j/(2 if web else 6)
                             for p,q in zip(ring[i], ring[(i+1)%4]))
            gold.beam(point(base), point(apex), .088)
    for t in (.475,.751):
        half = 4.176*(1-t)+.146*t+.062
        level = 47.014+(SPIRE-.42-47.014)*t
        loft(slate,[square(half,level-.091), square(half-.01,level+.104)])


def build(web=False):
    site = Assembly("武汉设计工程学院图书馆")
    footing(site, web)
    nave(site, web)
    portal(site, web)
    ridges(site, web)
    tower(site, web)
    site.finish()
