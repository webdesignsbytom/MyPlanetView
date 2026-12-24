# Grytviken, South Georgia, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the
# Norwegian whalers' church of 1913 turned three-quarters to the camera, its white weatherboards lapped course on
# course on a concrete footing, corner boards, fascias and barge boards, the pointed windows down both sides set
# back inside proud white frames with their sills and glazing bars, the steep roof of dark slates in courses; the
# tower rising from the front gable, its pointed window, the belfry with its louvre boards slanting in the pointed
# openings, the cornice, the slender eight-sided spire laid in shingles with its gilt ball and cross; the porch at
# the tower's foot with its pointed double doors under a glazed head, its own roof and steps; the little chancel
# behind. Beyond it what is left of the whaling station: rusted oil tanks with their riveted plate bands, roofs and
# ladders, and a long shed of corrugated iron, rib by rib, its windows broken. The old whale-catcher Petrel lies
# beached and listing at the shore: her hull with its rubbing strake and bulwarks, the deckhouse and its portholes,
# the wheelhouse and its windows, the funnel, the foremast with its crow's nest, the gangway to the gun platform at
# the bow and the harpoon gun on it. Elephant seals sprawled on the shingle, a crowd of king penguins, visitors;
# King Edward Cove in front, the tussock grass rising to snowy mountains behind, inside the rim.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band; the cove runs out over the edge, matte there.
# Run: blender -b --factory-startup -P south-georgia.py -- south-georgia-1024.png 1024 south-georgia.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise

setup(base=False)
BEFORE = set(bpy.data.objects)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a building's own frame (centre, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def world(self, x, y):
        """A point of the current frame in plan metres."""
        return self.cx + x * self.c - y * self.s, self.cy + x * self.s + y * self.c


def ccw(poly):
    """The outline turned anticlockwise."""
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return poly if a > 0 else poly[::-1]


