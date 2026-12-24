# The Church of the Nativity in Bethlehem, in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres (the convents drawn a little closer, to fit): Justinian's basilica in pale limestone ashlar over the
# grotto of the Nativity: the narthex's plain, fortress-like west front on Manger Square, its great sloping
# buttresses, the outline of Justinian's doorway and inside it the blocked Crusader arch, and in that the tiny
# Door of Humility; the long nave behind, its clerestory's round-arched windows over the aisles' lean-to
# roofs; the transept and its three rounded apses (the trefoil east end), every roof in lead with its
# standing seams; to the north the Franciscans' cloister of St Jerome (its arcades round a garden court and
# the saint's statue), their convent and bell tower, and St Catherine's church with its buttresses, its
# pointed windows and its rose; to the south the Armenian convent round its court and the Greek Orthodox
# convent; Manger Square paved in front, modest, with its lamps; olive groves and cypresses in groups on the
# dry grass round about; visitors.
# Laid out with y along the church (west to east) and x across it (south positive), then turned to the camera.
# Run: blender -b --factory-startup -P church-of-the-nativity.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from hq import window_outline
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.034, origin=(-6.0, 22.5))
S = PL.S
M['nvStone'] = cavity(ashlar('nvStone', '#dccfae', '#c8ba98', '#d0c29f', 1.2, 0.55, S), 0.02, 0.5)
M['nvOld'] = cavity(ashlar('nvOld', '#d1c19c', '#b9aa89', '#c5b590', 0.9, 0.42, S), 0.02, 0.5)       # the west front's older, smaller blocks
M['nvInfill'] = cavity(ashlar('nvInfill', '#c9b995', '#a39372', '#bead89', 0.5, 0.3, S), 0.02, 0.5)   # the blocked arch's small stones
M['nvTrim'] = cavity(material('nvTrim', '#e6dcc4', 0.75, vary='#dad0b7', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.45)
M['nvVous'] = cavity(material('nvVous', '#c0ad87', 0.8, vary='#b4a17c', vary_scale=14, bump=0.12, bump_scale=220), 0.02, 0.45)
M['nvLead'] = material('nvLead', '#939a9d', 0.5, vary='#8f979b', vary_scale=9, bump=0.04, bump_scale=200, metallic=0.25)
M['nvSeam'] = material('nvSeam', '#aab0b2', 0.45, vary='#a0a6a8', vary_scale=9, metallic=0.25)
M['nvDoor'] = material('nvDoor', '#4a3426', 0.7, vary='#3f2c20', vary_scale=30)
M['nvPave'] = ashlar('nvPave', '#e0d6c1', '#cbbfa8', '#d4c9b2', 1.6, 1.6, S)
M['nvPath'] = material('nvPath', '#d3c6a8', 0.95, vary='#c7b99a', vary_scale=60, bump=0.2, bump_scale=500)
M['nvLawn'] = material('nvLawn', '#7f9a4c', 0.9, vary='#738f45', vary_scale=40, bump=0.2, bump_scale=300)
M['nvHedge'] = material('nvHedge', '#4d6b35', 0.85, vary='#5a7a3c', vary_scale=20, bump=0.3, bump_scale=160)
M['nvCypress'] = material('nvCypress', '#2f4a2c', 0.85, vary='#3b5734', vary_scale=7, bump=0.35, bump_scale=120)
M['nvStatue'] = material('nvStatue', '#cfc7b3', 0.7, vary='#c3bba7', vary_scale=20)
M['nvLampGlass'] = material('nvLampGlass', '#f1e4c0', 0.3)
M['nvRoof'] = material('nvRoof', '#d3cab6', 0.9, vary='#c9bfaa', vary_scale=30, bump=0.1, bump_scale=300)   # the flat roofs' plaster
for _m in ('nvStone', 'nvOld', 'nvInfill', 'nvPave'):                    # the joints pressed in more gently
    for _n in M[_m].node_tree.nodes:
        if _n.bl_idname == 'ShaderNodeBump' and abs(_n.inputs['Distance'].default_value - 0.0015) < 1e-6:
            _n.inputs['Strength'].default_value = 0.28
M['nvField'] = rubble('nvField', '#c9bb9b', '#9c8f74', 0.6, 0.4, S, vary='#bdae8d')


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def sdf_rect(x, y, rect):
    x0, y0, x1, y1, rad = rect
    qx = abs(x - (x0 + x1) / 2) - ((x1 - x0) / 2 - rad)
    qy = abs(y - (y0 + y1) / 2) - ((y1 - y0) / 2 - rad)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - rad


def seg_d(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def steps_between(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]


# ------------------------------------------------------------------ the ground: level where the buildings and the square are, the dry hillside round about
PAVE = [(-16.0, -12.5, 14.0, 0.2, 3.0),            # Manger Square
        (13.0, -4.0, 23.0, 0.0, 2.0),              # before the Armenian convent
        (-32.0, -8.6, -15.5, -0.4, 2.5),           # before the cloister and the bell tower
        (-34.0, -1.0, 24.5, 34.3, 0.5),            # under the buildings, their courts and the alley
        (-18.5, 33.5, 18.5, 47.5, 1.0)]            # under the transept
LAWNS = [(-24.4, 4.1, -21.1, 6.15), (-19.9, 4.1, -16.6, 6.15), (-24.4, 7.35, -21.1, 9.4), (-19.9, 7.35, -16.6, 9.4)]   # the cloister garth
PATHS = [[(13.0, -10.5), (19.5, -17.5), (25.0, -25.0), (29.0, -31.0)],
         [(-15.5, -9.0), (-23.0, -15.5), (-30.0, -22.0), (-35.0, -27.0)],
         [(-15.0, 34.3), (-20.5, 45.0), (-16.0, 54.5), (-8.0, 62.0)]]
CORE = [(-34.5, -13.0, 25.0, 34.5, 0.0), (-19.0, 33.5, 24.5, 53.5, 0.0)]


def ground_m(xm, ym):
    d = min(sdf_rect(xm, ym, c) for c in CORE)
    n = mnoise.noise(Vector((xm * 0.06, ym * 0.06, 1.7)))
    return (0.7 * n + 0.25) * sst(1.0, 8.0, d) * (1.0 - sst(36.0, 42.5, PL.r(xm, ym)))


def paved(xm, ym):
    return any(sdf_rect(xm, ym, p) < 0.0 for p in PAVE)


def path_d(xm, ym):
    return min(seg_d(xm, ym, p[k], p[k + 1]) for p in PATHS for k in range(len(p) - 1))


def on_path(xm, ym):
    w = 1.5 * (1.0 - sst(36.0, 41.5, PL.r(xm, ym))) * (1.0 + 0.14 * mnoise.noise(Vector((xm * 0.6, ym * 0.6, 4.4))))
    return path_d(xm, ym) < w


class Ground(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) < RIM_IN:
            xm, ym = to_m(x, y)
            if any(a < xm < c and b < ym < d for a, b, c, d in LAWNS):
                return ILAWN
            if paved(xm, ym):
                return IPAVE
            if on_path(xm, ym):
                return IPATH
        return Land.pick(self, z, nzv, x, y)


land = Ground(base=lambda x, y: ground_m(*to_m(x, y)) * S, grass=('#8f9d55', '#99a65c'), earth='#9c7650', cut='#83623f')
IPAVE = land.mat(M['nvPave'])
IPATH = land.mat(M['nvPath'])
ILAWN = land.mat(M['nvLawn'])
land.build()
K = Kit(PL)


def hz(xm, ym):
    return land.z(*PL.xy(xm, ym)) / S


# ------------------------------------------------------------------ helpers: frames with depth, windows, arcades, lead roofs with standing seams
def frame_outline(w_out, h_out, s_out, w_in, h_in, s_in):
    """A band of wall round an opening, as (u, z) points, open at the foot: outside `s_out`, inside `s_in`."""
    outer = window_outline(w_out, h_out, s_out)
    inner = window_outline(w_in, h_in, s_in)
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


def win(x, y, nx, ny, z, w, h, shape='round', pane='glass', band=0.3, proud=0.22, sill=True):
    """A window set back in its stone surround: the surround standing proud of the wall, the pane behind it, a sill."""
    K.relief('trim', x, y, nx, ny, -0.1, proud, [(u, z + v) for u, v in frame_outline(w + 2 * band, h + band, shape, w, h, shape)])
    K.opening(pane, x, y, z, w, h, nx, ny, shape, 0.08)
    if sill:
        hw = w / 2 + band + 0.15
        K.relief('trim', x, y, nx, ny, -0.1, proud + 0.12, [(-hw, z - 0.25), (hw, z - 0.25), (hw, z), (-hw, z)])


def arcade(role, x0, y0, x1, y1, n, z0, H, aw, ah, th=0.6):
    """n round-arched bays from (x0, y0) to (x1, y1), facing to the right of that line, H high and th thick."""
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    bw = L / n
    for k in range(n):
        t = (k + 0.5) / n
        K.relief(role, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, nx, ny, -th / 2, th / 2,
                 [(u, z0 + v) for u, v in frame_outline(bw, H, 'rect', aw, ah, 'round')])


def pitched(along, a0, a1, b0, b1, ze, zr, t=0.35, over=0.6, seam=0.9):
    """A lead roof pitched over b0..b1, its ridge along `along` ('x' or 'y') from a0 to a1, the eaves at ze and
    the ridge at zr: standing seams down both slopes every `seam` metres and a roll on the ridge."""
    bm_ = (b0 + b1) / 2
    slope = (zr - ze) / (bm_ - b0)
    ze2 = ze - slope * over
    prism = K.prism_y if along == 'y' else K.prism_x
    sides = ((b0 - over, ze2), (b1 + over, ze2))
    for be, zz in sides:
        prism('lead', a0, a1, [(be, zz), (bm_, zr), (bm_, zr + t), (be, zz + t)])
    n = int((a1 - a0) / seam)
    for k in range(1, n):
        a = a0 + (a1 - a0) * k / n
        for be, zz in sides:
            prism('seam', a - 0.07, a + 0.07, [(be, zz + t - 0.03), (bm_, zr + t - 0.03), (bm_, zr + t + 0.12), (be, zz + t + 0.12)])
    prism('seam', a0, a1, [(bm_ - 0.24, zr + t - 0.06), (bm_ + 0.24, zr + t - 0.06), (bm_ + 0.24, zr + t + 0.13), (bm_, zr + t + 0.27), (bm_ - 0.24, zr + t + 0.13)])


def lean_to(along, a0, a1, hi, lo, t=0.35, seam=0.9):
    """A lead lean-to roof along `along` from a0 to a1, from (b, z) `hi` down to `lo`, seamed down its slope."""
    prism = K.prism_y if along == 'y' else K.prism_x
    (bh, zh), (bl, zl) = hi, lo
    prism('lead', a0, a1, [(bh, zh), (bl, zl), (bl, zl + t), (bh, zh + t)])
    n = int((a1 - a0) / seam)
    for k in range(1, n):
        a = a0 + (a1 - a0) * k / n
        prism('seam', a - 0.07, a + 0.07, [(bh, zh + t - 0.03), (bl, zl + t - 0.03), (bl, zl + t + 0.12), (bh, zh + t + 0.12)])


def rib(a, b, w=0.14, t=0.15):
    """A standing seam from a to b (metres), on the surface under that line."""
    d = Vector(b) - Vector(a)
    side = d.cross(Vector((0.0, 0.0, 1.0))).normalized() * (w / 2)
    up = side.cross(d).normalized()
    if up.z < 0.0:
        up = -up
    bm = K.bm('seam')

    def quad(p):
        return [bm.verts.new(PL.p(*q)) for q in (p - side, p + side, p + side + up * t, p - side + up * t)]
    add_prism(bm, quad(Vector(a) - up * 0.04), quad(Vector(b) - up * 0.04))


def apse(cx, cy, facing, r=5.5, h=10.5, rise=3.6):
    """One of the trefoil's rounded apses, its half cone of lead seamed to its apex, windows between its lesenes."""
    K.apse(cx, cy, r, h, rise, facing, wall='stone', roof='lead', trim='trim', recess='dark', bays=4, windows=(), plinth=0.8)
    f = math.radians(facing)
    for k in range(2, 23, 2):
        a = f - math.pi / 2 + math.pi * k / 24
        rib((cx + (r + 0.45) * math.cos(a), cy + (r + 0.45) * math.sin(a), h - 0.05), (cx, cy, h - 0.05 + rise))
    for d in (-67.5, -22.5, 22.5, 67.5):
        a = f + math.radians(d)
        win(cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), 4.0, 0.95, 2.3, 'round', band=0.26)


def parapet_x(x0, x1, y0, y1, z, h=0.8):
    K.box('stone', x0, y0, x1, y1, z, z + h)
    K.box('trim', x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, z + h, z + h + 0.18)


# ------------------------------------------------------------------ the narthex and its fortress-like west front
NX0, NX1 = -13.5, 13.5
K.box('old', NX0, 0.0, NX1, 6.0, -0.2, 10.2)
K.box('old', NX0, 0.0, NX1, 0.9, 10.2, 11.4)                              # its parapets
K.box('old', NX0, 0.9, NX0 + 0.9, 6.0, 10.2, 11.4)
K.box('old', NX1 - 0.9, 0.9, NX1, 6.0, 10.2, 11.4)
K.box('trim', NX0 - 0.15, -0.15, NX1 + 0.15, 1.05, 11.4, 11.7)
K.box('trim', NX0 - 0.15, 1.05, NX0 + 1.05, 6.05, 11.4, 11.7)
K.box('trim', NX1 - 1.05, 1.05, NX1 + 0.15, 6.05, 11.4, 11.7)
lean_to('x', NX0 + 0.9, NX1 - 0.9, (6.0, 11.1), (0.9, 10.2))
for x, w, d, top in ((-11.3, 2.4, 2.8, 9.6), (-4.6, 2.3, 3.0, 8.8), (4.6, 2.3, 2.9, 9.2), (11.3, 2.2, 2.5, 8.4)):    # the great sloping buttresses
    K.side_prism('old', x, 0.0, 0.0, -1.0, w, [(-0.3, -0.2), (d, -0.2), (d, 0.6), (d * 0.55, 4.6), (d * 0.55, top - 1.9), (0.0, top), (-0.3, top)])
    K.side_prism('old', x, 0.0, 0.0, -1.0, w + 0.2, [(-0.3, top - 0.05), (0.12, top - 0.05), (d * 0.55 + 0.12, top - 1.95), (d * 0.55 + 0.12, top - 2.2),
                                                       (d * 0.55 - 0.1, top - 2.2), (-0.3, top - 0.35)])
# Justinian's great doorway's outline, the Crusaders' pointed arch inside it, the stones that block it, the Door of Humility
K.relief('vous', 0.0, 0.0, 0.0, -1.0, -0.1, 0.2, [(u, z) for u, z in frame_outline(6.8, 7.0, 'rect', 5.6, 6.4, 'rect')])
K.relief('vous', 0.0, 0.0, 0.0, -1.0, -0.1, 0.32, [(-3.8, 6.35), (3.8, 6.35), (3.8, 7.4), (-3.8, 7.4)])
K.relief('vous', 0.0, 0.0, 0.0, -1.0, -0.1, 0.36, [(u, z) for u, z in frame_outline(3.8, 6.0, 'pointed', 3.0, 5.4, 'pointed')])
K.relief('infill', 0.0, 0.0, 0.0, -1.0, -0.1, 0.12, [(u, z) for u, z in frame_outline(3.0, 5.4, 'pointed', 0.95, 1.3, 'rect')])
K.relief('trim', 0.0, 0.0, 0.0, -1.0, -0.1, 0.28, [(u, z) for u, z in frame_outline(1.75, 2.0, 'rect', 0.95, 1.3, 'rect')])
K.opening('doorw', 0.0, 0.0, 0.0, 0.95, 1.3, 0.0, -1.0, 'rect', 0.12)
for x in (-8.2, 8.0):
    win(x, 0.0, 0.0, -1.0, 7.4, 0.75, 1.4, 'round', pane='dark', band=0.25)
for x in (-3.2, 0.0, 3.2):                                                # the nave's west wall over the narthex
    win(x, 5.8, 0.0, -1.0, 12.6, 1.1, 2.0, 'round')

# ------------------------------------------------------------------ the nave, the aisles, the transept and the trefoil of apses
NW, AW = 6.5, 13.0
ZN, ZR, ZAI, ZAO = 15.0, 19.3, 12.0, 9.5
K.prism_y('stone', 5.8, 34.5, [(-NW, -0.2), (NW, -0.2), (NW, ZN), (0.0, ZR), (-NW, ZN)])
for s in (-1.0, 1.0):
    K.prism_y('stone', 5.8, 34.5, [(s * NW, -0.2), (s * AW, -0.2), (s * AW, ZAO), (s * NW, ZAI)])
    sl = (ZAI - ZAO) / (AW - NW)
    lean_to('y', 5.8, 34.5, (s * NW, ZAI), (s * (AW + 0.6), ZAO - sl * 0.6))
    K.box('trim', s * NW, 5.8, s * (NW + 0.35), 34.0, 14.65, 15.0)        # the clerestory's cornice
pitched('y', 5.4, 40.5, -NW, NW, ZN, ZR)
for k in range(10):
    win(NW, 8.6 + 2.67 * k, 1.0, 0.0, 12.7, 1.0, 1.5, 'round')
K.prism_x('stone', -18.0, 18.0, [(34.0, -0.2), (47.0, -0.2), (47.0, ZN), (40.5, ZR), (34.0, ZN)])
pitched('x', -18.6, 18.6, 34.0, 47.0, ZN, ZR)
K.band('trim', [(-18.0, 34.0), (18.0, 34.0), (18.0, 47.0), (-18.0, 47.0)], 14.65, 15.0, 0.35)
apse(0.0, 47.0, 90.0)
apse(18.0, 40.5, 0.0)
apse(-18.0, 40.5, 180.0)
K.rose(18.0, 40.5, 16.75, 0.7, 1.0, 0.0, M['nvTrim'], M['glass'], spokes=8, name='transeptOculus')
win(15.8, 34.0, 0.0, -1.0, 10.3, 1.1, 2.4, 'round')
win(-15.5, 34.0, 0.0, -1.0, 8.6, 1.1, 2.4, 'round')

# ------------------------------------------------------------------ the Franciscans: cloister of St Jerome, convent, bell tower, St Catherine's church
K.box('stone', -27.5, -0.6, -13.5, 0.4, -0.2, 6.6)                        # the cloister's wall on the square
K.box('trim', -27.6, -0.7, -13.4, 0.5, 6.6, 6.85)
K.box('stone', -14.5, 0.4, -13.0, 12.5, -0.2, 6.6)
K.box('trim', -14.6, 0.5, -13.0, 12.5, 6.6, 6.85)
K.portal(-20.5, -0.6, 0.0, 1.8, 3.0, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='vous', door='doorw', step=0.35)
for x in (-25.0, -16.2):
    win(x, -0.6, 0.0, -1.0, 2.6, 0.9, 1.5, 'rect')
arcade('stone', -25.3, 10.0, -15.7, 10.0, 4, 0.0, 5.6, 1.5, 3.7)          # the arcades round the garth
arcade('stone', -15.7, 3.5, -25.3, 3.5, 4, 0.0, 5.6, 1.5, 3.7)
arcade('stone', -25.0, 3.8, -25.0, 9.7, 3, 0.0, 5.6, 1.3, 3.5)
arcade('stone', -16.0, 9.7, -16.0, 3.8, 3, 0.0, 5.6, 1.3, 3.5)
for a, b, c, d in ((-27.5, 0.4, -14.5, 3.8), (-27.5, 9.7, -14.5, 12.5), (-27.5, 3.8, -24.7, 9.7), (-16.3, 3.8, -14.5, 9.7)):
    K.box('trim', a, b, c, d, 5.6, 6.0)                                   # the galleries' terraces
for a, b, c, d in ((-25.3, 3.45, -15.7, 3.8), (-25.3, 9.7, -15.7, 10.05), (-25.3, 3.8, -24.95, 9.7), (-16.05, 3.8, -15.7, 9.7)):
    K.box('trim', a, b, c, d, 6.0, 6.7)
for a, b, c, d in LAWNS:                                                  # low box hedges round the garth's lawns
    for p, q, r_, s_ in ((a, b, c, b + 0.35), (a, d - 0.35, c, d), (a, b + 0.35, a + 0.35, d - 0.35), (c - 0.35, b + 0.35, c, d - 0.35)):
        K.box('hedge', p, q, r_, s_, -0.1, 0.55)
K.box('trim', -21.0, 6.25, -20.0, 7.25, -0.2, 1.6)                        # St Jerome on his pedestal
lathe('jeromeStatue', M['nvStatue'], [(0.0, 0.0), (0.36 * S, 0.0), (0.3 * S, 1.1 * S), (0.2 * S, 1.45 * S), (0.0, 1.5 * S)], PL.p(-20.5, 6.75, 1.6), segs=16, smooth=True)
K.blob('statue', -20.5, 6.75, 3.3, 0.17, 1.15)

K.box('stone', -33.5, -0.6, -27.5, 24.0, -0.2, 12.5)                      # the convent's west range
K.box('trim', -27.5, -0.6, -27.25, 12.5, 9.15, 9.45)
K.box('roof', -33.5, -0.15, -28.0, 24.0, 12.5, 12.56)
parapet_x(-33.5, -27.5, -0.6, -0.15, 12.5)
parapet_x(-28.0, -27.5, -0.15, 24.0, 12.5)
for y in (1.5, 4.5, 7.5, 10.5):
    for z in (7.0, 10.0):
        win(-27.5, y, 1.0, 0.0, z, 0.95, 1.5, 'rect')

BX0, BX1, BY0, BY1 = -33.5, -28.0, -6.1, -0.6                             # the bell tower
bcx, bcy = (BX0 + BX1) / 2, (BY0 + BY1) / 2
OUT = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
K.box('stone', BX0, BY0, BX1, BY1, -0.2, 19.5)
K.plinth('trim', OUT, h=1.0, out=0.25)
for z in (7.0, 13.2):
    K.string_course('trim', OUT, z, out=0.2, h=0.3)
K.cornice('trim', OUT, 20.1, out=0.45, h=0.6)
for z in (9.4, 15.0):
    win(bcx, BY0, 0.0, -1.0, z, 0.6, 1.5, 'round', pane='dark', band=0.22)
    win(BX1, bcy, 1.0, 0.0, z, 0.6, 1.5, 'round', pane='dark', band=0.22)
for px, py in ((BX0, BY0), (BX1 - 0.7, BY0), (BX1 - 0.7, BY1 - 0.7), (BX0, BY1 - 0.7)):
    K.box('stone', px, py, px + 0.7, py + 0.7, 19.5, 24.3)
arcade('stone', BX0 + 0.7, BY0 + 0.3, BX1 - 0.7, BY0 + 0.3, 2, 19.5, 4.8, 1.15, 3.3)    # the belfry's open arches
arcade('stone', BX1 - 0.3, BY0 + 0.7, BX1 - 0.3, BY1 - 0.7, 2, 19.5, 4.8, 1.15, 3.3)
arcade('stone', BX1 - 0.7, BY1 - 0.3, BX0 + 0.7, BY1 - 0.3, 2, 19.5, 4.8, 1.15, 3.3)
arcade('stone', BX0 + 0.3, BY1 - 0.7, BX0 + 0.3, BY0 + 0.7, 2, 19.5, 4.8, 1.15, 3.3)
K.box('dark', bcx - 1.55, bcy - 1.55, bcx + 1.55, bcy + 1.55, 19.5, 24.3)
for u in (-1.025, 1.025):
    K.blob('bronze', bcx + u, BY0 + 0.3, 21.5, 0.4, 1.25)
    K.blob('bronze', BX1 - 0.3, bcy + u, 21.5, 0.4, 1.25)
K.box('trim', BX0 - 0.35, BY0 - 0.35, BX1 + 0.35, BY1 + 0.35, 24.3, 24.9)
K.hip('trim', BX0 - 0.1, BY0 - 0.1, BX1 + 0.1, BY1 + 0.1, 24.9, 3.4, over=0.0)
K.box('iron', bcx - 0.1, bcy - 0.1, bcx + 0.1, bcy + 0.1, 28.0, 30.6)
K.box('iron', bcx - 0.7, bcy - 0.08, bcx + 0.7, bcy + 0.08, 29.5, 29.75)

SX0, SX1, SY0, SY1 = -27.5, -17.5, 12.5, 33.5                             # St Catherine's church
scx = (SX0 + SX1) / 2
K.prism_y('stone', SY0, SY1, [(SX0, -0.2), (SX1, -0.2), (SX1, 11.5), (scx, 15.3), (SX0, 11.5)])
pitched('y', SY0 - 0.5, SY1 + 0.3, SX0, SX1, 11.5, 15.3, over=0.5)
K.rose(scx, SY0, 9.0, 1.4, 0.0, -1.0, M['nvTrim'], M['glass'], spokes=12, name='stCatherineRose')
for x in (SX0 + 0.5, SX1 - 0.5):
    K.buttress(x, SY0, 0.0, -1.0, 0.9, 0.8, 11.3, steps=2, role='stone', z0=6.0)
for y in (15.0, 19.6, 24.2, 28.8, 33.0):
    K.buttress(SX1, y, 1.0, 0.0, 0.9, 1.0, 11.0, steps=2, role='stone')
for y in (17.3, 21.9, 26.5, 31.1):
    win(SX1, y, 1.0, 0.0, 5.5, 1.2, 3.6, 'pointed')
K.box('trim', SX1, SY0, SX1 + 0.35, SY1, 11.1, 11.5)
K.box('iron', scx - 0.09, SY0 + 0.1, scx + 0.09, SY0 + 0.28, 15.4, 17.4)
K.box('iron', scx - 0.55, SY0 + 0.12, scx + 0.55, SY0 + 0.26, 16.6, 16.8)

# ------------------------------------------------------------------ the Armenian convent round its court, the Greek Orthodox convent
AZ = 8.8
for a, b, c, d in ((13.5, -0.3, 24.0, 4.5), (12.95, 4.5, 15.8, 21.0), (20.0, 4.5, 24.0, 21.0), (15.8, 17.0, 20.0, 21.0)):
    K.box('stone', a, b, c, d, -0.2, AZ)
parapet_x(13.5, 24.0, -0.3, 0.15, AZ)
parapet_x(23.55, 24.0, 0.15, 21.0, AZ)
parapet_x(20.5, 23.55, 20.55, 21.0, AZ)
for a, b, c, d in ((13.5, 0.15, 23.55, 4.5), (12.95, 4.5, 15.8, 21.0), (20.0, 4.5, 23.55, 20.55), (15.8, 17.0, 20.0, 21.0)):
    K.box('roof', a, b, c, d, AZ, AZ + 0.06)
K.box('trim', 13.5, -0.55, 24.25, -0.3, 4.45, 4.75)
K.box('trim', 24.0, -0.3, 24.25, 21.0, 4.45, 4.75)
K.portal(18.6, -0.3, 0.0, 1.6, 2.8, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='vous', door='doorw', step=0.35)
for x in (16.4, 21.0):
    K.side_prism('stone', x, -0.3, 0.0, -1.0, 1.3, [(-0.3, -0.2), (1.8, -0.2), (1.8, 1.0), (0.5, 6.8), (-0.3, 6.8)])
K.side_prism('stone', 24.0, 10.5, 1.0, 0.0, 1.3, [(-0.3, -0.2), (1.8, -0.2), (1.8, 1.0), (0.5, 6.8), (-0.3, 6.8)])
for x in (14.7, 22.8):
    win(x, -0.3, 0.0, -1.0, 1.6, 0.8, 1.2, 'rect')
for x in (14.7, 18.6, 22.8):
    win(x, -0.3, 0.0, -1.0, 5.3, 1.0, 1.8, 'round')
for y in (3.0, 8.0, 13.0, 18.0):
    win(24.0, y, 1.0, 0.0, 5.3, 1.0, 1.8, 'round')
for y in (5.5, 15.5):
    win(24.0, y, 1.0, 0.0, 1.6, 0.8, 1.2, 'rect')
for x in (16.5, 17.9, 19.3):                                              # the court's arcade and windows
    win(x, 17.0, 0.0, -1.0, 0.0, 1.0, 2.6, 'round', pane='dark', band=0.2, sill=False)
    win(x, 17.0, 0.0, -1.0, 5.0, 0.7, 1.3, 'rect', band=0.2)
for y in (7.0, 10.3, 13.6):
    win(15.8, y, 1.0, 0.0, 1.6, 0.8, 1.3, 'rect', band=0.2)
    win(15.8, y, 1.0, 0.0, 5.0, 0.8, 1.4, 'round', band=0.2)

K.box('stone', 12.95, 21.0, 20.5, 34.0, -0.2, 8.5)                        # the Greek Orthodox convent
parapet_x(20.05, 20.5, 21.0, 34.0, 8.5)
K.box('roof', 12.95, 21.0, 20.05, 34.0, 8.5, 8.56)
K.box('trim', 20.5, 21.0, 20.75, 34.0, 4.05, 4.35)
for y in (23.0, 26.0, 29.0, 32.0):
    win(20.5, y, 1.0, 0.0, 5.0, 0.9, 1.7, 'round')
for y in (23.0, 29.0, 32.0):
    win(20.5, y, 1.0, 0.0, 1.6, 0.85, 1.3, 'rect')
K.portal(20.5, 26.0, 0.0, 1.4, 2.5, 1.0, 0.0, orders=1, shape='round', frame='trim', inner='vous', door='doorw', step=0.3)

# ------------------------------------------------------------------ Manger Square's lamps; the low field walls of the olive groves
for x, y in ((-13.5, -11.0), (-5.0, -12.0), (5.0, -12.0), (12.0, -10.5)):
    K.lamp(x, y, 4.2, 'iron')
WALLS = [[(26.0, 4.0), (31.5, 13.0)], [(31.5, 13.0), (31.0, 27.0)]]
for (ax, ay), (bx, by) in WALLS:
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / 1.3))
    a = math.atan2(by - ay, bx - ax)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        g = hz(x, y)
        K.turned_box('field', x, y, L / n, 0.6, g - 0.4, g + 0.7 + 0.08 * math.sin(k * 2.1), a)

