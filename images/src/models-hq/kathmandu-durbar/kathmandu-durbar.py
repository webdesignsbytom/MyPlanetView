# Kathmandu Durbar Square in the high-quality look (hq.py), laid out in metres: the old royal square's
# Newar pagoda temples, each on its stepped brick plinth with stone edges, its brick cella with carved
# dark wooden doors under gilded arches, its roofs of dark tiles stacked one over another, each held on
# a ring of carved wooden struts, and a golden finial on top: the Maju Deval on its nine tall steps (the
# square's meeting place, people sitting on them), the Trailokya Mohan Narayan, a small Narayan shrine,
# the tall Taleju temple on its twelve steps behind; the old palace's long brick front with rows of
# carved wooden windows and the nine-storey Basantapur tower rising from it; the paved square, its
# pigeons and people. (The temples' carved figures are left out.)
# Run: blender -b --factory-startup -P kathmandu-durbar.py -- kathmandu-durbar-1024.png 1024 kathmandu-durbar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2313)
M['kdBrick'] = material('durbarBrick', '#a4523a', 0.85, vary='#8f4530', vary_scale=40, bump=0.35, bump_scale=260)
M['kdStone'] = material('durbarStone', '#a08f7d', 0.85, vary='#94836f', vary_scale=24, bump=0.3, bump_scale=200)
M['kdWood'] = material('durbarWood', '#3b261b', 0.7, vary='#4a3022', vary_scale=60, bump=0.5, bump_scale=300)
M['kdTiles'] = banded(material('durbarTiles', '#4c2f24', 0.8, vary='#3f271e', vary_scale=30), 'Z', 22.0, 0.7)
M['kdPaving'] = material('durbarPaving', '#a99482', 0.88, vary='#9a8470', vary_scale=26, bump=0.3, bump_scale=180)
M['kdPigeon'] = material('pigeon', '#7d7f86', 0.7)
M['kdWhite'] = material('gaddiWhite', '#ece8df', 0.7, vary='#e2ddd2', vary_scale=24, bump=0.15, bump_scale=160)
bpy.data.objects['turf'].data.materials[0] = M['kdPaving']

S = 0.036               # metres to the tile's units
XO, YO = 0.0, 0.0
Z0 = G + 0.004
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def loft_squares(bm, cx, cy, rings):
    """A solid through square rings of (half-width x, half-width y, z), bottom to top."""
    vs = [[bm.verts.new(P(cx + sx * hx, cy + sy * hy, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for hx, hy, z in rings]
    for a_, b_ in zip(vs, vs[1:]):
        for k in range(4):
            bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])


def strut(bm, a, b, t):
    d = b - a
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((t, t, d.length, 1)))


br, stn, wd, tl = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WOOD, GILT = [], []
BEFORE = set(bpy.data.objects)
FACES = ((0, -1), (1, 0), (0, 1), (-1, 0))


def opening(spec_list, cx, cy, half, face, z0, w, h, shape='rect', along=0.0):
    nx, ny = face
    q = P(cx + nx * half - ny * along, cy + ny * half + nx * along, z0)
    spec_list.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def plinth(cx, cy, steps, a0, a1, rise, stair=None):
    """The stepped plinth: brick steps narrowing upwards, each edged in stone; a stair up one side."""
    for i in range(steps):
        a = a0 - (a0 - a1) * i / max(1, steps - 1)
        z0, z1 = i * rise, (i + 1) * rise
        mbox(br, cx - a, cx + a, cy - a, cy + a, z0 - (0.05 if i else 0.2), z1 - 0.12)
        mbox(stn, cx - a - 0.06, cx + a + 0.06, cy - a - 0.06, cy + a + 0.06, z1 - 0.15, z1)
    if stair:
        sw = stair
        top = steps * rise
        n = steps * 3
        run = (a0 - a1 + 0.6) / n
        for j in range(n):
            v0 = cy - a0 - 0.6 + j * run
            v1 = v0 + run if j < n - 1 else cy - a1 + 0.4
            mbox(stn, cx - sw, cx + sw, v0, v1, -0.1, top * (j + 1) / n + 0.03)
    return steps * rise


