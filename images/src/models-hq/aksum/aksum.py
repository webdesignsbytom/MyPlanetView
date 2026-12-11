# The Stelae of Aksum in the high-quality look (hq.py), laid out in metres: the Northern Stelae Park,
# with King Ezana's stela and the Obelisk of Aksum standing on their stone platforms, each a single
# granite block carved as a many-storeyed tower: a false door with its lock at the foot, then storey on
# storey of beam bands with their round "monkey head" ends and windows on every face, under a rounded
# top; the Great Stele lying where it fell, broken in pieces on its side, its top crashed onto the
# Nefas Mawcha's great capstone; rough undecorated stelae standing and leaning round them; paths,
# acacias and junipers on the dry highland grass, and visitors.
# Run: blender -b --factory-startup -P aksum.py -- aksum-1024.png 1024 aksum.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(2437)
M['akGrass'] = material('akGrass', '#a9a35e', 0.9, vary='#979152', vary_scale=6, bump=0.3, bump_scale=300)
M['akPath'] = material('akPath', '#cdb994', 0.92, vary='#bea983', vary_scale=9, bump=0.25, bump_scale=320)
M['akGranite'] = material('akGranite', '#968d7e', 0.72, vary='#7a7468', vary_scale=22, bump=0.35, bump_scale=170)
M['akGraniteLight'] = material('akGraniteLight', '#a99f8e', 0.72, vary='#958f81', vary_scale=22, bump=0.3, bump_scale=170)
M['akGraniteDark'] = material('akGraniteDark', '#615b52', 0.8, vary='#544f47', vary_scale=22, bump=0.3, bump_scale=170)
M['akEarth'] = material('akEarth', '#b49a6c', 0.95, vary='#a58b5f', vary_scale=7, bump=0.3, bump_scale=300)
M['akRough'] = material('akRough', '#7f7a70', 0.85, vary='#6b675e', vary_scale=12, bump=0.6, bump_scale=110)
M['akBlock'] = masonry('akBlock', '#a39c8b', '#7a7465', scale=70.0, vary='#958e7d')
M['akAcacia'] = material('akAcacia', '#748c43', 0.85, vary='#627a38', vary_scale=14, bump=0.35, bump_scale=90)
M['akJuniper'] = material('akJuniper', '#4f6b3a', 0.85, vary='#425c31', vary_scale=14, bump=0.35, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['akGrass']

S = 0.0450              # metres to the tile's units
CX0, CY0 = 0.0, 3.5
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
GR, GL, RO, BL = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN = []


def win(x, y, z0, w, h, nx, ny):
    q = P(x, y, z0)
    WIN.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), 'rect'))


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def frame_box(bm, frame, a, b, c, d, z0, z1):
    """A box given in a frame's own (u along the face, v out of it) coordinates."""
    pts = [frame(u, v) for u, v in ((a, b), (c, b), (c, d), (a, d))]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def head(bm, frame, u, v, z, r, out):
    """A round beam end (a 'monkey head') standing out of a face."""
    ring = [(u + r * math.cos(2 * math.pi * k / 10), z + r * math.sin(2 * math.pi * k / 10)) for k in range(10)]
    add_prism(bm, [bm.verts.new(P(*frame(uu, v - 0.05), zz)) for uu, zz in ring],
              [bm.verts.new(P(*frame(uu, v + out), zz)) for uu, zz in ring])


