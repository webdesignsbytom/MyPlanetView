# The Kazan Kremlin in the high-quality look (hq.py), laid out in metres and drawn closer together than
# they stand: the white walls with their round towers under green tent roofs and the Spasskaya gate
# tower with its clock and star; inside, the Kul Sharif Mosque in white and turquoise, its ribbed dome
# on an octagon, its four tall minarets with two balconies each and pointed turquoise tops, its arched
# windows of blue glass; the Annunciation Cathedral with its five blue domes strewn with gold stars, the
# leaning red-brick Söyembikä Tower of seven tiers with its green spire, the pale Governor's Palace; the
# lawns, paths and trees between.
# Run: blender -b --factory-startup -P kazan-kremlin.py -- kazan-kremlin-1024.png 1024 kazan-kremlin.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1552)
M['kzWhite'] = material('kzWhite', '#f3f0e9', 0.6, vary='#e4e0d6', vary_scale=24, bump=0.12, bump_scale=240)
M['kzShade'] = material('kzShade', '#dcd7cc', 0.65, vary='#cec8bb', vary_scale=24, bump=0.12, bump_scale=240)
M['kzTurq'] = material('kzTurq', '#33a3b3', 0.35, vary='#2b94a3', vary_scale=18, coat=0.3)
M['kzGlass'] = material('kzGlass', '#2f5f94', 0.25, coat=0.4)
M['kzDark'] = material('kzDark', '#2a2c33', 0.6)
M['kzGreen'] = banded(material('kzGreen', '#4d7d63', 0.55, vary='#436f57', vary_scale=14), 'Z', 120.0, 0.25)
M['kzBrick'] = banded(material('kzBrick', '#b0533c', 0.8, vary='#9c4632', vary_scale=20, bump=0.2, bump_scale=200), 'Z', 180.0, 0.2)
M['kzStars'] = mosaic('kzStars', ((0.9, '#2d5ea8'), (0.1, '#efc24c')), scale=55.0, mortar='#2d5ea8', rough=0.35)
M['kzPalace'] = material('kzPalace', '#f1dca5', 0.7, vary='#e6cf95', vary_scale=24, bump=0.12, bump_scale=240)
M['kzRoof'] = banded(material('kzRoof', '#86948d', 0.55, vary='#78867f', vary_scale=14), 'Z', 120.0, 0.25)
M['kzPave'] = material('kzPave', '#d3ccbe', 0.8, vary='#c4bdae', vary_scale=40, bump=0.15, bump_scale=300)

S = 0.0262              # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = 0.0, 2.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


BEFORE = set(bpy.data.objects)
white, shade, brick = bmesh.new(), bmesh.new(), bmesh.new()
WIN, GLASS, GOLD = [], [], []


def window(x, y, z, w, h, n, shape='round', glass=False):
    q = P(x, y, z)
    (GLASS if glass else WIN).append((q.x, q.y, q.z, w * S, h * S, n, shape))


def crescent(name, x, y, z, r):
    """A gilt finial: a rod, a ball and a crescent (a gilt ring stood upright)."""
    bar(f'{name}rod', M['gold'], P(x, y, z), P(x, y, z + r * 2.2), 0.14 * r * S)
    q = P(x, y, z + r * 0.9)
    GOLD.append(((q.x, q.y, q.z), 0.32 * r * S, 1.0))
    annulus(f'{name}moon', M['gold'], r * 0.75 * S, r * 0.55 * S, -0.06 * r * S, 0.06 * r * S, segs=24,
            matrix=Matrix.Translation(P(x, y, z + r * 2.4)) @ Matrix.Rotation(math.radians(90.0), 4, 'X'))


