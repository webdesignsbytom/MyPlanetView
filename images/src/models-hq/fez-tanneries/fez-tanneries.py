# The Chouara tannery in Fez in the high-quality look (hq.py), laid out in metres: the honeycomb of
# round stone vats in the heart of the medina on stepped stone platforms, full of white lime and the
# dyes, saffron, poppy red, indigo, henna, mint and the browns, tanners at work in them; the viewing
# terrace in front, the old houses packed round the yard, low ones in front with hides drying on their
# roofs, taller ones behind, and the mosque's green-tiled roofs and its minaret over them.
# Run: blender -b --factory-startup -P fez-tanneries.py -- fez-tanneries-1024.png 1024 fez-tanneries.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1907)
M['fzStone'] = material('fzStone', '#c2b08e', 0.85, vary='#ad9b79', vary_scale=40, bump=0.4, bump_scale=300)
M['fzRim'] = material('fzRim', '#d3c3a3', 0.8, vary='#bfae8d', vary_scale=40, bump=0.35, bump_scale=300)
M['fzPave'] = material('fzPave', '#b6a282', 0.9, vary='#a08d6e', vary_scale=60, bump=0.3, bump_scale=400)
M['fzHouse'] = [material(f'fzHouse{i}', c, 0.85, vary=v, vary_scale=24, bump=0.25, bump_scale=200) for i, (c, v) in
                enumerate((('#dcc9a5', '#c9b591'), ('#e6d8bb', '#d6c6a6'), ('#ece5d6', '#ddd4c2'), ('#d2ad80', '#c09b6f'), ('#d6b8a2', '#c4a48e')))]
M['fzWin'] = material('fzWin', '#3b3640', 0.8)
M['fzTile'] = banded(material('fzTile', '#2f7d56', 0.35, vary='#276b48', vary_scale=12, bump=0.2, bump_scale=200), 'Z', 140.0, 0.3)
DYES = {
    'lime': ('#ebe7dc', '#dcd7ca'), 'grey': ('#bdb8aa', '#aaa597'), 'saffron': ('#e3ab2c', '#d0981f'), 'red': ('#b9322b', '#a52822'),
    'indigo': ('#2f4a92', '#263d7c'), 'henna': ('#b56a31', '#a25b26'), 'mint': ('#5d9a52', '#4f8946'), 'brown': ('#7c5537', '#6b472c'),
    'tan': ('#a8835a', '#957149'), 'mud': ('#8e7553', '#7b6445'), 'cream': ('#cbb38a', '#b9a078'),
}
for k, (c, v) in DYES.items():
    M['dye' + k] = material('dye' + k, c, 0.14, vary=v, vary_scale=60, bump=0.05, bump_scale=200, coat=0.4)
HIDES = [material(f'hide{i}', c, 0.75, vary=v, vary_scale=40, bump=0.3, bump_scale=300) for i, (c, v) in
         enumerate((('#d9b27a', '#c79f68'), ('#e2b443', '#cfa034'), ('#e8d6b4', '#d8c4a0'), ('#a8603a', '#94512f'), ('#c9955e', '#b5824e')))]
bpy.data.objects['turf'].data.materials[0] = M['fzPave']

S = 0.021               # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def window(x, y, z, w, h, n, shape='rect'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


BEFORE = set(bpy.data.objects)
WIN = []
stone, rims = bmesh.new(), bmesh.new()
liquid = {k: bmesh.new() for k in DYES}
houses = [bmesh.new() for _ in M['fzHouse']]
hides = [bmesh.new() for _ in HIDES]