# ------------------------------------------------------------------ cypresses in groups, olive groves, dry grass
BUILT = [(-34.0, -6.4, 24.6, 34.3), (-18.6, 33.4, 18.6, 47.5), (-6.0, 46.5, 6.0, 53.0), (17.5, 34.5, 24.0, 46.5), (-24.0, 34.5, -17.5, 46.5)]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.8
    if any(p - m < xm < q + m and s_ - m < ym < t_ + m for p, s_, q, t_ in BUILT):
        return True
    if paved(xm, ym) or any(sdf_rect(xm, ym, p) < r / S + 1.0 for p in PAVE[:3]):
        return True
    if any(seg_d(xm, ym, *w) < 1.0 + r / S for w in WALLS):
        return True
    return path_d(xm, ym) < 1.8 + r / S


def cypress_tree(x, y, h, r, cr):
    """A Mediterranean cypress: a tall, narrow dark flame, its lumpy sides built up in overlapping tufts."""
    g = hz(x, y)
    K.box('trunk', x - 0.15, y - 0.15, x + 0.15, y + 0.15, g - 0.2, g + 1.2)
    n = 10
    for i in range(n):
        t = i / (n - 1)
        rr = r * (0.82 + 0.25 * math.sin(math.pi * min(1.0, t * 1.5))) * (1.0 - 0.72 * t ** 1.3)
        z = g + 0.9 + (h - 1.6) * t
        K.blob('cypress', x + cr.uniform(-0.08, 0.08), y + cr.uniform(-0.08, 0.08), z, rr, 1.45)
        for _ in range(2):
            a = cr.uniform(0.0, 2 * math.pi)
            K.blob('cypress', x + 0.5 * rr * math.cos(a), y + 0.5 * rr * math.sin(a), z + cr.uniform(-0.3, 0.3), rr * 0.6, 1.3)
    K.blob('cypress', x, y, g + h - 0.3, r * 0.22, 2.0)


