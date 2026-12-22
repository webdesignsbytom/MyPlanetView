# The Church of the Savior on Spilled Blood in Saint Petersburg in the high-quality look (hq.py, parts.py),
# laid out in metres: the church on the Griboyedov Canal, whose water runs north and south past its west end,
# the bell tower standing out into the canal over the place where Alexander II was struck. The red brick
# body on its granite plinth, its white string courses, pilasters and cornice, the round-headed windows in
# keel-arched white surrounds, panels of glazed tiles, the keel-arched kokoshnik gables with their gold
# mosaics; the tall tented spire over the middle on its windowed octagonal drum, the tent's enamelled tiles
# and white ribs, its little lucarnes, the gold onion and cross; the four onion domes round it twisted in
# stripes of blue and white, green and yellow, gold and green; the three apses to the east under gold
# domes; the bell tower with its portal, the great mosaic on its west face, the row of the provinces' arms,
# its belfry, its tier of kokoshniks and gilded dome; the north and south porches under tiled tents; the
# canal's granite embankments and iron railings, the footbridge, a tour boat, lamps; Mikhailovsky Garden's
# trees behind its railings to the east; people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P saint-petersburg.py -- saint-petersburg-1024.png 1024 saint-petersburg.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1907)
PL = Plan(0.032, origin=(-8.0, 0.0))
S = PL.S
M['spBrick'] = cavity(material('spBrick', '#a3472f', 0.8, vary='#8f3d29', vary_scale=14, bump=0.2, bump_scale=300), 0.02, 0.45)
M['spWhite'] = cavity(material('spWhite', '#efe9dd', 0.6, vary='#e2dccf', vary_scale=14, bump=0.1, bump_scale=160), 0.02, 0.5)
M['spMosaic'] = material('spMosaic', '#d4a64a', 0.35, vary='#3a6d8a', vary_scale=40, metallic=0.6, bump=0.1, bump_scale=400)
M['spTileB'] = chequer('spTileB', '#2c5c8c', '#e8e0cc', scale=60.0)
M['spTileG'] = chequer('spTileG', '#2f7a55', '#e3c24a', scale=60.0)
M['spTent'] = chequer('spTent', '#3f8f6a', '#efe6c8', scale=45.0)
M['spRoof'] = cavity(banded(material('spRoof', '#5a7a63', 0.55, vary='#4f6e58', vary_scale=12, metallic=0.2), 'Z', 0.314 / (0.5 * S), strength=0.4), 0.02, 0.5)
M['spGranite'] = cavity(ashlar('spGranite', '#8b6f62', '#6a5449', '#977b6d', 1.2, 0.6, S), 0.02, 0.5)
M['spPave'] = ashlar('spPave', '#a8a29a', '#85807a', '#b2aca4', 1.2, 0.8, S, rough=0.85)
M['spCanal'] = material('spCanal', '#3e5c66', 0.05, vary='#4a6973', vary_scale=3, coat=0.7, bump=0.1, bump_scale=40)
M['spLawn'] = material('spLawn', '#6c9a42', 0.9, vary='#62903b', vary_scale=8, bump=0.3, bump_scale=240)
M['spIron'] = material('spIron', '#25292b', 0.45, metallic=0.5)
M['spGlass'] = material('spGlass', '#2f3c47', 0.25, vary='#3c4a57', vary_scale=20)
M['spLeaf'] = material('spLeaf', '#4b6e38', 0.85, vary='#587b41', vary_scale=16, bump=0.3, bump_scale=90)
Z0 = 0.05
CW0, CW1 = -45.5, -26.5                 # the canal's west and east banks
ZWATER = Z0 - 1.3