def pagoda(cx, cy, z0, storeys, wall_mat=None, doors=True):
    """A Newar pagoda: for each storey its brick walls, a door or window on every side, the tiled roof
    over it held on carved struts; a gilded finial on the last."""
    z = z0
    for k, (wh, h, eh, rise) in enumerate(storeys):
        last = k == len(storeys) - 1
        mbox(br, cx - wh, cx + wh, cy - wh, cy + wh, z - 0.25, z + h)
        mbox(wd, cx - wh - 0.08, cx + wh + 0.08, cy - wh - 0.08, cy + wh + 0.08, z + h - 0.45, z + h + 0.05)          # the cornice beam
        for face in FACES:
            if k == 0 and doors:
                opening(WOOD, cx, cy, wh, face, z, min(1.6, wh * 0.5), min(2.5, h * 0.72))
                opening(GILT, cx, cy, wh + 0.04, face, z + min(2.5, h * 0.72) + 0.1, min(1.9, wh * 0.6), min(0.95, wh * 0.3), 'arch')
            else:
                for along in ((-0.9, 0.0, 0.9) if wh > 2.4 else (0.0,)):
                    opening(WOOD, cx, cy, wh, face, z + h * 0.3, 0.7 if wh > 2.4 else 1.0, h * 0.42, along=along)
        ze = z + h + 0.05
        top = 0.35 if last else storeys[k + 1][0] - 0.05
        loft_squares(tl, cx, cy, [(eh, eh, ze - 0.3), (eh, eh, ze), (top, top, ze + rise)])
        for nx, ny in FACES:                                          # the struts, wall to eave
            n = max(2, round(2 * wh / 1.05))
            for i in range(n):
                s = -wh + 0.35 + (2 * wh - 0.7) * i / (n - 1)
                a = P(cx + nx * (wh + 0.05) - ny * s, cy + ny * (wh + 0.05) + nx * s, z + h - 2.0 if not last else z + h - 1.3)
                b = P(cx + nx * (eh - 0.55) - ny * s * 1.12, cy + ny * (eh - 0.55) + nx * s * 1.12, ze - 0.32)
                strut(wd, a, b, 0.16 * S)
        for sx in (-1, 1):                                            # and one at each corner
            for sy in (-1, 1):
                strut(wd, P(cx + sx * wh, cy + sy * wh, z + h - 1.8), P(cx + sx * (eh - 0.7), cy + sy * (eh - 0.7), ze - 0.32), 0.18 * S)
        z = ze + rise - 0.25
    zt = z + 0.25
    lathe(f'gajur{cx:.0f}_{cy:.0f}', M['gold'], [(r * S, q * S) for r, q in ((0.55, 0.0), (0.6, 0.25), (0.3, 0.45), (0.5, 0.75), (0.5, 0.95), (0.22, 1.15), (0.34, 1.4),
                                                                                (0.12, 1.7), (0.2, 1.9), (0.05, 2.35), (0.0, 2.7))], P(cx, cy, zt - 0.1), segs=24, smooth=True)
    return zt + 2.6


# ------------------------------------------------------------------ the temples
zm = plinth(-12.0, -6.0, 9, 9.5, 5.8, 0.75, stair=1.6)                 # the Maju Deval
pagoda(-12.0, -6.0, zm, [(3.4, 3.4, 6.2, 2.4), (2.6, 2.0, 4.8, 1.9), (1.9, 1.7, 3.5, 2.4)])
zt = plinth(-16.0, 21.0, 12, 8.0, 4.6, 0.95)                           # the Taleju, behind
pagoda(-16.0, 21.0, zt, [(3.2, 3.6, 6.4, 2.4), (2.5, 2.4, 5.0, 2.0), (1.8, 2.0, 3.7, 2.6)])
zn = plinth(8.0, -12.0, 5, 6.0, 4.2, 0.6, stair=1.3)                   # the Trailokya Mohan Narayan
pagoda(8.0, -12.0, zn, [(2.7, 3.0, 5.0, 2.0), (2.0, 1.8, 3.9, 1.7), (1.5, 1.5, 2.9, 2.0)])
zs = plinth(-29.0, -14.0, 3, 3.6, 2.8, 0.6, stair=0.9)                 # a small Narayan shrine
pagoda(-29.0, -14.0, zs, [(1.8, 2.6, 3.4, 1.5), (1.3, 1.4, 2.5, 1.6)])

