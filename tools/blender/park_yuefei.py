"""岳飞广场 · 岳飞铜像与青石浮雕，西北偏西为正面 (-Y)。

The plinth stands at the origin. The City of Wuhan gives a two-metre pedestal,
eight metres overall and 25.6 m of blue stone relief. The bronze cast by Fu
Zhongwang and colleagues was reconstructed from three Commons photographs.
For the reverse and setting see 黄鹤楼设计纪事 4-3-22, 武汉市文化和旅游局 aerial,
and the ZOL gallery d34050_15749. The low relief is an interpretive drawing.
"""

from math import cos, pi, radians, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
import numpy as np

from gardens import Assembly, loft
from mesh import Part, pigment_grain
from tower import _GENERATED, raised_inscription

CAST_TEXT, ROCK_TEXT, POEM = _GENERATED['INSCRIPTIONS']['parkYuefei']

# Raw GLB is X-forward. The helmet tip is at Z=0.494995 and the lower
# edge of the generated stone fragment at -0.494995. Fit the *bronze*,
# not the false serrated edge of this fragment, to the six-metre rise.
SCALE = 6.87
ORIGIN = (-.055, .275, 8 - SCALE * .4949951171875)
REFERENCE = (SCALE, -90, (*ORIGIN[:2], 8 - SCALE * .989990234375))
DIRECTION = (.23, -1, .26)
BACKDROP = (.75, .71, .621, 1)
SUN = (.81, .79, -1)
DETAILS = (
    ("bronze", "岳飞扶鞍勒马", (-.25, -.16, 4.06), (-.162, -1, .086), 14.973),
    ("relief", "青石浮雕与还我河山题石", (7.051, 6.94, 2.236), (-.186, -1, .133), 12.01),
)

DETAIL_GROUPS = {
    "bronze": ("青铜", "台座"),
    "relief": ("青石", "浮雕", "题石"),
}

SCULPTURE = Path(__file__).with_name("park_yuefei_sculpture.npz")
PRECISION = 4095  # Integer units per metre. The highest point is exactly 8 m.


def _cut_cast(data):
    """Remove the invented steps, vegetation and slab below the cast hooves."""
    import bmesh

    def ramp(x, a, b):
        s = max(0, min(1, (x - a) / (b - a)))
        return s * s * (3 - 2 * s)

    def threshold(x, y):
        # Keep the extended forehoof. The back-left leg is drawn up and
        # must clear the stone; the back-right hoof lands on the bronze.
        hoof = ramp(-x, .17, .253) * (1 - ramp(y, .035, .11))
        rubble = ramp(y, .154, .187)
        return -.3295 - .039 * hoof + .053 * rubble

    bm = bmesh.new()
    try:
        bm.from_mesh(data)
        for v in bm.verts:
            v.co.z -= threshold(v.co.x, v.co.y)
        geometry = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geometry, plane_co=(0, 0, 0), plane_no=(0, 0, 1),
                               dist=.000002, clear_inner=True)
        for v in bm.verts:
            v.tag = False
        tip = max(bm.verts, key=lambda v: v.co.z)
        stack = [tip]
        tip.tag = True
        while stack:
            v = stack.pop()
            for e in v.link_edges:
                other = e.other_vert(v)
                if not other.tag:
                    other.tag = True
                    stack.append(other)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.tag], context='VERTS')
        edges = [e for e in bm.edges if e.is_boundary]
        caps = bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]
        bmesh.ops.triangulate(bm, faces=caps)
        for v in bm.verts:
            v.co.z += threshold(v.co.x, v.co.y)
            v.co = v.co * SCALE + Vector(ORIGIN)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00042)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(data)
    finally:
        bm.free()
    data.update()


def _cast_arrays(obj, budget):
    reduction = obj.modifiers.new("保留衣褶与甲片棱线", 'DECIMATE')
    reduction.ratio = min(1., budget / len(obj.data.polygons))
    reduction.use_collapse_triangulate = True
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    try:
        points = np.empty(3 * len(mesh.vertices), np.float32)
        indices = np.empty(3 * len(mesh.loop_triangles), np.int32)
        mesh.vertices.foreach_get('co', points)
        mesh.loop_triangles.foreach_get('vertices', indices)
        points = points.reshape((-1, 3))
        points[:, 2] += 8 - points[:, 2].max()
        coords = np.rint(points * PRECISION)
        if np.abs(coords).max() > 32767 or indices.max() >= 65536:
            raise ValueError('The bronze no longer fits its local frame')
        return coords.astype('<i2'), indices.reshape((-1, 3)).astype('<u2')
    finally:
        evaluated.to_mesh_clear()
        obj.modifiers.remove(reduction)