def sst(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


PL = HPlan(0.036)
S = PL.S
K = Kit(PL)
CX, CY, CA = -5.0, -3.0, math.radians(-30.0)              # the church: its tower's front middle and its turn
TANKS = ((13.0, 6.5, 3.0, 5.6), (20.5, 2.0, 3.4, 6.2), (27.0, 9.0, 3.0, 5.2))     # the oil tanks: x, y, radius, height
SHED = (30.0, -7.0, math.radians(12.0), 12.0, 6.0)                                 # the shed: x, y, turn, length, depth
SHIP = (16.0, -16.0, math.radians(168.0), math.radians(-9.0), -1.4)                # the Petrel: x, y, heading, heel, keel
# the church, in its own frame: x across, y from the tower's front back to the chancel
NW, N0, N1, EAVE, RIDGE = 4.6, 2.9, 19.0, 6.0, 11.8       # the nave
TW, T1, TB, TH, SP = 2.5, 4.6, 12.6, 16.4, 10.5             # the tower: half-width, back, belfry floor, top, spire
CW, C1, CE, CR = 3.0, 23.4, 4.2, 7.2                       # the chancel
PW, P0, PE, PR = 1.6, -2.6, 3.2, 4.8                       # the porch
PADZ = 1.7                                                 # its level terrace on the slope


# ------------------------------------------------------------------ the ground: the cove in front, the shingle shore, the tussock rising behind
def shore(X):
    return -15.0 + 2.5 * math.sin(X / 11.0 + 0.4) + 1.0 * math.sin(X / 4.3)


def sea_d(X, Y):
    """Metres out into the cove from the shore (below 0 inland)."""
    return shore(X) - Y + 0.6 * noise.noise(Vector((X * 0.08, Y * 0.08, 3.0)))


def pad(X, Y):
    """1 on the church's terrace, falling to 0 three metres out from it."""
    u = (X - CX) * math.cos(CA) + (Y - CY) * math.sin(CA)
    v = -(X - CX) * math.sin(CA) + (Y - CY) * math.cos(CA)
    return 1.0 - sst(0.0, 3.0, max(abs(u) - NW - 0.8, P0 - 2.4 - v, v - C1 - 0.8, 0.0))


def base(x, y):
    X, Y = x / S, y / S
    s = sea_d(X, Y)
    if s > 0.0:
        return 0.0
    fade = 1.0 - sst(PL.reach - 7.0, PL.reach - 0.5, math.hypot(X, Y))
    h = 1.4 * sst(0.0, 7.0, -s) + 3.0 * sst(2.0, 24.0, Y) + 0.15 * sst(0.0, 4.0, -s) * noise.noise(Vector((X / 6.0, Y / 6.0, 1.0)))
    w = pad(X, Y)
    return (h * (1.0 - w) + PADZ * w) * fade * S


def cove(name):
    """The cove, its colour following the mesh's 'depth' attribute (0 at the shore, 1 far out)."""
    mat = material(name, '#2b5a72', 0.25, bump=0.05, bump_scale=70, coat=0.15)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    sep = n.new('ShaderNodeSeparateColor')
    l.new(att.outputs['Color'], sep.inputs['Color'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    stops = ((0.0, '#7fa7a8'), (0.1, '#4f8590'), (0.35, '#336a7f'), (0.7, '#24546d'), (1.0, '#1d4760'))
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    l.new(sep.outputs['Red'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


def gravel(X, Y):
    """On the station's gravel or the path from the church down to the shore."""
    if any(math.hypot(X - tx, Y - ty) < r + 2.2 for tx, ty, r, _ in TANKS):
        return True
    sx, sy, sa, sl, sd = SHED
    u, v = (X - sx) * math.cos(sa) + (Y - sy) * math.sin(sa), -(X - sx) * math.sin(sa) + (Y - sy) * math.cos(sa)
    if abs(u) < sl / 2 + 2.0 and abs(v) < sd / 2 + 2.0:
        return True
    ax, ay = CX + 3.2 * math.sin(CA), CY - 3.2 * math.cos(CA)          # the path from the porch's steps to the shore
    bx, by = ax - 1.5, shore(ax - 1.5)
    t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)) < 1.1 + 0.4 * noise.noise(Vector((X * 0.4, Y * 0.4, 5.0)))


land = Land(base=base, grass=('#7d8a4a', '#87935a'), earth='#6e7650', cut='#7a8250')
for (mx, my), rad, ht, sd in (((-0.45, 0.9), 0.37, 0.7, 5), ((0.55, 0.85), 0.36, 0.6, 13), ((0.05, 1.12), 0.25, 0.5, 9)):
    mountain(land, (mx, my), radius=rad, height=ht, seed=sd, snowline=0.12)
SEA, SHINGLE = land.mat(cove('sgCove')), land.mat(material('sgShingle', '#7e7b74', 0.9, vary='#6f6c66', vary_scale=60, bump=0.5, bump_scale=500))


def pick(z, nzv, x, y):
    for f in reversed(land.feats):
        i = f.pick(z, nzv, x, y)
        if i is not None:
            return i
    X, Y = x / S, y / S
    s = sea_d(X, Y)
    if s > 0.0:
        return SEA
    if math.hypot(x, y) > RIM_IN:
        return 0                                           # grass at the rim, so the base's side is grass or water
    if s > -5.5 or gravel(X, Y):
        return SHINGLE
    return 0 if nzv > 0.45 else 1


land.pick = pick
land.build(rings=340, segs=1100)
depth = land.ob.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for vert, c in zip(land.ob.data.vertices, depth.data):
    s = sea_d(vert.co.x / S, vert.co.y / S)
    c.color = (sst(0.0, 20.0, max(s, 0.0)), 0.0, 0.0, 1.0)


def gz(x, y):
    """The ground's height in metres under (x, y) plan metres."""
    return land.z(x * S, y * S) / S


# ------------------------------------------------------------------ materials
def mat(name, c, v, rough=0.85, scale=1.0, bump=0.3, bscale=0.05, hollow=False):
    m = material(name, c, rough, vary=v, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (bscale * S))
    return cavity(m, 0.03, 0.7) if hollow else m


MATS = {'board': mat('sgBoard', '#f2efe8', '#e8e4db', 0.7, 2.0, 0.08, 0.05),
        'trim': mat('sgTrim', '#fbfaf6', '#f3f1ec', 0.6, 2.0, 0.05, 0.05),
        'roof': mat('sgRoof', '#45484d', '#3c3f44', 0.75, 0.6, 0.3, 0.04, True),
        'roofD': mat('sgRoofDark', '#34363a', '#2f3135', 0.75, 0.6, 0.3, 0.04),
        'joint': material('sgJoint', '#26282b', 0.9),
        'sp0': mat('sgSpire0', '#474a50', '#3f4247', 0.75, 0.3, 0.3, 0.03),
        'sp1': mat('sgSpire1', '#3b3e43', '#34373b', 0.75, 0.3, 0.3, 0.03),
        'footing': mat('sgFooting', '#a8a59d', '#9b988f', 0.9, 0.8, 0.3, 0.05, True),
        'glass': material('sgGlass', '#2e3a44', 0.25, coat=0.3),
        'shade': material('sgShade', '#1f1d1b', 0.9),
        'door': mat('sgDoor', '#5d4632', '#523d2b', 0.7, 0.3, 0.2, 0.03),
        'gold': material('sgGold', '#c9a23c', 0.35, metallic=0.85),
        'rust': mat('sgRust', '#7a3f25', '#5e301c', 0.9, 0.6, 0.5, 0.05, True),
        'rust2': mat('sgRust2', '#8f4f2e', '#6e3a22', 0.9, 0.5, 0.5, 0.05, True),
        'rust3': mat('sgRust3', '#5e3424', '#4b2a1d', 0.9, 0.5, 0.5, 0.05, True),
        'iron': material('sgIron', '#2a2a2c', 0.55, metallic=0.5),
        'hull': mat('sgHull', '#3d2c24', '#6b3a22', 0.85, 0.8, 0.4, 0.05, True),
        'deck': mat('sgDeck', '#6e5a48', '#5e4a3a', 0.9, 0.5, 0.4, 0.05),
        'upper': mat('sgUpper', '#c4b39c', '#9a6f4c', 0.85, 0.5, 0.35, 0.05, True),
        'black': material('sgBlack', '#24272b', 0.6),
        'seal0': mat('sgSeal0', '#8f7864', '#7f6a58', 0.55, 0.4, 0.2, 0.05),
        'seal1': mat('sgSeal1', '#7d6a5a', '#6e5d4f', 0.55, 0.4, 0.2, 0.05),
        'pBlack': material('sgPenguinBlack', '#22262c', 0.5),
        'pWhite': material('sgPenguinWhite', '#f3f1ea', 0.5),
        'pOrange': material('sgPenguinOrange', '#eb9a2a', 0.45)}


# ------------------------------------------------------------------ helpers: boards, pointed windows, tiled spires
def rect(role, x, y, nx, ny, d0, d1, u0, u1, z0, z1):
    K.relief(role, x, y, nx, ny, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def boards(ax, ay, bx, by, nx, ny, z0, z1, holes=(), span=None):
    """Weatherboards lapped up a wall from (ax, ay) to (bx, by) facing (nx, ny), z0 to z1, each board's lower edge
    standing out over the one below: holes [(u0, u1, z0, z1)] along the wall left open (a window), span(z) -> (u0, u1)
    the part of a gable a course covers."""
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    n = max(1, round((z1 - z0) / 0.36))
    hc = (z1 - z0) / n
    for c in range(n):
        za, zb = z0 + c * hc, z0 + (c + 1) * hc
        u0, u1 = span(za) if span else (0.0, L)
        cuts = [u0]
        for h0, h1, hb, ht in sorted(holes):
            if zb > hb and za < ht and h1 > u0 and h0 < u1:
                cuts += [max(u0, h0), min(u1, h1)]
        cuts.append(u1)
        for a, b in zip(cuts[::2], cuts[1::2]):
            if b - a > 0.05:
                m = (a + b) / 2
                K.side_prism('board', ax + tx * m, ay + ty * m, nx, ny, b - a, [(-0.02, za), (0.1, za), (0.1, za + 0.04), (0.0, zb)])


FR = 0.16                                                  # a window frame's width


def pointed(w, zt, pk, n=6):
    """A pointed head's curve across an opening w wide springing at zt and rising pk, from its right end to its left."""
    c = (pk * pk - w * w / 4) / w
    R = w / 2 + c
    ph = math.acos(c / R)
    right = [(R * math.cos(ph * i / n) - c, zt + R * math.sin(ph * i / n)) for i in range(n + 1)]
    return right + [(-u, z) for u, z in right[-2::-1]]


def gothic(x, y, nx, ny, z0, w, h, pk, kind='window'):
    """A pointed window or door on the wall facing (nx, ny) at (x, y): its white frame standing well out round the
    pointed head, the glass set back with its glazing bars and the sill (a window), or the panelled leaves under a
    glazed head (a door). Returns the hole it leaves in the boards, along the wall about (x, y)."""
    zt = z0 + h
    W, pko = w + 2 * FR, pk + 1.3 * FR
    rect('trim', x, y, nx, ny, -0.05, 0.3, -W / 2, -w / 2, z0, zt)
    rect('trim', x, y, nx, ny, -0.05, 0.3, w / 2, W / 2, z0, zt)
    K.relief('trim', x, y, nx, ny, -0.05, 0.3, ccw(pointed(w, zt, pk)[::-1] + pointed(W, zt, pko)))
    if kind == 'door':
        K.relief('shade', x, y, nx, ny, -0.05, -0.01, [(-w / 2, z0), (w / 2, z0)] + pointed(w, zt, pk))
        for u0, u1 in ((-w / 2, -0.02), (0.02, w / 2)):
            rect('door', x, y, nx, ny, -0.05, 0.06, u0, u1, z0, zt - 0.06)
            for k in range(2):
                za = z0 + 0.18 + k * (h - 0.3) / 2
                rect('door', x, y, nx, ny, 0.06, 0.1, u0 + 0.1, u1 - 0.1, za + 0.06, za + (h - 0.3) / 2 - 0.06)
        rect('trim', x, y, nx, ny, -0.05, 0.1, -w / 2, w / 2, zt - 0.06, zt + 0.04)
        K.relief('glass', x, y, nx, ny, -0.05, 0.04, [(-w / 2, zt), (w / 2, zt)] + pointed(w, zt, pk)[1:-1])
        return (-W / 2 - 0.02, W / 2 + 0.02, z0 - 0.2, zt + pko + 0.05)
    rect('trim', x, y, nx, ny, -0.05, 0.4, -W / 2 - 0.1, W / 2 + 0.1, z0 - 0.16, z0)            # the sill
    K.relief('glass', x, y, nx, ny, -0.05, 0.04, [(-w / 2, z0), (w / 2, z0)] + pointed(w, zt, pk))
    rect('trim', x, y, nx, ny, 0.0, 0.1, -0.03, 0.03, z0, zt + pk - 0.06)                     # the glazing bars
    for zr in (z0 + h / 3, z0 + 2 * h / 3, zt):
        rect('trim', x, y, nx, ny, 0.0, 0.1, -w / 2, w / 2, zr - 0.025, zr + 0.025)
    return (-W / 2 - 0.02, W / 2 + 0.02, z0 - 0.2, zt + pko + 0.05)


def louvred(x, y, nx, ny, z0, w, h, pk):
    """A belfry opening: its pointed white frame, dark inside, the louvre boards slanting across it."""
    zt = z0 + h
    W, pko = w + 2 * FR, pk + 1.3 * FR
    rect('trim', x, y, nx, ny, -0.05, 0.3, -W / 2, -w / 2, z0, zt)
    rect('trim', x, y, nx, ny, -0.05, 0.3, w / 2, W / 2, z0, zt)
    K.relief('trim', x, y, nx, ny, -0.05, 0.3, ccw(pointed(w, zt, pk)[::-1] + pointed(W, zt, pko)))
    rect('trim', x, y, nx, ny, -0.05, 0.36, -W / 2 - 0.08, W / 2 + 0.08, z0 - 0.14, z0)
    K.relief('shade', x, y, nx, ny, -0.05, 0.02, [(-w / 2, z0), (w / 2, z0)] + pointed(w, zt, pk))
    z = z0 + 0.2
    while z < zt:
        K.side_prism('trim', x, y, nx, ny, w, [(0.0, z), (0.24, z - 0.13), (0.24, z - 0.07), (0.0, z + 0.06)])
        z += 0.3
    return (-W / 2 - 0.1, W / 2 + 0.1, z0 - 0.2, zt + pko + 0.05)


def section(prof):
    """A roof's section [(apothem, height)] as a function of slant length: (apothem, height, normal's r, normal's z)."""
    seg = [0.0]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        seg.append(seg[-1] + math.hypot(r1 - r0, h1 - h0))

    def at(l):
        i = 0
        while i < len(prof) - 2 and l > seg[i + 1]:
            i += 1
        (r0, h0), (r1, h1) = prof[i], prof[i + 1]
        d = seg[i + 1] - seg[i]
        f = (l - seg[i]) / d
        return r0 + (r1 - r0) * f, h0 + (h1 - h0) * f, (h1 - h0) / d, -(r1 - r0) / d
    return at, seg[-1]


def tiled(cx, cy, z0, prof, sides, tile, pattern, roll):
    """A spire of `sides` faces about (cx, cy) from z0, its section prof [(apothem, height)] from the eaves up, laid
    shingle by shingle: each course's lower edge standing out over the one below, the tones by pattern(column,
    course), a dark body under them showing in the joints, and rolls up the hips."""
    at, L = section(prof)
    tn = math.tan(math.pi / sides)
    cr = 1.0 / math.cos(math.pi / sides)
    body = K.bm('joint')
    corners = [math.pi / sides + 2 * math.pi * k / sides for k in range(sides)]
    for (ra, ha), (rb, hb) in zip(prof, prof[1:]):         # the body in stacked frusta, each its own closed solid
        add_prism(body, [body.verts.new(PL.p(cx + ra * cr * math.cos(a), cy + ra * cr * math.sin(a), z0 + ha)) for a in corners],
                  [body.verts.new(PL.p(cx + rb * cr * math.cos(a), cy + rb * cr * math.sin(a), z0 + hb)) for a in corners])
    courses = max(1, round(L / tile))
    lc = L / courses
    for k in range(sides):
        th = 2 * math.pi * k / sides
        ex, ey, tx, ty = math.cos(th), math.sin(th), -math.sin(th), math.cos(th)

        def pt(r, h, u, out, nr, nh):
            return PL.p(cx + ex * (r + nr * out) + tx * u, cy + ey * (r + nr * out) + ty * u, z0 + h + nh * out)
        for j in range(courses):
            r0, h0, nr0, nh0 = at(j * lc + 0.03)
            r1, h1, nr1, nh1 = at((j + 1) * lc - 0.03)
            w0, w1 = r0 * tn, r1 * tn
            if w0 < 0.08:
                continue
            n = max(1, round(2 * w0 / tile))
            for i in range(n):
                f0, f1 = i / n, (i + 1) / n
                ub = (-w0 + 2 * w0 * f0 + 0.03, -w0 + 2 * w0 * f1 - 0.03)
                ut = (-w1 + 2 * w1 * f0 + 0.03 * w1 / w0, -w1 + 2 * w1 * f1 - 0.03 * w1 / w0)
                bm = K.bm(pattern(i - n // 2, j))
                inner = [bm.verts.new(pt(r0, h0, ub[0], 0.0, nr0, nh0)), bm.verts.new(pt(r0, h0, ub[1], 0.0, nr0, nh0)),
                         bm.verts.new(pt(r1, h1, ut[1], 0.0, nr1, nh1)), bm.verts.new(pt(r1, h1, ut[0], 0.0, nr1, nh1))]
                outer = [bm.verts.new(pt(r0, h0, ub[0], 0.13, nr0, nh0)), bm.verts.new(pt(r0, h0, ub[1], 0.13, nr0, nh0)),
                         bm.verts.new(pt(r1, h1, ut[1], 0.03, nr1, nh1)), bm.verts.new(pt(r1, h1, ut[0], 0.03, nr1, nh1))]
                add_prism(bm, inner, outer)
        a = th + math.pi / sides                           # the hip after this face, rolled
        hx, hy = math.cos(a), math.sin(a)
        bm = K.bm(roll)
        for (ra, ha), (rb, hb) in zip(prof, prof[1:]):
            add_prism(bm, *[[bm.verts.new(PL.p(cx + hx * (r * cr + dr) - hy * du, cy + hy * (r * cr + dr) + hx * du, z0 + h + dz))
                             for du, dr, dz in ((-0.16, 0.0, 0.05), (0.0, 0.1, 0.2), (0.16, 0.0, 0.05), (0.0, -0.1, -0.05))] for r, h in ((ra, ha), (rb, hb))])


# ------------------------------------------------------------------ the church, in its own frame: x across, y from the tower's front back to the chancel
PL.set(CX, CY, CA)
FL = max(gz(*PL.world(x, y)) for x in (-NW, 0.0, NW) for y in (P0 - 1.0, N0, 10.0, C1)) + 0.45
PL.set(CX, CY, CA, FL)
print('FLOORDIAG', FL, [round(gz(*PL.world(x, y)), 2) for x in (-NW, 0.0, NW) for y in (P0 - 1.6, P0 - 1.0, N0, 10.0, C1)])
for x0, y0, x1, y1 in ((-NW, N0, NW, N1), (-TW, 0.0, TW, T1), (-CW, N1, CW, C1), (-PW, P0, PW, 0.0)):
    K.box('footing', x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, -3.0, 0.02)
K.box('board', -NW, N0, NW, N1, 0.0, EAVE)
K.prism_y('board', N0, N1, [(-NW, EAVE - 0.05), (NW, EAVE - 0.05), (0.0, RIDGE - 0.3)])
K.prism_y('roof', N0 - 0.5, N1 + 0.5, coursed_profile(-NW - 0.6, NW + 0.6, EAVE - 0.1, 0.0, RIDGE, 16, 0.12))
K.prism_y('roofD', N0 - 0.5, N1 + 0.5, [(-0.2, RIDGE - 0.08), (0.2, RIDGE - 0.08), (0.0, RIDGE + 0.2)])
for s in (-1, 1):
    K.box('trim', s * (NW + 0.48), N0 - 0.5, s * (NW + 0.62), N1 + 0.5, EAVE - 0.42, EAVE - 0.1)       # the fascias
    for yy in (N0, N1):                                    # the corner boards
        K.box('trim', s * NW - 0.14, yy - 0.14, s * NW + 0.14, yy + 0.14, 0.0, EAVE - 0.1)
for yy in (N0 - 0.62, N1 + 0.5):                           # the barge boards
    K.prism_y('trim', yy, yy + 0.12, [(-NW - 0.72, EAVE - 0.5), (-NW - 0.56, EAVE - 0.5), (0.0, RIDGE - 0.12), (NW + 0.56, EAVE - 0.5),
                                       (NW + 0.72, EAVE - 0.5), (0.0, RIDGE + 0.24)])
WV = (5.8, 8.8, 11.8, 14.8, 17.5)                          # the nave's windows down both sides
for s in (-1, 1):
    holes = [(yy - N0 + a, yy - N0 + b, c, d) for yy in WV for a, b, c, d in (gothic(s * NW, yy, s, 0.0, 1.8, 1.1, 2.3, 0.8),)]
    boards(s * NW, N0, s * NW, N1, s, 0.0, 0.0, EAVE - 0.1, holes)
holes = [(NW + x + a, NW + x + b, c, d) for x in (-3.55, 3.55) for a, b, c, d in (gothic(x, N0, 0.0, -1.0, 2.0, 0.75, 1.8, 0.5),)]
boards(-NW, N0, NW, N0, 0.0, -1.0, 0.0, RIDGE - 0.35, holes,
       lambda z: (0.0, 2 * NW) if z < EAVE else (NW - NW * (RIDGE - z) / (RIDGE - EAVE), NW + NW * (RIDGE - z) / (RIDGE - EAVE)))
# the chancel
K.box('board', -CW, N1, CW, C1, 0.0, CE)
K.prism_y('board', N1, C1, [(-CW, CE - 0.05), (CW, CE - 0.05), (0.0, CR - 0.25)])
K.prism_y('roof', N1, C1 + 0.45, coursed_profile(-CW - 0.45, CW + 0.45, CE - 0.1, 0.0, CR, 8, 0.1))
for s in (-1, 1):
    K.box('trim', s * CW - 0.12, C1 - 0.12, s * CW + 0.12, C1 + 0.12, 0.0, CE - 0.1)
    hole = gothic(s * CW, 21.2, s, 0.0, 1.4, 0.85, 1.5, 0.55)
    boards(s * CW, N1, s * CW, C1, s, 0.0, 0.0, CE - 0.1, [(2.2 + hole[0], 2.2 + hole[1], hole[2], hole[3])])
# the tower: boarded, its window, the belfry, the cornice, the spire
K.box('board', -TW, 0.0, TW, T1, 0.0, TH)
OUT = [(-TW, 0.0), (TW, 0.0), (TW, T1), (-TW, T1)]
for s in (-1, 1):
    K.box('trim', s * TW - 0.14, -0.14, s * TW + 0.14, 0.14, 0.0, TB - 0.15)
K.string_course('trim', OUT, TB, out=0.22, h=0.3)
K.cornice('trim', OUT, TH, out=0.4, h=0.6)
win = gothic(0.0, 0.0, 0.0, -1.0, 6.0, 1.0, 2.3, 0.65)
bel = [louvred(x, y, nx, ny, TB + 0.4, 1.5, 1.5, 0.85) for x, y, nx, ny in ((0.0, 0.0, 0.0, -1.0), (-TW, T1 / 2, -1.0, 0.0), (TW, T1 / 2, 1.0, 0.0))]
boards(-TW, 0.0, TW, 0.0, 0.0, -1.0, 0.0, TH - 0.6, [(TW + win[0], TW + win[1], win[2], win[3]), (TW + bel[0][0], TW + bel[0][1], bel[0][2], bel[0][3]),
                                                       (0.0, 2 * TW, TB - 0.2, TB + 0.2)])
for s in (-1, 1):
    boards(s * TW, 0.0, s * TW, T1, s, 0.0, 0.0, TH - 0.6, [(T1 / 2 + bel[1][0], T1 / 2 + bel[1][1], bel[1][2], bel[1][3]), (0.0, T1, TB - 0.2, TB + 0.2)])
tiled(0.0, T1 / 2, TH, [(TW + 0.3, 0.0), (TW - 0.2, 0.7), (0.08, SP)], 8, 0.55, lambda q, j: 'sp1' if (q * 3 + j * 5) % 7 == 0 else 'sp0', 'roofD')
K.blob('gold', 0.0, T1 / 2, TH + SP + 0.3, 0.3)
K.box('gold', -0.07, T1 / 2 - 0.07, 0.07, T1 / 2 + 0.07, TH + SP + 0.5, TH + SP + 2.1)
K.box('gold', -0.5, T1 / 2 - 0.07, 0.5, T1 / 2 + 0.07, TH + SP + 1.4, TH + SP + 1.55)
# the porch at the tower's foot, its doors, roof and steps
K.box('board', -PW, P0, PW, 0.0, 0.0, PE)
K.prism_y('board', P0, 0.0, [(-PW, PE - 0.05), (PW, PE - 0.05), (0.0, PR - 0.2)])
K.prism_y('roof', P0 - 0.45, 0.0, coursed_profile(-PW - 0.45, PW + 0.45, PE - 0.08, 0.0, PR, 6, 0.1))
K.prism_y('trim', P0 - 0.57, P0 - 0.45, [(-PW - 0.55, PE - 0.45), (-PW - 0.4, PE - 0.45), (0.0, PR - 0.1), (PW + 0.4, PE - 0.45), (PW + 0.55, PE - 0.45),
                                         (0.0, PR + 0.22)])
for s in (-1, 1):
    K.box('trim', s * PW - 0.12, P0 - 0.12, s * PW + 0.12, P0 + 0.12, 0.0, PE - 0.1)
door = gothic(0.0, P0, 0.0, -1.0, 0.0, 1.3, 2.0, 0.66, kind='door')
boards(-PW, P0, PW, P0, 0.0, -1.0, 0.0, PR - 0.3, [(PW + door[0], PW + door[1], door[2], door[3])],
       lambda z: (0.0, 2 * PW) if z < PE else (PW - PW * (PR - z) / (PR - PE), PW + PW * (PR - z) / (PR - PE)))
for s in (-1, 1):
    hole = gothic(s * PW, P0 / 2, s, 0.0, 1.2, 0.5, 1.0, 0.35)
    boards(s * PW, P0, s * PW, 0.0, s, 0.0, 0.0, PE - 0.1, [(-P0 / 2 + hole[0], -P0 / 2 + hole[1], hole[2], hole[3])])
g = gz(*PL.world(0.0, P0 - 1.6)) - FL
n = max(1, math.ceil(-g / 0.2))
for i in range(n):                                         # the steps up to the doors
    K.box('footing', -1.2, P0 - 0.35 * (n - i), 1.2, P0, g - 0.3, g + (-g) * (i + 1) / n - 0.02)
PL.set()

# ------------------------------------------------------------------ the whaling station: the oil tanks and the shed
def circle(cx, cy, r, n=40):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


for k, (tx, ty, r, h) in enumerate(TANKS):
    g = min(gz(x, y) for x, y in circle(tx, ty, r, 8)) - 0.5
    top = gz(tx, ty) + h
    K.solid('rust', circle(tx, ty, r), g, top)
    z = g + 1.0
    while z < top - 0.5:                                   # the riveted plate bands
        K.solid('rust3' if k % 2 else 'rust2', circle(tx, ty, r + 0.12), z - 0.1, z + 0.1)
        z += 1.35
    bm = K.bm('rust2')
    add_prism(bm, [bm.verts.new(PL.p(x, y, top)) for x, y in circle(tx, ty, r + 0.15)],
              [bm.verts.new(PL.p(x, y, top + 0.25 * r)) for x, y in circle(tx, ty, 0.5)])
    a = math.radians(-120.0 + 25.0 * k)                    # the ladder, on the side to the camera
    for s in (-1, 1):
        lx, ly = tx + (r + 0.35) * math.cos(a) - s * 0.3 * math.sin(a), ty + (r + 0.35) * math.sin(a) + s * 0.3 * math.cos(a)
        K.box('iron', lx - 0.05, ly - 0.05, lx + 0.05, ly + 0.05, g + 0.5, top + 0.9)
    lx, ly = tx + (r + 0.35) * math.cos(a), ty + (r + 0.35) * math.sin(a)
    z = g + 0.9
    while z < top + 0.8:
        K.turned_box('iron', lx, ly, 0.06, 0.66, z - 0.03, z + 0.03, a)
        z += 0.4
sx, sy, sa, sl, sd = SHED
SG = min(gz(sx + u * math.cos(sa) - v * math.sin(sa), sy + u * math.sin(sa) + v * math.cos(sa)) for u in (-sl / 2, sl / 2) for v in (-sd / 2, sd / 2))
PL.set(sx, sy, sa, SG)
SE, SR = 4.6, 6.4                                          # the shed's eaves and ridge
K.box('rust', -sl / 2, -sd / 2, sl / 2, sd / 2, -0.8, SE)
K.prism_x('rust', -sl / 2, sl / 2, [(-sd / 2, SE - 0.05), (sd / 2, SE - 0.05), (0.0, SR - 0.2)])
K.prism_x('rust3', -sl / 2 - 0.3, sl / 2 + 0.3, [(-sd / 2 - 0.4, SE - 0.2), (0.0, SR), (sd / 2 + 0.4, SE - 0.2), (sd / 2 + 0.4, SE - 0.35), (0.0, SR - 0.15),
                                                 (-sd / 2 - 0.4, SE - 0.35)])
SWIN = (-5.2, -2.6, 0.0, 2.6, 5.2)                         # its windows, the glass long gone
u = -sl / 2 + 0.15
while u < sl / 2 - 0.1:                                    # the corrugations on the front, rib by rib, and on the roof
    if not any(abs(u - w) < 0.75 for w in SWIN):
        K.box('rust2', u - 0.05, -sd / 2 - 0.08, u + 0.05, -sd / 2, 0.0, SE - 0.1)
    else:
        K.box('rust2', u - 0.05, -sd / 2 - 0.08, u + 0.05, -sd / 2, 0.0, 1.6)
        K.box('rust2', u - 0.05, -sd / 2 - 0.08, u + 0.05, -sd / 2, 3.5, SE - 0.1)
    bm = K.bm('rust')
    for sgn in (-1, 1):
        a0, a1 = (sgn * (sd / 2 + 0.4), SE - 0.2 + 0.06), (0.0, SR + 0.06)
        add_prism(bm, [bm.verts.new(PL.p(u + du, a0[0], a0[1] + dz)) for du, dz in ((-0.06, 0.0), (0.06, 0.0), (0.0, 0.08))],
                  [bm.verts.new(PL.p(u + du, a1[0], a1[1] + dz)) for du, dz in ((-0.06, 0.0), (0.06, 0.0), (0.0, 0.08))])
    u += 0.32
for w in SWIN:
    rect('shade', w, -sd / 2, 0.0, -1.0, -0.05, 0.02, -0.7, 0.7, 1.6, 3.5)
    rect('rust3', w, -sd / 2, 0.0, -1.0, -0.05, 0.14, -0.85, 0.85, 1.45, 1.6)
    for uu in (-0.25, 0.25):
        rect('rust3', w, -sd / 2, 0.0, -1.0, -0.05, 0.06, uu - 0.04, uu + 0.04, 1.6, 3.5)
for s in (-1, 1):                                          # its gable ends ribbed too, a big door in the west one
    x = s * sl / 2
    v = -sd / 2 + 0.15
    while v < sd / 2 - 0.1:
        zt = SE - 0.1 + (SR - SE) * (1 - abs(v) / (sd / 2)) - 0.15
        if s > 0 or abs(v) > 1.6:
            K.box('rust2', x, v - 0.05, x + s * 0.08, v + 0.05, 0.0, zt)
        v += 0.32
rect('shade', -sl / 2, 0.0, -1.0, 0.0, -0.05, 0.02, -1.5, 1.5, 0.0, 3.4)
PL.set()

# ------------------------------------------------------------------ the Petrel, beached and listing
L_, B_ = 26.0, 6.0


def sp(u, v, w):
    """A point on the Petrel (u forward from her middle, v to port, w up from her keel) in the plan, heeled and turned."""
    cx, cy, hd, hl, z0 = SHIP
    w0 = w - 2.0
    v1 = v * math.cos(hl) - w0 * math.sin(hl)
    w1 = v * math.sin(hl) + w0 * math.cos(hl) + 2.0
    return PL.p(cx + u * math.cos(hd) - v1 * math.sin(hd), cy + u * math.sin(hd) + v1 * math.cos(hd), z0 + w1)


def half_beam(u):
    t = u / (L_ / 2)
    return max(0.08, B_ / 2 * (1.0 - abs(t) ** (2.2 if t > 0 else 4.0)) ** 0.5)


def sheer(u):
    t = u / (L_ / 2)
    return 3.4 + 1.6 * max(0.0, t) ** 2 + 0.4 * max(0.0, -t) ** 2


def keel(u):
    t = u / (L_ / 2)
    return 1.2 * max(0.0, -t - 0.6) / 0.4 + 2.0 * max(0.0, t - 0.8) / 0.2


def lbox(role, u0, u1, v0, v1, w0, w1):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(sp(u, v, w0)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))],
              [bm.verts.new(sp(u, v, w1)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])


def lcyl(role, u, v, w0, w1, r, n=16):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(sp(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n), w0)) for k in range(n)],
              [bm.verts.new(sp(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n), w1)) for k in range(n)])


