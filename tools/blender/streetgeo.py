"""Street geometry for the three core districts (pure Python, stdlib only).

Turns raw OpenStreetMap ways (Overpass `out geom tags`) into a cleaned road
network and cuts it into street blocks. It runs unchanged in unit tests and
inside Blender, so it must not import bpy or third-party packages.

Every public function takes a per-area context:
    {"grid": <grid dict or None>, "handStreets": [...], "towers": [...], "obstacles": [...], "guards": [...]}
grid=None means every point is buildable land.

Sections:
    1. Constants, projection and the land grid
    2. Small vector helpers
    3. Road network cleaning      -> network()
    4. Planar graph and street blocks -> blocks()
    5. Context checks (grid, towers, guards) and rectangles
    6. Frontage lots                  -> frontage_lots()
    7. House kinds and heights        -> assign_kinds()
    8. Street furniture               -> facilities()
    9. One area end to end            -> layout()
"""

import base64
import math
from collections import defaultdict

# ---------------------------------------------------------------------------
# 1. Constants, projection and the land grid
# ---------------------------------------------------------------------------

# Projection, identical to src/01-core.js.
MPU = 13
O = (114.29694, 30.54694)
M_LON = 111320 * math.cos(math.radians(30.55))
M_LAT = 110900

CLASS_WIDTH = {"main": 3.3, "street": 2.4, "lane": 1.5, "walk": 1.8}

HIGHWAY_CLASS = {
    "primary": "main",
    "secondary": "main",
    "tertiary": "street",
    "residential": "lane",
    "unclassified": "lane",
    "living_street": "lane",
    "pedestrian": "walk",
}
CLASS_RANK = {"main": 3, "street": 2, "walk": 1, "lane": 0}

# Cleaning parameters (plan, Global Constraints).
DUAL_GAP = 2.5          # dual carriageways closer than this merge
DUAL_MIN = 0.3          # ...but points this close are the same road, not a twin
SNAP = 1.2              # junction snap radius
SIMPLIFY = 0.35         # Douglas-Peucker tolerance
HAND_GAP = 4.0          # OSM segments this close to a hand street ...
HAND_ANGLE = 20.0       # ... and this parallel are dropped
PARALLEL_ANGLE = 20.0   # parallel test for dual carriageways
LANE_MIN = 6.0          # shortest lane kept
RESAMPLE = 2.0          # densify roads before merging/clipping
CLIP_STEP = 0.5         # grid/guard sampling step along a road

# Block parameters.
BLOCK_MIN = 60.0
BLOCK_MAX = 900.0
SHORE_REACH = 2.5       # dangling road ends this close to the shore join it
SHORE_SIMPLIFY = 0.75   # simplification of the staircase land boundary
COLLINEAR_DEG = 3.0     # consecutive block edges straighter than this merge
COLLAPSE_DRIFT = 0.2    # ...as long as the merged edge stays this close to the road
MAX_PASSES = 60

# Grid flag bits (Task 4 capture).
LAND = 1
LANDMARK = 2
APPROACH = 4
STEEP = 8

EPS = 1e-9
NODE_EPS = 1e-5

_FLAG_CACHE = {}


def project(lon, lat):
    """Longitude/latitude to map units (x, z), matching the web map."""
    return ((lon - O[0]) * M_LON / MPU, -(lat - O[1]) * M_LAT / MPU)


def _grid_bytes(grid):
    flags = grid["flags"]
    data = _FLAG_CACHE.get(flags)
    if data is None:
        if len(_FLAG_CACHE) > 4:
            _FLAG_CACHE.clear()
        data = base64.b64decode(flags)
        _FLAG_CACHE[flags] = data
    return data


def grid_flags(grid, x, z):
    """Flag byte of the grid cell under (x, z).

    Cell (ix, iz) covers [x0 + ix*cell, x0 + (ix+1)*cell) x [z0 + iz*cell, ...),
    flags are row-major by z then x. Outside the grid is 0 (not land).
    grid=None means land everywhere.
    """
    if grid is None:
        return LAND
    cell = grid.get("cell", 1) or 1
    ix = math.floor((x - grid["x0"]) / cell)
    iz = math.floor((z - grid["z0"]) / cell)
    w, h = grid["w"], grid["h"]
    if ix < 0 or iz < 0 or ix >= w or iz >= h:
        return 0
    return _grid_bytes(grid)[iz * w + ix]


def classify(tags):
    """Road class for OSM tags, or None if the way is not a street we keep."""
    tags = tags or {}
    if tags.get("area") == "yes":
        return None
    return HIGHWAY_CLASS.get(tags.get("highway"))


# ---------------------------------------------------------------------------
# 2. Small vector helpers
# ---------------------------------------------------------------------------