# ------------------------------------------------------------------ the Kul Sharif Mosque
KX, KY = 0.0, 2.0
paving_strip('mosqueplaza', P(KX, KY - 30.0, 0.0).x, P(KX, KY - 30.0, 0.0).y, P(KX, KY - 16.0, 0.0).x, P(KX, KY - 16.0, 0.0).y, 12.0 * S, tile=1.6 * S, gap=0.12 * S)
box(shade, KX - 16.5, KY - 16.5, KX + 16.5, KY + 16.5, 0.0, 1.2)
box(white, KX - 13.0, KY - 13.0, KX + 13.0, KY + 13.0, 1.2, 15.0)
box(shade, KX - 13.5, KY - 13.5, KX + 13.5, KY + 13.5, 14.6, 15.6)
for u in (-8.0, 0.0, 8.0):
    for nx, ny in ((0, -1), (-1, 0)):
        x, y = KX + (u if ny else -13.0), KY + (u if nx else -13.0)
        if ny and u == 0.0:
            continue
        window(x, y, 4.0, 4.2, 9.0, (nx, ny), glass=True)
box(white, KX - 5.0, KY - 15.0, KX + 5.0, KY - 13.0, 1.2, 16.5)            # the front portal
window(KX, KY - 15.0, 1.2, 4.6, 11.0, (0, -1), glass=True)
box(shade, KX - 5.4, KY - 15.4, KX + 5.4, KY - 12.8, 16.5, 17.3)
for sx in (-1, 1):                                                           # the corner domes
    for sy in (-1, 1):
        cylinder(f'cornerdrum{sx}{sy}', M['kzWhite'], 2.6 * S, 2.0 * S, P(KX + sx * 9.5, KY + sy * 9.5, 15.6), segs=16)
        lathe(f'cornerdome{sx}{sy}', M['kzTurq'], [(2.9 * S, 0.0), (2.9 * S, 0.6 * S), (2.2 * S, 2.4 * S), (0.9 * S, 3.6 * S), (0.0, 4.1 * S)],
              P(KX + sx * 9.5, KY + sy * 9.5, 17.6), segs=16, smooth=True)
        crescent(f'cornermoon{sx}{sy}', KX + sx * 9.5, KY + sy * 9.5, 21.6, 0.7)
prism(white, ngon(KX, KY, 10.8, 8, math.radians(22.5)), 15.6, 22.0)        # the octagon
prism(shade, ngon(KX, KY, 11.2, 8, math.radians(22.5)), 21.6, 22.6)
for k in range(8):
    a = math.radians(45.0 * k)
    ap = 10.8 * math.cos(math.radians(22.5))
    window(KX + ap * math.cos(a), KY + ap * math.sin(a), 16.6, 2.6, 4.4, (math.cos(a), math.sin(a)), glass=True)
cylinder('drum', M['kzWhite'], 9.4 * S, 2.4 * S, P(KX, KY, 22.6), segs=48)
for k in range(24):
    a = 2 * math.pi * (k + 0.5) / 24
    window(KX + 9.4 * math.cos(a), KY + 9.4 * math.sin(a), 22.9, 1.0, 1.7, (math.cos(a), math.sin(a)), glass=True)
DOME = [(9.6, 0.0), (9.7, 1.6), (9.2, 4.2), (7.8, 7.4), (5.6, 10.4), (3.4, 12.6), (1.6, 14.2), (0.0, 15.2)]
lathe('maindome', M['kzTurq'], [(r * S, z * S) for r, z in DOME], P(KX, KY, 25.0), segs=16)
for k in range(16):                                                          # the dome's white ribs
    a = 2 * math.pi * k / 16
    for (r0, z0), (r1, z1) in zip(DOME, DOME[1:]):
        bar(f'rib{k}{z0:.0f}', M['kzWhite'], P(KX + (r0 + 0.1) * math.cos(a), KY + (r0 + 0.1) * math.sin(a), 25.0 + z0),
            P(KX + (r1 + 0.1) * math.cos(a), KY + (r1 + 0.1) * math.sin(a), 25.0 + z1), 0.35 * S)