STATIONS = [-L_ / 2 + L_ * i / 30 for i in range(31)]


def hull_ring(bm, u, grow=0.0, lift=0.0):
    b, d, wk = half_beam(u) + grow, sheer(u) + lift, keel(u)
    side = [(b * math.cos(math.pi / 2 * k / 6) ** 0.35, d - (d - wk) * math.sin(math.pi / 2 * k / 6)) for k in range(7)]
    return [bm.verts.new(sp(u, v, w)) for v, w in side + [(-v, w) for v, w in side[-2::-1]]]


bm = K.bm('hull')
rings = [hull_ring(bm, u) for u in STATIONS]
bm.faces.new(rings[0][::-1])
bm.faces.new(rings[-1])
for ra, rb in zip(rings, rings[1:]):
    for k in range(len(ra)):
        j = (k + 1) % len(ra)
        bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
for ua, ub in zip(STATIONS, STATIONS[1:]):                 # the deck, the rubbing strake, the bulwarks
    for role, pts in (('deck', lambda u: [(half_beam(u) - 0.12, sheer(u) - 0.05), (-half_beam(u) + 0.12, sheer(u) - 0.05),
                                          (-half_beam(u) + 0.12, sheer(u) + 0.04), (half_beam(u) - 0.12, sheer(u) + 0.04)]),
                      ('rust2', lambda u: [(half_beam(u) - 0.05, sheer(u) - 0.75), (half_beam(u) + 0.14, sheer(u) - 0.75),
                                           (half_beam(u) + 0.14, sheer(u) - 0.5), (half_beam(u) - 0.05, sheer(u) - 0.5)]),
                      ('rust2', lambda u: [(-half_beam(u) + 0.05, sheer(u) - 0.75), (-half_beam(u) - 0.14, sheer(u) - 0.75),
                                           (-half_beam(u) - 0.14, sheer(u) - 0.5), (-half_beam(u) + 0.05, sheer(u) - 0.5)]),
                      ('hull', lambda u: [(half_beam(u) - 0.12, sheer(u)), (half_beam(u), sheer(u)), (half_beam(u), sheer(u) + 1.0),
                                          (half_beam(u) - 0.12, sheer(u) + 1.0)]),
                      ('hull', lambda u: [(-half_beam(u) + 0.12, sheer(u)), (-half_beam(u), sheer(u)), (-half_beam(u), sheer(u) + 1.0),
                                          (-half_beam(u) + 0.12, sheer(u) + 1.0)])):
        if role == 'hull' and ua < -3.0:
            continue
        b = K.bm(role)
        add_prism(b, [b.verts.new(sp(ua, v, w)) for v, w in pts(ua)], [b.verts.new(sp(ub, v, w)) for v, w in pts(ub)])