def rebuild_sculpture(source=None, destination=SCULPTURE):
    """Optional one-time rebuild from the unedited Tripo HD GLB in an empty scene.

    The ordinary build reads only these four numeric arrays and never imports
    the background, materials, cameras or object names of the reference GLB.
    """
    if bpy.context.scene.objects:
        raise ValueError('Rebuild the cast in an empty scene')
    if source is None:
        source = SCULPTURE.parents[2] / 'output/architecture/park_yuefei-multiview.glb'
    bpy.ops.import_scene.gltf(filepath=str(source), import_pack_images=True)
    bpy.context.view_layer.update()
    try:
        [obj] = [o for o in bpy.context.scene.objects if o.type == 'MESH']
        if len(obj.data.polygons) != 373760:
            raise ValueError('Expected the registered three-photo Tripo scan')
        obj.data.transform(Matrix.Rotation(radians(-90), 4, 'Z') @ obj.matrix_world)
        obj.matrix_world = Matrix.Identity(4)
        _cut_cast(obj.data)
        points, faces = _cast_arrays(obj, 103000)
        web_points, web_faces = _cast_arrays(obj, 6170)
        np.savez_compressed(destination, points=points, faces=faces, web_points=web_points, web_faces=web_faces)
    finally:
        for obj in list(bpy.context.scene.objects):
            bpy.data.objects.remove(obj, do_unlink=True)


def cast(site, web):
    with np.load(SCULPTURE, allow_pickle=False) as data:
        key = 'web_' if web else ''
        points = data[key + 'points'].astype(np.float64) / PRECISION
        faces = data[key + 'faces']
    bronze = site.part("青铜 · 人马合铸", "ink")
    bronze.smooth_angle = 55
    bronze.local_frame = 'micro'
    bronze.solid(points.tolist(), faces.tolist())
    if not web:
        emboss(site,points,faces)

def emboss(site, points, faces):
    """Follow the actual front surface with the helm boss, dragon and vambrace."""
    from mathutils.bvhtree import BVHTree

    skin = BVHTree.FromPolygons(points, faces, all_triangles=True)
    raised = site.part("青铜 · 盔额与胸甲纹", "ink")

    def trace(coords, radius=.011):
        # Hit the front surface of the fitted mesh, including folds in the cast.
        strand = []
        for start,end in zip(coords,coords[1:]):
            a, b = Vector(start), Vector(end)
            steps = max(1, round((b-a).length / .035))
            for i in range(0 if not strand else 1, steps+1):
                x,z = a.lerp(b,i/steps)
                hit,normal,_,_ = skin.ray_cast((x,-3,z),(0,1,0),6)
                if hit is None or (strand and abs(hit.y-strand[-1].y) > .141):
                    if len(strand) > 1:
                        strip(raised, strand, radius)
                    strand = []
                if hit is not None:
                    strand.append(hit + normal*(.32*radius))
        if len(strand) > 1:
            strip(raised,strand,radius)

    def arc(cx,cz,rx,rz,start,end,n=16,width=.01):
        trace([(cx+rx*cos(start+(end-start)*k/n), cz+rz*sin(start+(end-start)*k/n))
               for k in range(n+1)],width)

    for r in (.058, .082):
        arc(.391,7.527,r,r,0,2*pi,13,.009)
    for side in (-1,1):
        for z in (7.51,7.556,7.602):
            trace([(.391+side*.082,z),(.391+side*.171,z+.036),(.391+side*.227,z-.012)],.009)
        # Flaring, ridged cheek guards on the two sides of the helmet.
        for j in range(3):
            z = 7.32-j*.082
            trace([(.391+side*.339,z),(.391+side*.411,z+.076),(.391+side*.46,z+.083)],.008)
    # Woven border and a small embossed dragon in a cloud roundel.
    cx,cz = .467, 6.104
    for i in range(10):
        a = i*pi/5
        x,z = cx+.444*cos(a), cz+.454*sin(a)
        trace([(x+(.098-.0046*j)*cos(a+j*.46), z+(.089-.0041*j)*sin(a+j*.46))
               for j in range(16)],.012)
    for r in (.373,.398):
        arc(cx,cz,r,r*1.016,-.68,3.77,36,.012)
    for k in (-.019,.019):
        trace([(cx+x,cz+z+k) for (x,z) in [
            (-.298,.126),(-.225,.162),(-.114,.131),(-.16,.221),
            (-.093,.158),(.054,.099),(.139,.014),(.195,.016),(.254,.075),
            (.28,.015),(.18,-.086),(.059,-.033),(-.087,.015),(-.198,-.007),
            (-.246,-.102),(-.176,-.19),(-.013,-.163),(.116,-.23),(.033,-.277),
        ]], .012)
    arc(cx-.171,cz+.119,.023,.017,0,2*pi,8)
    for x,z in ((-.124,.075),(.145,-.032),(-.092,-.174)):
        trace([(cx+x,cz+z),(cx+x-.042,cz+z-.069),(cx+x-.125,cz+z-.029)],.016)
    # Horizontal lacing and the raised central weave of the shoulder guard.
    for j in range(5):
        z = 5.281+j*.058
        trace([(-.954,z+.034),(-.908,z+.019),(-.785,z-.008)],.015)
    for j in range(2):
        trace([(-.631+.035*j-.036*k+.032*sin(k*1.46+j*pi),
                6.535-.061*k+.031*cos(k*1.46+j*pi)) for k in range(10)],.017)