def stela(cx, cy, wb, db, h, storeys, door=True):
    """A carved stela facing south (-y): a tapering shaft, a rounded top, and its storeys on every face."""
    wt, dt = wb * 0.84, db * 0.82
    hs = h - wt / 2                                                              # the shaft below the round top
    hw = lambda z: (wb + (wt - wb) * z / hs) / 2
    hd = lambda z: (db + (dt - db) * z / hs) / 2
    add_prism(GR, [GR.verts.new(P(cx + u, cy + v, -0.3)) for u, v in ((-wb / 2, -db / 2), (wb / 2, -db / 2), (wb / 2, db / 2), (-wb / 2, db / 2))],
              [GR.verts.new(P(cx + u, cy + v, hs)) for u, v in ((-wt / 2, -dt / 2), (wt / 2, -dt / 2), (wt / 2, dt / 2), (-wt / 2, dt / 2))])
    arc = [(wt / 2 * math.cos(math.pi * k / 16), hs + wt / 2 * math.sin(math.pi * k / 16)) for k in range(17)]
    add_prism(GR, [GR.verts.new(P(cx + u, cy - dt / 2, z)) for u, z in arc], [GR.verts.new(P(cx + u, cy + dt / 2, z)) for u, z in arc])
    # the band under the round top, and a dished disc on its face
    box3(GL, cx - wt / 2 - 0.08, cy - dt / 2 - 0.08, cx + wt / 2 + 0.08, cy + dt / 2 + 0.08, hs - 0.5, hs)
    zb = 2.6 if door else 0.8                                                    # the storeys start above the door
    step = (hs - 0.9 - zb) / storeys
    for face in ('front', 'back', 'left', 'right'):
        for i in range(storeys + 1):
            z = zb + i * step
            w, d = hw(z), hd(z)
            if face in ('front', 'back'):
                s = -1 if face == 'front' else 1
                frame = lambda u, v, s=s, d=d: (cx + u * -s, cy + s * (d + v))
                half = w
            else:
                s = -1 if face == 'left' else 1
                frame = lambda u, v, s=s, w=w: (cx + s * (w + v), cy + u * s)
                half = d
            # the beam band across the face, and its round ends
            frame_box(GL, frame, -half - 0.06, -0.06, half + 0.06, 0.1, z - 0.22, z + 0.22)
            n = max(2, int(half * 2 / 0.55))
            for k in range(n):
                u = -half + (k + 0.5) * 2 * half / n
                head(GL, frame, u, 0.1, z, 0.1, 0.1)
            if i == storeys:
                continue
            # the windows of the storey above the band
            hwin = step * 0.5
            zw = z + 0.22 + (step - 0.22 - hwin) * 0.45
            nx, ny = (0.0, float(s)) if face in ('front', 'back') else (float(s), 0.0)
            cols = (-0.5, 0.5) if face in ('front', 'back') else (0.0,)
            for c in cols:
                ww = half * (0.34 if face in ('front', 'back') else 0.5)
                x, y = frame(c * half, 0.0)
                win(x, y, zw, ww, hwin, nx, ny)
                # the stone cross of the window frame
                frame_box(GL, frame, c * half - 0.05, -0.04, c * half + 0.05, 0.07, zw, zw + hwin)
                frame_box(GL, frame, c * half - ww / 2, -0.04, c * half + ww / 2, 0.07, zw + hwin * 0.55 - 0.05, zw + hwin * 0.55 + 0.05)
    if door:                                                                     # the false door, its frame and lock
        d = hd(0.0)
        win(cx, cy - d, 0.15, wb * 0.34, 2.1, 0.0, -1.0)
        frame_box(GL, lambda u, v: (cx + u, cy - d - v), -wb * 0.24, -0.05, wb * 0.24, 0.12, 2.25, 2.5)
        for s in (-1, 1):
            frame_box(GL, lambda u, v: (cx + u, cy - d - v), s * wb * 0.17 - 0.07, -0.05, s * wb * 0.17 + 0.07, 0.12, 0.0, 2.25)
        frame_box(GL, lambda u, v: (cx + u, cy - d - v), -0.14, -0.05, 0.14, 0.14, 1.05, 1.4)