for u in (-12.0, -10.0, -8.0, -6.0, -4.0):                 # the rail round her stern
    for s in (-1, 1):
        v = s * (half_beam(u) - 0.1)
        lbox('iron', u - 0.05, u + 0.05, v - 0.05, v + 0.05, sheer(u), sheer(u) + 1.0)
lbox('upper', -6.0, 1.5, -2.0, 2.0, 3.3, 5.8)              # the deckhouse, its portholes
for u in (-5.0, -3.4, -1.8, -0.2):
    lbox('rust3', u - 0.24, u + 0.24, 2.0, 2.06, 4.25, 4.73)
    lbox('shade', u - 0.15, u + 0.15, 2.06, 2.1, 4.34, 4.64)
lbox('upper', -1.5, 1.5, -1.6, 1.6, 5.8, 8.0)              # the wheelhouse, its windows, its roof
for u in (-0.9, 0.0, 0.9):
    lbox('glass', u - 0.35, u + 0.35, 1.6, 1.68, 6.7, 7.6)
for v in (-0.9, 0.0, 0.9):
    lbox('glass', 1.5, 1.58, v - 0.35, v + 0.35, 6.7, 7.6)
lbox('rust3', -1.8, 1.8, -1.9, 1.9, 8.0, 8.2)
lcyl('rust', -3.6, 0.0, 5.8, 10.0, 0.85)                   # the funnel, its black top
lcyl('black', -3.6, 0.0, 10.0, 10.6, 0.9)
lcyl('rust2', 4.0, 0.0, sheer(4.0), 13.0, 0.18)            # the foremast and its crow's nest
lcyl('upper', 4.0, 0.0, 11.0, 12.1, 0.55)
lbox('rust2', 1.5, 10.8, -0.4, 0.4, 6.0, 6.14)             # the gangway from the bridge to the gun platform, on its posts
for u in (4.5, 7.5):
    lbox('rust2', u - 0.08, u + 0.08, -0.08, 0.08, sheer(u), 6.0)