def pedestal(site, web):
    """A rough stepped grey-granite spur drops toward the outstretched foreleg."""
    rock = site.part("台座 · 三层花岗岩", "qcSlate")
    # Three courses share an almost planar face beneath the two bronze characters.
    contour = [
        (-3.44, -.74), (-2.48, -1.31), (-1.16, -1.94), (1.71, -1.94),
        (2.37, -1.54), (2.68, -.66), (2.61, .67), (2.22, 1.42),
        (1.54, 1.83), (.67, 1.94), (-1.06, 1.83), (-2.5, 1.28), (-3.45, .53),
    ]
    courses = [(0, 1.05, 1.02), (.523, 1.019, 1.006), (1.367, 1, 1),
               (1.88, .962, .977), (2, .885, .964)]
    rings = []
    for z, factor, depth in courses:
        row = []
        for i, (x, y) in enumerate(contour):
            spur = max(0, -x - 1.25) / 2.2
            u = x * factor + spur * (.74 * z - .996 + .145 * sin(3.83 * z + i))
            v = y * depth + spur * .137 * sin(i + z)
            height = z * (1 - .114 * spur ** 2)
            row.append((u, v, height))
        rings.append(row)
    loft(rock, rings)
    if not web:
        rock.bevel = (.024, 1)
    # The two plinths meet on a narrow lip of bronze. The hoof descends
    # from the higher body of the casting onto the end of the leading tongue.
    support = site.part("青铜 · 蹄下底盘", "ink")
    outline = [
        (-2.53, -.23), (-2.25, -.89), (-1.65, -1.35), (-.65, -1.70),
        (.4, -1.784), (1.4, -1.72), (1.96, -1.34), (2.06, -.55),
        (1.97, .64), (1.59, 1.37), (.72, 1.64), (-.64, 1.56),
        (-1.68, 1.15), (-2.34, .46),
    ]
    def cap(x, y):
        return 2.39 - .222 * max(0, -.88 - x) + .009 * cos(x + 2 * y)

    upper = [(x, y, cap(x, y)) for x, y in outline]
    lower = [(x * 1.02, y * 1.015, 1.889 - .115 * max(0, -x-1.1)) for x, y in outline]
    # The worn top surface slopes to the hoof, so use a fan at the crown.
    n = len(upper)
    faces = [tuple(reversed(range(n)))]
    for i in range(n):
        j = (i+1) % n
        faces.extend([(i,j,n+j,n+i),(n+i,n+j,2*n)])
    support.solid(lower + upper + [(-.75, 0, 2.383)], faces)

    letters = site.part("台座 · 鎏金题名", "bronze")
    letters.local_frame = "micro"
    raised_inscription(letters, CAST_TEXT, 0, -1.967, .956, .994, .000657, .036,
                       center_x=.391, face_only=web)
    if web:
        return
    seam = site.part("台座 · 斧凿石缝", "shadow")
    for row in rings[1:3]:
        for a, b in zip(row, row[1:] + row[:1]):
            seam.beam(a, b, .014)
    for a,b in [((-.527,-1.949,.525),(-.516,-1.94,1.364)), ((1.359,-1.949,.525),(1.343,-1.94,1.364)),
                ((-1.09,-1.94,1.366),(-1.08,-1.901,1.866)), ((.188,-1.94,1.366),(.223,-1.9,1.862))]:
        seam.beam(a, b, .011)
    string = site.part("台座 · 浅色石英脉", "cityShade")
    streak = [(-.37,-1.882,1.97),(-.22,-1.903,1.83),(.04,-1.917,1.79),(.26,-1.923,1.73),
              (.42,-1.93,1.58),(.69,-1.94,1.51),(.94,-1.949,1.36),(1.21,-1.963,1.236),
              (1.49,-1.967,1.138),(1.64,-1.978,.991)]
    for i, (a,b) in enumerate(zip(streak, streak[1:])):
        string.beam(a, b, (.041 - .003*i) + .005*sin(i), .033)