def _dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _unit(a, b):
    d = _dist(a, b)
    if d < EPS:
        return (0.0, 0.0)
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def _closest(p, a, b):
    """Closest point to p on segment ab, and its parameter."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    ll = dx * dx + dz * dz
    if ll < EPS:
        return a, 0.0
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / ll
    t = min(1.0, max(0.0, t))
    return (a[0] + dx * t, a[1] + dz * t), t


def _seg_dist(p, a, b):
    return _dist(p, _closest(p, a, b)[0])


def _line_angle(u, v):
    """Angle in degrees between two undirected unit directions."""
    c = abs(u[0] * v[0] + u[1] * v[1])
    return math.degrees(math.acos(min(1.0, c)))


def _length(points):
    return sum(_dist(a, b) for a, b in zip(points, points[1:]))


def _key(p):
    return (round(p[0], 6), round(p[1], 6))


def _bbox(points, pad=0.0):
    xs = [p[0] for p in points]
    zs = [p[1] for p in points]
    return (min(xs) - pad, min(zs) - pad, max(xs) + pad, max(zs) + pad)


def _bbox_overlap(a, b):
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


def _shoelace(points):
    s = 0.0
    n = len(points)
    for i in range(n):
        x0, z0 = points[i]
        x1, z1 = points[(i + 1) % n]
        s += x0 * z1 - x1 * z0
    return s / 2


def _inside(p, ring):
    x, z = p
    hit = False
    n = len(ring)
    for i in range(n):
        x0, z0 = ring[i]
        x1, z1 = ring[(i + 1) % n]
        if (z0 > z) != (z1 > z):
            xc = x0 + (z - z0) * (x1 - x0) / (z1 - z0)
            if xc > x:
                hit = not hit
    return hit


def _dedupe(points):
    out = []
    for p in points:
        if not out or _dist(out[-1], p) > EPS:
            out.append(p)
    return out


def _simplify(points, tol, keep=()):
    """Douglas-Peucker; vertices whose key is in `keep` always survive."""
    n = len(points)
    if n < 3:
        return list(points)
    marks = [False] * n
    marks[0] = marks[-1] = True
    for i in range(1, n - 1):
        if _key(points[i]) in keep:
            marks[i] = True
    anchors = [i for i in range(n) if marks[i]]
    stack = list(zip(anchors, anchors[1:]))
    while stack:
        lo, hi = stack.pop()
        best, best_d = -1, tol
        a, b = points[lo], points[hi]
        for i in range(lo + 1, hi):
            d = _seg_dist(points[i], a, b)
            if d > best_d:
                best, best_d = i, d
        if best >= 0:
            marks[best] = True
            stack.append((lo, best))
            stack.append((best, hi))
    return [p for p, m in zip(points, marks) if m]


class _SegIndex:
    """Uniform-grid bucket index over segments."""

    def __init__(self, segs, cell=16.0):
        self.cell = cell
        self.buckets = defaultdict(list)
        for i, (a, b) in enumerate(segs):
            for k in self._cells(min(a[0], b[0]), min(a[1], b[1]),
                                 max(a[0], b[0]), max(a[1], b[1])):
                self.buckets[k].append(i)

    def _cells(self, x0, z0, x1, z1):
        c = self.cell
        for ix in range(math.floor(x0 / c), math.floor(x1 / c) + 1):
            for iz in range(math.floor(z0 / c), math.floor(z1 / c) + 1):
                yield (ix, iz)

    def near(self, x0, z0, x1, z1):
        found = set()
        for k in self._cells(x0, z0, x1, z1):
            found.update(self.buckets.get(k, ()))
        return found


# ---------------------------------------------------------------------------
# 3. Road network cleaning
# ---------------------------------------------------------------------------

def _hand_segments(context):
    out = []
    for h in context.get("handStreets") or []:
        a, b = tuple(h["a"]), tuple(h["b"])
        if _dist(a, b) > EPS:
            out.append((a, b))
    return out


def _runs(points, keep_seg):
    """Split a polyline into runs of consecutive kept segments."""
    runs, cur = [], []
    for i, kept in enumerate(keep_seg):
        if kept:
            if not cur:
                cur = [points[i]]
            cur.append(points[i + 1])
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return runs


def _drop_hand_duplicates(points, hand):
    if not hand:
        return [points]
    keep = []
    for a, b in zip(points, points[1:]):
        m, u = _mid(a, b), _unit(a, b)
        dup = any(_seg_dist(m, c, d) < HAND_GAP and _line_angle(u, _unit(c, d)) < HAND_ANGLE
                  for c, d in hand)
        keep.append(not dup)
    return _runs(points, keep)


def _resample(points, step):
    out = [points[0]]
    for a, b in zip(points, points[1:]):
        n = max(1, math.ceil(_dist(a, b) / step))
        for k in range(1, n + 1):
            out.append(_lerp(a, b, k / n) if k < n else b)
    return out


def _road_ok(context):
    grid = context.get("grid")
    guards = [(g["x"], g["z"], g["r"]) for g in context.get("guards") or []]
    if grid is None and not guards:
        return None

    def ok(x, z):
        if grid is not None:
            f = grid_flags(grid, x, z)
            if not f & LAND or f & LANDMARK:
                return False
        for gx, gz, r in guards:
            if (x - gx) ** 2 + (z - gz) ** 2 < r * r:
                return False
        return True

    return ok


def _boundary(inside, outside, ok, iters=20):
    for _ in range(iters):
        m = _mid(inside, outside)
        if ok(*m):
            inside = m
        else:
            outside = m
    return inside


def _clip(points, ok):
    """Keep only the parts of a polyline where ok(x, z) holds."""
    if ok is None:
        return [points]
    runs, cur = [], []
    prev = points[0]
    prev_in = ok(*prev)
    if prev_in:
        cur = [prev]
    for a, b in zip(points, points[1:]):
        n = max(1, math.ceil(_dist(a, b) / CLIP_STEP))
        for k in range(1, n + 1):
            p = _lerp(a, b, k / n) if k < n else b
            inside = ok(*p)
            if inside != prev_in:
                if prev_in:
                    cur.append(_boundary(prev, p, ok))
                    runs.append(cur)
                    cur = []
                else:
                    cur = [_boundary(p, prev, ok)]
            prev, prev_in = p, inside
        if prev_in:
            cur.append(b)
    if prev_in and cur:
        runs.append(cur)
    return [r for r in (_dedupe(r) for r in runs) if len(r) >= 2]


def _local_dir(points, k):
    a = points[max(0, k - 1)]
    b = points[min(len(points) - 1, k + 1)]
    return _unit(a, b)


def _matches(P, Q):
    """For each point of P, its twin-carriageway projection onto Q, or None."""
    sin_par = math.sin(math.radians(PARALLEL_ANGLE))
    segs = list(zip(Q, Q[1:]))
    dirs = [_unit(a, b) for a, b in segs]
    out = []
    for k, p in enumerate(P):
        d = _local_dir(P, k)
        best = None
        for s, (a, b) in enumerate(segs):
            q, _ = _closest(p, a, b)
            dist = _dist(p, q)
            if not DUAL_MIN < dist < DUAL_GAP:
                continue
            if abs(_cross(d, dirs[s])) > sin_par:
                continue
            off = ((q[0] - p[0]) / dist, (q[1] - p[1]) / dist)
            if abs(off[0] * d[0] + off[1] * d[1]) > sin_par:
                continue
            if best is None or dist < best[0]:
                best = (dist, q, s)
        out.append(None if best is None else (best[1], best[2]))
    return out


def _find_dual_pair(lines):
    by_name = defaultdict(list)
    for i, L in enumerate(lines):
        if L is not None and L["name"]:
            by_name[L["name"]].append(i)
    fallback = None
    for idx in by_name.values():
        boxes = {i: _bbox(lines[i]["points"], DUAL_GAP) for i in idx}
        for i in idx:
            for j in idx:
                if i == j or not _bbox_overlap(boxes[i], boxes[j]):
                    continue
                A, B = lines[i], lines[j]
                hits = sum(1 for h in _matches(B["points"], A["points"]) if h)
                if hits < 2:
                    continue
                if any(B["fixed"]) and not any(A["fixed"]):
                    fallback = fallback or (i, j)
                    continue
                return (i, j)
    return fallback


def _merge_dual(lines):
    """Merge same-name parallel carriageways onto their centreline."""
    for L in lines:
        L["fixed"] = [False] * len(L["points"])
    for _ in range(10 * len(lines) + 10):
        pair = _find_dual_pair(lines)
        if pair is None:
            break
        i, j = pair
        A, B = lines[i], lines[j]
        a_hits = _matches(A["points"], B["points"])
        b_hits = _matches(B["points"], A["points"])
        a_fixed = A["fixed"]
        moved = {}

        new_pts, new_fix = [], []
        for p, f, h in zip(A["points"], a_fixed, a_hits):
            seg_fixed = h is not None and B["fixed"][h[1]] and B["fixed"][h[1] + 1]
            if h is not None and not f and not seg_fixed:
                m = _mid(p, h[0])
                moved[_key(p)] = m
                new_pts.append(m)
                new_fix.append(True)
            else:
                new_pts.append(p)
                new_fix.append(f or h is not None)

        runs, cur, cur_fix, last = [], [], [], None
        for k, (r, f, h) in enumerate(zip(B["points"], B["fixed"], b_hits)):
            if h is not None:
                q, s = h
                target = q if (a_fixed[s] and a_fixed[s + 1]) else _mid(r, q)
                moved[_key(r)] = target
                if cur:
                    cur.append(target)
                    cur_fix.append(True)
                    runs.append((cur, cur_fix))
                    cur, cur_fix = [], []
                last = target
            else:
                if not cur and k > 0 and b_hits[k - 1] is not None:
                    cur, cur_fix = [last], [True]
                cur.append(r)
                cur_fix.append(f)
        if len(cur) >= 2:
            runs.append((cur, cur_fix))

        if CLASS_RANK[B["cls"]] > CLASS_RANK[A["cls"]]:
            A["cls"] = B["cls"]
        A["points"], A["fixed"] = new_pts, new_fix
        lines[j] = None
        for pts, fix in runs:
            if len(pts) >= 2:
                lines.append({"cls": B["cls"], "name": B["name"], "points": pts, "fixed": fix})
        for L in lines:
            if L is not None and L is not A:
                L["points"] = [moved.get(_key(p), p) for p in L["points"]]
    out = []
    for L in lines:
        if L is None:
            continue
        pts = _dedupe(L["points"])
        if len(pts) >= 2:
            out.append({"cls": L["cls"], "name": L["name"], "points": pts,
                        "cut": L.get("cut", (False, False))})
    return out


def _snap_junctions(lines):
    """Snap nearby endpoints together, then onto nearby roads."""
    ends = [(li, e) for li in range(len(lines)) for e in (0, -1)]
    pts = [lines[li]["points"][e] for li, e in ends]
    parent = list(range(len(ends)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    buckets = defaultdict(list)
    for i, p in enumerate(pts):
        buckets[(math.floor(p[0] / SNAP), math.floor(p[1] / SNAP))].append(i)
    for i, p in enumerate(pts):
        cx, cz = math.floor(p[0] / SNAP), math.floor(p[1] / SNAP)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for j in buckets.get((cx + dx, cz + dz), ()):
                    if j > i and _dist(p, pts[j]) < SNAP:
                        parent[find(i)] = find(j)
    groups = defaultdict(list)
    for i in range(len(ends)):
        groups[find(i)].append(i)
    for members in groups.values():
        if len(members) < 2:
            continue
        cx = sum(pts[i][0] for i in members) / len(members)
        cz = sum(pts[i][1] for i in members) / len(members)
        for i in members:
            li, e = ends[i]
            lines[li]["points"][e] = (cx, cz)

    # Endpoint onto the body of another road (T junctions).
    at = defaultdict(list)
    for li, L in enumerate(lines):
        for e in (0, -1):
            at[_key(L["points"][e])].append((li, e))
    for members in at.values():
        li0, e0 = members[0]
        c = lines[li0]["points"][e0]
        own = {li for li, _ in members}
        best, joined = None, False
        for s, L in enumerate(lines):
            if s in own:
                continue
            box = _bbox(L["points"], SNAP)
            if not (box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3]):
                continue
            for k, (a, b) in enumerate(zip(L["points"], L["points"][1:])):
                q, t = _closest(c, a, b)
                d = _dist(c, q)
                if d < 1e-6:
                    joined = True
                    break
                if d < SNAP and (best is None or d < best[0]):
                    best = (d, s, k, q, t)
            if joined:
                break
        if joined or best is None:
            continue
        _, s, k, q, t = best
        pts_s = lines[s]["points"]
        if _dist(q, pts_s[k]) < 1e-6:
            q = pts_s[k]
        elif _dist(q, pts_s[k + 1]) < 1e-6:
            q = pts_s[k + 1]
        else:
            pts_s.insert(k + 1, q)
        for li, e in members:
            lines[li]["points"][e] = q
    for L in lines:
        L["points"] = _dedupe(L["points"])
    return [L for L in lines if len(L["points"]) >= 2]


def _snap_to_hand(lines, hand):
    """Move OSM ends near a hand street onto it (SNAP, or HAND_GAP for cut ends)."""
    if not hand:
        return
    at = defaultdict(list)
    for li, L in enumerate(lines):
        for e in (0, -1):
            at[_key(L["points"][e])].append((li, e))
    for members in at.values():
        li0, e0 = members[0]
        c = lines[li0]["points"][e0]
        cut = any(lines[li]["cut"][0 if e == 0 else 1] for li, e in members)
        reach = HAND_GAP if cut else SNAP
        best = None
        for a, b in hand:
            q, _ = _closest(c, a, b)
            d = _dist(c, q)
            if d < reach and (best is None or d < best[0]):
                best = (d, q)
        if best is None or best[0] < 1e-9:
            continue
        for li, e in members:
            lines[li]["points"][e] = best[1]
    for L in lines:
        L["points"] = _dedupe(L["points"])
    lines[:] = [L for L in lines if len(L["points"]) >= 2]


def _on_any(p, lines, skip, tol=1e-3):
    for i, L in enumerate(lines):
        if i in skip:
            continue
        box = _bbox(L["points"], tol)
        if not (box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]):
            continue
        for a, b in zip(L["points"], L["points"][1:]):
            if _seg_dist(p, a, b) < tol:
                return True
    return False


def _filter_lanes(lines, hand=()):
    """Join lane pieces end to end, then keep lanes tied to higher roads at both ends."""
    joined = True
    while joined:
        joined = False
        at = defaultdict(list)
        for li, L in enumerate(lines):
            for e in (0, -1):
                at[_key(L["points"][e])].append((li, e))
        for members in at.values():
            if len(members) != 2:
                continue
            (i, ei), (j, ej) = members
            if i == j or lines[i]["cls"] != "lane" or lines[j]["cls"] != "lane":
                continue
            p = lines[i]["points"][ei]
            if _on_any(p, lines, {i, j}):
                continue
            a = lines[i]["points"] if ei == -1 else lines[i]["points"][::-1]
            b = lines[j]["points"] if ej == 0 else lines[j]["points"][::-1]
            lines[i]["points"] = a + b[1:]
            del lines[j]
            joined = True
            break
    higher_lines = [L for L in lines if L["cls"] != "lane"]
    higher_lines += [{"points": [a, b]} for a, b in hand]
    out = []
    for L in lines:
        if L["cls"] != "lane":
            out.append(L)
            continue
        pts = L["points"]
        if _length(pts) < LANE_MIN:
            continue
        if _on_any(pts[0], higher_lines, set()) and _on_any(pts[-1], higher_lines, set()):
            out.append(L)
    return out


def network(elements, context):
    """Clean OSM ways into routes [{"cls": str, "points": [(x, z), ...]}]."""
    context = context or {}
    hand = _hand_segments(context)
    ok = _road_ok(context)
    lines = []
    for el in elements:
        if el.get("type") != "way":
            continue
        tags = el.get("tags") or {}
        cls = classify(tags)
        if cls is None:
            continue
        pts = _dedupe([project(g["lon"], g["lat"]) for g in el.get("geometry") or [] if g])
        if len(pts) < 2:
            continue
        name = tags.get("name") or ""
        for run in _drop_hand_duplicates(pts, hand):
            # Ends created by dropping a hand-street duplicate reach farther.
            cut = (_dist(run[0], pts[0]) > EPS, _dist(run[-1], pts[-1]) > EPS)
            for piece in _clip(_resample(run, RESAMPLE), ok):
                lines.append({"cls": cls, "name": name, "points": piece,
                              "cut": (cut[0] and piece[0] == run[0],
                                      cut[1] and piece[-1] == run[-1])})
    lines = _merge_dual(lines)
    lines = _snap_junctions(lines)
    _snap_to_hand(lines, hand)
    lines = _filter_lanes(lines, hand)
    keep = set()
    for L in lines:
        keep.add(_key(L["points"][0]))
        keep.add(_key(L["points"][-1]))
    routes = []
    for L in lines:
        pts = _simplify(L["points"], SIMPLIFY, keep)
        if len(pts) >= 2 and _length(pts) > 1e-6:
            routes.append({"cls": L["cls"], "points": [tuple(p) for p in pts]})
    return routes


# ---------------------------------------------------------------------------
# 4. Planar graph and street blocks
# ---------------------------------------------------------------------------

def _edge_priority(cls, width):
    return (cls != "shore", width)


class _Graph:
    def __init__(self):
        self.nodes = []
        self.lookup = {}
        self.adj = defaultdict(set)
        self.edges = {}

    def node(self, p):
        kx, kz = round(p[0] / NODE_EPS), round(p[1] / NODE_EPS)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                n = self.lookup.get((kx + dx, kz + dz))
                if n is not None and _dist(self.nodes[n], p) < 2 * NODE_EPS:
                    return n
        n = len(self.nodes)
        self.nodes.append((p[0], p[1]))
        self.lookup[(kx, kz)] = n
        return n

    def add_edge(self, u, v, cls, width):
        if u == v:
            return
        k = (min(u, v), max(u, v))
        old = self.edges.get(k)
        if old is None or _edge_priority(cls, width) > _edge_priority(*old):
            self.edges[k] = (cls, width)
        self.adj[u].add(v)
        self.adj[v].add(u)

    def edge(self, u, v):
        return self.edges[(min(u, v), max(u, v))]

    def remove_edge(self, u, v):
        self.edges.pop((min(u, v), max(u, v)), None)
        self.adj[u].discard(v)
        self.adj[v].discard(u)

    def prune(self):
        stack = [n for n in list(self.adj) if len(self.adj[n]) <= 1]
        while stack:
            n = stack.pop()
            for m in list(self.adj.get(n, ())):
                self.remove_edge(n, m)
                if len(self.adj[m]) <= 1:
                    stack.append(m)
            self.adj.pop(n, None)

    def segments(self):
        return [(self.nodes[u], self.nodes[v], c, w) for (u, v), (c, w) in self.edges.items()]

    def faces(self):
        """Trace every face; bounded faces come out counter-clockwise."""
        order, pos = {}, {}
        for v, nbrs in self.adj.items():
            vx, vz = self.nodes[v]
            lst = sorted(nbrs, key=lambda w: math.atan2(self.nodes[w][1] - vz,
                                                        self.nodes[w][0] - vx))
            order[v] = lst
            for i, w in enumerate(lst):
                pos[(v, w)] = i
        seen, faces = set(), []
        for u in order:
            for v in order[u]:
                if (u, v) in seen:
                    continue
                ring, cur = [], (u, v)
                while cur not in seen:
                    seen.add(cur)
                    a, b = cur
                    ring.append(a)
                    lst = order[b]
                    cur = (b, lst[(pos[(b, a)] - 1) % len(lst)])
                faces.append(ring)
        return faces


def _seg_cuts(a, b, c, d, tol=1e-6):
    r = (b[0] - a[0], b[1] - a[1])
    s = (d[0] - c[0], d[1] - c[1])
    lr, ls = math.hypot(*r), math.hypot(*s)
    den = _cross(r, s)
    qp = (c[0] - a[0], c[1] - a[1])
    if abs(den) > 1e-12 * lr * ls:
        t = _cross(qp, s) / den
        u = _cross(qp, r) / den
        tt, tu = tol / lr, tol / ls
        if -tt <= t <= 1 + tt and -tu <= u <= 1 + tu:
            return [(min(1.0, max(0.0, t)), min(1.0, max(0.0, u)))]
        return []
    if abs(_cross(qp, r)) / lr > tol:
        return []
    out = []
    for p, u in ((c, 0.0), (d, 1.0)):
        q, t = _closest(p, a, b)
        if _dist(p, q) < tol and 0 < t < 1:
            out.append((t, u))
    for p, t in ((a, 0.0), (b, 1.0)):
        q, u = _closest(p, c, d)
        if _dist(p, q) < tol and 0 < u < 1:
            out.append((t, u))
    return out


def _planarize(segs):
    """Split segments at every crossing and build the planar graph."""
    segs = [s for s in segs if _dist(s[0], s[1]) > NODE_EPS]
    index = _SegIndex([(a, b) for a, b, _, _ in segs])
    cuts = [[0.0, 1.0] for _ in segs]
    for i, (a, b, _, _) in enumerate(segs):
        near = index.near(min(a[0], b[0]) - 1e-6, min(a[1], b[1]) - 1e-6,
                          max(a[0], b[0]) + 1e-6, max(a[1], b[1]) + 1e-6)
        for j in near:
            if j <= i:
                continue
            c, d = segs[j][0], segs[j][1]
            if (max(a[0], b[0]) < min(c[0], d[0]) - 1e-6 or max(c[0], d[0]) < min(a[0], b[0]) - 1e-6
                    or max(a[1], b[1]) < min(c[1], d[1]) - 1e-6
                    or max(c[1], d[1]) < min(a[1], b[1]) - 1e-6):
                continue
            for t, u in _seg_cuts(a, b, c, d):
                cuts[i].append(t)
                cuts[j].append(u)
    g = _Graph()
    for (a, b, cls, width), ts in zip(segs, cuts):
        prev = None
        for t in sorted(set(ts)):
            n = g.node(_lerp(a, b, t) if 0 < t < 1 else (a if t == 0 else b))
            if prev is not None:
                g.add_edge(prev, n, cls, width)
            prev = n
    return g


def _shore_segments(grid):
    """Land-cell boundary as simplified segments (land on the left)."""
    w, h = grid["w"], grid["h"]
    cell = grid.get("cell", 1) or 1
    x0, z0 = grid["x0"], grid["z0"]
    data = _grid_bytes(grid)

    def land(ix, iz):
        return bool(data[iz * w + ix] & LAND)

    # Only land next to in-grid water is shore; the grid border never is.
    unit = []
    for iz in range(h):
        for i in range(1, w):
            left, right = land(i - 1, iz), land(i, iz)
            if right and not left:
                unit.append(((i, iz + 1), (i, iz)))
            elif left and not right:
                unit.append(((i, iz), (i, iz + 1)))
    for j in range(1, h):
        for ix in range(w):
            below, above = land(ix, j - 1), land(ix, j)
            if above and not below:
                unit.append(((ix, j), (ix + 1, j)))
            elif below and not above:
                unit.append(((ix + 1, j), (ix, j)))
    starts = defaultdict(list)
    for e in unit:
        starts[e[0]].append(e[1])
    segs = []
    while starts:
        start = next(iter(starts))
        chain = [start]
        cur = start
        while cur in starts:
            nxt = starts[cur].pop()
            if not starts[cur]:
                del starts[cur]
            chain.append(nxt)
            cur = nxt
        pts = [(x0 + ix * cell, z0 + iz * cell) for ix, iz in chain]
        pts = _simplify(pts, SHORE_SIMPLIFY * cell)
        segs.extend(zip(pts, pts[1:]))
    return segs


def _join_shore(graph, shore):
    """Join dangling road ends that stop just short of the shore."""
    if not shore:
        return graph
    index = _SegIndex(shore)
    moves, extra = {}, []
    for v, nbrs in graph.adj.items():
        if len(nbrs) != 1:
            continue
        (u,) = tuple(nbrs)
        cls, width = graph.edge(u, v)
        if cls == "shore":
            continue
        p = graph.nodes[v]
        best = None
        for i in index.near(p[0] - SHORE_REACH, p[1] - SHORE_REACH,
                            p[0] + SHORE_REACH, p[1] + SHORE_REACH):
            q, _ = _closest(p, *shore[i])
            d = _dist(p, q)
            if d < SHORE_REACH and (best is None or d < best[0]):
                best = (d, q)
        if best is None:
            continue
        if best[0] < 0.05:
            moves[v] = best[1]
        else:
            extra.append((p, best[1], cls, width))
    if not moves and not extra:
        return graph
    segs = [(moves.get(u, graph.nodes[u]), moves.get(v, graph.nodes[v]), c, w)
            for (u, v), (c, w) in graph.edges.items()]
    return _planarize(segs + extra)


def _collapse(points, info):
    """Drop vertices between straight runs of the same edge class.

    A vertex goes only if the turn there is below COLLINEAR_DEG and the merged
    chord stays within COLLAPSE_DRIFT of every vertex it replaces, so block
    edges never drift off a gently curving road.
    """
    pts, inf = list(points), list(info)
    hidden = [[] for _ in pts]     # hidden[k]: vertices dropped from edge k
    changed = True
    while changed and len(pts) > 3:
        changed = False
        n = len(pts)
        for i in range(n):
            if inf[i - 1] != inf[i]:
                continue
            u = _unit(pts[i - 1], pts[i])
            v = _unit(pts[i], pts[(i + 1) % n])
            turn = math.degrees(math.atan2(_cross(u, v), u[0] * v[0] + u[1] * v[1]))
            if abs(turn) >= COLLINEAR_DEG:
                continue
            merged = hidden[i - 1] + [pts[i]] + hidden[i]
            a, b = pts[i - 1], pts[(i + 1) % n]
            if any(_seg_dist(p, a, b) > COLLAPSE_DRIFT for p in merged):
                continue
            hidden[i - 1] = merged
            pts.pop(i)
            inf.pop(i)
            hidden.pop(i)
            changed = True
            break
    return pts, inf


def _net_area(points, halves):
    """Area left after the road strips (half widths per edge) are taken off."""
    n = len(points)
    area = _shoelace(points)
    for i in range(n):
        area -= _dist(points[i], points[(i + 1) % n]) * halves[i]
    for i in range(n):
        u = _unit(points[i - 1], points[i])
        v = _unit(points[i], points[(i + 1) % n])
        turn = math.atan2(_cross(u, v), u[0] * v[0] + u[1] * v[1])
        area += halves[i - 1] * halves[i] * max(-4.0, min(4.0, math.tan(turn / 2)))
    return max(0.0, area)


def _halves(info):
    return [w / 2 for _, w in info]


def _on_land(points, grid):
    samples = []
    area = _shoelace(points)
    if abs(area) > EPS:
        cx = cz = 0.0
        n = len(points)
        for i in range(n):
            x0, z0 = points[i]
            x1, z1 = points[(i + 1) % n]
            c = x0 * z1 - x1 * z0
            cx += (x0 + x1) * c
            cz += (z0 + z1) * c
        samples.append((cx / (6 * area), cz / (6 * area)))
    n = len(points)
    for i in range(n):
        a, b = points[i], points[(i + 1) % n]
        u = _unit(a, b)
        m = _mid(a, b)
        samples.append((m[0] - u[1] * 0.5, m[1] + u[0] * 0.5))
    inside = [p for p in samples if _inside(p, points)]
    if not inside:
        return False
    land = sum(1 for p in inside if grid_flags(grid, *p) & LAND)
    return land * 2 > len(inside)


def _cut_ring(points, info, i, m, j, h):
    """Split a ring along chord m (on edge i) -> h (on edge j) into two rings."""
    n = len(points)
    lane = ("lane", CLASS_WIDTH["lane"])
    rings = []
    for (s0, p0), (s1, p1) in (((i, m), (j, h)), ((j, h), (i, m))):
        pts, inf = [p0], [info[s0]]
        k = (s0 + 1) % n
        while True:
            pts.append(points[k])
            inf.append(info[k])
            if k == s1:
                break
            k = (k + 1) % n
        pts.append(p1)
        inf.append(lane)
        rings.append(_dedupe_ring(pts, inf))
    return rings


def _split_chord(points, info, raw, raw_info):
    """Chord from the midpoint of the longest edge across the block, or None.

    The edge is picked on the collapsed ring (points/info); the chord itself is
    cast on the real ring (raw/raw_info) so its ends land on graph edges.
    """
    n, nr = len(points), len(raw)
    for e in sorted(range(n), key=lambda k: -_dist(points[k], points[(k + 1) % n])):
        a, b = points[e], points[(e + 1) % n]
        if _dist(a, b) < 2.0:
            break
        m0 = _mid(a, b)
        best = None
        for k in range(nr):
            q, _ = _closest(m0, raw[k], raw[(k + 1) % nr])
            if best is None or _dist(m0, q) < best[0]:
                best = (_dist(m0, q), k, q)
        _, i, m = best
        u = _unit(a, b)
        far = (m[0] - u[1] * 1e4, m[1] + u[0] * 1e4)
        hit = None
        for j in range(nr):
            if j == i:
                continue
            c, d = raw[j], raw[(j + 1) % nr]
            for t, s in _seg_cuts(m, far, c, d):
                if t * 1e4 > 1e-3 and (hit is None or t < hit[0]):
                    hit = (t, j, _lerp(c, d, s))
        if hit is None:
            continue
        _, j, h = hit
        (p1, i1), (p2, i2) = _cut_ring(raw, raw_info, i, m, j, h)
        if len(p1) < 3 or len(p2) < 3:
            continue
        if _net_area(*_collapsed_net(p1, i1)) >= BLOCK_MIN and \
                _net_area(*_collapsed_net(p2, i2)) >= BLOCK_MIN:
            return (m, h)
    return None


def _collapsed_net(points, info):
    cpts, cinf = _collapse(points, info)
    return cpts, _halves(cinf)


def _dedupe_ring(points, info):
    pts, inf = [], []
    n = len(points)
    for k in range(n):
        if _dist(points[k], points[(k + 1) % n]) > 1e-6:
            pts.append(points[k])
            inf.append(info[k])
    return pts, inf


def _ring_key(points):
    cx = sum(p[0] for p in points) / len(points)
    cz = sum(p[1] for p in points) / len(points)
    return (round(cx, 2), round(cz, 2), len(points))


def _touches_border(points, grid):
    cell = grid.get("cell", 1) or 1
    x0, z0 = grid["x0"], grid["z0"]
    x1, z1 = x0 + grid["w"] * cell, z0 + grid["h"] * cell
    tol = 0.01 * cell
    return any(x < x0 + tol or x > x1 - tol or z < z0 + tol or z > z1 - tol
               for x, z in points)


def _valid_faces(graph, grid):
    faces = graph.faces()
    owner = {}
    for fi, ring in enumerate(faces):
        for k in range(len(ring)):
            owner[(ring[k], ring[(k + 1) % len(ring)])] = fi
    valid = {}
    for fi, ring in enumerate(faces):
        pts = [graph.nodes[n] for n in ring]
        if len(pts) < 3 or _shoelace(pts) <= 1e-6:
            continue
        if grid is not None and (_touches_border(pts, grid) or not _on_land(pts, grid)):
            continue
        info = [graph.edge(ring[k], ring[(k + 1) % len(ring)]) for k in range(len(ring))]
        if all(c == "shore" for c, _ in info):
            continue
        cpts, cinf = _collapse(pts, info)
        valid[fi] = (ring, cpts, cinf, _net_area(cpts, _halves(cinf)), pts, info)
    return valid, owner


def _merge_tiny(graph, valid, owner):
    """Remove one shared edge per tiny block so it joins its neighbour."""
    removed, touched = False, set()
    for fi in sorted(valid, key=lambda f: valid[f][3]):
        ring, net = valid[fi][0], valid[fi][3]
        if net >= BLOCK_MIN:
            break
        if fi in touched:
            continue
        shared = defaultdict(float)
        best_edge = {}
        for k in range(len(ring)):
            a, b = ring[k], ring[(k + 1) % len(ring)]
            g = owner.get((b, a))
            if g is None or g == fi or g not in valid or graph.edge(a, b)[0] == "shore":
                continue
            length = _dist(graph.nodes[a], graph.nodes[b])
            shared[g] += length
            if g not in best_edge or length > best_edge[g][0]:
                best_edge[g] = (length, a, b)
        if not shared:
            continue
        g = max(sorted(shared), key=lambda f: shared[f])
        if g in touched:
            continue
        _, a, b = best_edge[g]
        graph.remove_edge(a, b)
        touched.update((fi, g))
        removed = True
    return removed


def _ring_dist(p, ring):
    n = len(ring)
    return min(_seg_dist(p, ring[k], ring[(k + 1) % n]) for k in range(n))


def _enclosing(p, rings, tol=1e-3):
    """Index of the block whose interior holds p (off its boundary), else None."""
    for i, (ring, box) in enumerate(rings):
        if box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3] \
                and _inside(p, ring) and _ring_dist(p, ring) > tol:
            return i
    return None


def _within(p, ring, tol=1e-3):
    return _inside(p, ring) or _ring_dist(p, ring) <= tol


def _drop_enclosed(routes, rings):
    """Remove route pieces that bound no block and run inside one.

    A piece is a run of segments whose midpoints lie strictly inside the same
    block, with every vertex inside or on that block. This takes out isolated
    loops, boundaries merged away and dead ends left inside blocks.
    """
    out = []
    for r in routes:
        pts = r["points"]
        segs = [_enclosing(_mid(a, b), rings) for a, b in zip(pts, pts[1:])]
        drop = [False] * len(segs)
        k = 0
        while k < len(segs):
            if segs[k] is None:
                k += 1
                continue
            j = k
            while j + 1 < len(segs) and segs[j + 1] == segs[k]:
                j += 1
            ring = rings[segs[k]][0]
            if all(_within(p, ring) for p in pts[k:j + 2]):
                for m in range(k, j + 1):
                    drop[m] = True
            k = j + 1
        if not any(drop):
            out.append(r)
            continue
        for run in _runs(pts, [not d for d in drop]):
            out.append({"cls": r["cls"], "points": run})
    return out


def _split_at_graph(routes, graph):
    """Split route segments wherever they meet a live graph edge.

    Routes are polylines that were never cut at junctions; cutting them where
    they touch or cross the final graph lets _drop_enclosed see exactly which
    pieces bound no block (including pruned twins crossing a split lane).
    """
    gsegs = [(a, b) for a, b, _, _ in graph.segments()]
    if not gsegs:
        return routes
    index = _SegIndex(gsegs)
    out = []
    for r in routes:
        pts = [tuple(p) for p in r["points"]]
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            ts = set()
            for j in index.near(min(a[0], b[0]) - 1e-6, min(a[1], b[1]) - 1e-6,
                                max(a[0], b[0]) + 1e-6, max(a[1], b[1]) + 1e-6):
                c, d = gsegs[j]
                for t, _ in _seg_cuts(a, b, c, d):
                    ts.add(round(t, 12))
            seg = _dist(a, b)
            new.extend(_lerp(a, b, t) for t in sorted(ts) if 1e-6 < t * seg < seg - 1e-6)
            new.append(b)
        out.append({"cls": r["cls"], "points": _dedupe(new)})
    return out


def _unsplit(routes):
    """Remove interior vertices that lie exactly on the line through their neighbours."""
    out = []
    for r in routes:
        pts = r["points"]
        keep = [pts[0]]
        for k in range(1, len(pts) - 1):
            if _seg_dist(pts[k], keep[-1], pts[k + 1]) > 1e-7:
                keep.append(pts[k])
        keep.append(pts[-1])
        out.append({"cls": r["cls"], "points": keep})
    return out


def blocks(routes, context):
    """Cut routes (plus hand streets and, with a grid, the shore) into blocks.

    Block = {"ring": [(x, z), ...] counter-clockwise in (x, z),
             "edges": [{"a", "b", "cls", "width"}] with edges[i] = ring[i] -> ring[i+1],
             "area": net area after half road widths are taken off}.
    Edge cls is a road class, "hand" for hand-drawn streets or "shore".
    With a grid, faces touching the grid border and faces bounded only by
    shore are not blocks. `routes` is updated in place: the lanes added to
    split big blocks are appended, and route pieces left inside a block
    (isolated loops, merged-away edges, dead ends) are removed.
    """
    context = context or {}
    grid = context.get("grid")
    segs = []
    for r in routes:
        w = CLASS_WIDTH[r["cls"]]
        pts = r["points"]
        segs.extend((tuple(a), tuple(b), r["cls"], w) for a, b in zip(pts, pts[1:]))
    for h in context.get("handStreets") or []:
        segs.append((tuple(h["a"]), tuple(h["b"]), "hand", float(h.get("width", CLASS_WIDTH["main"]))))
    shore = _shore_segments(grid) if grid is not None else []
    segs.extend((a, b, "shore", 0.0) for a, b in shore)

    graph = _planarize(segs)
    graph = _join_shore(graph, shore)
    graph.prune()

    nosplit, tries = set(), defaultdict(int)
    valid = {}
    split_lanes = []
    for _ in range(MAX_PASSES):
        valid, owner = _valid_faces(graph, grid)
        if _merge_tiny(graph, valid, owner):
            graph.prune()
            continue
        chords = []
        for ring, cpts, cinf, net, raw, raw_info in valid.values():
            if net <= BLOCK_MAX:
                continue
            key = _ring_key(cpts)
            if key in nosplit:
                continue
            tries[key] += 1
            chord = _split_chord(cpts, cinf, raw, raw_info) if tries[key] <= 2 else None
            if chord is None:
                nosplit.add(key)
            else:
                chords.append(chord)
        if not chords:
            break
        split_lanes.extend(chords)
        lane = CLASS_WIDTH["lane"]
        graph = _planarize(graph.segments() + [(m, h, "lane", lane) for m, h in chords])
        graph.prune()

    out, rings = [], []
    for ring, cpts, cinf, net, raw, _ in valid.values():
        if net < BLOCK_MIN:
            continue
        n = len(cpts)
        edges = [{"a": cpts[k], "b": cpts[(k + 1) % n], "cls": cinf[k][0], "width": cinf[k][1]}
                 for k in range(n)]
        out.append({"ring": list(cpts), "edges": edges, "area": net})
        rings.append((raw, _bbox(raw)))
    routes.extend({"cls": "lane", "points": [m, h]} for m, h in split_lanes)
    routes[:] = _unsplit(_drop_enclosed(_split_at_graph(routes, graph), rings))
    out.sort(key=lambda b: (min(p[1] for p in b["ring"]), min(p[0] for p in b["ring"])))
    return out


# ---------------------------------------------------------------------------
# 5. Context checks (grid, towers, guards) and rectangles
# ---------------------------------------------------------------------------

HOUSE_HW = 5.25         # house half width at scale 1 (local x)
HOUSE_HD = 3.95         # house half depth at scale 1 (local z, front is +z)
BLOCKED = LANDMARK | APPROACH | STEEP
TOWER_PAD = 2.0         # towers are grown by this before anything may stand near
OBSTACLE_PAD = 0.06     # other web houses: the web tight check's 0.05 house gap, plus 0.01 for the rounded capture
AVOID_CLEAR = 0.15      # avoid paths keep this far past their edge from houses and furniture


def _front(yaw):
    """World direction of a house's front (local +z)."""
    return (math.sin(yaw), math.cos(yaw))


