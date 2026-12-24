# The Rock Mosques of Mangystau (Beket-Ata, Kazakhstan), built to the HQ standard (hq.py, parts.py, scenery.py),
# seen from the corner over the desert floor: the chalk-white cliff of the Ustyurt plateau's edge (scenery.py's
# cliff, blocky jointed beds all in chalk tones so no stripes show) in a shallow bay across the tile, coming down
# inside the rim at both ends; in the middle the underground mosque carved into it: a deep cut in the rock, the
# face's rock over its top, its carved front with arched doorways and windows opening dark into the rock, white
# surrounds and pilasters, over a stone terrace with steps down to the floor, and the small whitewashed domed
# pavilion on the terrace; the stone stairs running down across the face from the plateau to it; on the plateau
# the old necropolis, set back from the brink in a loose group: carved stone kulpytas, box tombs and small domed
# mausoleums; the desert floor in front, a band of it, with saxaul scrub in groups, scattered stones, dry grass in
# drifts and a dusty track to the terrace; a few pilgrims.
# Run: blender -b --factory-startup -P rock-mosques-of-mangystau.py -- out.png 1024 out.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, cliff, scenery_rock
import scenery as sc
import bmesh
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(2601)
R = 40.0
PL = Plan(1.494 / R)
S = PL.S                                                              # tile units to the metre
K = Kit(PL)

AV = math.atan2(0.73, 0.68)
VX, VY = math.cos(AV), math.sin(AV)                                   # away from the camera, into the plateau
UX, UY = VY, -VX                                                      # along the cliff, to the right on screen


def T(u, v):
    """A point on the tile (tile units) from u along the cliff and v back into the plateau."""
    return (u * UX + v * VX, u * UY + v * VY)


def m(p):
    """Tile units to the Kit's metres."""
    return (p[0] / S, p[1] / S)