def hedge(site, path, depth, height, web):
    """A clipped planting ribbon in the outline of the beds, tied to the ground."""
    closed = path[0] == path[-1]
    label = "花池 · 修剪灌木" if closed else "青石 · 墙下修剪灌木"
    leaf = site.part(label, "pineNeedles")
    leaf.smooth_angle = 74
    steps = 2 if web else 6
    points = []
    for (ax,ay),(bx,by) in zip(path,path[1:]):
        length = max(1, round(((bx-ax)**2 + (by-ay)**2)**.5 * steps / 2))
        for j in range(length):
            f = j / length
            points.append((ax+(bx-ax)*f, ay+(by-ay)*f))
    if not closed:
        points.append(path[-1])
    base = .101 if closed else 0
    rings = []
    for i, (x,y) in enumerate(points):
        p = points[i-1 if closed or i else 0]
        q = points[(i+1) % len(points) if closed else min(len(points)-1,i+1)]
        side = Vector((q[1]-p[1], p[0]-q[0], 0)).normalized()
        lift = height * (1 + .084*sin(2.41*i) + .051*cos(x*1.27))
        width = depth * (1 + .127*sin(1.82*i))
        profile = [(-.42,.08),(-.54,.83),(0,1.03),(.51,.86),(.42,.08)] if web else [
            (-.35,.07),(-.5,.42),(-.518,.76),(-.39,.91),(-.172,.996),(.146,1.023),
            (.38,.941),(.496,.734),(.513,.49),(.354,.07)]
        rings.append([(x+u*width*side.x, y+u*width*side.y, base if h < .09 else h*lift+.016)
                      for u,h in profile])
    if closed:
        rings.append(rings[0])
    loft(leaf, rings, cap=not closed)


def planting(site, web):
    # The reverse aerial shows a clipped corner and a short rebate in the rear edge.
    rim = [(-6.34,-2.41),(-5.77,-3.81),(-4.29,-4.67),(5.83,-4.67),(5.83,4.36),
           (-2.28,4.36),(-2.28,3.76),(-5.06,3.76),(-6.34,1.73)]
    curb = site.part("花池 · 低石缘", "granite")
    curb.prism(rim, 0, .115)
    earth = site.part("花池 · 土床", "shadow")
    earth.prism([(.977*x,.969*y) for x,y in rim], .114, .148)
    centre = [(.891*x,.849*y) for x,y in rim]
    # The shrub crown is wider than the short rebate in the stone. Ease
    # the hedge across it so the two inside flanks do not cross.
    centre[5] = (-1.19, centre[5][1])
    centre[6] = (-2.24, centre[6][1])
    hedge(site, centre + centre[:1], .933, .697, web)
    if web:
        low = site.part("花池 · 低矮花木", "glaze")
        for i in range(10):
            x = -4.12 + .932*i
            circular_top = [(x+.658*cos(j*pi/3), -2.996+.588*sin(j*pi/3),.131+.014*sin(i+j)) for j in range(6)]
            low.solid(circular_top+[(x,-3.02,.478+.093*sin(i))], [(j,(j+1)%6,6) for j in range(6)])
        return
    bed = site.part("花池 · 低矮花木", "glaze")
    for i in range(64):
        a = 2*pi*i / 64
        x, y = 4.56*cos(a) - .19, 3.08*sin(a)
        h = .289 + .089*cos(i*1.723)
        r = .439 + .087*sin(i*.819)
        rings = []
        for radius, top in ((.88,.124), (1,.13+h*.55), (.58,.149+h)):
            rings.append([(x + r*radius*cos(j*pi/3+a), y+r*radius*sin(j*pi/3+a),
                           top+.021*sin(i+3.2*j)) for j in range(6)])
        loft(bed, rings)