def _yaw(front):
    return math.atan2(front[0], front[1])


def _rect(x, z, yaw, hw, hd):
    """Corners of a rectangle centred at (x, z); local +x is (cos, -sin), +z (sin, cos)."""
    f = _front(yaw)
    r = (f[1], -f[0])
    return [(x + r[0] * hw * a + f[0] * hd * b, z + r[1] * hw * a + f[1] * hd * b)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _sat_overlap(p, q, eps=1e-6):
    """Separating-axis test on two convex polygons; touching is not overlap."""
    for poly in (p, q):
        n = len(poly)
        for k in range(n):
            a, b = poly[k], poly[(k + 1) % n]
            ax = (b[1] - a[1], a[0] - b[0])
            ll = math.hypot(*ax)
            if ll < EPS:
                continue
            ax = (ax[0] / ll, ax[1] / ll)
            pa = [c[0] * ax[0] + c[1] * ax[1] for c in p]
            pb = [c[0] * ax[0] + c[1] * ax[1] for c in q]
            if max(pa) <= min(pb) + eps or max(pb) <= min(pa) + eps:
                return False
    return True


def _poly_point_dist(poly, p):
    if _inside(p, poly):
        return 0.0
    return _ring_dist(p, poly)


def _poly_seg_dist(poly, a, b):
    """Distance from a convex polygon to segment ab (0 if they touch)."""
    if _inside(a, poly) or _inside(b, poly):
        return 0.0
    n = len(poly)
    best = math.inf
    for k in range(n):
        c, d = poly[k], poly[(k + 1) % n]
        if _seg_cuts(c, d, a, b, tol=1e-9):
            return 0.0
        best = min(best, _seg_dist(a, c, d), _seg_dist(b, c, d),
                   _seg_dist(c, a, b), _seg_dist(d, a, b))
    return best


class _Checker:
    """Where houses and furniture may stand in one area's context."""

    def __init__(self, context):
        context = context or {}
        self.grid = context.get("grid")
        self.towers = []
        # Towers keep TOWER_PAD around them; obstacles (every other house on the
        # web outside the core layout) only keep the web's 0.05 house gap.
        for t, pad in [(t, TOWER_PAD) for t in context.get("towers") or []] + \
                [(t, OBSTACLE_PAD) for t in context.get("obstacles") or []]:
            x, z = float(t["x"]), float(t["z"])
            c, s = float(t.get("c", 1.0)), float(t.get("s", 0.0))
            hw, hd = float(t["hw"]) + pad, float(t["hd"]) + pad
            ax, az = (c, -s), (s, c)
            poly = [(x + ax[0] * hw * i + az[0] * hd * j, z + ax[1] * hw * i + az[1] * hd * j)
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            self.towers.append((x, z, ax, az, hw, hd, poly, math.hypot(hw, hd)))
        self.guards = [(float(g["x"]), float(g["z"]), float(g["r"]))
                       for g in context.get("guards") or []]
        # Riverfront walks, park and bridgehead paths: not roads (they bound
        # no block), but no house or furniture may come within half width +
        # AVOID_CLEAR of them.
        self.avoid = [(tuple(p["a"]), tuple(p["b"]), float(p.get("width", 0.0)) / 2 + AVOID_CLEAR)
                      for p in context.get("avoidPaths") or []
                      if _dist(tuple(p["a"]), tuple(p["b"])) > EPS]
        self.avoid_index = _SegIndex([(a, b) for a, b, _ in self.avoid], cell=8.0)
        self.avoid_reach = max([r for _, _, r in self.avoid], default=0.0)
        self.use_avoid = True
        self.free = None    # optional ok(x, z) for points, e.g. "not inside a house"

    def _near_avoid(self, x0, z0, x1, z1):
        if not self.use_avoid or not self.avoid:
            return ()
        g = self.avoid_reach
        return (self.avoid[k] for k in self.avoid_index.near(x0 - g, z0 - g, x1 + g, z1 + g))

    def land(self, x, z):
        f = grid_flags(self.grid, x, z)
        return bool(f & LAND) and not f & BLOCKED

    def point(self, x, z):
        if not self.land(x, z):
            return False
        for tx, tz, ax, az, hw, hd, _, _ in self.towers:
            dx, dz = x - tx, z - tz
            if abs(dx * ax[0] + dz * ax[1]) < hw and abs(dx * az[0] + dz * az[1]) < hd:
                return False
        for gx, gz, r in self.guards:
            if (x - gx) ** 2 + (z - gz) ** 2 < r * r:
                return False
        for a, b, r in self._near_avoid(x, z, x, z):
            if _seg_dist((x, z), a, b) < r:
                return False
        return self.free is None or self.free(x, z)

    def rect(self, poly, center):
        for p in list(poly) + [center]:
            if not self.land(*p):
                return False
        reach = max(_dist(center, p) for p in poly)
        for tx, tz, _, _, _, _, tpoly, tr in self.towers:
            if _dist(center, (tx, tz)) < reach + tr and _sat_overlap(poly, tpoly):
                return False
        for gx, gz, r in self.guards:
            if _poly_point_dist(poly, (gx, gz)) < r:
                return False
        for a, b, r in self._near_avoid(*_bbox(poly)):
            if _poly_seg_dist(poly, a, b) < r:
                return False
        return True


# ---------------------------------------------------------------------------
# 6. Frontage lots
# ---------------------------------------------------------------------------

SCALE_MIN, SCALE_START, SCALE_MAX = 0.50, 0.56, 0.62
LOT_GAP = 0.15          # gap between neighbouring houses on one street face
SETBACK = 0.4           # building line = road half width + this
BACK_LANE = (1.1, 1.5)  # width of the lane between back-to-back rows
FRONT_RANK = {"main": 3, "street": 2, "walk": 1, "lane": 0}


def _edge_frame(k, e):
    a, b = tuple(e["a"]), tuple(e["b"])
    u = _unit(a, b)
    shore = e["cls"] == "shore"
    if e["cls"] == "hand":
        rank = 3 if e["width"] >= CLASS_WIDTH["main"] else 2
    else:
        rank = FRONT_RANK.get(e["cls"], 0)
    length = _dist(a, b)
    return {"a": a, "b": b, "u": u, "n": (-u[1], u[0]), "len": length,
            "sb": 0.0 if shore else e["width"] / 2 + SETBACK, "front": not shore,
            "prio": (not shore, rank, round(length, 6), -k)}


def _ray_hit(p, d, fr, skip):
    """Nearest crossing of ray p + h*d (h > 0) with the edges of `fr` except `skip`."""
    best = None
    for j, f in enumerate(fr):
        if j == skip:
            continue
        a, b = f["a"], f["b"]
        s = (b[0] - a[0], b[1] - a[1])
        den = _cross(d, s)
        if abs(den) < 1e-12:
            continue
        q = (a[0] - p[0], a[1] - p[1])
        h = _cross(q, s) / den
        v = _cross(q, d) / den
        if h > 1e-6 and -1e-9 <= v <= 1 + 1e-9 and (best is None or h < best[0]):
            best = (h, j)
    return best


def _interval(i, fr, smax):
    """Usable stretch [t0, t1] of edge i's building line, given neighbour bands."""
    f = fr[i]
    n = len(fr)
    di = HOUSE_HD * 2 * smax[i]
    t0, t1 = 0.0, f["len"]
    lo, hi = -math.inf, math.inf
    for j, at_end in (((i - 1) % n, False), ((i + 1) % n, True)):
        g = fr[j]
        turn = _cross(f["u"], g["u"]) if at_end else _cross(g["u"], f["u"])
        du = f["u"][0] * g["n"][0] + f["u"][1] * g["n"][1]
        if abs(turn) < 0.05 or abs(du) < 0.05:
            continue        # (nearly) straight on: the shared vertex is the limit
        dn = f["n"][0] * g["n"][0] + f["n"][1] * g["n"][1]
        k0 = (f["a"][0] - g["a"][0]) * g["n"][0] + (f["a"][1] - g["a"][1]) * g["n"][1]
        if turn > 0:
            # Convex: stay out of the neighbour's street, and of its row if it wins.
            c = g["sb"] + (HOUSE_HD * 2 * smax[j] if g["front"] and g["prio"] > f["prio"] else 0.0)
            sign = 1
        else:
            # Reflex: stop at the neighbour's building line.
            c = g["sb"]
            sign = -1
        for d in (f["sb"], f["sb"] + di):
            t = (c - k0 - d * dn) / du
            # sign*(k0 + t*du + d*dn - c) >= 0 bounds t from one side.
            if sign * du > 0:
                lo = max(lo, t)
            else:
                hi = min(hi, t)
    if lo > -math.inf:
        t0 = lo
    if hi < math.inf:
        t1 = hi
    return t0, t1


def _depth(i, fr, t0, t1):
    """Clear depth behind edge i's building line, and the edge it runs into."""
    f = fr[i]
    if t1 <= t0:
        return None
    best = None
    for frac in (0.25, 0.375, 0.5, 0.625, 0.75):
        t = t0 + (t1 - t0) * frac
        p = (f["a"][0] + f["u"][0] * t, f["a"][1] + f["u"][1] * t)
        hit = _ray_hit(p, f["n"], fr, i)
        if hit is None:
            continue
        h, j = hit
        depth = h - f["sb"] - fr[j]["sb"]
        if best is None or depth < best[0]:
            best = (depth, j)
    return best


def _scale_range(i, fr, hit):
    """Allowed (smin, smax) for edge i's houses from the block depth, or None."""
    if hit is None:
        return SCALE_MIN, SCALE_MAX
    depth, j = hit
    one = 2 * HOUSE_HD
    if depth < one * SCALE_MIN:
        return None
    if not fr[j]["front"]:
        return SCALE_MIN, min(SCALE_MAX, depth / one)
    two_min = 2 * one * SCALE_MIN + BACK_LANE[0]
    two_max = 2 * one * SCALE_MAX + BACK_LANE[1]
    if depth > two_max:
        return SCALE_MIN, SCALE_MAX     # rows on both sides, a yard between
    if depth >= two_min:
        # Back to back: both rows leave a lane of BACK_LANE width.
        lo = max(SCALE_MIN, (depth - BACK_LANE[1]) / (2 * one))
        hi = min(SCALE_MAX, (depth - BACK_LANE[0]) / (2 * one))
        return (lo, hi) if lo <= hi + 1e-12 else None
    # Only one row fits: the stronger street keeps it.
    if fr[i]["prio"] < fr[j]["prio"]:
        return None
    return SCALE_MIN, min(SCALE_MAX, depth / one)


def _fit(length, smin, smax):
    """(n, s, leftover) filling `length` with houses of scale in [smin, smax]."""
    w0 = 2 * HOUSE_HW
    best = None
    n_max = math.floor((length + LOT_GAP) / (w0 * smin + LOT_GAP) + 1e-9)
    for n in range(1, n_max + 1):
        s = ((length + LOT_GAP) / n - LOT_GAP) / w0
        s = min(smax, max(smin, s))
        rest = length - (n * w0 * s + (n - 1) * LOT_GAP)
        if rest < -1e-9:
            continue
        key = (round(rest, 9), abs(s - SCALE_START))
        if best is None or key < best[0]:
            best = (key, n, s, max(0.0, rest))
    if best is None:
        return None
    return best[1], best[2], best[3]


def _lot_rect(lot):
    _, x, z, yaw, s, _ = lot
    return _rect(x, z, yaw, HOUSE_HW * s, HOUSE_HD * s)


def frontage_lots(block, context):
    """Houses along a block's street faces: [(None, x, z, yaw, scale, None)].

    Each street edge gets a building line at road half width + SETBACK; houses
    of scale 0.50-0.62 fill it front to the street with LOT_GAP between them.
    Corners that cannot take a house stay empty (the stronger street keeps the
    corner). Blocks deep enough for two rows leave a back lane of 1.1-1.5
    between them. Shore edges get no houses. Every lot passes the grid,
    tower and guard checks.
    """
    check = _Checker(context)
    ring = [tuple(p) for p in block["ring"]]
    fr = [_edge_frame(k, e) for k, e in enumerate(block["edges"])]
    n = len(fr)
    if n < 3:
        return []
    smax = [SCALE_MAX] * n
    ranges = [None] * n
    for _ in range(2):
        for i in range(n):
            if not fr[i]["front"] or fr[i]["len"] < 2 * HOUSE_HW * SCALE_MIN:
                ranges[i] = None
                continue
            t0, t1 = _interval(i, fr, smax)
            ranges[i] = _scale_range(i, fr, _depth(i, fr, t0, t1))
        smax = [r[1] if r else SCALE_MAX for r in ranges]

    accepted = []
    for i in sorted(range(n), key=lambda k: fr[k]["prio"], reverse=True):
        if ranges[i] is None:
            continue
        f = fr[i]
        t0, t1 = _interval(i, fr, smax)
        fit = _fit(t1 - t0, *ranges[i])
        if fit is None:
            continue
        count, s, rest = fit
        w = 2 * HOUSE_HW * s
        yaw = _yaw((-f["n"][0], -f["n"][1]))
        off = f["sb"] + HOUSE_HD * s
        for m in range(count):
            t = t0 + rest / 2 + w / 2 + m * (w + LOT_GAP)
            x = f["a"][0] + f["u"][0] * t + f["n"][0] * off
            z = f["a"][1] + f["u"][1] * t + f["n"][1] * off
            lot = (None, x, z, yaw, s, None)
            poly = _lot_rect(lot)
            if not all(_inside(c, ring) for c in poly):
                continue
            if any(g["front"] and _poly_seg_dist(poly, g["a"], g["b"]) < g["sb"] - 1e-6
                   for g in fr):
                continue
            if any(_sat_overlap(poly, q) for _, q, _ in accepted):
                continue
            if not check.rect(poly, (x, z)):
                continue
            accepted.append(((i, t), poly, lot))
    accepted.sort(key=lambda a: a[0])
    return [lot for _, _, lot in accepted]


# ---------------------------------------------------------------------------
# 7. House kinds and heights
# ---------------------------------------------------------------------------

BUILDING_REACH = 6.0    # an OSM building this close to a lot centre decides its kind
REF_LEVELS = {"lane": 2, "arcade": 3, "wharf": 2, "apartment": 6}
AREA_HEIGHT = {"hankou": 0.8, "wuchang": 0.7, "hanyang": 0.65}
HEIGHT_RANGE = (0.45, 1.1)
HANKOU_ARCADE = 0.4     # share of lane houses on Hankou main streets turned arcade
COMPOUND = {"school", "hospital", "university", "place_of_worship"}
ZONE_KIND = {"residential": "lane", "commercial": "arcade", "retail": "arcade",
             "industrial": "wharf", "compound": "lane"}

_FEATURES = {}


def _close_rings(lines):
    """Join open polylines end to end into closed rings (open leftovers dropped)."""
    rings = []
    lines = [list(l) for l in lines if len(l) >= 2]
    while lines:
        cur = lines.pop()
        grown = True
        while grown and _dist(cur[0], cur[-1]) > 1e-6:
            grown = False
            for k, l in enumerate(lines):
                if _dist(cur[-1], l[0]) < 1e-6:
                    cur = cur + l[1:]
                elif _dist(cur[-1], l[-1]) < 1e-6:
                    cur = cur + l[::-1][1:]
                elif _dist(cur[0], l[-1]) < 1e-6:
                    cur = l + cur[1:]
                elif _dist(cur[0], l[0]) < 1e-6:
                    cur = l[::-1] + cur[1:]
                else:
                    continue
                lines.pop(k)
                grown = True
                break
        if _dist(cur[0], cur[-1]) <= 1e-6 and len(cur) >= 4:
            rings.append(cur[:-1])
    return rings


def _element_rings(el):
    def pts(geom):
        return _dedupe([project(g["lon"], g["lat"]) for g in geom or [] if g])

    if el.get("type") == "way":
        p = pts(el.get("geometry"))
        if len(p) >= 4 and _dist(p[0], p[-1]) < 1e-6:
            return [p[:-1]]
        return []
    if el.get("type") == "relation":
        outer = [pts(m.get("geometry")) for m in el.get("members") or []
                 if m.get("role", "outer") in ("outer", "") and m.get("geometry")]
        return _close_rings(outer)
    return []


def _centroid(ring):
    a = _shoelace(ring)
    if abs(a) < EPS:
        return (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    cx = cz = 0.0
    n = len(ring)
    for i in range(n):
        x0, z0 = ring[i]
        x1, z1 = ring[(i + 1) % n]
        c = x0 * z1 - x1 * z0
        cx += (x0 + x1) * c
        cz += (z0 + z1) * c
    return (cx / (6 * a), cz / (6 * a))


def _ccw(ring):
    return list(ring) if _shoelace(ring) >= 0 else list(ring[::-1])


def _features(elements):
    """Projected buildings, land-use zones, voids (parks, squares) and plazas."""
    hit = _FEATURES.get("ref")
    if hit is elements:
        return _FEATURES["feat"]
    buildings, zones, voids, plazas, compounds = [], [], [], [], []
    buckets = defaultdict(list)
    for el in elements:
        tags = el.get("tags") or {}
        rings = _element_rings(el)
        if not rings:
            continue
        if tags.get("building", "no") != "no":
            for ring in rings:
                c = _centroid(ring)
                buckets[(math.floor(c[0] / BUILDING_REACH),
                         math.floor(c[1] / BUILDING_REACH))].append(len(buildings))
                buildings.append((c, tags))
            continue
        kind = None
        if tags.get("amenity") in COMPOUND:
            kind = "compound"
        elif tags.get("landuse") in ZONE_KIND:
            kind = tags["landuse"]
        square = tags.get("place") == "square" or (
            tags.get("highway") == "pedestrian" and tags.get("area") == "yes")
        for ring in rings:
            ring = _ccw(ring)
            entry = (ring, _bbox(ring), abs(_shoelace(ring)))
            if tags.get("leisure") == "park" or square:
                voids.append(entry)
            if square:
                plazas.append(ring)
            if kind:
                zones.append((kind,) + entry)
            if kind == "compound":
                compounds.append(ring)
    feat = {"buildings": buildings, "buckets": buckets, "zones": zones,
            "voids": voids, "plazas": plazas, "compounds": compounds}
    _FEATURES.clear()
    _FEATURES.update(ref=elements, feat=feat)
    return feat


def _in_entry(p, entry):
    ring, box = entry[0], entry[1]
    return box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3] and _inside(p, ring)


def _levels(tags):
    raw = str(tags.get("building:levels") or "").strip()
    num = ""
    for ch in raw:
        if ch.isdigit() or (ch == "." and "." not in num):
            num += ch
        elif num:
            break
    try:
        v = float(num)
    except ValueError:
        return None
    return v if v > 0 else None


def _noise(x, z):
    v = math.sin(x * 12.9898 + z * 78.233) * 43758.5453
    return v - math.floor(v)


def _faces_main(lot, block):
    """True if the lot's front edge is a main street (or a main-width hand street)."""
    _, x, z, yaw, s, _ = lot
    f = _front(yaw)
    m = (x + f[0] * HOUSE_HD * s, z + f[1] * HOUSE_HD * s)
    edge = min(block["edges"], key=lambda e: _seg_dist(m, tuple(e["a"]), tuple(e["b"])))
    return edge["cls"] == "main" or (edge["cls"] == "hand" and edge["width"] >= CLASS_WIDTH["main"])


def assign_kinds(lots, block, elements, area_key):
    """Fill kind and height; drop lots left blank.

    A building within BUILDING_REACH of the lot centre decides the kind from
    its tags. Without one, the land use under the lot does (residential and
    compounds -> lane, commercial -> arcade, industrial -> wharf); with
    neither the lot is dropped. Parks and squares never get houses.
    """
    feat = _features(elements)
    out = []
    for lot in lots:
        _, x, z, yaw, s, _ = lot
        p = (x, z)
        if any(_in_entry(p, v) for v in feat["voids"]):
            continue
        main = _faces_main(lot, block)
        best = None
        cx, cz = math.floor(x / BUILDING_REACH), math.floor(z / BUILDING_REACH)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for k in feat["buckets"].get((cx + dx, cz + dz), ()):
                    c, tags = feat["buildings"][k]
                    d = _dist(p, c)
                    if d <= BUILDING_REACH and (best is None or d < best[0]):
                        best = (d, tags)
        levels = None
        if best is not None:
            tags = best[1]
            b = tags.get("building")
            levels = _levels(tags)
            if b in ("industrial", "warehouse"):
                kind = "wharf"
            elif b == "apartments" or (levels is not None and levels >= 6):
                kind = "apartment"
            elif main and (b in ("commercial", "retail") or tags.get("shop")):
                kind = "arcade"
            else:
                kind = "lane"
        else:
            zone = None
            for entry in feat["zones"]:
                if _in_entry(p, entry[1:]) and (zone is None or entry[3] < zone[3]):
                    zone = entry
            if zone is None:
                continue
            kind = ZONE_KIND[zone[0]]
        if area_key == "hankou" and main and kind == "lane" and _noise(x, z) < HANKOU_ARCADE:
            kind = "arcade"
        if levels is not None:
            height = min(HEIGHT_RANGE[1], max(HEIGHT_RANGE[0], levels / REF_LEVELS[kind]))
        else:
            height = AREA_HEIGHT.get(area_key, 0.7)
        out.append((kind, x, z, yaw, s, height))
    return out


# ---------------------------------------------------------------------------
# 8. Street furniture
# ---------------------------------------------------------------------------

LAMP_STEP = 8.0         # lamps every 8 along main streets and streets (7-9)
LAMP_OFFSET = 0.35      # lamps stand this far past the road edge
JUNCTION_CLEAR = 4.0    # no lamps or verge trees this close to a junction
VERGE_STEP = 10.0       # verge trees every 10 along main streets ...
VERGE_GAP = (9.0, 11.0)  # ... never closer than 9 or farther than 11 within a run
VERGE_SEARCH = 0.25     # station search step
VERGE_LAMP_CLEAR = 0.9  # verge trees keep this far from lamps (under half the
                        # 9-11 window, so a lamp can always be stepped around)
WALL_ROAD_CLEAR = 0.2   # walls keep this far past the road edge
GATE_REACH = 6.0        # a wall edge this close to a road edge faces the street
WALL_MIN = 2.0


class _Roads:
    """Route and hand-street centre segments with their half widths."""

    def __init__(self, routes, context):
        self.segs = []
        for ri, r in enumerate(routes):
            half = CLASS_WIDTH[r["cls"]] / 2
            pts = [tuple(p) for p in r["points"]]
            for a, b in zip(pts, pts[1:]):
                self.segs.append((a, b, half, ri))
        for h in (context or {}).get("handStreets") or []:
            a, b = tuple(h["a"]), tuple(h["b"])
            if _dist(a, b) > EPS:
                self.segs.append((a, b, float(h.get("width", CLASS_WIDTH["main"])) / 2, -1))
        self.index = _SegIndex([(a, b) for a, b, _, _ in self.segs], cell=8.0)

    def near(self, p, reach):
        for k in self.index.near(p[0] - reach, p[1] - reach, p[0] + reach, p[1] + reach):
            yield self.segs[k]

    def clear(self, p, extra):
        """True if p is at least half width + extra from every road."""
        for a, b, half, _ in self.near(p, 3.0 + extra):
            if _seg_dist(p, a, b) < half + extra - 1e-6:
                return False
        return True

    def nearest(self, p, reach):
        best = None
        for a, b, half, _ in self.near(p, reach):
            q, _ = _closest(p, a, b)
            d = _dist(p, q) - half
            if best is None or d < best[0]:
                best = (d, q)
        return best


def _junctions(routes, roads):
    """Route ends plus every crossing between different roads."""
    pts = []
    for r in routes:
        pts.append(tuple(r["points"][0]))
        pts.append(tuple(r["points"][-1]))
    for i, (a, b, _, ri) in enumerate(roads.segs):
        if ri < 0:
            continue
        for j in roads.index.near(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])):
            c, d, _, rj = roads.segs[j]
            if rj == ri or (rj >= 0 and j < i):
                continue
            for t, _ in _seg_cuts(a, b, c, d):
                pts.append(_lerp(a, b, t))
    out = []
    for p in pts:
        if all(_dist(p, q) > 1e-3 for q in out):
            out.append(p)
    return out