def spiral(name, c1, c2, n=8, twist=0.8):
    """Stripes winding round an onion dome made at its own origin: n bands, shifting `twist` bands a metre up."""
    mat = material(name, c1, 0.35, coat=0.3)
    nd, l = mat.node_tree.nodes, mat.node_tree.links
    coord = nd.new('ShaderNodeTexCoord')
    sep = nd.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    at = nd.new('ShaderNodeMath')
    at.operation = 'ARCTAN2'
    l.new(sep.outputs['Y'], at.inputs[0])
    l.new(sep.outputs['X'], at.inputs[1])
    a = nd.new('ShaderNodeMath')
    a.operation = 'MULTIPLY'
    l.new(at.outputs[0], a.inputs[0])
    a.inputs[1].default_value = n / (2 * math.pi)
    b = nd.new('ShaderNodeMath')
    b.operation = 'MULTIPLY'
    l.new(sep.outputs['Z'], b.inputs[0])
    b.inputs[1].default_value = twist / S
    c = nd.new('ShaderNodeMath')
    c.operation = 'ADD'
    l.new(a.outputs[0], c.inputs[0])
    l.new(b.outputs[0], c.inputs[1])
    f = nd.new('ShaderNodeMath')
    f.operation = 'FRACT'
    l.new(c.outputs[0], f.inputs[0])
    ramp = nd.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = lin(c1)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = lin(c2)
    l.new(f.outputs[0], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], nd['Principled BSDF'].inputs['Base Color'])
    return mat


DOMES = {'blueWhite': spiral('domeBlueWhite', '#2f62a8', '#f2efe6'), 'greenYellow': spiral('domeGreenYellow', '#2f8a5a', '#e8c43c'),
         'goldGreen': spiral('domeGoldGreen', '#d9ab3a', '#3a7d52', n=10, twist=-0.7), 'blueWhite2': spiral('domeBlueWhite2', '#3a73b8', '#f2efe6', n=10, twist=-0.8)}


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if CW0 < mx < CW1:
        return 1
    if mx > 23.5:
        return 2
    return 0


land = ground_tile(lambda x, y: (ZWATER if CW0 < x / S + PL.ox < CW1 else Z0) * S, [M['spPave'], M['spCanal'], M['spLawn']], pick, rings=360, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def onion(name, mat, x, y, z0, r, h, cross=True):
    """An onion dome made at its own origin (so its stripes wind round it) and set at (x, y, z0), with its gold cross."""
    ob = lathe(name, mat, [(rr * S, zz * S) for rr, zz in ((r * 0.82, 0.0), (r * 1.08, h * 0.22), (r * 1.0, h * 0.42), (r * 0.55, h * 0.72),
                                                             (r * 0.16, h * 0.92), (r * 0.08, h))], (0, 0, 0), segs=32, smooth=True)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z0))
    if cross:
        bar(name + 'Cross', M['gold'], PL.p(x, y, z0 + h - 0.2), PL.p(x, y, z0 + h + 3.2), 0.18 * S)
        bar(name + 'CrossArm', M['gold'], PL.p(x - 0.8, y, z0 + h + 2.1), PL.p(x + 0.8, y, z0 + h + 2.1), 0.16 * S)
        bar(name + 'CrossFoot', M['gold'], PL.p(x - 0.5, y, z0 + h + 0.9), PL.p(x + 0.5, y, z0 + h + 1.3), 0.14 * S)


def window(x, y, z, w, h, nx, ny):
    """A round-headed window in its keel-arched white surround."""
    K.opening('white', x, y, z - 0.35, w + 1.1, h + 1.2, nx, ny, 'pointed', 0.45)
    K.window(x, y, z, w, h, nx, ny, 'round', frame='white', glass='glass', sill=True, bars=False, depth=0.55)


def kokoshnik(x, y, nx, ny, z, w, h):
    """A keel-arched kokoshnik gable: its white moulded frame and the gold mosaic in it."""
    K.opening('white', x, y, z, w + 1.0, h + 0.8, nx, ny, 'pointed', 0.9)
    K.opening('mosaic', x, y, z + 0.3, w, h, nx, ny, 'pointed', 1.02)