# Arc length is measured along the inscribed face. The ends turn toward the
# forecourt; positive depth stands proud of the stone, toward the viewer.
RADIUS = 20.8
CREST = [
    (-12.8, 2.87), (-12.42, 3.16), (-11.91, 3.23), (-11.63, 3.65), (-10.84, 3.57),
    (-10.62, 4.07), (-9.59, 4.13), (-9.44, 3.87), (-8.57, 3.94), (-7.64, 3.83),
    (-6.51, 4.01), (-5.16, 3.92), (-3.77, 4.15), (-2.38, 4.19), (-1.94, 3.97),
    (-1.69, 4.25), (-.86, 4.34), (.54, 4.66), (1.87, 4.72), (2.41, 4.54),
    (3.55, 4.18), (4.64, 4.27), (5.81, 3.97), (6.41, 4.02), (7.72, 3.79),
    (9.05, 3.97), (10.42, 3.83), (11.94, 3.63), (12.48, 3.12), (12.8, 2.45)
]


def panel(s, z, depth=0):
    a = s / RADIUS
    return ((RADIUS - depth) * sin(a), 10.18 - RADIUS + (RADIUS - depth) * cos(a), z)


def strip(part, points, width, sides=5):
    """A narrow cast line, swept across a relief or over the breastplate."""
    vectors = [Vector(p) for p in points]
    rings = []
    for i, point in enumerate(vectors):
        tangent = (vectors[min(i+1, len(vectors)-1)] - vectors[max(i-1, 0)]).normalized()
        right = tangent.cross(Vector((0, -1, 0))).normalized()
        if right.length < .01:
            right = Vector((1, 0, 0))
        up = tangent.cross(right)
        r = width * (.54 if i in (0, len(points)-1) else 1)
        rings.append([point + r*(right*cos(2*pi*j/sides)+up*sin(2*pi*j/sides))
                      for j in range(sides)])
    loft(part, rings)


def carving(part, outline, height, base=-.042):
    """Extrude a carved profile along the changing normal of the screen."""
    n = len(outline)
    area = sum(x*v-z*u for (x,z),(u,v) in zip(outline,outline[1:]+outline[:1]))
    loop = outline if area > 0 else outline[::-1]
    vertices = [panel(x, z, d) for d in (base, height) for x, z in loop]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    part.solid(vertices, faces)


def wall(site, web):
    blocks = site.part("青石 · 弧形浮雕墙", "qcSlate")
    rings = []
    for i,(s,h) in enumerate(CREST):
        thickness = .679 + .061*sin(i*.95)
        crown = -.132 - .07*sin(i*3.97)
        profile = [
            (-.029,0),(-thickness,0),(-thickness,h-.053),(-.49,h+.044*sin(2*i)),
            (crown,h),(0,h-.215-.085*sin(1.37*i)),(0,.418)
        ]
        rings.append([panel(s,z,d) for d,z in profile])
    loft(blocks, rings)
    if not web:
        cuts = site.part("青石 · 石材接缝", "shadow")
        for z in (.844, 1.717, 2.64, 3.483):
            s_list = [s for s,h in CREST if h>z+.23]
            strip(cuts, [panel(s,z,.002) for s in s_list], .006, 4)
        for i,(s,h) in enumerate(CREST[1:-1]):
            if -8.96 < s < -1.6:
                continue
            j = i%4
            strip(cuts,[panel(s,j*.844,.002), panel(s, min(h-.27,(j+1)*.844),.002)],.005,4)
    hedge(site, [panel(s,0,.68)[:2] for s in range(-12,13)], 1.01, 1.033, web)
    poem(site, web)
    motto(site, web)