def vat(cx, cy, z, dye, ro=1.3, ri=1.05, h=0.34, segs=18):
    loops = []
    for r, zz in ((ro, z - 0.2), (ro, z + h), (ri, z + h), (ri, z - 0.2)):
        loops.append([rims.verts.new(P(cx + r * math.cos(2 * math.pi * k / segs), cy + r * math.sin(2 * math.pi * k / segs), zz)) for k in range(segs)])
    for a, b in zip(loops, loops[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            rims.faces.new((a[k], a[j], b[j], b[k]))
    bm = liquid[dye]
    lo = [bm.verts.new(P(cx + (ri + 0.01) * math.cos(2 * math.pi * k / segs), cy + (ri + 0.01) * math.sin(2 * math.pi * k / segs), z - 0.1)) for k in range(segs)]
    hi = [bm.verts.new(P(cx + (ri + 0.01) * math.cos(2 * math.pi * k / segs), cy + (ri + 0.01) * math.sin(2 * math.pi * k / segs), z + rng.uniform(0.12, 0.22))) for k in range(segs)]
    add_prism(bm, lo, hi)


# ------------------------------------------------------------------ the vats, block by block: (x0, x1, y0, y1, level, palette)
BLOCKS = [(-36.0, -9.0, 11.0, 27.0, 2.6, (('lime', 6), ('grey', 2), ('cream', 1))),
          (-6.0, 36.0, 13.0, 28.0, 3.0, (('brown', 3), ('tan', 3), ('mud', 2), ('cream', 2), ('henna', 1))),
          (-36.0, -10.0, -6.0, 8.0, 1.3, (('tan', 3), ('cream', 2), ('mud', 2), ('lime', 1), ('saffron', 1))),
          (-7.0, 17.0, -6.0, 10.0, 1.5, (('red', 2), ('saffron', 2), ('indigo', 2), ('mint', 1), ('henna', 2), ('brown', 1))),
          (20.0, 37.0, -8.0, 10.0, 1.1, (('brown', 3), ('mud', 2), ('tan', 2), ('red', 1))),
          (-30.0, 30.0, -21.0, -9.0, 0.4, (('saffron', 2), ('red', 2), ('henna', 2), ('tan', 2), ('cream', 2), ('indigo', 1), ('brown', 1)))]
D = 2.75
VATS = []
for x0, x1, y0, y1, lv, pal in BLOCKS:
    box(stone, x0, y0, x1, y1, -0.5, lv)
    bag = [k for k, n in pal for _ in range(n)]
    r = 0
    while True:
        y = y0 + 1.45 + r * D * math.sqrt(3) / 2
        if y > y1 - 1.45:
            break
        x = x0 + 1.45 + (D / 2 if r % 2 else 0.0)
        while x <= x1 - 1.45:
            dye = rng.choice(bag)
            vat(x, y, lv, dye)
            VATS.append((x, y, lv, dye))
            x += D
        r += 1

# ------------------------------------------------------------------ the viewing terrace in front of the yard
box(stone, -42.0, -36.0, 42.0, -27.0, -0.5, 2.2)
box(stone, -42.0, -27.6, 42.0, -27.0, 2.2, 3.1)

# ------------------------------------------------------------------ the medina's houses
CAMD = (math.cos(math.radians(-100.0)), math.sin(math.radians(-100.0)))
YARD = (-41.0, 41.0, -37.0, 31.0)
DOORS = []
ROOFS = []
STEP = 9.4


def house(x0, x1, y0, y1, h):
    mi = rng.randrange(len(houses))
    box(houses[mi], x0, y0, x1, y1, -0.5, h)
    if h > 6.0:
        for a, b, c, e in ((x0, y0, x1, y0 + 0.35), (x0, y1 - 0.35, x1, y1), (x0, y0, x0 + 0.35, y1), (x1 - 0.35, y0, x1, y1)):
            box(houses[mi], a, b, c, e, h, h + 0.7)
        if rng.random() < 0.3 and x1 - x0 > 4.5 and y1 - y0 > 4.0:
            px, py = rng.uniform(x0 + 1.0, x1 - 3.5), rng.uniform(y0 + 1.0, y1 - 3.0)
            box(houses[(mi + 1) % len(houses)], px, py, px + 2.6, py + 2.2, h, h + 2.4)
    ROOFS.append((x0, x1, y0, y1, h))
    if x1 - x0 > 3.0 and rng.random() < 0.6:
        q = P(rng.uniform(x0 + 1.2, x1 - 1.2), y0, 0.0)
        DOORS.append((q.x, q.y, q.z, 1.3 * S, 2.3 * S, (0, -1), 'round'))
    for (fx0, fy0, fx1, fy1), nrm in (((x0, y0, x1, y0), (0, -1)), ((x0, y0, x0, y1), (-1, 0))):
        if nrm[0] * CAMD[0] + nrm[1] * CAMD[1] < 0.05:
            continue
        span = math.hypot(fx1 - fx0, fy1 - fy0)
        m = max(1, int(span / 3.6))
        for st in range(int(h / 3.2)):
            for j in range(m):
                if rng.random() < 0.55:
                    continue
                f = (j + 0.5) / m
                window(fx0 + (fx1 - fx0) * f, fy0 + (fy1 - fy0) * f, st * 3.2 + 1.0, 1.0, 1.4, nrm,
                       'pointed' if rng.random() < 0.25 else 'rect')


def storeys(cy):
    if cy < -37.0:
        return 3.3 if cy > -47.0 else rng.choice((3.4, 3.6, 6.4, 6.6))
    if cy > 31.0:
        return rng.choice((9.6, 10.0, 12.8, 13.2, 16.0)) + rng.uniform(0.0, 0.6)
    return rng.choice((6.4, 6.8, 9.6, 10.0)) + rng.uniform(0.0, 0.5)


for gx in range(-8, 9):
    for gy in range(-8, 9):
        cx, cy = gx * STEP, gy * STEP
        gx0 = cx - STEP / 2 + rng.choice((0.0, 0.0, 1.3))
        gy0 = cy - STEP / 2 + rng.choice((0.0, 0.0, 1.3))
        x0, x1, y0, y1 = gx0, cx + STEP / 2, gy0, cy + STEP / 2
        if x1 > YARD[0] + 0.1 and x0 < YARD[1] - 0.1 and y1 > YARD[2] + 0.1 and y0 < YARD[3] - 0.1:
            continue
        if -52.0 < x0 < -30.0 and 32.0 < y0 < 50.0:
            continue
        if max(math.hypot(x, y) for x in (x0, x1) for y in (y0, y1)) > RC - 1.0:
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            for a, b, c, e in ((x0, xm, y0, ym), (xm, x1, y0, ym), (x0, xm, ym, y1), (xm, x1, ym, y1)):
                if max(math.hypot(x, y) for x in (a, b) for y in (c, e)) < RC - 1.0:
                    house(a, b, c, e, storeys(cy))
            continue
        r = rng.random()
        if r < 0.35:
            xm = x0 + (x1 - x0) * rng.uniform(0.35, 0.65)
            house(x0, xm, y0, y1, storeys(cy))
            house(xm, x1, y0, y1, storeys(cy))
        elif r < 0.7:
            ym = y0 + (y1 - y0) * rng.uniform(0.35, 0.65)
            house(x0, x1, y0, ym, storeys(cy))
            house(x0, x1, ym, y1, storeys(cy))
        else:
            house(x0, x1, y0, y1, storeys(cy))

# hides drying on the low roofs in front, and on a few others
for x0, x1, y0, y1, h in ROOFS:
    if not (y1 < -37.0 or rng.random() < 0.12):
        continue
    y = y0 + 1.0
    while y < y1 - 1.6:
        x = x0 + 0.9
        while x < x1 - 1.5:
            if rng.random() < 0.85:
                a = rng.uniform(-0.25, 0.25)
                hw, hd = rng.uniform(0.6, 0.75), rng.uniform(0.45, 0.6)
                pts = [(x + 0.7 + math.cos(a) * px - math.sin(a) * py, y + 0.55 + math.sin(a) * px + math.cos(a) * py)
                       for px, py in ((-hw, -hd), (hw, -hd), (hw * 0.9, hd), (-hw * 0.9, hd))]
                prism(hides[rng.randrange(len(hides))], pts, h + 0.04, h + 0.12)
            x += 1.6
        y += 1.3

# ------------------------------------------------------------------ the mosque's green-tiled roofs and its minaret
box(houses[1], -48.0, 34.0, -32.0, 50.0, -0.5, 9.0)
for k in range(4):
    q = P(-46.0 + k * 4.0, 34.0, 1.0)
    DOORS.append((q.x, q.y, q.z, 2.0 * S, 4.6 * S, (0, -1), 'pointed'))
    q = P(-48.0, 36.5 + k * 4.0, 3.0)
    WIN.append((q.x, q.y, q.z, 1.2 * S, 2.6 * S, (-1, 0), 'pointed'))
for k in range(2):
    xa = -48.0 + k * 8.0
    gable_roof(f'mosqueroof{k}', M['fzTile'], (xa - 0.3) * S, (xa + 8.3) * S, 33.6 * S, 50.4 * S, Z0 + 9.0 * S, 3.4 * S, over=0.003, along='y')
MX, MY = 26.0, 47.0
box(houses[0], MX - 3.0, MY - 3.0, MX + 3.0, MY + 3.0, -0.5, 26.0)
for (nx, ny) in ((0, -1), (-1, 0)):
    for zz, hh in ((6.0, 4.5), (12.0, 4.5)):
        q = P(MX + nx * 3.0, MY + ny * 3.0, zz)
        WIN.append((q.x, q.y, q.z, 1.2 * S, hh * S, (nx, ny), 'pointed'))
    q = P(MX + nx * 3.15, MY + ny * 3.15, 21.6)
    WIN.append((q.x, q.y, q.z, 2.4 * S, 1.8 * S, (nx, ny), 'pointed'))
for s, (a, b, c, e) in enumerate(((MX - 3.15, MY - 3.15, MX + 3.15, MY - 2.95), (MX - 3.15, MY - 3.15, MX - 2.95, MY + 3.15),
                                  (MX + 2.95, MY - 3.15, MX + 3.15, MY + 3.15), (MX - 3.15, MY + 2.95, MX + 3.15, MY + 3.15))):
    zel = bmesh.new()
    box(zel, a, b, c, e, 21.0, 24.0)
    finish(f'tileband{s}', zel, M['fzTile'], smooth_sides=False)
box(houses[0], MX - 3.3, MY - 3.3, MX + 3.3, MY + 3.3, 26.0, 26.6)
for k in range(4):                                                     # the stepped merlons
    t = -2.6 + k * 1.75
    for a, b, c, e in ((MX + t - 0.45, MY - 3.3, MX + t + 0.45, MY - 2.8), (MX - 3.3, MY + t - 0.45, MX - 2.8, MY + t + 0.45),
                       (MX + t - 0.45, MY + 2.8, MX + t + 0.45, MY + 3.3), (MX + 2.8, MY + t - 0.45, MX + 3.3, MY + t + 0.45)):
        box(houses[0], a, b, c, e, 26.6, 27.8)
box(houses[0], MX - 1.4, MY - 1.4, MX + 1.4, MY + 1.4, 26.6, 30.6)
for (nx, ny) in ((0, -1), (-1, 0)):
    q = P(MX + nx * 1.4, MY + ny * 1.4, 27.6)
    WIN.append((q.x, q.y, q.z, 0.8 * S, 2.0 * S, (nx, ny), 'pointed'))
pyramid('minaretcap', M['fzTile'], MX * S, MY * S, Z0 + 30.6 * S, 3.4 * S, 2.2 * S)
cylinder('finialrod', M['gold'], 0.08 * S, 3.0 * S, P(MX, MY, 32.6), segs=8)
for k, r in enumerate((0.55, 0.42, 0.3)):
    q = P(MX, MY, 33.1 + k * 0.95)
    blob_cloud(f'finial{k}', M['gold'], [((q.x, q.y, q.z), r * S, 1.0)], subdivisions=2)

for i, bm in enumerate(houses):
    finish(f'houses{i}', bm, M['fzHouse'][i], smooth_sides=False)
for i, bm in enumerate(hides):
    finish(f'hides{i}', bm, HIDES[i], smooth_sides=False)
finish('stone', stone, M['fzStone'], smooth_sides=False)
finish('rims', rims, M['fzRim'], smooth_sides=False)
for k, bm in liquid.items():
    finish('dye' + k, bm, M['dye' + k], smooth_sides=False)
windows('windows', M['fzWin'], WIN, depth=0.4 * S)
windows('doors', M['door'], DOORS, depth=0.5 * S)

# ------------------------------------------------------------------ the tanners in the vats, people on the terrace
SC = 1.75 * S / 0.075 * 1.5
picked = rng.sample([v for v in VATS if v[3] not in ('lime',)], 9)
for k, (x, y, lv, dye) in enumerate(picked):
    q = P(x, y, lv - 0.9)
    person(f'tanner{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('white', 'blue', 'denim', 'white', 'yellow')), scale=SC, z=q.z)
for k, (x, y) in enumerate(((-6.5, 11.6), (18.5, 2.0), (-8.5, -2.0), (19.0, -7.0))):
    q = P(x, y, 0.0)
    person(f'walker{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('white', 'blue')), scale=SC, z=q.z)
for k, x in enumerate((-30.0, -21.0, -4.0, 3.0, 17.0, 33.0)):
    q = P(x, -30.0 + rng.uniform(-1.0, 1.0), 2.2)
    person(f'visitor{k}', q.x, q.y, math.pi / 2 + rng.uniform(-0.4, 0.4), rng.choice(('red', 'yellow', 'green', 'blue', 'white')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('fez-tanneries')