GU = 11.4
lcyl('deck', GU, 0.0, sheer(GU) + 0.9, sheer(GU) + 1.15, 1.1)    # the gun platform and the harpoon gun
lcyl('iron', GU, 0.0, sheer(GU) + 1.15, sheer(GU) + 2.0, 0.24)
lbox('iron', GU - 0.6, GU + 1.6, -0.16, 0.16, sheer(GU) + 1.9, sheer(GU) + 2.2)

# ------------------------------------------------------------------ elephant seals and king penguins on the shingle, visitors
sr = random.Random(1913)


def seal(x, y, a, size, bull):
    """An elephant seal sprawled on the shingle: its body a run of rounded folds tapering to the tail flippers, the
    head, and a bull's trunk of a nose."""
    tone = sr.choice(('seal0', 'seal1'))
    bend = sr.uniform(-0.25, 0.25)
    ca, sa_ = math.cos(a), math.sin(a)

    def at(u, v=0.0):
        return x + ca * u * size - sa_ * (bend * u * u + v) * size, y + sa_ * u * size + ca * (bend * u * u + v) * size
    for u, rad in ((-1.0, 0.5), (-0.45, 0.78), (0.15, 0.82), (0.75, 0.66), (1.25, 0.42)):
        bx, by = at(u)
        K.blob(tone, bx, by, gz(bx, by) + 0.25 * rad * size, rad * size, 0.62)
    bx, by = at(-1.5)
    K.blob(tone, bx, by, gz(bx, by) + 0.4 * size, 0.42 * size, 0.85)
    if bull:
        bx, by = at(-1.88)
        K.blob(tone, bx, by, gz(bx, by) + 0.3 * size, 0.2 * size, 1.0)
    for v in (-0.22, 0.22):
        bx, by = at(1.7, v)
        K.blob(tone, bx, by, gz(bx, by) + 0.05 * size, 0.24 * size, 0.3)