def poem(site, web):
    polished = site.part("青石 · 长卷墨刻", "ink")
    for j in range(8):
        left = -8.91 + .908*j
        carving(polished, [(left,1.086),(left+.905,1.086),(left+.905,3.637),(left,3.637)], .044)
    patina = site.part("青石 · 词迹铜绿", "patina")
    # Visible columns in the photograph read down, then right to left.
    # Use the 93-character classical text in WenKai. This is typesetting,
    # not a reproduction of the original hand. Shorter columns vary in pitch.
    count = (7, 6, 6, 7, 6, 7, 5, 7, 6, 7, 6, 7, 6, 7, 3)
    if sum(count) != len(POEM):
        raise ValueError('Inscription text does not fit the stone')
    offset = 0
    for i, n in enumerate(count):
        text = POEM[offset:offset+n]
        offset += n
        pitch = 2.331 / max(6,n)
        s = -1.936 - .472*i
        top = 3.366 - .016*sin(2.3*i)
        if web:
            for j in range(n):
                x = s+.033*sin(2*j+i)
                z = top-j*pitch
                stroke = [(-.068,-.104),(.069,-.04),(.017,.124),(-.074,.056)]
                patina.solid([panel(x+u+.034*sin(i+j+k),z+h,.054)
                              for k,(u,h) in enumerate(stroke)],[(0,1,2,3)])
        else:
            glyph = Part("词迹", "patina")
            # The 44 mm stone faces are chords of the wall. Inlay each stroke
            # from 41 to 53 mm so it enters the stone even at the panel edges.
            raised_inscription(glyph,text,0,0,0,pitch,.000277,.006,vertical=True)
            h = top-(n-1)*pitch/2
            patina.solid([panel(s+x,h+z,.047-y) for x,y,z in glyph.vertices], glyph.faces)


def motto(site, web):
    # Detached inscription stone in front of the right-hand end of the relief.
    rock = site.part("题石 · 花岗岩", "shadow")
    x, y, angle = 10.379, 5.64, -.394
    def point(u,v,z):
        return (x+u*cos(angle)-v*sin(angle), y+u*sin(angle)+v*cos(angle), z)
    rim = [(-1.76,-.65),(1.49,-.65),(1.906,-.47),(1.975,.121),(1.673,.634),
           (.35,.78),(-.38,.661),(-1.86,.46),(-2.073,-.147)]
    rings = []
    for k,(width,d,z) in enumerate([(1.016,1,0), (1.012,1,.637),(.985,1,1.565),(.841,.586,1.969)]):
        ring = []
        for i,(u,v) in enumerate(rim):
            top = z if k < 3 else z+.132*sin(i+1.73)-.124*cos(i*1.73)
            ring.append(point(u*width,v*d,top))
        rings.append(ring)
    loft(rock,rings)
    if not web:
        rock.bevel = (.026,1)
    text = site.part("题石 · 朱书", "qcRed")
    text.local_frame = "micro"
    glyph = Part("题记", "qcRed")
    raised_inscription(glyph, ROCK_TEXT, 0, -.657, 1.186, .711, .000627, .021, face_only=web)
    text.solid([point(*v) for v in glyph.vertices], glyph.faces)


# Low-relief groups follow the field photograph: two riders on the higher
# bank, a descending line of cavalry, lances, trailing pennants and masonry.
RANKS = (
    (-10.48, 2.049, .97, -1), (-.453, 2.025, .865, -1), (1.33, 2.777, .897, 1),
    (2.41, 1.985, .918, 1), (4.324, 2.316, .936, 1), (6.187, 2.092, 1.037, 1),
    (8.352, 2.085, .908, 1), (10.29, 1.948, .988, 1),
)