def platform(cx, cy, w, d, h=0.9, plates=4):
    """The stone base platform a stela stands on, with its offering plates."""
    box3(BL, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, -0.2, h)
    box3(BL, cx - w / 2 + 0.6, cy - d / 2 + 0.6, cx + w / 2 - 0.6, cy + d / 2 - 0.6, h - 0.1, h + 0.35)
    for k in range(plates):
        x = cx - w / 2 + 1.1 + k * (w - 2.2) / max(1, plates - 1)
        cylinder(f'plate{cx:.0f}{k}', M['akGraniteLight'], 0.42 * S, 0.22 * S, P(x, cy - d / 2 - 0.9, -0.05), segs=18)


# ------------------------------------------------------------------ the two standing stelae
platform(-6.5, 7.0, 7.5, 5.0)
stela(-6.5, 7.0, 2.4, 1.15, 24.0, 10)                                            # the Obelisk of Aksum
platform(7.5, 4.0, 7.0, 4.6)
stela(7.5, 4.0, 2.6, 1.2, 20.6, 9)                                               # King Ezana's stela

# ------------------------------------------------------------------ the Great Stele, fallen and broken, on its side
# it lies from its foot towards the west-north-west, its top part crashed onto the Nefas Mawcha's capstone
L0, WB, DB = 33.0, 3.8, 2.4
ax, ay, ang = 12.5, -15.0, math.radians(166.0)
ca0, sa0 = math.cos(ang), math.sin(ang)
cap_s = 27.5                                                                     # the capstone's middle along the stele
ccx, ccy = ax + ca0 * cap_s, ay + sa0 * cap_s
cfr = lambda u, v: (ccx + ca0 * u - sa0 * v, ccy + sa0 * u + ca0 * v)
pts = [cfr(u, v) for u, v in ((-8.0, -3.6), (8.0, -3.6), (8.0, 3.6), (-8.0, 3.6))]
add_prism(BL, [BL.verts.new(P(x, y, -0.2)) for x, y in pts], [BL.verts.new(P(x, y, 0.9)) for x, y in pts])
PIECES = [(0.0, 7.2, -0.06, 0.0, 0.0), (8.0, 14.8, 0.09, 0.5, 0.0), (15.8, 22.4, -0.1, 1.4, 0.0), (23.4, 30.6, 0.12, 1.2, 0.9)]
for k, (s0, s1, twist, side, z0) in enumerate(PIECES):
    a = ang + twist
    mid = (s0 + s1) / 2
    ox, oy = ax + ca0 * mid - sa0 * side, ay + sa0 * mid + ca0 * side
    ca, sa = math.cos(a), math.sin(a)
    fr = lambda u, v, ox=ox, oy=oy, ca=ca, sa=sa: (ox + ca * u - sa * v, oy + sa * u + ca * v)
    half = (s1 - s0) / 2
    tap = 1.0 - 0.16 * mid / L0
    wd, dp = WB * tap, DB * tap
    pts = [fr(-half, -dp / 2), fr(half, -dp / 2), fr(half, dp / 2), fr(-half, dp / 2)]
    add_prism(GR, [GR.verts.new(P(x, y, z0 - 0.3)) for x, y in pts], [GR.verts.new(P(x, y, z0 + wd - 0.2)) for x, y in pts])
    if k == len(PIECES) - 1:                                                     # the rounded top, at its far end
        r = (wd - 0.1) / 2
        arc = [(half + r * math.sin(math.pi * q / 16), z0 - 0.25 + r + r * math.cos(math.pi * q / 16)) for q in range(17)]
        add_prism(GR, [GR.verts.new(P(*fr(u, -dp / 2), z)) for u, z in arc], [GR.verts.new(P(*fr(u, dp / 2), z)) for u, z in arc])
    # its storeys lie along it: bands across, and windows between them, on the face turned to us (+v)
    nst = 4
    for i in range(nst + 1):
        u = -half + i * (2 * half) / nst
        frame_box(GL, fr, u - 0.2, dp / 2 - 0.05, u + 0.2, dp / 2 + 0.12, z0 - 0.1, z0 + wd - 0.15)
        for j in range(3):
            zz = z0 + 0.5 + j * (wd - 1.2) / 2
            ring = [(u + 0.1 * math.cos(2 * math.pi * q / 10), zz + 0.1 * math.sin(2 * math.pi * q / 10)) for q in range(10)]
            add_prism(GL, [GL.verts.new(P(*fr(uu, dp / 2 + 0.05), zt)) for uu, zt in ring], [GL.verts.new(P(*fr(uu, dp / 2 + 0.2), zt)) for uu, zt in ring])
        if i < nst:
            uc = u + (2 * half) / nst / 2
            x, y = fr(uc, dp / 2)
            for j in (0, 1):
                q = P(x, y, z0 + 0.35 + j * (wd - 0.75) / 2)
                WIN.append((q.x, q.y, q.z, 0.7 * S, (wd - 1.4) / 2 * 0.8 * S, (-sa, ca), 'rect'))

