# Khiva's Itchan Kala in the high-quality look (hq.py), laid out in metres (its western part, drawn
# nearer together): the battered mud walls with their crenellations and round bastions, and the West
# Gate between its two towers; inside, the Kalta Minor, the squat, unfinished minaret clad all over in
# bands of turquoise, blue and white tiles, beside the Muhammad Amin Khan Madrasa and its portal; the
# Kunya Ark's walls and tiled iwan across the street; further in, the slender Islam Khodja minaret
# with its turquoise bands, the green-blue dome of the Pakhlavan Makhmud mausoleum, the domes of other
# madrasas, and the flat-roofed mud houses between them; people on the street.
# Run: blender -b --factory-startup -P khiva.py -- khiva-1024.png 1024 khiva.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1852)
M['kvMud'] = material('kvMud', '#bf9a6a', 0.95, vary='#ae8a5c', vary_scale=9, bump=0.35, bump_scale=140)
M['kvMud2'] = material('kvMud2', '#ad875a', 0.95, vary='#9c794e', vary_scale=9, bump=0.35, bump_scale=140)
M['kvBrick'] = banded(material('kvBrick', '#d4b27f', 0.85, vary='#c6a471', vary_scale=24, bump=0.2, bump_scale=260), 'Z', 380.0, 0.2)
M['kvBrick2'] = banded(material('kvBrick2', '#c29d68', 0.85, vary='#b4905c', vary_scale=24, bump=0.25, bump_scale=260), 'Z', 380.0, 0.25)
M['kvTurq'] = material('kvTurq', '#2aa3b6', 0.3, vary='#2496a8', vary_scale=30, coat=0.4)
M['kvGreen'] = material('kvGreen', '#3fa79a', 0.3, vary='#36988b', vary_scale=30, coat=0.4)
M['kvTile'] = mosaic('kvTile', ((0.45, '#2b56a3'), (0.35, '#2aa3b6'), (0.15, '#f0ead8'), (0.05, '#e4b54a')), scale=160.0, mortar='#d8cdb6')
M['kvKalta'] = striped('kvKalta', ('#2aa3b6', '#2aa3b6', '#2aa3b6', '#2aa3b6', '#2b56a3', '#f0ead8', '#2aa3b6', '#2aa3b6', '#2aa3b6', '#2b56a3', '#c49a62', '#2b56a3'), 'Z', 3.4, rough=0.3)
M['kvIslam'] = striped('kvIslam', ('#d4b27f',) * 9 + ('#2aa3b6', '#f0ead8', '#2aa3b6'), 'Z', 1.6, rough=0.6)
M['kvDark'] = material('kvDark', '#3a2b20', 0.75)
M['kvStreet'] = material('kvStreet', '#d9c9a8', 0.85, vary='#cdbb98', vary_scale=40, bump=0.15, bump_scale=300)
M['kvGround'] = material('kvGround', '#dccfb4', 0.9, vary='#d0c2a6', vary_scale=6, bump=0.2, bump_scale=300)
M['kvTree'] = material('kvTree', '#5d8f3a', 0.8, vary='#4f7f31', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['kvGround']

S = 0.0182              # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = -12.0, 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def tbox(bm, x0, y0, x1, y1, z0, z1, inset=0.0):
    lo = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    hi = [(x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in lo], [bm.verts.new(P(x, y, z1)) for x, y in hi])


BEFORE = set(bpy.data.objects)
mud, mud2, brick, brick2, tile = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN = []
TAKEN = []


def window(x, y, z, w, h, n, shape='pointed'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def dome(name, x, y, z, r, h, mat, drum=0.0):
    if drum:
        cylinder(name + 'Drum', M['kvBrick'], r * 1.02 * S, drum * S, P(x, y, z), segs=40)
        z += drum
    prof = [(r * math.cos(math.radians(a)) * S, h * math.sin(math.radians(a)) * S) for a in range(0, 91, 6)]
    prof[-1] = (0.0, h * S)
    lathe(name, mat, prof, P(x, y, z), segs=40, smooth=True)
    cylinder(name + 'Tip', M['gold'], 0.15 * S, 2.0 * S, P(x, y, z + h - 0.2), segs=8)


def pishtaq(cx, cy, n, width, depth, height, arch_w, arch_h, turrets=True, mat=None):
    tx, ty = -n[1], n[0]
    hw, hd = width / 2, depth / 2
    pts = [(cx + tx * u + n[0] * v, cy + ty * u + n[1] * v) for u, v in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]
    prism(brick, pts, 0.0, height)
    fx, fy = cx + n[0] * hd, cy + n[1] * hd
    a, b = (fx + tx * (-arch_w / 2 - 1.4), fy + ty * (-arch_w / 2 - 1.4)), (fx + tx * (arch_w / 2 + 1.4), fy + ty * (arch_w / 2 + 1.4))
    prism(tile, [(a[0] - n[0] * 0.3, a[1] - n[1] * 0.3), (b[0] - n[0] * 0.3, b[1] - n[1] * 0.3), (b[0] + n[0] * 0.12, b[1] + n[1] * 0.12), (a[0] + n[0] * 0.12, a[1] + n[1] * 0.12)], 0.0, arch_h + 3.0)
    window(fx + n[0] * 0.25, fy + n[1] * 0.25, 0.0, arch_w, arch_h, n, 'pointed')
    a, b = (fx - tx * hw, fy - ty * hw), (fx + tx * hw, fy + ty * hw)
    prism(tile, [(a[0] - n[0] * 0.3, a[1] - n[1] * 0.3), (b[0] - n[0] * 0.3, b[1] - n[1] * 0.3), (b[0] + n[0] * 0.15, b[1] + n[1] * 0.15), (a[0] + n[0] * 0.15, a[1] + n[1] * 0.15)], height - 2.4, height - 0.6)
    if turrets:
        for s_ in (-1, 1):
            x, y = fx + tx * s_ * (hw - 0.5), fy + ty * s_ * (hw - 0.5)
            cylinder(f'guldasta{cx:.0f}{cy:.0f}{s_}', M['kvBrick'], 0.9 * S, (height + 2.0) * S, P(x, y, 0.0), segs=16)
            lathe(f'guldastaTop{cx:.0f}{cy:.0f}{s_}', M['kvTurq'], [(1.1 * S, 0.0), (1.1 * S, 0.5 * S), (0.0, 1.9 * S)], P(x, y, height + 2.0), segs=16, smooth=True)


def courtyard_block(name, x0, y0, x1, y1, h, court, front_n=None, mat=None):
    """A madrasa: a ring of two-storey cells round a courtyard, arched niches all round."""
    cx0, cy0, cx1, cy1 = court
    b = brick
    box(b, x0, y0, x1, cy0, 0.0, h)
    box(b, x0, cy1, x1, y1, 0.0, h)
    box(b, x0, cy0 - 0.2, cx0, cy1 + 0.2, 0.0, h)
    box(b, cx1, cy0 - 0.2, x1, cy1 + 0.2, 0.0, h)
    for xa, ya, xb, yb, n in ((x0, y0, x1, y0, (0, -1)), (x0, y1, x1, y1, (0, 1)), (x0, y0, x0, y1, (-1, 0)), (x1, y0, x1, y1, (1, 0))):
        L = math.hypot(xb - xa, yb - ya)
        k = int(L / 4.2)
        for j in range(1, k):
            f = j / k
            for z in (0.6, h / 2 + 0.3):
                window(xa + (xb - xa) * f, ya + (yb - ya) * f, z, 2.0, h / 2 - 2.0, n)
    for xa, ya, xb, yb, n in ((cx0, cy0, cx1, cy0, (0, 1)), (cx0, cy1, cx1, cy1, (0, -1)), (cx0, cy0, cx0, cy1, (1, 0)), (cx1, cy0, cx1, cy1, (-1, 0))):
        L = math.hypot(xb - xa, yb - ya)
        k = int(L / 4.0)
        for j in range(1, k):
            f = j / k
            for z in (0.5, h / 2 + 0.2):
                window(xa + (xb - xa) * f, ya + (yb - ya) * f, z, 1.9, h / 2 - 1.8, n)
    for xa, ya, xb, yb in ((x0, y0, x1, y0 + 1.0), (x0, y1 - 1.0, x1, y1), (x0, y0 + 0.95, x0 + 1.0, y1 - 0.95), (x1 - 1.0, y0 + 0.95, x1, y1 - 0.95)):
        box(brick2, xa - 0.2, ya - 0.2, xb + 0.2, yb + 0.2, h - 0.5, h + 0.5)
    for k, (x, y) in enumerate(((x0, y0), (x1, y0), (x1, y1), (x0, y1))):
        cylinder(f'{name}Corner{k}', M['kvBrick'], 1.6 * S, (h + 3.0) * S, P(x, y, 0.0), segs=20, r2=1.3 * S)
        lathe(f'{name}CornerTop{k}', M['kvTurq'], [(1.6 * S, 0.0), (1.4 * S, 0.6 * S), (0.0, 2.4 * S)], P(x, y, h + 3.0), segs=20, smooth=True)
    slab(name + 'Court', M['kvStreet'], [P(cx0, cy0, 0).to_2d(), P(cx1, cy0, 0).to_2d(), P(cx1, cy1, 0).to_2d(), P(cx0, cy1, 0).to_2d()], Z0 - 0.0015, Z0 + 0.0008)
    TAKEN.append((x0 - 3, y0 - 3, x1 + 3, y1 + 3))


# ------------------------------------------------------------------ the walls and the West Gate
WX = -62.0
WH = 9.0


def wall_run(pts, height=WH, thick=7.0):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = -uy, ux
        lo = [(ax - nx * thick / 2, ay - ny * thick / 2), (bx - nx * thick / 2, by - ny * thick / 2), (bx + nx * thick / 2, by + ny * thick / 2), (ax + nx * thick / 2, ay + ny * thick / 2)]
        top = thick / 2 - 1.4
        hi = [(ax - nx * top, ay - ny * top), (bx - nx * top, by - ny * top), (bx + nx * top, by + ny * top), (ax + nx * top, ay + ny * top)]
        add_prism(mud, [mud.verts.new(P(x, y, 0.0)) for x, y in lo], [mud.verts.new(P(x, y, height)) for x, y in hi])
        k = int(L / 2.6)
        for j in range(k):                                         # the rounded merlons on the outer edge
            f = (j + 0.5) / k
            x, y = ax + (bx - ax) * f - nx * (top - 0.5), ay + (by - ay) * f - ny * (top - 0.5)
            bmesh.ops.create_cone(mud2, cap_ends=True, cap_tris=False, segments=8, radius1=0.75 * S, radius2=0.45 * S, depth=1.8 * S,
                                  matrix=Matrix.Translation(P(x, y, height + 0.9)))
        TAKEN.append((min(ax, bx) - 5, min(ay, by) - 5, max(ax, bx) + 5, max(ay, by) + 5))


WALL = [(WX, -80.0), (WX, 80.0)]
WEND = math.sqrt((RC - 7.0) ** 2 - (WX - CX0) ** 2)                # the wall stops where the base does
wall_run([(WX, -WEND), (WX, -7.0)])
wall_run([(WX, 7.0), (WX, WEND)])
for k, y in enumerate((-WEND, -32.0, 32.0, WEND)):                  # the round bastions
    lathe(f'bastion{k}', M['kvMud'], [(5.2 * S, 0.0), (4.4 * S, (WH + 1.5) * S), (0.0, (WH + 1.5) * S)], P(WX - 1.5, y, 0.0), segs=32)
    for j in range(12):
        a = 2 * math.pi * j / 12
        bmesh.ops.create_cone(mud2, cap_ends=True, cap_tris=False, segments=8, radius1=0.75 * S, radius2=0.45 * S, depth=1.8 * S,
                              matrix=Matrix.Translation(P(WX - 1.5 + 3.9 * math.cos(a), y + 3.9 * math.sin(a), WH + 2.4)))
for s_ in (-1, 1):                                                 # the West Gate's towers
    lathe(f'gateTower{s_}', M['kvMud'], [(5.6 * S, 0.0), (4.6 * S, 13.0 * S), (0.0, 13.0 * S)], P(WX - 2.0, s_ * 8.0, 0.0), segs=32)
    for j in range(12):
        a = 2 * math.pi * j / 12
        bmesh.ops.create_cone(mud2, cap_ends=True, cap_tris=False, segments=8, radius1=0.75 * S, radius2=0.45 * S, depth=1.8 * S,
                              matrix=Matrix.Translation(P(WX - 2.0 + 4.1 * math.cos(a), s_ * 8.0 + 4.1 * math.sin(a), 13.9)))
box(brick, WX - 4.0, -4.6, WX + 6.0, 4.6, 0.0, 12.0)              # the gatehouse and its gallery
box(brick2, WX - 4.4, -5.0, WX + 6.4, 5.0, 11.4, 12.4)
for y in (-2.6, 0.0, 2.6):
    window(WX - 4.0, y, 8.6, 1.4, 2.4, (-1, 0))
window(WX - 4.0, 0.0, 0.0, 4.4, 6.4, (-1, 0))
dome('gateDome', WX + 1.0, 0.0, 12.4, 3.4, 2.8, M['kvBrick'])

# ------------------------------------------------------------------ the Kalta Minor and the Muhammad Amin Khan Madrasa
KX, KY = -44.0, 15.0
cylinder('kaltaFoot', M['kvBrick2'], 7.6 * S, 1.6 * S, P(KX, KY, 0.0), segs=56)
lathe('kalta', M['kvKalta'], [(7.2 * S, 0.0), (6.9 * S, 8.0 * S), (6.4 * S, 18.0 * S), (5.9 * S, 26.0 * S), (5.8 * S, 26.6 * S), (0.0, 26.6 * S)], P(KX, KY, 1.6), segs=56)
annulus('kaltaRim', M['kvBrick2'], 6.0 * S, 5.0 * S, 0.0, 0.8 * S, segs=56, center=P(KX, KY, 0).to_2d())
for ob in [bpy.data.objects['kaltaRim']]:
    ob.location.z = Z0 + 28.0 * S
courtyard_block('amin', -36.0, 6.0, 6.0, 46.0, 14.0, (-24.0, 16.0, -6.0, 36.0))
pishtaq(-15.0, 4.0, (0, -1), 20.0, 6.0, 22.0, 9.0, 15.0)
dome('aminDome', -2.0, 40.0, 14.5, 4.6, 4.6, M['kvTurq'], drum=2.6)

# ------------------------------------------------------------------ the Kunya Ark across the street
AX0, AX1, AY0, AY1 = -56.0, -14.0, -62.0, -10.0
tbox(mud, AX0, AY0, AX1, AY0 + 5.0, 0.0, 10.0, 0.9)
tbox(mud, AX0, AY0 + 4.9, AX0 + 5.0, AY1, 0.0, 10.0, 0.9)
tbox(mud, AX1 - 5.0, AY0 + 4.9, AX1, AY1, 0.0, 10.0, 0.9)
tbox(mud, AX0, AY1 - 5.0, AX1, AY1, 0.0, 10.0, 0.9)
for xa, ya, xb, yb in ((AX0, AY1, AX1, AY1), (AX0, AY0, AX0, AY1), (AX1, AY0, AX1, AY1)):
    L = math.hypot(xb - xa, yb - ya)
    for j in range(int(L / 2.6)):
        f = (j + 0.5) / int(L / 2.6)
        x, y = xa + (xb - xa) * f, ya + (yb - ya) * f
        bmesh.ops.create_cone(mud2, cap_ends=True, cap_tris=False, segments=8, radius1=0.75 * S, radius2=0.45 * S, depth=1.8 * S, matrix=Matrix.Translation(P(x, y, 10.9)))
box(brick, -46.0, -50.0, -24.0, -30.0, 0.0, 11.0)                 # the Kurinish-khana and its tiled iwan
box(tile, -40.0, -30.6, -30.0, -29.9, 0.0, 13.5)
window(-35.0, -29.85, 0.0, 6.0, 9.0, (0, 1), 'rect')
for j in range(3):
    cylinder(f'iwanColumn{j}', M['wood'], 0.35 * S, 9.0 * S, P(-38.0 + 3.0 * j, -29.0, 0.0), segs=10)
lathe('akSheikh', M['kvMud'], [(5.0 * S, 0.0), (4.0 * S, 13.0 * S), (0.0, 13.0 * S)], P(AX0 + 1.0, AY1 - 1.0, 0.0), segs=28)
box(brick2, -30.0, -56.0, -18.0, -46.0, 0.0, 8.0)
dome('arkDome', -24.0, -51.0, 8.0, 3.4, 3.2, M['kvGreen'])
TAKEN.append((AX0 - 3, AY0 - 3, AX1 + 3, AY1 + 3))

# ------------------------------------------------------------------ the Islam Khodja minaret, its madrasa, Pakhlavan Makhmud
IX, IY = 34.0, -22.0
lathe('islamKhodja', M['kvIslam'], [(4.4 * S, 0.0), (3.8 * S, 16.0 * S), (3.1 * S, 34.0 * S), (2.6 * S, 44.0 * S)], P(IX, IY, 0.0), segs=40)
cylinder('ikLantern', M['kvBrick'], 2.6 * S, 3.4 * S, P(IX, IY, 44.0), segs=40)
for j in range(8):
    a = 2 * math.pi * (j + 0.5) / 8
    window(IX + 2.6 * math.cos(a), IY + 2.6 * math.sin(a), 44.4, 0.9, 2.4, (math.cos(a), math.sin(a)), 'round')
lathe('ikCornice', M['kvTurq'], [(2.6 * S, 0.0), (3.2 * S, 0.8 * S), (3.2 * S, 1.3 * S), (2.2 * S, 1.4 * S)], P(IX, IY, 47.4), segs=40)
dome('ikTop', IX, IY, 48.8, 2.0, 2.4, M['kvTurq'])
courtyard_block('islamMadrasa', 38.0, -36.0, 60.0, -10.0, 9.0, (44.0, -30.0, 54.0, -16.0))
dome('ikMadrasaDome', 49.0, -8.0, 9.0, 4.2, 4.2, M['kvTurq'], drum=2.0)
TAKEN.append((IX - 6, IY - 6, IX + 6, IY + 6))
box(brick, 16.0, -6.0, 30.0, 10.0, 0.0, 11.0)                      # Pakhlavan Makhmud
dome('pakhlavan', 23.0, 2.0, 11.0, 6.4, 7.8, M['kvGreen'], drum=3.0)
TAKEN.append((13.0, -9.0, 33.0, 13.0))
box(brick, 22.0, 26.0, 40.0, 44.0, 0.0, 10.0)                      # another madrasa's domed hall, and the Juma minaret
dome('jumaDome', 31.0, 35.0, 10.0, 4.6, 4.2, M['kvTurq'], drum=2.0)
TAKEN.append((19.0, 23.0, 43.0, 47.0))
lathe('jumaMinaret', M['kvIslam'], [(3.0 * S, 0.0), (2.5 * S, 20.0 * S), (2.1 * S, 30.0 * S)], P(46.0, 18.0, 0.0), segs=32)
dome('jumaTop', 46.0, 18.0, 30.0, 2.0, 2.4, M['kvBrick'])
TAKEN.append((42.0, 14.0, 50.0, 22.0))

# ------------------------------------------------------------------ the mud houses between them, the street
hb = bmesh.new()
PLACED = []
for k in range(900):
    x, y = rng.uniform(WX + 6.0, 90.0), rng.uniform(-90.0, 90.0)
    w, d = rng.uniform(7.0, 12.0), rng.uniform(7.0, 12.0)
    corners = [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]
    if max(rad(cx, cy) for cx, cy in corners) > RC - 2.0 or abs(y) < d / 2 + 3.5:
        continue
    if any(x0 < x + w / 2 and x - w / 2 < x1 and y0 < y + d / 2 and y - d / 2 < y1 for x0, y0, x1, y1 in TAKEN):
        continue
    if any(abs(x - hx) < (w + hw_) / 2 + 1.6 and abs(y - hy) < (d + hd_) / 2 + 1.6 for hx, hy, hw_, hd_ in PLACED):
        continue
    PLACED.append((x, y, w, d))
    h = rng.uniform(4.5, 7.5)
    tbox(hb, x - w / 2, y - d / 2, x + w / 2, y + d / 2, 0.0, h, 0.15)
    tbox(hb, x - w / 2, y - d / 2, x + w / 2, y - d / 2 + 0.5, h - 0.1, h + 0.6, 0.04)
finish('houses', hb, M['kvMud'], bevel=0.1 * S, smooth_sides=False)
slab('street', M['kvStreet'], [P(WX - 4.0, -3.4, 0).to_2d(), P(95.0, -3.4, 0).to_2d(), P(95.0, 3.4, 0).to_2d(), P(WX - 4.0, 3.4, 0).to_2d()], Z0 - 0.0015, Z0 + 0.0008)

finish('mud', mud, M['kvMud'], bevel=0.15 * S, smooth_sides=False)
finish('mud2', mud2, M['kvMud2'], smooth_sides=False)
finish('brick', brick, M['kvBrick'], smooth_sides=False)
finish('brick2', brick2, M['kvBrick2'], smooth_sides=False)
finish('tiles', tile, M['kvTile'], smooth_sides=False)
windows('openings', M['kvDark'], WIN, depth=0.4 * S)

# ------------------------------------------------------------------ trees and people outside the gate and on the street
LEAF = []
for k, (x, y) in enumerate(((-74.0, -26.0), (-76.0, 24.0), (-72.0, 48.0), (-74.0, -54.0))):
    if rad(x, y) > RC - 4.0:
        continue
    cylinder(f'trunk{k}', M['trunk'], 0.4 * S, 3.5 * S, P(x, y, 0.0), segs=8)
    for j in range(5):
        q = P(x + rng.uniform(-2.0, 2.0), y + rng.uniform(-2.0, 2.0), 5.0 + rng.uniform(0.0, 1.6))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(1.9, 2.6) * S, 0.85))
blob_cloud('trees', M['kvTree'], LEAF, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
for k in range(18):
    if k < 8:
        x, y = rng.uniform(-80.0, WX - 6.0), rng.uniform(-12.0, 12.0)
    else:
        x, y = rng.uniform(WX + 8.0, 30.0), rng.uniform(-2.6, 2.6)
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(43.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('khiva')