def relief(site, web):
    cut = site.part("浮雕 · 奔马与军士", "deck")
    helmet = site.part("浮雕 · 盔甲旌旗", "wtStone")
    if not web:
        cut.bevel = (.018, 1)
    for i, (s, z, scale, sign) in enumerate(RANKS):
        rider(cut, helmet, i, s, z, scale, sign, web)
    for s, z, size in [(-11.426,2.47,.89),(1.29,3.276,.934),(3.531,2.96,1.12),(8.03,2.729,.704)]:
        # Banner and a notched flying edge, attached to the lance.
        pole = [(-.358,-.361),(.073,.692),(.105,.69),(-.311,-.362)]
        flag = [(.063,.61),(.421,.709),(.767,.581),(1.315,.632),(1.063,.472),(1.322,.391),
                (.883,.323),(.416,.447),(.189,.332)]
        for outline in (pole,flag):
            carving(cut,[(s+x*size,z+y*size) for x,y in outline],.113)
    if not web:
        # The gate is partly lost beneath the banner and the leading rider.
        for i in range(7):
            s = -.103 + .272*i
            carving(cut, [(s,3.89),(s+.253,3.89),(s+.253,4.24),(s+.157,4.24),
                          (s+.157,4.365),(s,4.365)],.079)
        for i in range(12):
            u = -12.02 + i*1.99
            if -9 < u < -1.62:
                continue
            # The ground strokes are carved from the wall. Return the back
            # of every section into the stone even where no hoof crosses it.
            trail = []
            for j in range(12):
                z = 1.412+.088*sin(i+j*.624)
                r = .043 * (.54 if j in (0, 11) else 1.)
                profile = [(-.029,-.56),(-.029,.56),(.064,1),(.087+r,0),(.064,-1)]
                trail.append([panel(u+j*.123, z+t*r, d) for d,t in profile])
            loft(cut, trail)