cylinder('lantern', M['kzWhite'], 1.2 * S, 2.0 * S, P(KX, KY, 39.4), segs=12)
lathe('lanterncap', M['kzTurq'], [(1.5 * S, 0.0), (0.0, 2.6 * S)], P(KX, KY, 41.4), segs=12)
crescent('mainmoon', KX, KY, 43.8, 1.3)
for sx in (-1, 1):                                                           # the four minarets
    for sy in (-1, 1):
        mx, my = KX + sx * 15.0, KY + sy * 15.0
        prism(white, ngon(mx, my, 2.6, 8, math.radians(22.5)), 0.0, 16.0)
        prism(shade, ngon(mx, my, 2.9, 8, math.radians(22.5)), 15.6, 16.4)
        lathe(f'minshaft{sx}{sy}', M['kzWhite'], [(2.0 * S, 0.0), (1.8 * S, 14.0 * S), (1.6 * S, 28.0 * S)], P(mx, my, 16.4), segs=8)
        for k, bz in enumerate((30.0, 43.0)):
            lathe(f'minbalc{sx}{sy}{k}', M['kzShade'], [(1.7 * S, 0.0), (2.3 * S, 0.7 * S), (2.8 * S, 1.6 * S), (2.8 * S, 1.9 * S)], P(mx, my, bz - 1.9), segs=8)
            annulus(f'minrail{sx}{sy}{k}', M['kzWhite'], 2.8 * S, 2.55 * S, 0.0, 1.0 * S, segs=8, center=P(mx, my, 0.0)[:2],
                    matrix=Matrix.Translation((0.0, 0.0, Z0 + bz * S)))
        lathe(f'minupper{sx}{sy}', M['kzWhite'], [(1.45 * S, 0.0), (1.35 * S, 7.0 * S)], P(mx, my, 44.4), segs=8)
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            window(mx + 1.4 * math.cos(a), my + 1.4 * math.sin(a), 46.0, 0.6, 2.4, (math.cos(a), math.sin(a)), glass=True)
        lathe(f'minspire{sx}{sy}', M['kzTurq'], [(1.75 * S, 0.0), (1.4 * S, 1.2 * S), (0.0, 9.0 * S)], P(mx, my, 51.4), segs=8)
        crescent(f'minmoon{sx}{sy}', mx, my, 60.2, 0.8)
        for zz in (20.0, 25.0, 36.0):
            if sx < 0:
                window(mx - 1.85, my, zz, 0.6, 2.0, (-1, 0), glass=True)
            else:
                window(mx, my - 1.85, zz, 0.6, 2.0, (0, -1), glass=True)

# ------------------------------------------------------------------ the Annunciation Cathedral
AX, AY = 34.0, 4.0
box(white, AX - 8.0, AY - 7.0, AX + 8.0, AY + 7.0, 0.0, 13.0)
box(shade, AX - 8.4, AY - 7.4, AX + 8.4, AY + 7.4, 12.6, 13.6)
box(white, AX - 7.0, AY - 7.0, AX + 7.0, AY - 13.0, 0.0, 8.0)                 # the refectory in front
gable_roof('refectoryroof', M['kzRoof'], P(AX - 7.4, 0, 0).x, P(AX + 7.4, 0, 0).x, P(0, AY - 13.4, 0).y, P(0, AY - 6.8, 0).y, Z0 + 8.0 * S, 3.0 * S, over=0.2 * S, along='y')
hip_roof('cathroof', M['kzRoof'], P(AX, AY, 0).x, P(AX, AY, 0).y, Z0 + 13.6 * S, 17.0 * S, 15.0 * S, 2.2 * S, over=0.2 * S)
for k in range(3):
    window(AX - 8.0, AY - 4.0 + 4.0 * k, 3.0, 1.6, 3.6, (-1, 0))
    window(AX - 8.0, AY - 4.0 + 4.0 * k, 8.4, 1.4, 2.8, (-1, 0))
    window(AX - 4.0 + 4.0 * k, AY - 13.0, 2.0, 1.4, 3.2, (0, -1))
