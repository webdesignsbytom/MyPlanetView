# Pattadakal in the high-quality look (hq.py, parts.py), laid out in metres: the Chalukya temples on the
# Malaprabha in Karnataka. The Virupaksha temple of 745: its moulded base, the sanctum's walls with their
# pilasters and figure niches, the curved eave and the parapet of little shrines, and the southern tower
# over it in three storeys, each ringed with its miniature shrines, the square domed crown and its finial,
# the frontal arch reaching out over the vestibule; the pillared hall before it with its pierced stone
# windows, its porches and steps, its eave and parapet; the Nandi pavilion facing it with the bull in it;
# and two of the smaller temples nearby with the curved northern towers, their ribbed crowns and pots, drawn
# nearer than they stand; the lawns, paths and trees, and people.
# Run: blender -b --factory-startup -P pattadakal.py -- pattadakal-1024.png 1024 pattadakal.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(745)
PL = Plan(0.052, origin=(0.0, -3.0))
S = PL.S
M['ptStone'] = cavity(ashlar('ptStone', '#c09366', '#ae8661', '#b38a62', 2.2, 0.6, S, rough=0.85), 0.03, 0.4)
M['ptShade'] = cavity(material('ptShade', '#a97f58', 0.85, vary='#97704c', vary_scale=12, bump=0.3, bump_scale=200), 0.03, 0.4)
M['ptCarved'] = cavity(material('ptCarved', '#b88b60', 0.85, vary='#8e6a49', vary_scale=40, bump=0.6, bump_scale=300), 0.04, 0.35)
M['ptBasalt'] = cavity(material('ptBasalt', '#36322e', 0.4, vary='#2a2724', vary_scale=14, bump=0.15, bump_scale=220), 0.03, 0.45)
M['ptPath'] = material('ptPath', '#d6c7a6', 0.9, vary='#c8b896', vary_scale=60, bump=0.4, bump_scale=600)
M['ptLeaf'] = material('ptLeaf', '#3f7d34', 0.8, vary='#356d2b', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sq(cx, cy, hx, hy=None):
    hy = hx if hy is None else hy
    return [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)]


