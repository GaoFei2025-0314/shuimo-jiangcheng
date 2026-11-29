"""Street geometry for the three core districts (pure Python, stdlib only).

Turns raw OpenStreetMap ways (Overpass `out geom tags`) into a cleaned road
network and cuts it into street blocks. It runs unchanged in unit tests and
inside Blender, so it must not import bpy or third-party packages.

Every public function takes a per-area context:
    {"grid": <grid dict or None>, "handStreets": [...], "towers": [...], "guards": [...]}
grid=None means every point is buildable land.

Sections:
    1. Constants, projection and the land grid
    2. Small vector helpers
    3. Road network cleaning      -> network()
    4. Planar graph and street blocks -> blocks()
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
    """Drop vertices between straight runs of the same edge class."""
    pts, inf = list(points), list(info)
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
            if abs(turn) < COLLINEAR_DEG:
                pts.pop(i)
                inf.pop(i)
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


def blocks(routes, context):
    """Cut routes (plus hand streets and, with a grid, the shore) into blocks.

    Block = {"ring": [(x, z), ...] counter-clockwise in (x, z),
             "edges": [{"a", "b", "cls", "width"}] with edges[i] = ring[i] -> ring[i+1],
             "area": net area after half road widths are taken off}.
    Edge cls is a road class, "hand" for hand-drawn streets or "shore".
    With a grid, faces touching the grid border and faces bounded only by
    shore are not blocks. Route pieces left inside a block (isolated loops,
    merged-away edges, dead ends) are removed from `routes` in place.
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
    routes[:] = _drop_enclosed(routes, rings)
    out.sort(key=lambda b: (min(p[1] for p in b["ring"]), min(p[0] for p in b["ring"])))
    return out