def penguin(x, y, a, s=1.6):
    """A king penguin standing: black back and head, white front, the orange patches at its ears and breast, its bill."""
    g = gz(x, y)
    fx, fy = math.cos(a), math.sin(a)
    K.blob('pBlack', x - fx * 0.05 * s, y - fy * 0.05 * s, g + 0.38 * s, 0.22 * s, 1.75)
    K.blob('pWhite', x + fx * 0.07 * s, y + fy * 0.07 * s, g + 0.36 * s, 0.18 * s, 1.75)
    K.blob('pBlack', x + fx * 0.02 * s, y + fy * 0.02 * s, g + 0.86 * s, 0.12 * s)
    K.blob('pOrange', x + fx * 0.12 * s, y + fy * 0.12 * s, g + 0.7 * s, 0.09 * s, 0.9)
    for side in (-1, 1):
        K.blob('pOrange', x + (fx * 0.04 - fy * side * 0.09) * s, y + (fy * 0.04 + fx * side * 0.09) * s, g + 0.83 * s, 0.05 * s, 1.2)
    K.blob('pOrange', x + fx * 0.17 * s, y + fy * 0.17 * s, g + 0.85 * s, 0.06 * s, 0.5)


for x, off, a, bull in ((-16.5, 3.2, 0.3, True), (-13.0, 4.8, 3.3, False), (-10.5, 2.6, 2.6, False), (-7.0, 3.8, 1.2, False), (-3.5, 2.4, 3.4, True),
                        (0.5, 3.4, 0.4, False), (7.0, 3.0, 0.2, False), (9.5, 4.6, 2.9, False)):
    seal(x, shore(x) + off, a, 1.6, bull)