def tile_panel(x, y, z, w, h, nx, ny, role):
    K.opening('white', x, y, z - 0.3, w + 0.6, h + 0.6, nx, ny, 'rect', 0.3)
    K.opening(role, x, y, z, w, h, nx, ny, 'rect', 0.36)


# ------------------------------------------------------------------ the body: granite plinth, brick, white courses, pilasters, windows, tile panels, kokoshniks
BX0, BX1, BY0, BY1 = -14.0, 14.0, -15.0, 15.0
ZB = Z0 + 22.0
K.box('brick', BX0, BY0, BX1, BY1, Z0 - 0.3, ZB)
K.band('granite', rect(BX0, BY0, BX1, BY1), Z0 - 0.3, Z0 + 1.4, 0.3)
for z in (Z0 + 6.4, Z0 + 14.2):
    K.string_course('white', rect(BX0, BY0, BX1, BY1), z, out=0.3, h=0.6)
K.cornice('white', rect(BX0, BY0, BX1, BY1), ZB, out=0.8, h=1.2)
K.pilasters(BX0, BY0, BX1, BY0, 3, Z0 + 1.4, ZB - 1.2, w=1.1, out=0.35, role='white')
K.pilasters(BX1, BY1, BX0, BY1, 3, Z0 + 1.4, ZB - 1.2, w=1.1, out=0.35, role='white')
K.hip('roof', BX0 + 0.4, BY0 + 0.4, BX1 - 0.4, BY1 - 0.4, ZB - 0.2, 6.0, over=0.0)
for ny, y in ((-1.0, BY0), (1.0, BY1)):
    for x in (-9.3, 0.0, 9.3):
        tile_panel(x, y, Z0 + 2.3, 5.0, 3.0, 0.0, ny, 'tileB')
        window(x, y, Z0 + 7.7, 2.6, 5.0, 0.0, ny)
        window(x, y, Z0 + 15.5, 2.0, 3.8, 0.0, ny)
        kokoshnik(x, y, 0.0, ny, ZB - 0.3, 7.2, 6.2)
for y in (-10.6, 10.6):
    window(BX0, y, Z0 + 7.7, 2.2, 4.6, -1.0, 0.0)
    window(BX0, y, Z0 + 15.5, 1.8, 3.6, -1.0, 0.0)
    kokoshnik(BX0, y, -1.0, 0.0, ZB - 0.3, 6.0, 5.4)
for y in (-9.3, 0.0, 9.3):
    kokoshnik(BX1, y, 1.0, 0.0, ZB - 0.3, 7.2, 6.2)