def rider(cut, detail, i, s, z, scale, sign, web):
    lift = .167*sin(2.48*i)
    lean = .137*cos(1.82*i) - .054
    stance = .158*sin(1.4*i)
    depth = .162 + .06*(i % 2)

    def to_wall(u, v):
        return s+sign*scale*(u+lean*max(v-.24, 0)), z+v*scale

    def plate(part, outline, d, start=-.012):
        carving(part, [to_wall(u, v) for u,v in outline],d,start)

    # The silhouette includes the four legs, bent at different points of the stride.
    horse = [
        (-1.075,.12+lift),(-.936,.372+lift),(-.914,.521+lift),(-.812,.422+lift),
        (-.658,.43+lift),(-.436,.209),(-.212,.152),(-.174,.616),(-.102,.736),
        (-.152,.805),(-.136,.969),(-.034,1.083),(.077,.99),(.133,.812),
        (.054,.746),(.174,.526),(.203,.299),(.501,.233),(.64,.17),
        (.898,.21), (1.125,.065+stance),(.891,.116),(.702,.029),(.64,-.135),
        (.826,-.29),(.977+stance,-.355),(.99+stance,-.451),(.705,-.392),
        (.401,-.201),(.387,-.414),(.536,-.594+lift),(.496,-.642+lift),
        (.253,-.494),(.246,-.205),(-.183,-.23),(-.542,-.671+stance),(-.706,-.712+stance),
        (-.645,-.601+stance),(-.425,-.186),(-.73,-.112),(-1.007,-.347+lift),
        (-1.074,-.313+lift),(-.777,.013),(-.565,.015),(-.721,.221+lift),
        (-.958,.055+lift),
    ]
    plate(cut, horse, depth)
    if web:
        return

    def boss(cx, cz, a, b, rise, turn=0):
        # Low, rounded carving on the same blue stone. Keep the back
        # embedded in the wall and vary the relief at the shoulder and haunch.
        rings = []
        for r, f in [(1, -.029), (.924,.24), (.691,.715), (.26,.986)]:
            row = []
            for j in range(9):
                x, y = r*a*cos(2*pi*j/9), r*b*sin(2*pi*j/9)
                uv = to_wall(cx+x*cos(turn)-y*sin(turn),cz+x*sin(turn)+y*cos(turn))
                row.append(panel(*uv, depth+f*rise))
            # A left-facing rider mirrors the carving across the wall tangent.
            rings.append(row if sign > 0 else row[::-1])
        loft(cut,rings)

    boss(.056,.026,.537,.204,.089)
    boss(.398,.038,.254,.211,.117,.116)
    boss(-.339,.037,.205,.209,.123,.332)
    boss(-.573,.191+lift*.376,.327,.136,.129,-.577)
    boss(-.868,.246+lift,.203,.105,.133,.982)
    boss(.018,.46,.178,.254,.152,lean)
    boss(-.042,.825,.099,.126,.159)
    boss(-.023,.937,.165,.111,.159)
    boss(-.032,.985,.116,.114,.15)
    boss(.038,.156,.19,.087,.149,-.094)
    boss(.068,-.061,.063,.254,.158,-.171)
    # Follow the swinging hind leg, including on the longer strides.
    for x,h,slant in [(-.462,-.416+.47*stance,.934),(.607,-.226,-.611)]:
        boss(x,h,.121,.052,.026,slant)

    def outline(coords, width=.015, delta=.054):
        strip(detail,[panel(*to_wall(x,h),depth+delta) for x,h in coords],width,4)

    # Model different relief heights at the two haunches, neck and chamfron.
    plate(cut,[(-.856,.391+lift),(-.736,.349+lift),(-.362,.154),(-.459,-.056),
               (-.695,.184+lift),(-.916,.121+lift)],depth+.054,.084)
    boss(-.842,.29+lift,.025,.025,.147)
    outline([(-.902,.379+lift),(-.817,.199+lift),(-.645,.158),(-.229,.443)],.012,.073)
    plate(cut,[(-.372,.231),(.274,.274),(.287,-.079),(-.031,-.134),(-.267,-.079)],
          depth+.071,.066)
    plate(cut,[(-.216,.535),(-.119,.736),(.109,.721),(.233,.37),(.349,.187),
               (-.225,.191)],depth+.136,.103)
    plate(cut,[(-.133,.936),(-.087,1.041),(-.031,1.132),(.036,1.054),(.129,.918),
               (.198,.813),(-.202,.834)],depth+.139,.134)
    plate(cut,[(-.112,.792),(-.113,.911),(-.024,.958),(.073,.866),(.065,.709),
               (-.053,.68)],depth+.115,.088)
    plate(cut,[(-.138,.285),(.057,.146),(-.083,-.292),(.037,-.414),(.166,-.343),
               (.067,-.27),(.196,.214)],depth+.133,.136)
    for j in range(5):
        h = .269+j*.065
        outline([(-.167,h),(.034,h-.021),(.18,h+.031)],.013,.147)
        x = -.217+j*.096
        outline([(x,.095),(x+.031,-.052)],.014,.077)
    # A few are raising the spear instead of holding it level.
    a = [.239,-.271,.33,.481,-.207,.411,.206,.11][i]
    # Set the width normal to the shaft. A fixed diagonal cut at the tail
    # would turn inside out when the spear is raised.
    z0, z1 = .478-a, .4575+.722*a
    unit = .021 / (1.441**2 + (z1-z0)**2)**.5
    dx, dz = (z0-z1)*unit, 1.441*unit
    plate(detail,[(-.801-dx,z0-dz),(-.801+dx,z0+dz),(.64+dx,z1+dz),(.64-dx,z1-dz)],
          depth+.178,.068)
    outline([(.099,.648),(.211,.469),(-.149,.427)],.057,.144)
    outline([(.262,.183),(.317,.052),(.568,.021)],.019,.062)
    outline([(.682,.127),(.868,.174),(1.063,.086+stance)],.012,.003)


def finish(site, web):
    parts = site.finish()
    if web:
        return parts
    # Existing scene pigments for the map. Preserve the warmer, dark oxidised
    # bronze of the monument in the editable study and in the exported GLB.
    cast_material = None
    for obj in parts:
        if "青铜 ·" not in obj.name:
            continue
        if cast_material is None:
            cast_material = obj.data.materials[0].copy()
            cast_material.name = "岳飞广场 · 古铜"
            cast_material.diffuse_color = (.099, .115, .09, 1)
            bsdf = cast_material.node_tree.nodes["Principled BSDF"]
            bsdf.inputs["Base Color"].default_value = cast_material.diffuse_color
            bsdf.inputs["Roughness"].default_value = .49
            bsdf.inputs["Metallic"].default_value = .44
            pigment_grain(cast_material, (2.7, 2.7, 2.1), .77)
        obj.data.materials[0] = cast_material
    return parts


def build(web=False):
    site = Assembly("岳飞广场")
    cast(site, web)
    pedestal(site, web)
    planting(site, web)
    wall(site, web)
    relief(site, web)
    return finish(site, web)