def _spans(points, junctions, clear):
    """Arclength runs between junctions, each shortened by `clear` at both ends."""
    cum = [0.0]
    for a, b in zip(points, points[1:]):
        cum.append(cum[-1] + _dist(a, b))
    total = cum[-1]
    cuts = {0.0, total}
    for j in junctions:
        for k, (a, b) in enumerate(zip(points, points[1:])):
            q, t = _closest(j, a, b)
            if _dist(j, q) < 0.05:
                cuts.add(cum[k] + t * (cum[k + 1] - cum[k]))
    cuts = sorted(cuts)
    spans = [(s0 + clear, s1 - clear) for s0, s1 in zip(cuts, cuts[1:]) if s1 - s0 >= 2 * clear]
    return spans, cum


def _stations(points, junctions, step, clear):
    """Arclength stations at `step`, centred in each run between junctions."""
    spans, cum = _spans(points, junctions, clear)
    out = []
    for lo, hi in spans:
        span = hi - lo
        n = math.floor(span / step + 1e-9) + 1
        start = lo + (span - step * (n - 1)) / 2
        out.extend(start + step * m for m in range(n))
    return out, cum


def _verge_chain(lo, hi, fits):
    """Stations in [lo, hi] spaced VERGE_GAP apart where fits(s, m) allows.

    Each next station is searched within VERGE_GAP of the last one (nearest
    VERGE_STEP first), so a lamp in the way only nudges the tree. Where no
    station fits, the chain restarts past the obstacle.
    """
    out = []
    step = VERGE_SEARCH
    s = lo
    while s <= hi + 1e-9:          # first station of a chain
        if fits(s, len(out)):
            out.append(s)
            break
        s += step
    while out:
        last = out[-1]
        cands = []
        k = 0
        while last + VERGE_GAP[0] + k * step <= min(hi, last + VERGE_GAP[1]) + 1e-9:
            cands.append(last + VERGE_GAP[0] + k * step)
            k += 1
        if not cands:
            break
        cands.sort(key=lambda c: abs(c - last - VERGE_STEP))
        hit = next((c for c in cands if fits(c, len(out))), None)
        if hit is None:
            s = last + VERGE_GAP[1] + step
            while s <= hi + 1e-9 and not fits(s, len(out)):
                s += step
            if s > hi + 1e-9:
                break
            hit = s
        out.append(hit)
    return out