for (dx, dy), r, h in (((0.0, 0.0), 3.0, 7.0), ((-4.4, -3.8), 1.9, 4.2), ((4.4, -3.8), 1.9, 4.2), ((-4.4, 3.8), 1.9, 4.2), ((4.4, 3.8), 1.9, 4.2)):
    x, y = AX + dx, AY + dy
    cylinder(f'cathdrum{dx}{dy}', M['kzWhite'], r * S, h * S, P(x, y, 14.6), segs=16)
    for k in range(4):
        a = math.radians(-90.0 - 45.0 + 45.0 * k)
        window(x + r * math.cos(a), y + r * math.sin(a), 14.6 + h * 0.3, r * 0.35, h * 0.45, (math.cos(a), math.sin(a)))
    lathe(f'cathonion{dx}{dy}', M['kzStars'], [(r * 1.0 * S, 0.0), (r * 1.35 * S, r * 0.9 * S), (r * 1.15 * S, r * 1.7 * S), (r * 0.45 * S, r * 2.4 * S), (0.0, r * 2.9 * S)],
          P(x, y, 14.6 + h), segs=24, smooth=True)
    top = 14.6 + h + r * 2.9
    bar(f'crossup{dx}{dy}', M['gold'], P(x, y, top), P(x, y, top + r * 1.3), 0.16 * r * S)
    bar(f'crossarm{dx}{dy}', M['gold'], P(x - r * 0.35, y, top + r * 0.9), P(x + r * 0.35, y, top + r * 0.9), 0.13 * r * S)

# ------------------------------------------------------------------ the Söyembikä Tower (leaning)
sy_from = set(bpy.data.objects)
NW0 = len(WIN)
SX, SY = -34.0, 24.0
tower = bmesh.new()
trim = bmesh.new()
for (h0, h1, w, n) in ((0.0, 11.0, 10.0, 4), (11.0, 18.5, 8.6, 4), (18.5, 25.0, 7.4, 4), (25.0, 31.0, 3.8, 8), (31.0, 36.0, 3.2, 8), (36.0, 40.0, 2.6, 8)):
    if n == 4:
        box(tower, SX - w / 2, SY - w / 2, SX + w / 2, SY + w / 2, h0, h1)
        box(trim, SX - w / 2 - 0.35, SY - w / 2 - 0.35, SX + w / 2 + 0.35, SY + w / 2 + 0.35, h1 - 0.6, h1)
        for u in (-w / 4, w / 4):
            window(SX + u, SY - w / 2, h0 + 1.4, 1.2, (h1 - h0) * 0.55, (0, -1))
            window(SX - w / 2, SY + u, h0 + 1.4, 1.2, (h1 - h0) * 0.55, (-1, 0))
    else:
        prism(tower, ngon(SX, SY, w, 8, math.radians(22.5)), h0, h1)
        prism(trim, ngon(SX, SY, w + 0.35, 8, math.radians(22.5)), h1 - 0.5, h1)
        for k in range(8):
            a = math.radians(45.0 * k)
            ap = w * math.cos(math.radians(22.5))
            window(SX + ap * math.cos(a), SY + ap * math.sin(a), h0 + 1.0, 0.9, (h1 - h0) * 0.6, (math.cos(a), math.sin(a)))
window(SX, SY - 5.0, 0.0, 3.2, 6.0, (0, -1))
finish('soyembika', tower, M['kzBrick'], smooth_sides=False)
finish('soyembikatrim', trim, M['kzWhite'], smooth_sides=False)
lathe('soyspire', M['kzGreen'], [(2.6 * S, 0.0), (0.0, 13.0 * S)], P(SX, SY, 40.0), segs=8)
crescent('soymoon', SX, SY, 53.0, 0.9)
windows('soywindows', M['kzDark'], WIN[NW0:], depth=0.4 * S)
del WIN[NW0:]
lean = Matrix.Translation(P(SX, SY, 0.0)) @ Matrix.Rotation(math.radians(1.8), 4, Vector((1.0, -0.4, 0.0)).normalized()) @ Matrix.Translation(-P(SX, SY, 0.0))
for ob in set(bpy.data.objects) - sy_from:
    ob.matrix_world = lean @ ob.matrix_world