def hara(cx, cy, hw, z, unit=1.1, role='shade'):
    """A parapet of miniature shrines round a square: a domed square one at each corner, a long vaulted one
    in the middle of each side, and little cells between."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * (hw - unit / 2), cy + sy * (hw - unit / 2)
            K.box(role, x - unit / 2, y - unit / 2, x + unit / 2, y + unit / 2, z - 0.02, z + unit * 0.8)
            K.blob(role, x, y, z + unit * 0.95, unit * 0.48, 0.8)
    for (x, y, along_x) in ((cx, cy - hw + unit / 2, True), (cx, cy + hw - unit / 2, True), (cx - hw + unit / 2, cy, False), (cx + hw - unit / 2, cy, False)):
        L = hw * 0.7
        if along_x:
            K.box(role, x - L / 2, y - unit / 2, x + L / 2, y + unit / 2, z - 0.02, z + unit * 0.75)
            K.prism_x(role, x - L / 2, x + L / 2, [(y - unit / 2, z + unit * 0.73), (y + unit / 2, z + unit * 0.73), (y, z + unit * 1.3)])
        else:
            K.box(role, x - unit / 2, y - L / 2, x + unit / 2, y + L / 2, z - 0.02, z + unit * 0.75)
            K.prism_y(role, y - L / 2, y + L / 2, [(x - unit / 2, z + unit * 0.73), (x + unit / 2, z + unit * 0.73), (x, z + unit * 1.3)])


def ribbed(name, cx, cy, z0, r, h, lobes=20):
    """An amalaka: a ribbed, cushion-shaped stone ring."""
    bm = bmesh.new()
    segs = lobes * 4
    rings = []
    for (fr, fz) in ((0.55, 0.0), (0.92, 0.2), (1.0, 0.5), (0.92, 0.8), (0.5, 1.0)):
        rings.append([bm.verts.new(PL.p(cx + r * fr * (1 + 0.07 * math.cos(lobes * t)) * math.cos(t), cy + r * fr * (1 + 0.07 * math.cos(lobes * t)) * math.sin(t),
                                        z0 + h * fz)) for t in (2 * math.pi * k / segs for k in range(segs))])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish(name, bm, M['ptStone'], smooth_all=True)


def nagara_temple(name, cx, cy, hw, wall, h, storeys):
    """A small temple with a curved northern tower: its base and walls with a niche each side, the tower
    in courses narrowing in a curve, the ribbed crown and the pot."""
    K.box('shade', cx - hw - 0.7, cy - hw - 0.7, cx + hw + 0.7, cy + hw + 0.7, -0.2, 1.1)
    K.box('stone', cx - hw, cy - hw, cx + hw, cy + hw, 1.05, 1.1 + wall)
    for (x, y, nx, ny) in ((cx, cy - hw, 0.0, -1.0), (cx - hw, cy, -1.0, 0.0), (cx + hw, cy, 1.0, 0.0)):
        K.opening('carved', x, y, 1.6, hw * 0.75, wall - 1.0, nx, ny, 'rect', 0.3)
        K.opening('dark', x, y, 1.9, hw * 0.45, wall - 1.7, nx, ny, 'rect', 0.35)
    K.band('shade', sq(cx, cy, hw), 1.1 + wall - 0.5, 1.1 + wall, 0.35)
    z0 = 1.1 + wall
    w = lambda t: hw * (1.0 - 0.58 * t ** 1.5)

    def ring(half, z):
        b = half * 0.36
        o = half * 0.13
        pts = []
        for k in range(4):
            side = [(-half, -half), (-b, -half), (-b, -half - o), (b, -half - o), (b, -half)]
            c, s_ = round(math.cos(k * math.pi / 2)), round(math.sin(k * math.pi / 2))
            pts += [PL.p(cx + c * x - s_ * y, cy + s_ * x + c * y, z) for x, y in side]
        return pts
    rings = []
    for k in range(storeys):
        t0, t1 = k / storeys, (k + 1) / storeys
        za, dz = z0 + h * t0, h / storeys
        rings += [ring(w(t0), za), ring(w(t0) * 1.06, za), ring(w(t0 + 0.15 / storeys) * 1.06, za + 0.15 * dz), ring(w(t0 + 0.15 / storeys), za + 0.15 * dz)]
    rings.append(ring(w(1.0), z0 + h))
    loft(name + 'Tower', M['ptStone'], rings, smooth=False)
    top = z0 + h
    cylinder(name + 'Neck', M['ptShade'], w(1.0) * 0.8 * S, 0.5 * S, PL.p(cx, cy, top - 0.02), segs=20)
    ribbed(name + 'Amalaka', cx, cy, top + 0.45, w(1.0) * 1.25, 1.0)
    lathe(name + 'Kalasha', M['ptStone'], [(0.35 * S, 0.0), (0.55 * S, 0.35 * S), (0.5 * S, 0.6 * S), (0.18 * S, 0.9 * S), (0.25 * S, 1.05 * S), (0.0, 1.6 * S)],
          PL.p(cx, cy, top + 1.42), segs=20, smooth=True)
    for j in range(5):                                                                             # its steps up to the door
        K.box('shade', cx - 1.0, cy - hw - 0.7 - (j + 1) * 0.35, cx + 1.0, cy - hw - 0.7 - j * 0.35 + 0.02, -0.2, 1.1 - (j + 1) * 0.2)


# ------------------------------------------------------------------ the Virupaksha temple: base, sanctum, its storeys and crown
VX, VY = 4.0, 9.0                                                                                  # the sanctum's middle
VH = 6.0                                                                                           # its half width
ZB = 1.6                                                                                           # the base's top
WZ = 7.4                                                                                           # the walls' top
K.box('stone', VX - VH - 0.6, VY - VH - 0.6, VX + VH + 0.6, VY + VH + 0.6, -0.2, ZB)
for (z0, z1, out) in ((0.3, 0.6, 0.25), (0.9, 1.15, 0.15)):
    K.band('shade', sq(VX, VY, VH + 0.6), z0, z1, out)
K.box('stone', VX - VH, VY - VH, VX + VH, VY + VH, ZB - 0.05, WZ)
for (x, y, nx, ny) in ((VX - VH, VY, -1.0, 0.0), (VX + VH, VY, 1.0, 0.0), (VX, VY + VH, 0.0, 1.0)):
    for u in (-3.6, 0.0, 3.6):                                                                     # the figure niches between the pilasters
        ox, oy = x - ny * u, y + nx * u
        K.opening('shade', ox, oy, ZB + 0.4, 2.0, WZ - ZB - 1.2, nx, ny, 'rect', 0.35)
        K.opening('carved', ox, oy, ZB + 0.7, 1.3, WZ - ZB - 1.9, nx, ny, 'rect', 0.2)
K.pilasters(VX - VH, VY + VH, VX - VH, VY - VH, 4, ZB, WZ - 0.3, w=0.55, out=0.4, role='shade', capitals=False)
K.pilasters(VX + VH, VY - VH, VX + VH, VY + VH, 4, ZB, WZ - 0.3, w=0.55, out=0.4, role='shade', capitals=False)
K.band('shade', sq(VX, VY, VH), WZ - 0.4, WZ, 0.5)
z = WZ
for (zz0, zz1, out) in ((z - 0.05, z + 0.45, 0.9), (z + 0.45, z + 0.7, 0.5)):                       # the curved eave
    K.band('shade', sq(VX, VY, VH), zz0, zz1, out)
hara(VX, VY, VH + 0.3, z + 0.7)
TIERS = [(VH - 0.9, 2.2), (VH - 2.1, 2.0), (VH - 3.1, 1.8)]
z += 0.7
for k, (hw, th) in enumerate(TIERS):
    K.box('stone', VX - hw, VY - hw, VX + hw, VY + hw, z - 0.05, z + th)
    K.band('shade', sq(VX, VY, hw), z + th - 0.35, z + th, 0.45)
    hara(VX, VY, hw + 0.2, z + th, unit=0.95 - 0.1 * k)
    for (x, y, nx, ny) in ((VX - hw, VY, -1.0, 0.0), (VX, VY - hw, 0.0, -1.0), (VX + hw, VY, 1.0, 0.0)):
        K.opening('dark', x, y, z + 0.3, 0.7, th - 0.8, nx, ny, 'round', 0.15)
    z += th
K.box('shade', VX - 1.6, VY - 1.6, VX + 1.6, VY + 1.6, z + 0.6, z + 1.5)                           # the neck and the square domed crown
CROWN = [(2.4, 0.0), (2.55, 0.35), (2.4, 0.9), (1.9, 1.5), (1.0, 2.0), (0.2, 2.2), (0.0, 2.2)]
lathe('crown', M['ptStone'], [(r * 1.4 * S, h * S) for r, h in CROWN], (0.0, 0.0, 0.0), segs=4,
      matrix=Matrix.Translation(PL.p(VX, VY, z + 1.45)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
lathe('crownFinial', M['ptShade'], [(0.4 * S, 0.0), (0.55 * S, 0.4 * S), (0.25 * S, 0.8 * S), (0.3 * S, 1.05 * S), (0.0, 1.6 * S)], PL.p(VX, VY, z + 3.6), segs=16,
      smooth=True)
SN0 = WZ + 0.7                                                                                     # the frontal arch over the vestibule
K.prism_x('stone', VX - 2.4, VX + 2.4, [(VY - VH - 2.6, SN0), (VY - VH + 0.5, SN0), (VY - VH + 0.5, SN0 + 4.6), (VY - VH - 1.2, SN0 + 4.6), (VY - VH - 2.6, SN0 + 2.4)])
K.opening('dark', VX, VY - VH - 1.9, SN0 + 1.2, 2.0, 2.4, 0.0, -1.0, 'round', 0.2)
K.opening('shade', VX, VY - VH - 1.9, SN0 + 1.0, 3.0, 3.0, 0.0, -1.0, 'round', 0.12)

# ------------------------------------------------------------------ the vestibule and the pillared hall
K.box('stone', VX - 3.0, VY - VH - 3.2, VX + 3.0, VY - VH + 0.2, -0.2, WZ)
HX0, HY0, HX1, HY1 = VX - 7.5, VY - VH - 17.0, VX + 7.5, VY - VH - 3.0
HALL = sq((HX0 + HX1) / 2, (HY0 + HY1) / 2, (HX1 - HX0) / 2, (HY1 - HY0) / 2)
K.box('stone', HX0 - 0.6, HY0 - 0.6, HX1 + 0.6, HY1 + 0.6, -0.2, ZB)
K.band('shade', offset_outline(HALL, 0.6), 0.3, 0.6, 0.25)
K.box('stone', HX0, HY0, HX1, HY1, ZB - 0.05, WZ - 0.6)
for (x0, y0, x1, y1, nx, ny, n) in ((HX0, HY0, HX1, HY0, 0.0, -1.0, 5), (HX0, HY1, HX0, HY0, -1.0, 0.0, 5), (HX1, HY0, HX1, HY1, 1.0, 0.0, 5)):
    for i in range(n):
        t = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if (ny and i == 2) or (nx and i == 2):
            continue
        K.opening('shade', x, y, ZB + 0.6, 1.9, 3.4, nx, ny, 'rect', 0.15)                          # a pierced stone window in its frame
        for gx in (-0.55, 0.0, 0.55):
            for gz in (0.9, 1.7, 2.5):
                K.opening('dark', x + abs(ny) * gx, y + abs(nx) * gx, ZB + 0.6 + gz, 0.34, 0.5, nx, ny, 'round', 0.2)
K.pilasters(HX0, HY0, HX1, HY0, 6, ZB, WZ - 0.9, w=0.5, out=0.25, role='shade', capitals=False)
K.band('shade', HALL, WZ - 0.65, WZ - 0.15, 0.9)
K.band('shade', offset_outline(HALL, -0.3), WZ - 0.2, WZ + 0.6, 0.5)
K.box('stoneRoof', HX0 + 0.15, HY0 + 0.15, HX1 - 0.15, HY1 - 0.15, WZ - 0.7, WZ - 0.5)
for (cx, cy, nx, ny) in ((VX, HY0, 0.0, -1.0), (HX0, (HY0 + HY1) / 2, -1.0, 0.0), (HX1, (HY0 + HY1) / 2, 1.0, 0.0)):
    px, py = cx + nx * 2.2, cy + ny * 2.2                                                          # the porches: pillars, roof, steps
    for u in (-1.6, 1.6):
        for d in (0.6, 2.2):
            x, y = cx + nx * d - ny * u, cy + ny * d + nx * u
            K.box('shade', x - 0.3, y - 0.3, x + 0.3, y + 0.3, ZB - 0.05, WZ - 1.2)
    K.box('stone', px - abs(ny) * 2.2 - abs(nx) * 1.6, py - abs(nx) * 2.2 - abs(ny) * 1.6, px + abs(ny) * 2.2 + abs(nx) * 1.6, py + abs(nx) * 2.2 + abs(ny) * 1.6,
          -0.2, ZB)
    K.box('shade', px - abs(ny) * 2.3 - abs(nx) * 1.9, py - abs(nx) * 2.3 - abs(ny) * 1.9, px + abs(ny) * 2.3 + abs(nx) * 1.9, py + abs(nx) * 2.3 + abs(ny) * 1.9,
          WZ - 1.25, WZ - 0.75)
    K.opening('dark', cx, cy, ZB, 1.4, 3.0, nx, ny, 'rect', 0.12)
    for j in range(5):
        o = 3.8 + 0.4 * j
        ax_, ay_ = cx + nx * (o - 0.02), cy + ny * (o - 0.02)
        bx_, by_ = cx + nx * (o + 0.4), cy + ny * (o + 0.4)
        K.box('shade', min(ax_, bx_) - abs(ny) * 1.2, min(ay_, by_) - abs(nx) * 1.2, max(ax_, bx_) + abs(ny) * 1.2, max(ay_, by_) + abs(nx) * 1.2, -0.2,
              ZB - (j + 1) * ZB / 6)

# ------------------------------------------------------------------ the Nandi pavilion
NX, NY = VX, HY0 - 9.5
K.box('stone', NX - 4.2, NY - 4.2, NX + 4.2, NY + 4.2, -0.2, 1.3)
K.band('shade', sq(NX, NY, 4.2), 0.4, 0.7, 0.2)
for i in range(4):
    for j in range(4):
        if 0 < i < 3 and 0 < j < 3:
            continue
        x, y = NX - 3.3 + 2.2 * i, NY - 3.3 + 2.2 * j
        K.box('shade', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 1.25, 4.6)
K.box('stone', NX - 3.9, NY - 3.9, NX + 3.9, NY + 3.9, 4.55, 5.1)
K.band('shade', sq(NX, NY, 3.9), 4.6, 5.0, 0.8)
K.band('shade', sq(NX, NY, 3.6), 5.05, 5.7, 0.3)
K.blob('basalt', NX, NY - 0.2, 1.95, 1.2, 0.6)
K.blob('basalt', NX, NY + 0.9, 2.3, 0.55, 1.0)
K.blob('basalt', NX, NY + 0.3, 2.4, 0.5, 0.9)
K.box('basalt', NX - 1.0, NY - 1.4, NX + 1.0, NY + 1.4, 1.28, 1.5)

# ------------------------------------------------------------------ two of the smaller temples with northern towers
nagara_temple('galaganatha', -13.0, 6.0, 3.2, 4.2, 7.5, 6)
nagara_temple('kadasiddeshwara', -12.0, -14.0, 2.4, 3.4, 5.6, 5)

# ------------------------------------------------------------------ the paths, trees and people
for poly in (((VX - 1.6, NY - 4.2 - 5.0), (VX + 1.6, NY - 4.2 - 5.0), (VX + 1.6, NY - 4.2), (VX - 1.6, NY - 4.2)),
             ((VX - 1.6, NY + 4.2), (VX + 1.6, NY + 4.2), (VX + 1.6, HY0 - 2.2 - 3.8 - 2.0), (VX - 1.6, HY0 - 2.2 - 3.8 - 2.0))):
    slab('path', M['ptPath'], [PL.xy(x, y) for x, y in poly], G - 0.003, G + 0.0008, margin=0.006, ground=False)
LEAVES = []
for k, (x, y) in enumerate(((20.0, -8.0), (19.0, 8.0), (-6.0, 20.0))):
    if PL.r(x, y) + 3.4 < PL.reach - 0.6:
        tube(f'treeTrunk{k}', M['trunk'], [PL.p(x, y, 0.0), PL.p(x + 0.3, y, 3.0), PL.p(x - 0.3, y + 0.3, 5.0)], 0.35 * S)
        for j in range(16):
            a = rng.uniform(0.0, 6.283)
            d = rng.uniform(0.0, 2.6)
            LEAVES.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), 5.8 + rng.uniform(-1.0, 1.5)).to_tuple(), rng.uniform(1.2, 1.7) * S, 0.8))
blob_cloud('trees', M['ptLeaf'], LEAVES, subdivisions=3)
K.people([(rng.uniform(VX - 1.4, VX + 1.4), rng.uniform(NY - 8.5, NY - 5.0)) for _ in range(3)] + [(rng.uniform(-10.0, -6.0), rng.uniform(-6.0, 0.0)) for _ in range(3)],
         PL.people_scale(), seed=745)

K.build({'stone': M['ptStone'], 'stoneRoof': M['ptShade'], 'shade': M['ptShade'], 'carved': M['ptCarved'], 'basalt': M['ptBasalt'], 'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('pattadakal')