def _at(points, cum, s):
    """Point and unit direction at arclength s."""
    for k in range(len(points) - 1):
        if s <= cum[k + 1] or k == len(points) - 2:
            seg = cum[k + 1] - cum[k]
            t = 0.0 if seg < EPS else min(1.0, max(0.0, (s - cum[k]) / seg))
            return _lerp(points[k], points[k + 1], t), _unit(points[k], points[k + 1])
    return points[0], (1.0, 0.0)


def _far_from(p, pts, r):
    return all(_dist(p, q) >= r - 1e-6 for q in pts)


def _lamps_and_verges(routes, roads, check):
    junctions = _junctions(routes, roads)
    lamps, verges = [], []
    for r in routes:
        if r["cls"] not in ("main", "street"):
            continue
        pts = [tuple(p) for p in r["points"]]
        half = CLASS_WIDTH[r["cls"]] / 2
        off = half + LAMP_OFFSET
        stations, cum = _stations(pts, junctions, LAMP_STEP, JUNCTION_CLEAR)
        mine = []
        for s in stations:
            c, u = _at(pts, cum, s)
            n = (-u[1], u[0])
            for side in (1, -1):
                p = (c[0] + n[0] * side * off, c[1] + n[1] * side * off)
                if not check.point(*p) or not roads.clear(p, LAMP_OFFSET - 0.05):
                    continue
                if not _far_from(p, junctions, JUNCTION_CLEAR):
                    continue
                lamps.append((p[0], p[1], _yaw((-n[0] * side, -n[1] * side))))
                mine.append(p)
        if r["cls"] != "main":
            continue
        spans, cum = _spans(pts, junctions, JUNCTION_CLEAR)

        def verge_at(s, m):
            c, u = _at(pts, cum, s)
            n = (-u[1], u[0])
            side = 1 if m % 2 == 0 else -1
            return (c[0] + n[0] * side * off, c[1] + n[1] * side * off)

        def fits(s, m):
            p = verge_at(s, m)
            return (check.point(*p) and roads.clear(p, LAMP_OFFSET - 0.05)
                    and _far_from(p, junctions, JUNCTION_CLEAR)
                    and _far_from(p, mine, VERGE_LAMP_CLEAR))

        for lo, hi in spans:
            verges.extend(verge_at(s, m) for m, s in enumerate(_verge_chain(lo, hi, fits)))
    return lamps, verges