# ------------------------------------------------------------------ the Governor's Palace
pal = bmesh.new()
box(pal, -22.0, 32.0, 14.0, 42.0, 0.0, 15.0)
hip_roof('palaceroof', M['kzRoof'], P(-4.0, 37.0, 0).x, P(-4.0, 37.0, 0).y, Z0 + 15.0 * S, 36.0 * S, 10.0 * S, 3.4 * S, over=0.3 * S)
for k in range(12):
    x = -20.5 + 3.0 * k
    for zz in (2.0, 9.0):
        window(x, 32.0, zz, 1.3, 3.4, (0, -1), 'rect')
finish('palace', pal, M['kzPalace'], smooth_sides=False)

# ------------------------------------------------------------------ the walls and towers
WALL = [(-47.0, -24.0), (-20.0, -46.0), (18.0, -46.0), (46.0, -22.0), (52.0, 8.0), (40.0, 40.0), (6.0, 50.0), (-30.0, 46.0), (-52.0, 18.0)]
WALL = [(x * 0.92, CY0 + (y - CY0) * 0.92) for x, y in WALL]
SPASS = (0.0, CY0 + (-46.0 - CY0) * 0.92)
for k in range(len(WALL)):
    (ax, ay), (bx, by) = WALL[k], WALL[(k + 1) % len(WALL)]
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L * 1.3, (bx - ax) / L * 1.3
    prism(white, [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)], 0.0, 7.0)
    for j in range(int(L / 2.2)):
        f = (j + 0.5) / int(L / 2.2)
        x, y = ax + (bx - ax) * f, ay + (by - ay) * f
        if math.hypot(x - SPASS[0], y - SPASS[1]) < 7.5:
            continue
        ux, uy = (bx - ax) / L * 0.55, (by - ay) / L * 0.55
        prism(white, [(x - ux - nx * 0.9, y - uy - ny * 0.9), (x + ux - nx * 0.9, y + uy - ny * 0.9), (x + ux + nx * 0.9, y + uy + ny * 0.9), (x - ux + nx * 0.9, y - uy + ny * 0.9)], 7.0, 8.4)
for k, (x, y) in enumerate(WALL):
    cylinder(f'walltower{k}', M['kzWhite'], 3.6 * S, 12.0 * S, P(x, y, 0.0), segs=20)
    cylinder(f'walltowerband{k}', M['kzShade'], 3.9 * S, 0.7 * S, P(x, y, 11.3), segs=20)
    lathe(f'walltowerroof{k}', M['kzGreen'], [(4.1 * S, 0.0), (0.0, 7.5 * S)], P(x, y, 12.0), segs=20)
    q = P(x, y, 20.0)
    GOLD.append(((q.x, q.y, q.z), 0.35 * S, 1.0))
    a = math.atan2(y - CY0, x - CX0)
    window(x + 3.6 * math.cos(a), y + 3.6 * math.sin(a), 7.0, 0.7, 1.6, (math.cos(a), math.sin(a)), 'rect')
# the Spasskaya gate tower
GX, GY = SPASS
box(white, GX - 6.5, GY - 6.5, GX + 6.5, GY + 6.5, 0.0, 15.0)
box(shade, GX - 7.0, GY - 7.0, GX + 7.0, GY + 7.0, 14.6, 15.4)
window(GX, GY - 6.5, 0.0, 4.2, 7.6, (0, -1))
box(white, GX - 5.0, GY - 5.0, GX + 5.0, GY + 5.0, 15.4, 23.0)
for nx, ny in ((0, -1), (-1, 0)):
    window(GX + nx * 5.0, GY + ny * 5.0, 17.0, 1.6, 4.0, (nx, ny))