CYPRESSES = [(17.6, 8.0, 9.5), (18.1, 13.6, 8.5),                                       # in the Armenians' court
             (-19.5, -11.2, 10.0), (-18.0, -12.6, 8.5), (-21.2, -12.9, 9.0),              # by the square
             (25.2, 18.5, 9.5), (26.8, 21.8, 10.5), (25.0, 25.0, 9.0),                    # by the Greek convent
             (-36.0, 6.0, 10.0), (-36.8, 9.6, 11.0), (-35.6, 13.2, 9.5)]                  # behind the bell tower
crng = random.Random(327)
for x, y, h in CYPRESSES:
    cypress_tree(x, y, h, 1.15, crng)


def clear_all(x, y, r):
    xm, ym = to_m(x, y)
    return keep_clear(x, y, r) or any(math.hypot(xm - p, ym - q) < 1.8 + r / S for p, q, h in CYPRESSES)


OLIVE = ('#6f7d4f', '#7e8b5c', '#62714a')
for (gx, gy, gr), seed in (((30.0, 16.0, 6.5), 41), ((21.0, -10.0, 5.0), 42), ((-38.5, 18.0, 5.0), 43), ((-30.0, 44.0, 7.0), 44),
                           ((-5.0, 59.0, 6.0), 45), ((11.0, 55.0, 5.0), 46), ((27.0, 40.0, 5.5), 47), ((-26.5, -14.5, 5.0), 48), ((-38.0, 30.0, 4.5), 49)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.068, density=2.2, cap=45, seed=seed, gaps=0.08, edge=0.2, colours=OLIVE,
         avoid=clear_all)