def _walls_and_gates(compounds, roads, check):
    def ok(x, z):
        return check.point(x, z) and roads.clear((x, z), WALL_ROAD_CLEAR)

    walls, gates = [], []
    for ring in compounds:
        closed = list(ring) + [ring[0]]
        runs = _clip(closed, ok)
        if len(runs) > 1 and _dist(runs[0][0], closed[0]) < EPS and _dist(runs[-1][-1], closed[0]) < EPS:
            runs = [runs[-1] + runs[0][1:]] + runs[1:-1]
        walls.extend(run for run in runs if _length(run) >= WALL_MIN)
        best = None
        n = len(ring)
        for k in range(n):
            a, b = ring[k], ring[(k + 1) % n]
            length = _dist(a, b)
            if length < 3.0:
                continue
            m = _mid(a, b)
            near = roads.nearest(m, GATE_REACH + 3.0)
            if near is None or near[0] > GATE_REACH:
                continue
            if best is None or length > best[0]:
                best = (length, m, a, b, near[1])
        if best is None:
            continue
        _, m, a, b, q = best
        u = _unit(a, b)
        nrm = (u[1], -u[0])
        if (q[0] - m[0]) * nrm[0] + (q[1] - m[1]) * nrm[1] < 0:
            nrm = (-nrm[0], -nrm[1])
        if ok(*m):
            gates.append((m[0], m[1], _yaw(nrm)))
    return walls, gates