PENGUINS = []
while len(PENGUINS) < 40:
    x, y = sr.uniform(-27.0, -18.0), sr.uniform(0.0, 5.0)
    y += shore(x) + 1.2
    if all(math.hypot(x - px, y - py) > 0.62 for px, py in PENGUINS) and math.hypot(x, y) < PL.reach - 4.0:
        PENGUINS.append((x, y))
        penguin(x, y, -math.pi / 2 + sr.uniform(-1.1, 1.1))
for x, off in ((-12.5, 5.5), (-8.8, 4.2), (1.5, 5.6)):
    penguin(x, shore(x) + off, sr.uniform(0.0, 2 * math.pi))
K.build(MATS, 'sg')
print('PENGUINS', len(PENGUINS) + 3)

# ------------------------------------------------------------------ the tussock grass, people
def open_ground(x, y):
    """Above 0 on the tussock, clear of the shore, the church, the station and the path (tile units in)."""
    X, Y = x / S, y / S
    if sea_d(X, Y) > -5.5 or gravel(X, Y):
        return -1.0
    cx, cy = CX - 10.0 * math.sin(CA), CY + 10.0 * math.cos(CA)
    if math.hypot(X - cx, Y - cy) < 13.0:
        return -1.0
    return (PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02


grass_drifts(land, open_ground, size=0.03, density=2.2, cap=900, seed=31, colours=('#6f7d3e', '#7d8a47', '#66733a'))
SPOTS = [(x, y, gz(x, y)) for x, y in ((-9.5, -9.0), (-6.8, -9.6), (0.5, -8.4), (-13.0, -5.5))]
K.people(SPOTS, PL.people_scale(1.5), seed=1913)
R_TURN = Matrix.Rotation(math.radians(-36.0), 4, 'Z')   # the cove to the camera, the church three-quarters
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('south-georgia')