DRY = ('#9ea35f', '#8a9552', '#aaa96a')
grass_drifts(land, area=None, size=0.022, density=3.4, cap=800, seed=51, colours=DRY, avoid=clear_all)

# ------------------------------------------------------------------ visitors
spots = [(-8.0, -6.0), (-4.0, -9.0), (0.6, -4.5), (3.0, -8.0), (7.4, -5.2), (10.0, -9.6), (-12.0, -3.4), (-2.0, -11.0), (2.2, -2.0),
         (-1.4, -1.2), (-10.0, -9.5), (12.2, -3.6), (18.0, -2.5), (-24.0, -4.0), (-29.0, -8.0), (-22.0, 5.0), (-18.6, 8.6), (17.6, 11.0),
         (-15.2, 20.0), (-20.5, -2.6)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=194)

K.build({'stone': M['nvStone'], 'old': M['nvOld'], 'infill': M['nvInfill'], 'trim': M['nvTrim'], 'vous': M['nvVous'], 'lead': M['nvLead'],
         'seam': M['nvSeam'], 'dark': M['shadow'], 'glass': M['glass'], 'doorw': M['nvDoor'], 'iron': M['iron'], 'lampGlass': M['nvLampGlass'],
         'cypress': M['nvCypress'], 'trunk': M['trunk'], 'field': M['nvField'], 'bronze': M['bronze'], 'hedge': M['nvHedge'], 'statue': M['nvStatue'], 'roof': M['nvRoof']})

R = Matrix.Rotation(math.radians(-64.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('church-of-the-nativity')