def facilities(routes, blocks, elements, context, lots=None):
    """Street furniture for one area.

    walls: compound boundaries (school, hospital, university, place of
    worship) cut back from roads; gates: one at the midpoint of each
    compound's longest street-facing side; lamps: both sides of main streets
    and streets every LAMP_STEP; verges: tree points along main streets every
    VERGE_STEP, alternating sides; plazas: squares and pedestrian areas.
    Everything passes the grid, tower and guard checks and keeps
    JUNCTION_CLEAR from junctions. With `lots`, nothing stands inside a house
    (grown by 0.1); verge trees then step around houses like around lamps.
    `blocks` is accepted for symmetry with the other steps; furniture is
    placed from routes and elements alone.
    """
    check = _Checker(context)
    if lots:
        check.free = _clear_of_lots(lots)
    feat = _features(elements)
    roads = _Roads(routes, context)
    lamps, verges = _lamps_and_verges(routes, roads, check)
    walls, gates = _walls_and_gates(feat["compounds"], roads, check)
    check.free = None   # squares carry no houses; a house edge may brush one
    check.use_avoid = False   # ...and paths may cross a square
    plazas = []
    for ring in feat["plazas"]:
        if all(check.point(*p) for p in ring) and check.point(*_centroid(ring)):
            plazas.append(list(ring))
    return {"walls": walls, "gates": gates, "lamps": lamps, "plazas": plazas, "verges": verges}


# ---------------------------------------------------------------------------
# 9. One area end to end
# ---------------------------------------------------------------------------

def _clear_of_lots(lots, grow=0.1):
    """ok(x, z): False inside any lot rectangle grown by `grow`."""
    cell = 8.0
    buckets = defaultdict(list)
    rects = []
    for lot in lots:
        _, x, z, yaw, s, _ = lot
        poly = _rect(x, z, yaw, HOUSE_HW * s + grow, HOUSE_HD * s + grow)
        box = _bbox(poly)
        for ix in range(math.floor(box[0] / cell), math.floor(box[2] / cell) + 1):
            for iz in range(math.floor(box[1] / cell), math.floor(box[3] / cell) + 1):
                buckets[(ix, iz)].append(len(rects))
        rects.append(poly)

    def ok(x, z):
        for k in buckets.get((math.floor(x / cell), math.floor(z / cell)), ()):
            if _inside((x, z), rects[k]):
                return False
        return True

    return ok


LOT_ROAD_CLEAR = 0.15   # any road keeps this far past its edge from a house (web tight rule)
def _lot_clear(lot, roads):
    """False if any road (not only the block's own edges) comes too close to the lot."""
    poly = _lot_rect(lot)
    center = (lot[1], lot[2])
    reach = HOUSE_HW + HOUSE_HD + 3.0
    for a, b, half, _ in roads.near(center, reach):
        if _poly_seg_dist(poly, a, b) < half + LOT_ROAD_CLEAR:
            return False
    return True


# Open frontage: street faces with no closed block behind them.
OPEN_CLASSES = ("main", "street", "lane")
OPEN_BACK_CLEAR = 1.2   # the back of an open-frontage lot keeps this far past other roads' edges
OPEN_JUNCTION_REACH = 6.0   # junctions this close to a segment's line cut its frontage
OPEN_SCALE_STEP = 0.02