# ------------------------------------------------------------------ rough stelae, standing and leaning
STELAE = [(-17.0, 14.0, 7.0), (-12.0, 19.0, 4.6), (-22.0, 5.0, 3.8), (-1.0, 16.0, 6.0), (3.0, 20.5, 4.2),
          (17.0, 13.0, 7.5), (21.0, 3.0, 5.2), (13.0, 19.0, 3.4), (-7.0, 22.0, 3.0), (24.5, -6.0, 3.8),
          (-27.0, -3.0, 3.2), (-2.5, 23.5, 2.6), (24.0, 10.0, 2.8), (-24.0, 12.0, 2.5), (19.0, -14.0, 2.4),
          (0.5, 6.5, 3.4), (-14.0, 2.0, 2.8), (-19.0, 20.0, 2.2), (9.0, 15.0, 2.6), (-27.0, 7.0, 2.0),
          (27.0, -1.0, 2.2), (-9.0, 13.0, 2.0), (-21.0, -19.0, 3.0), (-14.0, -23.0, 2.2), (6.0, -24.0, 2.4)]
for k, (x, y, h) in enumerate(STELAE):
    w, d = 0.55 + 0.16 * h * rng.uniform(0.8, 1.2), 0.45 + 0.05 * h
    lean = (rng.uniform(-0.09, 0.09), rng.uniform(-0.06, 0.1))
    rot = rng.uniform(-0.3, 0.3)
    c, s_ = math.cos(rot), math.sin(rot)
    base = [(x + c * u - s_ * v, y + s_ * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    rings = [[P(px, py, -0.3) for px, py in base]]
    for t in (0.5, 0.85, 1.0):
        sh = 1.0 - 0.25 * t
        top = []
        for j, (px, py) in enumerate(base):
            ux, uy = x + (px - x) * sh + lean[0] * h * t, y + (py - y) * sh + lean[1] * h * t
            zz = h * t - (0.0 if t < 1.0 else (0.25 * h * 0.2 if j in (0, 3) else 0.0)) + (rng.uniform(-0.15, 0.15) if t == 1.0 else 0.0)
            top.append(P(ux, uy, zz))
        rings.append(top)
    loft(f'stone{k}', M['akRough'], [[v.to_tuple() for v in r] for r in rings], cap=True, smooth=False)

# ------------------------------------------------------------------ paths, trees, visitors
def ribbon(name, pts, w, top=0.003):
    """A path of width w along a line of points (metres), cut to the base."""
    left, right = [], []
    for k, (x, y) in enumerate(pts):
        a0 = pts[max(0, k - 1)]
        a1 = pts[min(len(pts) - 1, k + 1)]
        dx, dy = a1[0] - a0[0], a1[1] - a0[1]
        n = math.hypot(dx, dy)
        nx, ny = -dy / n * w / 2, dx / n * w / 2
        left.append(P(x + nx, y + ny, 0).to_tuple()[:2])
        right.append(P(x - nx, y - ny, 0).to_tuple()[:2])
    slab(name, M['akPath'], left + right[::-1], G - 0.002, G + top)


ribbon('pathIn', [(20.0, -34.0), (19.5, -24.0), (17.5, -15.0), (13.0, -7.0), (8.5, -0.5)], 3.2)
ribbon('pathAcross', [(13.0, -7.0), (5.0, -0.5), (-2.0, 2.5), (-6.5, 3.0)], 2.6, top=0.0024)          # never level with the other: coplanar tops render black
for k, (pts) in enumerate(([(-26.0, -14.0), (-20.0, -15.5), (-10.0, -15.5)], [(-30.0, 9.0), (-24.0, 1.0), (-18.0, -2.0)], [(24.0, 16.0), (16.0, 8.0), (11.0, 7.0)])):
    poly = [P(x + 4.0 * math.cos(t) * (1.0 + 0.2 * math.sin(3 * t + k)), y + 2.6 * math.sin(t), 0).to_tuple()[:2] for x, y in pts[1:2] for t in [2 * math.pi * q / 14 for q in range(14)]]
    slab(f'earth{k}', M['akEarth'], poly, G - 0.002, G + 0.0015)

CROWNS, JUNI = [], []
TREES = []
for _ in range(4000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 5.0 or len(TREES) >= 15:
        continue
    if -20.0 < x < 16.0 or x < -8.0 and y < -2.0 or y < -12.0 and abs(x) < 24.0 or 12.0 < x < 24.0 and y < -5.0:
        continue
    if any(math.hypot(x - a, y - b) < 3.0 for a, b, h in STELAE) or any(math.hypot(x - a, y - b) < 7.0 for a, b in TREES):
        continue
    TREES.append((x, y))
for k, (x, y) in enumerate(TREES):
    if y > 18.0 or k % 3 == 0:
        h = rng.uniform(5.5, 8.0)                                                # a juniper
        bar(f'jun{k}', M['trunk'], P(x, y, -0.2), P(x, y, h * 0.5), 0.3 * S)
        for j in range(9):
            t = j / 8
            JUNI.append((P(x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), h * (0.35 + 0.6 * t)).to_tuple(), (2.0 - 1.3 * t) * S, 0.9))
        continue
    h = rng.uniform(3.8, 5.2)                                                    # a flat-topped acacia
    bar(f'acacia{k}', M['trunk'], P(x, y, -0.2), P(x + 0.4, y - 0.3, h * 0.7), 0.32 * S)
    for j in range(3):
        a = rng.uniform(0, 2 * math.pi)
        bar(f'acacia{k}b{j}', M['trunk'], P(x + 0.4, y - 0.3, h * 0.7), P(x + 0.4 + 1.8 * math.cos(a), y - 0.3 + 1.8 * math.sin(a), h), 0.2 * S)
    for j in range(10):
        a = 2 * math.pi * j / 10 + rng.uniform(-0.3, 0.3)
        d = rng.uniform(0.6, 2.8)
        CROWNS.append((P(x + 0.4 + d * math.cos(a), y - 0.3 + d * math.sin(a), h + rng.uniform(-0.1, 0.3)).to_tuple(), rng.uniform(1.3, 1.8) * S, 0.38))
blob_cloud('acacias', M['akAcacia'], CROWNS, subdivisions=2)
blob_cloud('junipers', M['akJuniper'], JUNI, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(18.8, -25.5), (18.5, -20.0), (16.0, -12.0), (10.5, -3.5), (3.0, 0.5), (-3.5, 2.6), (-1.0, 1.8), (11.0, 0.0), (-4.0, -2.0), (14.5, -9.0)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

windows('openings', M['akGraniteDark'], WIN, depth=0.003)
finish('granite', GR, M['akGranite'], smooth_sides=False)
finish('carving', GL, M['akGraniteLight'], smooth_sides=False)
finish('platforms', BL, M['akBlock'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('aksum')