# ------------------------------------------------------------------ the old palace's front and the Basantapur tower
PX0, PX1, PY0, PY1, PH = 0.0, 22.0, 13.5, 21.5, 11.0
mbox(br, PX0, PX1, PY0, PY1, -0.2, PH)
mbox(stn, PX0 - 0.1, PX1 + 0.1, PY0 - 0.1, PY1 + 0.1, -0.2, 0.7)
for zb in (3.7, 7.4):
    mbox(wd, PX0 - 0.15, PX1 + 0.15, PY0 - 0.15, PY1 + 0.15, zb - 0.3, zb)
loft_squares(tl, (PX0 + PX1) / 2, (PY0 + PY1) / 2, [((PX1 - PX0) / 2 + 1.3, (PY1 - PY0) / 2 + 1.3, PH - 0.25), ((PX1 - PX0) / 2 + 1.3, (PY1 - PY0) / 2 + 1.3, PH),
                                                    ((PX1 - PX0) / 2 - (PY1 - PY0) / 2 + 0.6, 0.15, PH + 4.2)])
for zb, h, w in ((0.9, 2.3, 1.3), (4.4, 2.0, 1.1), (8.0, 1.8, 1.1)):
    for x in [PX0 + 1.6 + 2.4 * i for i in range(9)]:
        q = P(x, PY0, zb)
        WOOD.append((q.x, q.y, q.z, w * S, h * S, (0, -1), 'rect'))
    for y in [PY0 + 1.6 + 2.4 * i for i in range(3)]:
        q = P(PX0, y, zb)
        WOOD.append((q.x, q.y, q.z, w * S, h * S, (-1, 0), 'rect'))
TX, TY, TH = 25.0, 17.5, 14.0
mbox(br, TX - 4.2, TX + 4.2, TY - 4.2, TY + 4.2, -0.2, TH)
mbox(stn, TX - 4.3, TX + 4.3, TY - 4.3, TY + 4.3, -0.2, 0.7)
for zb in (3.7, 7.4, 11.0):
    mbox(wd, TX - 4.35, TX + 4.35, TY - 4.35, TY + 4.35, zb - 0.3, zb)
for zb in (0.9, 4.4, 8.0, 11.4):
    for face in ((0, -1), (-1, 0)):
        for along in (-2.0, 0.0, 2.0):
            opening(WOOD, TX, TY, 4.2, face, zb, 1.1, 2.0 if zb < 11 else 1.5, along=along)
pagoda(TX, TY, TH, [(3.6, 2.6, 5.4, 1.8), (2.9, 2.0, 4.4, 1.5), (2.2, 1.8, 3.4, 1.3), (1.6, 1.5, 2.6, 1.8)], doors=False)

# ------------------------------------------------------------------ the Gaddi Baithak, the palace's white columned wing on the square
wh = bmesh.new()
GX0, GX1, GY0, GY1 = 19.0, 31.0, -10.0, 2.0
mbox(wh, GX0, GX1, GY0, GY1, -0.2, 10.0)
mbox(stn, GX0 - 2.2, GX1 + 0.2, GY0 - 0.2, GY1 + 0.2, -0.2, 1.2)
for j in range(4):                                                    # its steps
    mbox(stn, GX0 - 2.2 - 0.45 * (j + 1), GX0 - 2.2 - 0.45 * j + (0.05 if j == 0 else 0.0), -6.0, -2.0, -0.2, 1.2 - 0.3 * (j + 1))