def ccw(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if area > 0.0 else pts[::-1]


# ------------------------------------------------------------------ materials
M['bkCarved'] = cavity(material('bkCarved', '#e6dfcf', 0.88, vary='#ddd5c3', vary_scale=1.0 / (1.5 * S), bump=0.2, bump_scale=1.0 / (0.08 * S)), 0.02, 0.6)
M['bkReveal'] = scenery_rock('bkReveal', '#b8ad96', dark='#a99e87', scale=0.05, bump=0.6)
M['bkFlag'] = masonry('bkFlag', '#c7b28a', '#b09b74', scale=1.0 / (0.6 * S), vary='#bfaa82')
M['bkFlagD'] = masonry('bkFlagD', '#a8926c', '#957f5b', scale=1.0 / (0.6 * S), vary='#9f8964')        # the stairs' parapet, a step darker
M['bkStele'] = cavity(material('bkStele', '#ddd3bb', 0.85, vary='#d2c7ad', vary_scale=1.0 / (0.4 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.03, 0.6)
M['bkSteleD'] = cavity(material('bkSteleD', '#cbbf9f', 0.88, vary='#c0b493', vary_scale=1.0 / (0.4 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.03, 0.6)
M['bkCarve'] = material('bkCarve', '#a89a7a', 0.9)
M['bkWhite'] = cavity(material('bkWhite', '#f3f0e8', 0.8, vary='#ebe7dd', vary_scale=1.0 / (1.0 * S)), 0.02, 0.6)
M['bkDark'] = material('bkDark', '#3d352d', 0.95)
M['bkStone'] = scenery_rock('bkStone', '#cbbfa3', dark='#b8ab8d', scale=0.03, bump=0.6, ao=0.01)
M['bkOutcrop'] = scenery_rock('bkOutcrop', '#e3dccb', dark='#d2c9b4', scale=0.04, bump=0.7, ao=0.015)
M['bkStoneD'] = scenery_rock('bkStoneD', '#94866a', dark='#86785d', scale=0.03, bump=0.6, ao=0.01)

# ------------------------------------------------------------------ the land: the desert floor, the cliff in a shallow bay across the tile, the plateau behind
land = Land(base=lambda x, y: 0.004 * mnoise.noise(Vector((x * 1.8, y * 1.8, 2.3))), grass=('#a48c62', '#ad966b'), earth='#c0ae88', cut='#b5a37d')
CLIFF = [T(u, v) for u, v in ((-1.30, -0.70), (-0.70, -0.52), (0.0, -0.44), (0.70, -0.52), (1.15, -0.60))]
CH = 0.80                                                             # the cliff's height (tile units): some 21 m
cl = cliff(land, CLIFF, height=CH, seed=2603, colours=('#ece7da', '#e2dbc9', '#efebe2', '#dfd7c4'), talus='#d9d1bd', fade=0.22, back=1.8)

# no gullies or talus cones behind the mosque and the stairs (no smooth strips, no posts), few elsewhere
for k in range(len(cl.P)):
    u = cl.P[k][0] * UX + cl.P[k][1] * UY
    g0 = cl.gu[k]
    g1 = g0 * 0.3 * (1.0 - sst(-1.25, -1.05, u) * sst(0.85, 0.65, u))
    taper = min(1.0, cl.Tng[k] / CH)
    cl.bk[k] -= 0.035 * (g0 - g1) * (CH / 0.22) * taper
    tn = cl.Tng[k] * (1.0 - 0.4 * g1)
    ratio = tn / cl.T[k] if cl.T[k] > 0.0 else 0.0
    cl.wf[k] = (cl.wf[k] - 0.004) * ratio + 0.004
    cl.T[k] = tn
    cl.gu[k] = g1
    cl.th[k] = tn * (0.08 + 0.5 * g1)
    cl.tw[k] = cl.th[k] * 2.6 + 0.012
# blocky jointed chalk: mostly hard beds, standing out boldly, cut into chunky blocks
br = random.Random(2604)
beds, z_, last = [], -0.05 * CH, -1
while z_ < CH * 1.35:
    t_ = CH * br.uniform(0.06, 0.12)
    tone = br.choice([i for i in range(4) if i != last])
    beds.append((z_, t_, br.random() < 0.75, tone))
    z_ += t_
    last = tone
cl.beds = beds
cl.R = 0.075 * CH
cl.jw = 0.065
# small eroded scarps on the plateau's flanks, broken into blocks, one chalk tone (no bands)
for n_, (pts_, h_) in enumerate(((((-0.98, 0.50), (-1.06, 0.30), (-1.10, 0.10)), 0.06), (((1.04, 0.05), (1.06, 0.25), (1.00, 0.50)), 0.055))):
    scarp = cliff(land, [T(*q_) for q_ in pts_], height=h_, seed=2650 + n_, colours=('#e3dccb',), talus='#d6cdb8', fade=0.35, back=0.12)
    scarp.beds = [(-0.05 * h_ + 0.5 * h_ * i, 0.5 * h_, True, 0) for i in range(3)]
    scarp.R = 0.12 * h_
    scarp.jw = 0.03


def frame_k(u):
    return cl.frame(*T(u, -0.40))[0]


def face(k, zz):
    """The cliff's face at frame k and height zz above G (tile units), before its beds' relief: (x, y, nx, ny, ztop),
    n pointing into the cliff."""
    x, y, nx, ny = cl.F[k][:4]
    bk, wf = cl.bk[k], cl.wf[k]
    ztop = land.z_upto(cl, x + nx * bk, y + ny * bk) + cl.T[k]
    zin = land.z_upto(cl, x + nx * (bk - wf), y + ny * (bk - wf))
    zfoot = zin - 0.012
    t = min(1.0, max(0.0, (zz - zfoot) / (ztop - zfoot)))
    dd = bk - wf * (1.0 - t) ** 1.3
    return x + nx * dd, y + ny * dd, nx, ny, ztop


# ------------------------------------------------------------------ the mosque's frame: along the cliff (a) and into it (d) about its middle
KM = frame_k(0.0)
x0, y0, nx0, ny0, tx0, ty0 = cl.F[KM]
ox, oy = -nx0, -ny0                                                   # out of the cliff, towards the camera
ROT = math.atan2(ty0, tx0)


def pt(a, d):
    """A point a along the cliff and d into it (tile units) from the mosque's middle on the cliff's line."""
    return (x0 + tx0 * a + nx0 * d, y0 + ty0 * a + ny0 * d)


def ad(x, y):
    return ((x - x0) * tx0 + (y - y0) * ty0, (x - x0) * nx0 + (y - y0) * ny0)


HW, PH = 9.8 * S, 10.5 * S                                            # the cut's half width at the face and its height
HWV = 8.0 * S                                                         # its half width at the carved front: the sides splay out to the face
TA0, TA1 = -12.5 * S, 15.8 * S                                        # the terrace's ends
TD = 4.5 * S                                                          # its depth in front of the face's foot
feet = []
for i in range(13):
    a = TA0 + (TA1 - TA0) * i / 12
    k = KM + int(round(a / cl.ds))
    fx, fy = cl.F[k][0] + cl.F[k][2] * (cl.bk[k] - cl.wf[k]), cl.F[k][1] + cl.F[k][3] * (cl.bk[k] - cl.wf[k])
    feet.append(ad(fx, fy)[1])
D_FRONT = min(feet) - cl.R - TD
samples = [pt(TA0 + (TA1 - TA0) * i / 8, D_FRONT + (min(feet) - D_FRONT) * j / 3) for i in range(9) for j in range(4)]
ZT = max(land.z(*p) for p in samples) + 0.25 * S                     # the terrace's top
ZLO = min(land.z(*p) for p in samples) - 0.6 * S
ZH = ZT + PH
ZTm, ZHm = ZT / S, ZH / S
zf = min(land.z(*pt(a, D_FRONT - 1.0 * S)) for a in (-2.0 * S, 0.0, 2.0 * S)) / S
NST = max(2, int(math.ceil((ZTm - zf) / 0.3)))                        # the steps down from the terrace to the floor
STEPS_END = D_FRONT - NST * 0.4 * S


# ------------------------------------------------------------------ a dusty track from the terrace's steps across the floor, fading out before the rim
class Track:
    order = 5

    def __init__(self, pts, w, colour):
        self.P = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / 0.008))
            self.P += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
        self.P.append(pts[-1])
        self.w = w
        self.box = (min(p[0] for p in self.P) - 2 * w, max(p[0] for p in self.P) + 2 * w, min(p[1] for p in self.P) - 2 * w, max(p[1] for p in self.P) + 2 * w)
        self.i = land.mat(material('bkTrack', colour, 0.95, vary='#ae9a74', vary_scale=40.0, bump=0.2, bump_scale=300.0))

    def dist(self, x, y):
        if not (self.box[0] < x < self.box[1] and self.box[2] < y < self.box[3]):
            return 9.0
        return min(math.hypot(x - px, y - py) for px, py in self.P)

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        d = self.dist(x, y)
        if d > 1.5 * self.w:
            return None
        w = self.w * (1.0 + 0.3 * mnoise.noise(Vector((x * 40.0, y * 40.0, 1.7)))) * (1.0 - sst(1.15, 1.32, math.hypot(x, y)))
        return self.i if d < w else None

    def clear(self, x, y, r):
        return self.dist(x, y) > self.w + r

    def dress(self):
        return None


land.add(Track([pt(0.0, STEPS_END), T(0.06, -1.10), T(0.30, -1.26), T(0.62, -1.36)], 0.035, '#b8a47c'))

land.build()

# ------------------------------------------------------------------ the cut: the cliff's face opened over the mosque's front, its sides and top carried back into the rock
cob = bpy.data.objects['scCliff1']                                     # the main cliff (the first made)
me = cob.data
me.materials.append(M['bkReveal'])
REV = len(me.materials) - 1
bm = bmesh.new()
bm.from_mesh(me)


def adz(co):
    a, d = ad(co.x, co.y)
    return a, d, co.z - G


DF = max(adz(v.co)[1] for v in bm.verts if abs(adz(v.co)[0]) < HW + 0.03 and ZT - 0.01 < adz(v.co)[2] < ZH + 0.03) + 0.012   # the carved front, behind every bit of the face about it
dead = []
for f in bm.faces:
    a, d, zz = adz(f.calc_center_median())
    if abs(a) < HW and ZT - 0.006 < zz < ZH:
        dead.append(f)
bmesh.ops.delete(bm, geom=dead, context='FACES')
bnd = [e for e in bm.edges if len(e.link_faces) == 1 and all(abs(adz(v.co)[0]) < HW + 0.012 and ZT - 0.014 < adz(v.co)[2] < ZH + 0.014 for v in e.verts)]
ret = bmesh.ops.extrude_edge_only(bm, edges=bnd)
for g in ret['geom']:
    if isinstance(g, bmesh.types.BMVert):
        a, d, _z = adz(g.co)
        g.co.x += nx0 * (DF - d) - tx0 * a * (1.0 - HWV / HW)
        g.co.y += ny0 * (DF - d) - ty0 * a * (1.0 - HWV / HW)
    elif isinstance(g, bmesh.types.BMFace):
        g.material_index = REV
        g.smooth = False
bm.to_mesh(me)
bm.free()

# ------------------------------------------------------------------ the carved front: bays with arched doorways and windows opening into the rock
Q = m(pt(0.0, DF))
ZB, ZTOP = ZTm - 0.3, ZHm + 0.8


def arc(c, zs, r, a0, a1, n=8):
    return [(c + r * math.cos(a0 + (a1 - a0) * i / n), zs + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def half_bay(c, bw, door, win):
    """The left half of a bay about c, its doorway and its window cut out of it."""
    dw, dh = door
    ww, wz, wh = win
    pts = [(c - bw / 2, ZB), (c - dw / 2, ZB)]
    pts += arc(c, ZTm + dh - dw / 2, dw / 2, math.pi, math.pi / 2)
    pts += [(c, ZTm + wz), (c - ww / 2, ZTm + wz)]
    pts += arc(c, ZTm + wz + wh - ww / 2, ww / 2, math.pi, math.pi / 2)
    pts += [(c, ZTOP), (c - bw / 2, ZTOP)]
    return pts


def surround(c, z0, w, h, m_):
    """A white surround about an arched opening: its jambs and arch, standing just clear of its edge."""
    r, ri = w / 2 + 0.05 + m_, w / 2 + 0.05
    zs = z0 + h - w / 2
    return [(c - r, z0), (c - ri, z0)] + arc(c, zs, ri, math.pi, 0.0, 12) + [(c + ri, z0), (c + r, z0)] + arc(c, zs, r, 0.0, math.pi, 12)


BAYS = [(0.0, 6.0, (3.6, 5.4), (1.6, 6.9, 2.4)), (-5.4, 4.8, (2.4, 3.9), (1.3, 6.5, 2.0)), (5.4, 4.8, (2.4, 3.9), (1.3, 6.5, 2.0))]
for c, bw, door, win in BAYS:
    left = half_bay(c, bw, door, win)
    K.relief('carved', *Q, ox, oy, -0.4, 0.06, ccw(left))
    K.relief('carved', *Q, ox, oy, -0.4, 0.06, ccw([(2 * c - u, z) for u, z in left]))
    dw, dh = door
    ww, wz, wh = win
    K.relief('white', *Q, ox, oy, 0.0, 0.14, ccw(surround(c, ZTm - 0.1, dw, dh + 0.1, 0.35)))
    K.relief('white', *Q, ox, oy, 0.0, 0.12, ccw(surround(c, ZTm + wz, ww, wh, 0.2)))
    for w_, z0, h_ in ((dw, ZTm, dh), (ww, ZTm + wz, wh)):             # the dark rooms behind the openings (the rock's close behind)
        K.relief('dark', *Q, ox, oy, -0.36, -0.32, [(c - w_ / 2 - 0.3, z0 - 0.3), (c + w_ / 2 + 0.3, z0 - 0.3), (c + w_ / 2 + 0.3, z0 + h_ + 0.3), (c - w_ / 2 - 0.3, z0 + h_ + 0.3)])
    fl = [(c - dw / 2 - 0.2, 0.0), (c + dw / 2 + 0.2, 0.0), (c + dw / 2 + 0.2, -0.34), (c - dw / 2 - 0.2, -0.34)]
    K.solid('dark', [(Q[0] + tx0 * u + ox * d, Q[1] + ty0 * u + oy * d) for u, d in fl], ZTm - 0.05, ZTm + 0.03)   # the dark floor inside the doorway
for u0, u1 in ((-8.8, -7.8), (7.8, 8.8)):                             # the front's ends, into the rock
    K.relief('carved', *Q, ox, oy, -0.4, 0.06, [(u0, ZB), (u1, ZB), (u1, ZTOP), (u0, ZTOP)])
for c in (-3.0, 3.0):                                                 # pilasters between the bays
    K.relief('white', *Q, ox, oy, 0.0, 0.3, [(c - 0.3, ZB), (c + 0.3, ZB), (c + 0.3, ZHm - 0.2), (c - 0.3, ZHm - 0.2)])
K.relief('white', *Q, ox, oy, 0.0, 0.18, [(-8.8, ZTm + 5.9), (8.8, ZTm + 5.9), (8.8, ZTm + 6.2), (-8.8, ZTm + 6.2)])     # a carved band over the doorways
K.relief('white', *Q, ox, oy, 0.0, 0.22, [(-8.8, ZTm + 9.6), (8.8, ZTm + 9.6), (8.8, ZTm + 10.0), (-8.8, ZTm + 10.0)])    # and one under the rock

# ------------------------------------------------------------------ the terrace: from inside the cut out over the face's foot, a low parapet, steps down to the floor
D_BACK = DF + 1.6 * S
K.solid('flag', [m(pt(TA0, D_FRONT)), m(pt(TA1, D_FRONT)), m(pt(TA1, D_BACK)), m(pt(TA0, D_BACK))], ZLO / S, ZTm)
for a0, a1 in ((TA0, -2.2 * S), (2.2 * S, TA1)):
    K.turned_box('flagD', *m(pt((a0 + a1) / 2, D_FRONT + 0.32 * S)), (a1 - a0) / S, 0.5, ZTm - 0.1, ZTm + 0.8, ROT)
for a in (-2.2 * S, 2.2 * S):                                         # the parapet's ends at the steps
    K.turned_box('flagD', *m(pt(a, D_FRONT + 0.36 * S)), 0.6, 0.62, ZTm - 0.15, ZTm + 1.1, ROT)
for i in range(NST):                                                  # each step its own block, so no faces lie on each other
    d0, d1 = D_FRONT - (i + 1) * 0.4 * S, D_FRONT - i * 0.4 * S + (0.1 * S if i == 0 else 0.0)
    K.solid('flag', [m(pt(-2.0 * S, d0)), m(pt(2.0 * S, d0)), m(pt(2.0 * S, d1)), m(pt(-2.0 * S, d1))], zf - 0.3, ZTm - (i + 1) * (ZTm - zf) / NST)
for i in range(7):
    land.occupy(*pt(TA0 + (TA1 - TA0) * i / 6, (D_FRONT + D_BACK) / 2), 0.08)
land.occupy(*pt(0.0, STEPS_END), 0.05)

# the small domed entrance pavilion on the terrace's right
cx, cy = m(pt(12.6 * S, D_FRONT + 3.0 * S))
K.turned_box('white', cx, cy, 4.6, 4.6, ZTm - 0.2, ZTm + 4.0, ROT)
K.turned_box('white', cx, cy, 5.0, 5.0, ZTm + 4.0, ZTm + 4.4, ROT)
K.window(cx + ox * 2.3, cy + oy * 2.3, ZTm, 1.6, 2.6, ox, oy, shape='round', frame='white', glass='dark', sill=False, bars=False, depth=0.3)
K.window(cx - tx0 * 2.3, cy - ty0 * 2.3, ZTm + 1.2, 0.8, 1.3, -tx0, -ty0, shape='round', frame='white', glass='dark', sill=False, bars=False, depth=0.3)
K.dome(cx, cy, ZTm + 4.4, 2.1, 2.4, M['bkWhite'], drum=0.7, drum_mat=M['bkWhite'], name='pavilionDome')
K.blob('white', cx, cy, ZTm + 7.65, 0.25, 1.6)

# ------------------------------------------------------------------ the stone stairs down across the cliff face from the plateau to the terrace's left end
K1 = frame_k(-0.98)
K2 = KM + int(round((TA0 + 1.5 * S) / cl.ds))
z1 = face(K1, CH)[4] - 0.003
STEPS = max(12, int((z1 - ZT) / (0.32 * S)))
run = abs(K2 - K1) * cl.ds / STEPS
O_IN, O_OUT = -0.006, cl.R + 3.0 * S                                  # into the rock behind; out in front of the boldest bed


def stair_pt(fr, o, side):
    """A corner of a step: o out from the face at frame fr, on its upper (-1) or lower (1) side."""
    x, y, nx_, ny_, tkx, tky = fr
    return m((x - nx_ * o + tkx * side * run * 0.55, y - ny_ * o + tky * side * run * 0.55))


for i in range(STEPS + 1):
    f = i / STEPS
    k = int(round(K1 + (K2 - K1) * f))
    z = z1 + (ZT - z1) * f
    x, y, nx_, ny_, zt_ = face(k, z)
    z = min(z, zt_ - 0.002)
    fr = (x, y, nx_, ny_, cl.F[k][4], cl.F[k][5])
    K.solid('flag', [stair_pt(fr, O_IN, -1), stair_pt(fr, O_IN, 1), stair_pt(fr, O_OUT, 1), stair_pt(fr, O_OUT, -1)], z / S - 1.4, z / S)
    K.solid('flagD', [stair_pt(fr, O_OUT - 0.4 * S, -1), stair_pt(fr, O_OUT - 0.4 * S, 1), stair_pt(fr, O_OUT, 1), stair_pt(fr, O_OUT, -1)], z / S - 0.05, z / S + 0.8)
    land.occupy(x - nx_ * O_OUT * 0.5, y - ny_ * O_OUT * 0.5, 0.04)
TOP = face(K1, CH)
for j in range(6):                                                    # flags leading from the stairs' head onto the plateau
    p = (TOP[0] + TOP[2] * (0.014 + 0.024 * j), TOP[1] + TOP[3] * (0.014 + 0.024 * j))
    K.turned_box('flag', *m(p), 3.0, 0.75, land.z(*p) / S - 0.5, land.z(*p) / S + 0.12, math.atan2(cl.F[K1][5], cl.F[K1][4]))
    land.occupy(*p, 0.03)
A_K1 = ad(*cl.P[K1])[0]


# no fallen blocks under the terrace, its steps or the stairs' foot
def in_works(x, y):
    a, d = ad(x, y)
    return A_K1 - 0.03 < a < TA1 + 0.03 and STEPS_END - 0.03 < d < DF + 0.06


for tob in [o for o in bpy.data.objects if o.name.startswith('scTalusBlocks')]:
    tbm = bmesh.new()
    tbm.from_mesh(tob.data)
    tbm.verts.ensure_lookup_table()
    seen, drop = set(), []
    for v in tbm.verts:
        if v.index in seen:
            continue
        stack, isl = [v], []
        seen.add(v.index)
        while stack:
            w = stack.pop()
            isl.append(w)
            for e in w.link_edges:
                o2 = e.other_vert(w)
                if o2.index not in seen:
                    seen.add(o2.index)
                    stack.append(o2)
        if in_works(sum(q_.co.x for q_ in isl) / len(isl), sum(q_.co.y for q_ in isl) / len(isl)):
            drop += isl
    bmesh.ops.delete(tbm, geom=drop, context='VERTS')
    tbm.to_mesh(tob.data)
    tbm.free()


# ------------------------------------------------------------------ the necropolis on the plateau, set back from the brink in a loose group
def on_plateau(p, margin=0.2, r=0.02):
    k, d, beyond = cl.frame(*p)
    return (not beyond) and d - cl.bk[k] > margin and math.hypot(*p) < 1.06 and land.clear(p[0], p[1], r)


def kulpyta(p, h, rot, role):
    x, y = m(p)
    z = land.ground(p[0], p[1], 0.5 * S) / S
    K.turned_box(role, x, y, 0.72, 0.55, z - 0.4, z + h * 0.82, rot)
    K.turned_box(role, x, y, 0.9, 0.72, z + h * 0.82, z + h * 0.88, rot)
    K.blob(role, x, y, z + h * 0.95, 0.38, 1.25)
    c, s_ = math.cos(rot), math.sin(rot)
    K.relief('carve', x + s_ * 0.27, y - c * 0.27, s_, -c, 0.0, 0.05, [(-0.22, z + 0.7), (0.22, z + 0.7), (0.22, z + h * 0.72), (-0.22, z + h * 0.72)])   # its carved face to the camera


placed = []
for gi, (u, v) in enumerate(((-0.50, 0.30), (0.12, 0.52), (0.58, 0.26))):    # small domed mausoleums among the graves
    p = T(u, v)
    if not on_plateau(p, 0.2, 0.06):
        continue
    x, y = m(p)
    z = land.ground(p[0], p[1], 2.4 * S) / S
    K.turned_box('steleD', x, y, 3.6, 3.6, z - 0.5, z + 2.5, ROT)
    K.turned_box('stele', x, y, 3.9, 3.9, z + 2.5, z + 2.8, ROT)
    K.window(x + ox * 1.8, y + oy * 1.8, z + 0.2, 0.9, 1.5, ox, oy, shape='round', frame='stele', glass='dark', sill=False, bars=False, depth=0.3)
    K.dome(x, y, z + 2.8, 1.6, 1.75, M['bkStele'], name=f'tombDome{gi}')
    K.blob('stele', x, y, z + 4.65, 0.22, 1.5)
    land.occupy(p[0], p[1], 0.13)
CENTRES = [T(u, v) for u, v in ((-0.62, 0.34), (-0.32, 0.18), (-0.05, 0.36), (0.30, 0.30), (0.62, 0.22), (0.25, 0.56), (-0.35, 0.56))]
for gi, c0 in enumerate(CENTRES):
    n_here = 0
    for _ in range(400):
        if n_here >= 6:
            break
        p = (c0[0] + rng.gauss(0.0, 0.07), c0[1] + rng.gauss(0.0, 0.07))
        if not on_plateau(p) or any(math.hypot(p[0] - q_[0], p[1] - q_[1]) < 0.08 for q_ in placed):
            continue
        placed.append(p)
        n_here += 1
        if rng.random() < 0.7:
            kulpyta(p, rng.uniform(2.6, 3.6), ROT + rng.uniform(-0.08, 0.08), rng.choice(('stele', 'stele', 'steleD')))
            land.occupy(p[0], p[1], 0.02)
        else:                                                         # a box tomb, stepped on top
            x, y = m(p)
            z = land.ground(p[0], p[1], 1.3 * S) / S
            K.turned_box('steleD', x, y, 2.8, 1.15, z - 0.4, z + 0.7, ROT)
            K.turned_box('stele', x, y, 2.4, 0.85, z + 0.7, z + 1.05, ROT)
            land.occupy(p[0], p[1], 0.035)



# ------------------------------------------------------------------ the desert: saxaul scrub in groups, scattered stones, dry grass in drifts
SCRUB = [T(u, v) + (r_,) for u, v, r_ in ((-0.80, -0.92, 0.10), (-0.42, -1.10, 0.08), (0.42, -0.98, 0.09), (0.85, -0.82, 0.10), (-0.15, -1.30, 0.07),
                                            (1.10, -0.55, 0.07), (-1.12, -0.50, 0.07), (-0.70, 0.62, 0.09), (0.62, 0.70, 0.08), (0.92, 0.30, 0.07),
                                            (-0.95, 0.20, 0.07), (-1.16, 0.42, 0.07), (-1.20, -0.12, 0.06), (-0.98, 0.78, 0.06), (1.18, -0.05, 0.07),
                                            (1.14, 0.48, 0.06), (0.98, 0.78, 0.06))]
for k, (cx_, cy_, r_) in enumerate(SCRUB):
    wood(land, (cx_, cy_, r_), kind='broadleaf', size=0.022, density=2.0, cap=10, seed=2610 + k, colours=('#7b7f56', '#6d7350', '#878a60'), edge=0.3,
         gaps=0.1, trunks=True)
for n_, (mat_, rlo, rhi, seed_) in enumerate(((M['bkStone'], 0.005, 0.014, 2640), (M['bkStoneD'], 0.005, 0.011, 2641))):
    sr = random.Random(seed_)
    V, F = [], []
    groups = [(sr.uniform(-1.3, 1.3), sr.uniform(-1.3, 1.3)) for _ in range(40)]
    for gx, gy in groups:
        for _ in range(sr.randint(3, 9)):
            x, y = gx + sr.gauss(0.0, 0.05), gy + sr.gauss(0.0, 0.05)
            r = sr.uniform(rlo, rhi) * (1.8 if sr.random() < 0.08 else 1.0)
            if math.hypot(x, y) + r > sc.REACH - 0.03 or not land.clear(x, y, r) or land.slope(x, y) > 0.5 or in_works(x, y):
                continue
            sc._block(V, F, x, y, land.z(x, y) - 0.3 * r, r, sr)
    sc._mesh(f'bkStones{n_}', V, F, [mat_], smooth=False)
# low chalk outcrops and darker gravel in drifts on the flanks
orr = random.Random(2660)
V, F = [], []
for cx_, cy_ in [T(u, v) for u, v in ((-1.22, 0.22), (-1.28, -0.10), (-1.14, 0.62), (1.24, 0.25), (1.16, -0.25), (1.16, 0.70))]:
    for _ in range(orr.randint(3, 6)):
        x, y = cx_ + orr.gauss(0.0, 0.035), cy_ + orr.gauss(0.0, 0.035)
        r = orr.uniform(0.014, 0.032)
        if math.hypot(x, y) + r > sc.REACH - 0.04 or not land.clear(x, y, r):
            continue
        sc._block(V, F, x, y, land.ground(x, y, 0.7 * r) - 0.35 * r, r, orr)
        land.occupy(x, y, r)
sc._mesh('bkOutcrops', V, F, [M['bkOutcrop']], smooth=False)
V, F = [], []
for cx_, cy_ in [T(u, v) for u, v in ((-1.12, 0.05), (-1.25, 0.42), (-1.30, -0.30), (1.14, 0.10), (1.25, 0.45), (1.10, -0.42))]:
    for _ in range(45):
        x, y = cx_ + orr.gauss(0.0, 0.05), cy_ + orr.gauss(0.0, 0.035)
        r = orr.uniform(0.003, 0.006)
        if math.hypot(x, y) + r > sc.REACH - 0.03 or not land.clear(x, y, r) or land.slope(x, y) > 1.2:
            continue
        sc._block(V, F, x, y, land.z(x, y) - 0.3 * r, r, orr)
sc._mesh('bkGravel', V, F, [M['bkStoneD']], smooth=False)
grass_drifts(land, None, size=0.02, density=1.2, cap=2200, seed=2620, colours=('#8f7f4c', '#9c8a55', '#7f7444'))
grass_drifts(land, None, size=0.015, density=0.45, cap=400, seed=2621, colours=('#7a7650', '#86825a', '#6f6c4a'))

# ------------------------------------------------------------------ pilgrims: on the terrace, on the stairs, among the graves, coming along the track
SPOTS = [(*m(pt(a * S, D_FRONT + d * S)), ZTm) for a, d in ((-4.0, 2.4), (-0.8, 4.2), (2.6, 1.6), (7.4, 2.2))]
for f in (0.3, 0.65):
    k = int(round(K1 + (K2 - K1) * f))
    z = z1 + (ZT - z1) * f
    x, y, nx_, ny_, _ = face(k, z)
    SPOTS.append((*m((x - nx_ * (cl.R + 1.5 * S), y - ny_ * (cl.R + 1.5 * S))), z / S))
for p in (T(-0.20, 0.30), T(0.42, 0.44), T(0.12, 0.10)):
    if on_plateau(p, 0.15, 0.0):
        SPOTS.append((*m(p), land.z(*p) / S))
for p in (T(0.05, -0.92), T(0.22, -1.08), T(-0.30, -0.95)):
    SPOTS.append((*m(p), land.z(*p) / S))
K.people(SPOTS, PL.people_scale(1.5), seed=2630)

roles = {'carved': M['bkCarved'], 'flag': M['bkFlag'], 'flagD': M['bkFlagD'], 'stele': M['bkStele'], 'steleD': M['bkSteleD'], 'carve': M['bkCarve'],
         'white': M['bkWhite'], 'dark': M['bkDark']}
K.build(roles)
render('rock-mosques-of-mangystau')