class _PolyIndex:
    """Bucket index over convex polygons for overlap tests."""

    def __init__(self, polys=(), cell=8.0):
        self.cell = cell
        self.buckets = defaultdict(list)
        self.polys = []
        for p in polys:
            self.add(p)

    def _cells(self, box):
        c = self.cell
        for ix in range(math.floor(box[0] / c), math.floor(box[2] / c) + 1):
            for iz in range(math.floor(box[1] / c), math.floor(box[3] / c) + 1):
                yield (ix, iz)

    def add(self, poly):
        k = len(self.polys)
        self.polys.append(poly)
        for cell in self._cells(_bbox(poly)):
            self.buckets[cell].append(k)

    def overlaps(self, poly):
        seen = set()
        for cell in self._cells(_bbox(poly)):
            for k in self.buckets.get(cell, ()):
                if k not in seen:
                    seen.add(k)
                    if _sat_overlap(poly, self.polys[k]):
                        return True
        return False


def _in_rings(poly, center, rings):
    """True if the polygon reaches into any block ring."""
    box = _bbox(poly)
    for ring, rbox in rings:
        if not _bbox_overlap(box, rbox):
            continue
        if any(_inside(p, ring) for p in list(poly) + [center]):
            return True
        n = len(ring)
        for k in range(n):
            if _poly_seg_dist(poly, ring[k], ring[(k + 1) % n]) < 1e-6:
                return True
    return False


def open_frontage(routes, found, lots, elements, area_key, context, roads=None, stats=None):
    """Single-row lots on route faces that no closed block lies behind.

    For every main street, street and lane segment and each side, houses are
    laid as frontage_lots lays a block edge: building line at half width +
    SETBACK, scale 0.50-0.62 fitted with LOT_GAP, front to the street. The
    stretch within JUNCTION_CLEAR of a junction is skipped (corners belong to
    blocks). A lot shrinks (never below SCALE_MIN) until its back keeps
    OPEN_BACK_CLEAR past every other road; it must stay out of every block
    ring, clear of the other lots, and pass the grid, tower, guard, avoid-path,
    leave-blank and road checks. Returns finished lots (kind and height set).
    """
    context = context or {}
    check = _Checker(context)
    roads = roads or _Roads(routes, context)
    junctions = _junctions(routes, roads)
    jindex = _SegIndex([(p, p) for p in junctions], cell=8.0)
    rings = [([tuple(p) for p in b["ring"]], _bbox(b["ring"])) for b in found]
    taken = _PolyIndex(_lot_rect(lot) for lot in lots)
    w_min = 2 * HOUSE_HW * SCALE_MIN
    segs = []
    for ri, r in enumerate(routes):
        if r["cls"] not in OPEN_CLASSES:
            continue
        pts = [tuple(p) for p in r["points"]]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            if _dist(a, b) >= w_min:
                segs.append((CLASS_RANK[r["cls"]], _dist(a, b), ri, k, a, b, r["cls"]))
    segs.sort(key=lambda g: (-g[0], -g[1], g[2], g[3]))
    out, counts = [], defaultdict(int)
    for _, length, ri, k, a, b, cls in segs:
        half = CLASS_WIDTH[cls] / 2
        sb = half + SETBACK
        u = _unit(a, b)
        # Stretches of the segment free of junctions.
        cuts = []
        for j in jindex.near(min(a[0], b[0]) - OPEN_JUNCTION_REACH, min(a[1], b[1]) - OPEN_JUNCTION_REACH,
                             max(a[0], b[0]) + OPEN_JUNCTION_REACH, max(a[1], b[1]) + OPEN_JUNCTION_REACH):
            p = junctions[j]
            q = (p[0] - a[0], p[1] - a[1])
            t = q[0] * u[0] + q[1] * u[1]
            if abs(_cross(u, q)) <= OPEN_JUNCTION_REACH and -JUNCTION_CLEAR < t < length + JUNCTION_CLEAR:
                cuts.append((t - JUNCTION_CLEAR, t + JUNCTION_CLEAR))
        free = [(0.0, length)]
        for c0, c1 in cuts:
            free = [piece for lo, hi in free
                    for piece in ((lo, min(hi, c0)), (max(lo, c1), hi)) if piece[1] - piece[0] > EPS]
        edge = {"a": a, "b": b, "cls": cls, "width": CLASS_WIDTH[cls]}
        pseudo = {"edges": [edge]}
        for side in (1, -1):
            n = (-u[1] * side, u[0] * side)
            mid = _mid(a, b)
            probe = (mid[0] + n[0] * (sb + 0.5), mid[1] + n[1] * (sb + 0.5))
            if any(_inside(probe, ring) for ring, rbox in rings
                   if rbox[0] <= probe[0] <= rbox[2] and rbox[1] <= probe[1] <= rbox[3]):
                counts["sideInBlock"] += 1
                continue
            yaw = _yaw((-n[0], -n[1]))
            for t0, t1 in free:
                fit = _fit(t1 - t0, SCALE_MIN, SCALE_MAX)
                if fit is None:
                    continue
                count, s0, rest = fit
                w = 2 * HOUSE_HW * s0
                for m in range(count):
                    t = t0 + rest / 2 + w / 2 + m * (w + LOT_GAP)
                    counts["candidates"] += 1
                    s = s0
                    placed = None
                    while s >= SCALE_MIN - 1e-9:
                        off = sb + HOUSE_HD * s
                        x = a[0] + u[0] * t + n[0] * off
                        z = a[1] + u[1] * t + n[1] * off
                        lot = (None, x, z, yaw, s, None)
                        poly = _lot_rect(lot)
                        if _back_clear(poly, (x, z), roads, ri, a, b):
                            placed = (lot, poly)
                            break
                        s -= OPEN_SCALE_STEP
                    if placed is None:
                        counts["backRoad"] += 1
                        continue
                    lot, poly = placed
                    if _in_rings(poly, (lot[1], lot[2]), rings):
                        counts["inBlock"] += 1
                        continue
                    if taken.overlaps(poly):
                        counts["overlap"] += 1
                        continue
                    if not check.rect(poly, (lot[1], lot[2])):
                        counts["context"] += 1
                        continue
                    kinds = assign_kinds([lot], pseudo, elements, area_key)
                    if not kinds:
                        counts["blank"] += 1
                        continue
                    if not _lot_clear(kinds[0], roads):
                        counts["roads"] += 1
                        continue
                    taken.add(poly)
                    out.append(kinds[0])
    if stats is not None:
        stats["openFrontage"] = dict(counts, lots=len(out))
    return out


def _back_clear(poly, center, roads, ri, a, b):
    """The lot keeps OPEN_BACK_CLEAR past every road but its own segment and its neighbours."""
    reach = HOUSE_HW + HOUSE_HD + 3.0 + OPEN_BACK_CLEAR
    for c, d, half, rj in roads.near(center, reach):
        if rj == ri and ({c, d} & {a, b}):
            continue    # own segment or the next piece of the same road
        if _poly_seg_dist(poly, c, d) < half + OPEN_BACK_CLEAR:
            return False
    return True


# Existing street blocks can predate the landmarks fitted into the map.
# Keep the approved houses and routes intact; the web pass uses these
# alternative sites only when a landmark now occupies a primary site.
def reserve_frontage(routes, lots, elements, area_key, context):
    """Find unoccupied, buildable frontages on the existing OSM street lines.

    Sample both sides of bends at half-unit intervals. A compact house may
    straddle two nearly collinear edges, so test its complete footprint against
    every nearby road. Keep half a unit of pavement after coordinate rounding.
    """
    roads = _Roads(routes, context)
    check = _Checker(context)
    voids = [(ring, box) for ring, box, _ in _features(elements)["voids"]]
    taken = _PolyIndex(_lot_rect(lot) for lot in lots)
    scale = SCALE_MIN
    hw, hd = HOUSE_HW * scale, HOUSE_HD * scale
    pavement = 0.5
    reserve = []
    for route in routes:
        cls, points = route["cls"], route["points"]
        width = CLASS_WIDTH[cls]
        offset = width / 2 + pavement + 0.04 + hd
        for a, b in zip(points, points[1:]):
            length = _dist(a, b)
            if length < 1:
                continue
            edge = {"edges": [{"a": a, "b": b, "cls": cls, "width": width}]}
            ux, uz = _unit(a, b)
            for nx, nz in ((uz, -ux), (-uz, ux)):
                yaw = round(_yaw((-nx, -nz)), 4)
                for step in range(math.floor(length / 0.5) + 1):
                    x = round(a[0] + ux * step * 0.5 + nx * offset, 2)
                    z = round(a[1] + uz * step * 0.5 + nz * offset, 2)
                    center = (x, z)
                    if taken.overlaps(_rect(x, z, yaw, hw + LOT_GAP, hd + LOT_GAP)):
                        continue
                    poly = _rect(x, z, yaw, hw, hd)
                    if not check.rect(poly, center) or _in_rings(poly, center, voids):
                        continue
                    if any(_poly_seg_dist(poly, p, q) < half + pavement
                           for p, q, half, _ in roads.near(center, HOUSE_HW + HOUSE_HD + 3)):
                        continue
                    kinds = assign_kinds([(None, x, z, yaw, scale, None)], edge, elements, area_key)
                    if kinds:
                        kind, _, _, _, _, height = kinds[0]
                        reserve.append([kind, x, z, yaw, scale, round(height, 3)])
                        taken.add(poly)
    return reserve


def layout(area_key, elements, context, stats=None):
    """Routes, lots and furniture for one area (coordinates rounded to 0.01).

    Returns {"routes": [{"cls", "points"}], "lots": [[kind, x, z, yaw, scale, height]],
    "walls": [[[x, z], ...]], "gates": [[x, z, yaw]], "lamps": [[x, z, yaw]],
    "plazas": [[[x, z], ...]], "verges": [[x, z]]}.
    Lots any road comes too close to are dropped as a safety net (block
    edges follow the roads, so this should be rare); their count goes to
    stats["lotsDroppedByRoads"] when a `stats` dict is passed. Route faces
    with no block behind them then get a single row (open_frontage();
    its counts go to stats["openFrontage"]). Furniture inside lots is
    dropped too.
    """
    context = context or {}
    routes = network(elements, context)
    found = blocks(routes, context)
    roads = _Roads(routes, context)
    lots, dropped = [], 0
    for b in found:
        for lot in assign_kinds(frontage_lots(b, context), b, elements, area_key):
            if _lot_clear(lot, roads):
                lots.append(lot)
            else:
                dropped += 1
    lots.extend(open_frontage(routes, found, lots, elements, area_key, context, roads, stats))
    if stats is not None:
        stats["lotsDroppedByRoads"] = dropped
    fac = facilities(routes, found, elements, context, lots)
    walls, gates, lamps, verges = fac["walls"], fac["gates"], fac["lamps"], fac["verges"]

    def r2(v):
        return round(v + 0.0, 2) + 0.0

    def pt(p):
        return [r2(p[0]), r2(p[1])]

    return {
        "routes": [{"cls": r["cls"], "points": [pt(p) for p in r["points"]]} for r in routes],
        "lots": [[k, r2(x), r2(z), round(yaw, 4), round(s, 4), round(h, 3)]
                 for k, x, z, yaw, s, h in lots],
        "walls": [[pt(p) for p in w] for w in walls],
        "gates": [[r2(x), r2(z), round(yaw, 4)] for x, z, yaw in gates],
        "lamps": [[r2(x), r2(z), round(yaw, 4)] for x, z, yaw in lamps],
        "plazas": [[pt(p) for p in ring] for ring in fac["plazas"]],
        "verges": [pt(p) for p in verges],
    }