for z0, z1 in ((5.0, 5.7), (9.4, 10.4)):                              # the entablatures over the two rows of columns
    mbox(wh, GX0 - 2.0, GX1 + 0.15, GY0 - 0.15, GY1 + 0.15, z0, z1)
mbox(wh, GX0 - 2.0, GX0 - 1.7, GY0 - 0.15, GY1 + 0.15, 11.3, 11.55)        # the balustrade's rail
for y in [GY0 + 0.3 + 11.4 * i / 7 for i in range(8)]:
    for z0, z1 in ((1.2, 5.0), (5.7, 9.4)):
        bmesh.ops.create_cone(wh, cap_ends=True, cap_tris=False, segments=16, radius1=0.3 * S, radius2=0.26 * S, depth=(z1 - z0) * S,
                              matrix=Matrix.Translation(P(GX0 - 1.6, y, (z0 + z1) / 2)))
    bmesh.ops.create_cone(wh, cap_ends=True, cap_tris=False, segments=8, radius1=0.11 * S, radius2=0.11 * S, depth=0.9 * S,
                          matrix=Matrix.Translation(P(GX0 - 1.85, y, 10.85)))
GLASS = []
for y in [GY0 + 1.4 + 9.2 * i / 4 for i in range(5)]:
    for z0 in (1.6, 6.1):
        q = P(GX0, y, z0)
        GLASS.append((q.x, q.y, q.z, 1.2 * S, 2.6 * S, (-1, 0), 'arch'))
for x in [GX0 + 1.6 + 8.8 * i / 3 for i in range(4)]:
    for z0 in (1.6, 6.1):
        q = P(x, GY0, z0)
        GLASS.append((q.x, q.y, q.z, 1.2 * S, 2.6 * S, (0, -1), 'arch'))
finish('gaddiBaithak', wh, M['kdWhite'], smooth_sides=False)
windows('gaddiWindows', M['window'], GLASS, depth=0.2 * S)

finish('brick', br, M['kdBrick'], smooth_sides=False)
finish('stone', stn, M['kdStone'], smooth_sides=False)
finish('woodwork', wd, M['kdWood'], smooth_sides=False)
finish('roofs', tl, M['kdTiles'], smooth_sides=False)
windows('carvedWindows', M['kdWood'], WOOD, depth=0.3 * S)
windows('gilding', M['gold'], GILT, depth=0.12 * S)

# ------------------------------------------------------------------ people, pigeons
PEOPLE = [(-12.0 + d, -6.0 - 9.5 + 0.4 + (9.5 - 5.8) * i / 8 + 0.0, i * 0.75 + 0.75, 1.57, c) for i, d, c in
          ((1, -5.0, 'red'), (2, 3.6, 'yellow'), (3, -3.0, 'white'), (4, 5.0, 'blue'), (2, -6.4, 'green'), (5, 2.6, 'red'), (1, 6.4, 'denim'))]
PEOPLE += [(-3.0, -22.0, 0.0, 1.0, 'yellow'), (2.0, -25.0, 0.0, 4.0, 'red'), (-20.0, -22.0, 0.0, 0.5, 'blue'), (14.0, 2.0, 0.0, 3.0, 'white'),
           (-2.0, 6.0, 0.0, 2.2, 'green'), (20.0, -20.0, 0.0, 5.0, 'denim'), (-24.0, 4.0, 0.0, 0.2, 'red'), (5.0, 8.0, 0.0, 4.4, 'yellow')]
for i, (u, v, z, rot, shirt) in enumerate(PEOPLE):
    q = P(u, v, z)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)
BIRDS = []
for cxp, cyp in ((-4.0, -18.0), (12.0, 6.0), (-22.0, 2.0)):
    for _ in range(14):
        q = P(cxp + rng.uniform(-2.5, 2.5), cyp + rng.uniform(-2.0, 2.0), 0.15)
        BIRDS.append(((q.x, q.y, q.z), 0.16 * S, 0.7))
blob_cloud('pigeons', M['kdPigeon'], BIRDS, subdivisions=1)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('kathmandu-durbar')