# ------------------------------------------------------------------ the tented spire: windowed octagonal drum, kokoshniks, tiled tent with ribs and lucarnes, gold onion
DR = 7.4
lathe('drum', M['spBrick'], [(DR * S, 0.0), (DR * S, 15.8 * S), (0.0, 15.8 * S)], PL.p(0.0, 0.0, ZB - 0.2), segs=8)
lathe('drumCornice', M['spWhite'], [(DR * 1.06 * S, 0.0), (DR * 1.06 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(0.0, 0.0, ZB + 15.2), segs=8)
APO = DR * math.cos(math.pi / 8)
for k in range(8):
    phi = math.pi / 8 + k * math.pi / 4
    nx, ny = math.cos(phi), math.sin(phi)
    window(APO * nx, APO * ny, ZB + 4.6, 1.5, 5.0, nx, ny)
    kokoshnik(APO * nx, APO * ny, nx, ny, ZB + 15.6, 3.8, 3.0)
    cx, cy = DR * math.cos(k * math.pi / 4), DR * math.sin(k * math.pi / 4)
    bar(f'drumColumn{k}', M['spWhite'], PL.p(cx, cy, ZB), PL.p(cx, cy, ZB + 15.2), 0.55 * S)
ZTENT = ZB + 16.6
TENT = ((7.0, 0.0), (6.5, 2.0), (1.3, 30.0), (1.0, 31.0), (0.0, 31.0))
lathe('tent', M['spTent'], [(r * S, z * S) for r, z in TENT], PL.p(0.0, 0.0, ZTENT), segs=8)
for k in range(8):
    a = k * math.pi / 4
    bar(f'tentRib{k}', M['spWhite'], PL.p(6.6 * math.cos(a), 6.6 * math.sin(a), ZTENT + 1.6), PL.p(1.35 * math.cos(a), 1.35 * math.sin(a), ZTENT + 30.0), 0.4 * S)
for tier, t in enumerate((0.2, 0.42, 0.62)):
    zr = ZTENT + 2.0 + 28.0 * t
    rr = (6.5 + (1.3 - 6.5) * t) * math.cos(math.pi / 8)
    for k in range(4):
        phi = math.pi / 8 + (2 * k + tier % 2) * math.pi / 4
        nx, ny = math.cos(phi), math.sin(phi)
        K.turned_box('white', (rr + 0.2) * nx, (rr + 0.2) * ny, 1.5 - 0.3 * tier, 1.2, zr - 0.5, zr + 1.5 - 0.3 * tier, phi + math.pi / 2)
        K.opening('tileG', (rr + 0.8) * nx, (rr + 0.8) * ny, zr - 0.3, 0.9 - 0.15 * tier, 1.4 - 0.3 * tier, nx, ny, 'pointed', 0.2)
cylinder('tentNeck', M['gold'], 1.1 * S, 1.6 * S, PL.p(0.0, 0.0, ZTENT + 30.6), segs=16)
onion('tentOnion', M['gold'], 0.0, 0.0, ZTENT + 32.0, 2.0, 6.0)

# ------------------------------------------------------------------ the four striped onions round the tent on their windowed drums
for name, (x, y) in zip(('goldGreen', 'blueWhite', 'greenYellow', 'blueWhite2'), ((-9.6, -9.8), (-9.6, 9.8), (9.6, -9.8), (9.6, 9.8))):
    cylinder(f'{name}Drum', M['spBrick'], 3.3 * S, 9.4 * S, PL.p(x, y, ZB - 0.2), segs=24)
    lathe(f'{name}DrumBase', M['spWhite'], [(3.7 * S, 0.0), (3.7 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(x, y, ZB - 0.2), segs=24)
    lathe(f'{name}DrumTop', M['spWhite'], [(3.75 * S, 0.0), (3.75 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(x, y, ZB + 8.6), segs=24)
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6
        nx, ny = math.cos(a), math.sin(a)
        K.opening('white', x + 3.3 * nx, y + 3.3 * ny, ZB + 2.6, 1.3, 3.6, nx, ny, 'pointed', 0.4)
        K.opening('glass', x + 3.3 * nx, y + 3.3 * ny, ZB + 2.9, 0.8, 2.9, nx, ny, 'round', 0.5)
    onion(f'{name}Dome', DOMES[name], x, y, ZB + 9.2, 4.4, 10.2)

# ------------------------------------------------------------------ the three apses to the east under their gold domes
for k, (y, r, h, dr, dh) in enumerate(((0.0, 5.2, 19.0, 2.6, 6.2), (-9.8, 3.6, 15.0, 2.0, 5.0), (9.8, 3.6, 15.0, 2.0, 5.0))):
    lathe(f'apse{k}', M['spBrick'], [(r * S, 0.0), (r * S, h * S), (0.0, h * S)], PL.p(BX1, y, Z0 - 0.3), segs=28)
    lathe(f'apsePlinth{k}', M['spGranite'], [((r + 0.3) * S, 0.0), ((r + 0.3) * S, 1.7 * S), (0.0, 1.7 * S)], PL.p(BX1, y, Z0 - 0.3), segs=28)
    for z in (Z0 + 6.4, Z0 + h - 1.0):
        lathe(f'apseBand{k}{z:.0f}', M['spWhite'], [((r + 0.25) * S, 0.0), ((r + 0.25) * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(BX1, y, z), segs=28)
    for a in (-0.9, 0.0, 0.9):
        nx, ny = math.cos(a), math.sin(a)
        window(BX1 + r * nx, y + r * ny, Z0 + 8.0, 1.4, 4.0, nx, ny)
    cylinder(f'apseDrum{k}', M['spBrick'], dr * 0.75 * S, 2.4 * S, PL.p(BX1, y, Z0 + h - 0.4), segs=20)
    onion(f'apseDome{k}', M['gold'], BX1, y, Z0 + h + 1.9, dr, dh)

# ------------------------------------------------------------------ the bell tower: portal, the great mosaic, the provinces' arms, belfry, kokoshniks, gilded dome
TX0, TX1, TY = -25.0, -14.0, 6.0
ZT = Z0 + 34.0
K.box('brick', TX0, -TY, TX1 + 0.3, TY, Z0 - 0.3, ZT)
K.band('granite', rect(TX0, -TY, TX1, TY), Z0 - 0.3, Z0 + 1.4, 0.3)
for z in (Z0 + 8.8, Z0 + 20.2):
    K.string_course('white', rect(TX0, -TY, TX1, TY), z, out=0.3, h=0.6)
K.cornice('white', rect(TX0, -TY, TX1, TY), ZT, out=0.8, h=1.2)
for y in (-TY, TY):
    K.box('white', TX0 - 0.3, y - 0.6, TX0 + 0.9, y + 0.6, Z0 + 1.4, ZT - 1.2)
K.portal(TX0, 0.0, Z0, 3.0, 5.2, -1.0, 0.0, orders=3, shape='pointed', frame='white', inner='tileB', door='door', step=0.45)
K.opening('white', TX0, 0.0, Z0 + 9.6, 7.6, 9.8, -1.0, 0.0, 'pointed', 0.6)
K.opening('mosaic', TX0, 0.0, Z0 + 10.1, 6.4, 8.8, -1.0, 0.0, 'pointed', 0.72)
for ny, y in ((-1.0, -TY), (1.0, TY)):
    tile_panel(-19.5, y, Z0 + 2.3, 4.4, 3.0, 0.0, ny, 'tileG')
    window(-19.5, y, Z0 + 10.6, 2.2, 5.6, 0.0, ny)
for j, u in enumerate((-4.2, -2.1, 0.0, 2.1, 4.2)):            # the provinces' arms
    K.opening('white', TX0, u, Z0 + 21.0, 1.6, 1.9, -1.0, 0.0, 'round', 0.4)
    K.opening(('tileB', 'gold', 'tileG')[j % 3], TX0, u, Z0 + 21.15, 1.2, 1.5, -1.0, 0.0, 'round', 0.48)
for nx, ny, cx, cy, us in ((-1.0, 0.0, TX0, 0.0, (-2.8, 0.0, 2.8)), (0.0, -1.0, -19.5, -TY, (-2.6, 2.6)), (0.0, 1.0, -19.5, TY, (-2.6, 2.6))):
    for u in us:
        x, y = cx - ny * u, cy + nx * u
        K.opening('white', x, y, Z0 + 24.6, 2.4, 6.2, nx, ny, 'pointed', 0.45)
        K.opening('shade', x, y, Z0 + 24.9, 1.8, 5.4, nx, ny, 'round', 0.55)
        K.blob('bronze', x - nx * 0.6, y - ny * 0.6, Z0 + 26.8, 0.7, 1.1)
for nx, ny, cx, cy in ((-1.0, 0.0, TX0, 0.0), (0.0, -1.0, -19.5, -TY), (0.0, 1.0, -19.5, TY), (1.0, 0.0, TX1, 0.0)):
    for u in (-3.6, 0.0, 3.6):
        kokoshnik(cx - ny * u, cy + nx * u, nx, ny, ZT - 0.3, 2.8, 3.0)
K.hip('roof', TX0 + 0.4, -TY + 0.4, TX1 - 0.1, TY - 0.4, ZT - 0.2, 3.4, over=0.0)
lathe('bellDrum', M['spWhite'], [(3.4 * S, 0.0), (3.4 * S, 5.0 * S), (0.0, 5.0 * S)], PL.p(-19.5, 0.0, ZT + 1.6), segs=8)
for k in range(8):
    phi = math.pi / 8 + k * math.pi / 4
    nx, ny = math.cos(phi), math.sin(phi)
    a = 3.4 * math.cos(math.pi / 8)
    K.opening('brick', -19.5 + a * nx, a * ny, ZT + 2.4, 1.0, 2.8, nx, ny, 'pointed', 0.3)
onion('bellDome', M['gold'], -19.5, 0.0, ZT + 6.5, 4.0, 9.4)

# ------------------------------------------------------------------ the north and south porches under their tiled tents
for ny in (-1.0, 1.0):
    y0, y1 = sorted((ny * 15.0, ny * 19.6))
    yf = ny * 19.6
    K.box('brick', -12.2, y0, -5.4, y1, Z0 - 0.3, Z0 + 7.0)
    K.band('granite', rect(-12.2, y0, -5.4, y1), Z0 - 0.3, Z0 + 1.2, 0.25)
    K.band('white', rect(-12.2, y0, -5.4, y1), Z0 + 6.4, Z0 + 7.0, 0.35)
    K.portal(-8.8, yf, Z0, 2.4, 4.2, 0.0, ny, orders=2, shape='pointed', frame='white', inner='tileG', door='door', step=0.4)
    kokoshnik(-8.8, yf, 0.0, ny, Z0 + 6.7, 5.0, 3.6)
    for x, nx in ((-12.2, -1.0), (-5.4, 1.0)):
        window(x, (y0 + y1) / 2, Z0 + 2.4, 1.1, 2.6, nx, 0.0)
    K.hip('tent', -12.6, y0 - 0.2, -5.0, y1 + 0.4, Z0 + 7.0, 6.4, over=0.0)
    onion(f'porchDome{ny:.0f}', M['gold'], -8.8, (y0 + y1) / 2 + 0.1, Z0 + 12.4, 1.2, 3.0)

# ------------------------------------------------------------------ the canal: granite embankments, railings, the footbridge, a tour boat, lamps
RC = (PLINTH_R - 0.01) / S


def chord(x, margin=0.6):
    return math.sqrt(max(0.0, (RC - margin) ** 2 - (x - PL.ox) ** 2))


BY = -24.0                                     # the footbridge's line
for xb, inward in ((CW1, -1.0), (CW0, 1.0)):
    L = chord(xb + inward * 0.8, 0.8)
    xa, xc = sorted((xb, xb + inward * 0.8))
    K.box('granite', xa, -L, xc, L, ZWATER - 0.3, Z0 + 0.3)
    xr = xb - inward * 0.3
    L = chord(xr, 1.2)
    y = -L
    while y < L:
        if abs(y - BY) > 2.6:
            K.box('iron', xr - 0.07, y - 0.07, xr + 0.07, y + 0.07, Z0 + 0.3, Z0 + 1.35)
            y1 = min(L, y + 2.4)
            if abs((y + y1) / 2 - BY) > 2.6:
                K.box('iron', xr - 0.05, y, xr + 0.05, y1, Z0 + 1.25, Z0 + 1.35)
                K.box('iron', xr - 0.03, y, xr + 0.03, y1, Z0 + 0.7, Z0 + 0.76)
        y += 2.4
XM, HALF = (CW0 + CW1) / 2, (CW1 - CW0) / 2 + 1.0


def deck(x):
    return Z0 + 0.3 + 1.2 * math.cos(math.pi / 2 * (x - XM) / HALF)


xs = [XM - HALF + 2 * HALF * k / 20 for k in range(21)]
K.prism_y('iron', BY - 2.0, BY + 2.0, [(x, deck(x)) for x in xs] + [(x, deck(x) - 0.55) for x in reversed(xs)])
for yy in (BY - 1.95, BY + 1.95):
    tube(f'bridgeRail{yy:.0f}', M['spIron'], [PL.p(x, yy, deck(x) + 1.1) for x in xs], 0.1 * S)
    for x in xs[::2]:
        bar(f'bridgePost{yy:.0f}{x:.0f}', M['spIron'], PL.p(x, yy, deck(x)), PL.p(x, yy, deck(x) + 1.1), 0.08 * S)
K.box('hull', -38.0, 4.0, -34.0, 18.0, ZWATER - 0.3, ZWATER + 0.7)
K.box('glass', -37.7, 5.5, -34.3, 15.5, ZWATER + 0.7, ZWATER + 1.9)
K.box('hull', -37.8, 5.3, -34.2, 15.7, ZWATER + 1.9, ZWATER + 2.05)
for y in (-36.0, -12.0, 8.0, 28.0):
    if abs(y) < chord(CW1 + 1.2, 1.5):
        K.lamp(CW1 + 1.2, y, 5.0)

# ------------------------------------------------------------------ Mikhailovsky Garden's railings and trees to the east, people
L = chord(23.5, 1.0)
y = -L
while y < L:
    K.box('iron', 23.4, y - 0.1, 23.6, y + 0.1, Z0 - 0.1, Z0 + 2.4)
    K.blob('gold', 23.5, y, Z0 + 2.55, 0.16, 1.4)
    y1 = min(L, y + 2.5)
    for z in (Z0 + 0.4, Z0 + 2.1):
        K.box('iron', 23.45, y, 23.55, y1, z, z + 0.1)
    for yy in [y + 0.25 * j for j in range(1, 10)]:
        if yy < y1:
            K.box('iron', 23.47, yy - 0.03, 23.53, yy + 0.03, Z0 + 0.4, Z0 + 2.15)
    y += 2.5
for j in range(40):
    x, y = rng.uniform(26.5, 40.0), rng.uniform(-38.0, 38.0)
    if math.hypot(x - PL.ox, y - PL.oy) < RC - 4.5:
        p = PL.p(x, y, Z0)
        tree(f'garden{j}', p.x, p.y, h=rng.uniform(0.38, 0.48), r=rng.uniform(0.13, 0.17), z=p.z, mat='spLeaf')
K.people([(-20.0, -10.0, Z0), (-22.5, -12.0, Z0), (-8.8, -22.5, Z0), (-6.6, -23.5, Z0), (-24.0, 12.0, Z0), (-24.5, -20.0, Z0), (-30.0, -24.0, deck(-30.0)),
          (-40.0, -23.6, deck(-40.0)), (4.0, -19.0, Z0), (16.0, -18.0, Z0), (-28.0, 22.0, Z0)], PL.people_scale() * 0.85, seed=1907)
K.build({'brick': M['spBrick'], 'white': M['spWhite'], 'mosaic': M['spMosaic'], 'tileB': M['spTileB'], 'tileG': M['spTileG'], 'tent': M['spTent'],
         'roof': M['spRoof'], 'granite': M['spGranite'], 'glass': M['spGlass'], 'iron': M['spIron'], 'hull': M['white'], 'gold': M['gold'],
         'bronze': M['bronze'], 'door': M['door'], 'shade': M['shadow'], 'trim': M['spWhite'], 'lampGlass': M['white']})

# turned so the bell tower's west front and the church's south side both face the camera, the canal running past on the left
R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('saint-petersburg')