prism(white, ngon(GX, GY, 4.6, 8, math.radians(22.5)), 23.0, 30.0)
prism(shade, ngon(GX, GY, 4.9, 8, math.radians(22.5)), 29.6, 30.3)
for k in range(8):
    a = math.radians(45.0 * k)
    ap = 4.6 * math.cos(math.radians(22.5))
    if k % 2 == 0:
        cylinder(f'clock{k}', M['kzWhite'], 1.35 * S, 0.25 * S, (0, 0, 0), segs=24,
                 matrix=Matrix.Translation(P(GX + (ap + 0.05) * math.cos(a), GY + (ap + 0.05) * math.sin(a), 26.6)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(90.0), 4, 'X'))
        bar(f'clockhand{k}', M['kzDark'], P(GX + (ap + 0.25) * math.cos(a), GY + (ap + 0.25) * math.sin(a), 26.6),
            P(GX + (ap + 0.25) * math.cos(a), GY + (ap + 0.25) * math.sin(a), 27.6), 0.12 * S)
prism(white, ngon(GX, GY, 3.4, 8, math.radians(22.5)), 30.3, 35.0)
for k in range(8):
    a = math.radians(45.0 * k)
    window(GX + 3.15 * math.cos(a), GY + 3.15 * math.sin(a), 31.0, 1.2, 3.0, (math.cos(a), math.sin(a)))
lathe('spassspire', M['kzGreen'], [(3.8 * S, 0.0), (0.0, 13.0 * S)], P(GX, GY, 35.0), segs=8)
bar('spassrod', M['gold'], P(GX, GY, 47.5), P(GX, GY, 50.0), 0.15 * S)
for k in range(5):
    a = math.pi / 2 + 2 * math.pi * k / 5
    bar(f'spassstar{k}', M['gold'], P(GX, GY, 50.6), P(GX + 0.9 * math.cos(a), GY, 50.6 + 0.9 * math.sin(a)), 0.3 * S)

finish('white', white, M['kzWhite'], smooth_sides=False)
finish('whiteShade', shade, M['kzShade'], smooth_sides=False)
windows('windows', M['kzDark'], WIN, depth=0.4 * S)
windows('glass', M['kzGlass'], GLASS, depth=0.4 * S)
blob_cloud('gilt', M['gold'], GOLD, subdivisions=2)

# ------------------------------------------------------------------ paths, lawns, trees, people
def pave(name, x0, y0, x1, y1, w):
    a, b = P(x0, y0, 0.0), P(x1, y1, 0.0)
    paving_strip(name, a.x, a.y, b.x, b.y, w * S, tile=1.6 * S, gap=0.12 * S)


pave('gatepath', GX, GY + 6.0, KX, KY - 16.0, 8.0)
pave('cathpath', KX + 16.0, KY - 12.0, AX - 8.0, AY - 10.0, 5.0)
pave('soypath', KX - 16.0, KY + 10.0, SX + 5.0, SY - 4.0, 5.0)
pave('palacepath', KX, KY + 16.0, KX, 32.0, 6.0)
LEAF = []
TREES = [(-30.0, -18.0), (-38.0, -8.0), (-24.0, -30.0), (24.0, -30.0), (30.0, -22.0), (-40.0, 4.0), (22.0, 30.0), (30.0, 24.0), (-14.0, 26.0)]
for k, (x, y) in enumerate(TREES):
    cylinder(f'trunk{k}', M['trunk'], 0.35 * S, 4.0 * S, P(x, y, 0.0), segs=8)
    for j in range(5):
        q = P(x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6), 5.0 + rng.uniform(0.0, 2.0))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(1.5, 2.2) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
for k in range(16):
    f = rng.uniform(0.1, 0.9)
    x, y = GX + (KX - GX) * f + rng.uniform(-3.0, 3.0), GY + 6.0 + (KY - 16.0 - GY - 6.0) * f
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('kazan-kremlin')
