# Bamberg's Old Town Hall in the high-quality look (hq.py), laid out in metres: the town hall on its island
# in the Regnitz, the river running off the base both ways; the Upper Bridge's sandstone arches crossing to
# it from both banks and through the gate under its tower; the tower's Baroque cupola, clock and balcony;
# the main hall's painted walls (Anwander's trompe-l'oeil frescoes: painted pilasters, figures in their
# fields), its steep tiled roof and dormers; the half-timbered Rottmeisterhaus at the island's end,
# jutting over the water on its brackets; the townhouses along the far bank, the quay's trees on the near
# one, and people.
# Run: blender -b --factory-startup -P bamberg.py -- bamberg-1024.png 1024 bamberg.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1386)
S = 0.0235              # metres to the tile's units
M['sandstone'] = cavity(ashlar('bambergSandstone', '#c7a982', '#957a58', '#bb9d76', 1.1, 0.5, S, rough=0.82), 0.02, 0.4)
M['sandDark'] = cavity(material('bambergSandDark', '#a98d68', 0.85, vary='#9a7f5b', vary_scale=24, bump=0.2, bump_scale=200), 0.015, 0.45)
M['quay'] = cavity(ashlar('bambergQuay', '#9d9585', '#716a5d', '#a69e8e', 1.3, 0.8, S, rough=0.85), 0.02, 0.6)
M['regnitz'] = material('regnitz', '#4b7a86', 0.1, vary='#55838f', vary_scale=8, bump=0.05, bump_scale=30)
M['fresco'] = cavity(material('bambergFresco', '#ecdcba', 0.8, vary='#e3d0aa', vary_scale=20, bump=0.04, bump_scale=200), 0.015, 0.5)
M['paintOchre'] = cavity(material('bambergOchre', '#c99a5a', 0.8), 0.01, 0.6)
M['paintBlue'] = material('bambergBlue', '#8ea4b6', 0.8, vary='#7a92a6', vary_scale=60)
M['paintRose'] = material('bambergRose', '#c98f7c', 0.8, vary='#b67d6b', vary_scale=60)
M['paintGreen'] = material('bambergGreen', '#93a882', 0.8, vary='#81976f', vary_scale=60)
M['tileB'] = cavity(banded(material('bambergTile', '#a84f35', 0.7, vary='#93432c', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 420.0, strength=0.35), 0.02, 0.5)
M['plasterB'] = cavity(material('bambergPlaster', '#f3eee3', 0.8, vary='#e9e2d4', vary_scale=30), 0.015, 0.5)
M['timber'] = material('bambergTimber', '#5a3826', 0.7, vary='#4a2c1d', vary_scale=40)
M['cupola'] = cavity(material('bambergCupola', '#6f7d7a', 0.45, vary='#62706d', vary_scale=14, metallic=0.3), 0.02, 0.5)
M['leafB'] = material('bambergLeaf', '#5f8f3e', 0.85, vary='#51803a', vary_scale=14, bump=0.3, bump_scale=90)
HOUSES = [cavity(material(f'bambergHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.05, bump_scale=200), 0.015, 0.5)
          for k, c in enumerate(('#e9d8a8', '#d9a98d', '#c9d2b8', '#efe6d4', '#e3bf8a', '#b9c7cf'))]
bpy.data.objects['turf'].data.materials[0] = M['quay']


def scene(name, stops, scale):
    """A painted scene, as the frescoes read from afar: soft patches of sky, robes, stone and foliage."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.8
    tc = n.new('ShaderNodeTexCoord')
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 3.0
    l.new(tc.outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    for k, (at, colour) in enumerate(stops):
        el = els[k] if k < 2 else els.new(at)
        el.position, el.color = at, lin(colour)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    return cavity(mat, 0.01, 0.6)


M['sceneA'] = scene('bambergSceneA', ((0.30, '#9db7c9'), (0.42, '#c9b48e'), (0.5, '#b9786a'), (0.58, '#d8c39a'), (0.66, '#7d9468'), (0.76, '#a3b9c8')), 95.0)
M['sceneB'] = scene('bambergSceneB', ((0.30, '#a9bfcd'), (0.44, '#d2bb93'), (0.52, '#6f8db0'), (0.6, '#c99b6a'), (0.7, '#e2d2ae'), (0.8, '#9fb5c4')), 85.0)
M['shutter'] = material('bambergShutter', '#5d7a5a', 0.7, vary='#4f6b4d', vary_scale=60)
M['door'] = material('bambergDoor', '#6b4a33', 0.7, vary='#5a3c28', vary_scale=60)

Z0 = G + 0.004          # the river's surface
BANK, ISL = 1.6, 1.6    # the banks' and the island's height over the water
RIVER = (-31.0, 31.0)   # the river's banks (y)
DECK = 5.2              # the bridge's deck


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cubes(bm, c, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the river off the base both ways, its banks, the island
slab('regnitz', M['regnitz'], [(-200.0 * S, RIVER[0] * S), (200.0 * S, RIVER[0] * S), (200.0 * S, RIVER[1] * S), (-200.0 * S, RIVER[1] * S)], G - 0.084, Z0, margin=-0.0015)
slab('bankNear', M['quay'], [(-200.0 * S, -200.0 * S), (200.0 * S, -200.0 * S), (200.0 * S, RIVER[0] * S), (-200.0 * S, RIVER[0] * S)], G - 0.003, Z0 + BANK * S, margin=0.0)
slab('bankFar', M['quay'], [(-200.0 * S, RIVER[1] * S), (200.0 * S, RIVER[1] * S), (200.0 * S, 200.0 * S), (-200.0 * S, 200.0 * S)], G - 0.003, Z0 + BANK * S, margin=0.0)
for side, y in ((-1, RIVER[0]), (1, RIVER[1])):              # the quays' coping stones along the water
    ya, yb = (y - 0.7, y + 0.08) if side < 0 else (y - 0.08, y + 0.7)
    slab(f'coping{side}', M['sandDark'], [(-200.0 * S, ya * S), (200.0 * S, ya * S), (200.0 * S, yb * S), (-200.0 * S, yb * S)], Z0 + (BANK - 0.2) * S, Z0 + (BANK + 0.3) * S, margin=0.0)
IX0, IX1 = -26.0, 33.0          # the island
bm = bmesh.new()
isl = [(IX0 + 4.0, -8.5), (IX1 - 3.0, -8.5), (IX1 + 2.0, 0.0), (IX1 - 3.0, 8.5), (IX0 + 4.0, 8.5), (IX0, 0.0)]
add_prism(bm, [bm.verts.new(P(x, y, ISL)) for x, y in isl], [bm.verts.new(P(x, y, -1.0)) for x, y in isl])
finish('island', bm, M['quay'], smooth_sides=False)

# ------------------------------------------------------------------ the Upper Bridge, arch by arch, from both banks to the tower
TX = 0.0                        # the tower and the bridge's line
BW = 8.0
for side, ys in ((-1, [RIVER[0] - 0.5, -20.0, -8.4]), (1, [8.4, 20.0, RIVER[1] + 0.5])):
    arcade_path(f'bridge{side}', M['sandstone'], [((TX - BW / 2) * S, y * S) for y in ys], BW * S, Z0 - 1.0 * S, (DECK + 1.0) * S, 4.3 * S, normal_side=-1)
    y_end = RIVER[0] - 10.0 if side < 0 else RIVER[1] + 10.0
    y_at = RIVER[0] if side < 0 else RIVER[1]
    bm = bmesh.new()                                        # the ramp down to the bank
    sec = [(y_at, -0.5), (y_at, DECK), (y_end, BANK + 0.05), (y_end, -0.5)]
    add_prism(bm, [bm.verts.new(P(TX - BW / 2, y, z)) for y, z in sec], [bm.verts.new(P(TX + BW / 2, y, z)) for y, z in sec])
    finish(f'ramp{side}', bm, M['sandstone'], smooth_sides=False)
    for sx in (-1, 1):                                       # the parapets
        ya, yb = (y_end, -5.6) if side < 0 else (5.6, y_end)
        bm = bmesh.new()
        if side < 0:
            sec = [(y_end, BANK), (y_at, DECK), (-5.6, DECK), (-5.6, DECK + 1.1), (y_at, DECK + 1.1), (y_end, BANK + 1.1)]
        else:
            sec = [(5.6, DECK), (y_at, DECK), (y_end, BANK), (y_end, BANK + 1.1), (y_at, DECK + 1.1), (5.6, DECK + 1.1)]
        x = TX + sx * (BW / 2 - 0.25)
        add_prism(bm, [bm.verts.new(P(x - 0.25, y, z)) for y, z in sec], [bm.verts.new(P(x + 0.25, y, z)) for y, z in sec])
        finish(f'parapet{side}{sx}', bm, M['sandDark'], smooth_sides=False)
    for y in ys[1:-1]:                                      # the cutwaters on the piers
        for sx in (-1, 1):
            bmc = bmesh.new()
            tri = [(TX + sx * BW / 2, y - 1.6), (TX + sx * (BW / 2 + 2.4), y), (TX + sx * BW / 2, y + 1.6)]
            add_prism(bmc, [bmc.verts.new(P(x, yy, -0.8)) for x, yy in tri], [bmc.verts.new(P(x, yy, 3.0)) for x, yy in tri])
            finish(f'cutwater{side}{y:.0f}{sx}', bmc, M['sandDark'], smooth_sides=False)

# ------------------------------------------------------------------ the tower: its gate over the bridge, balcony, clock and cupola
TW, TH = 11.0, 30.0
block('tower', M['fresco'], TX - TW / 2, TX + TW / 2, -TW / 2, TW / 2, ISL - 0.5, TH)
block('towerBase', M['sandstone'], TX - TW / 2 - 0.3, TX + TW / 2 + 0.3, -TW / 2 - 0.3, TW / 2 + 0.3, ISL - 0.5, DECK + 7.4, bevel=0)
for z0, z1 in ((DECK + 7.4, DECK + 8.0), (TH - 1.2, TH)):
    block(f'towerCornice{z0:.0f}', M['sandDark'], TX - TW / 2 - 0.5, TX + TW / 2 + 0.5, -TW / 2 - 0.5, TW / 2 + 0.5, z0, z1, bevel=0)
GATE = []
for ny in (-1, 1):
    c = P(TX, ny * (TW / 2 + 0.32), 0)
    GATE.append((c.x, c.y, Z0 + DECK * S, 4.6 * S, 6.2 * S, (0, ny), 'round'))
windows('towerGate', M['shadow'], GATE, depth=0.3 * S)
VOUS = bmesh.new()
for ny in (-1, 1):
    for k in range(13):
        t = math.pi * k / 12
        c = P(TX + 2.75 * math.cos(t), ny * (TW / 2 + 0.36), DECK + 3.9 + 2.75 * math.sin(t))
        cubes(VOUS, c, (0.75 * S, 0.4 * S, 1.2 * S), 0.0)
        VOUS.verts.ensure_lookup_table()
finish('gateArch', VOUS, M['sandDark'], smooth_sides=False)
# the painted tower: pilasters at its corners, fields between them
PNT = {k: bmesh.new() for k in ('paintOchre', 'paintBlue', 'paintRose', 'paintGreen', 'sceneA', 'sceneB')}
for nx, ny in ((0, -1), (-1, 0), (0, 1), (1, 0)):
    tx_, ty_ = (-ny, nx)
    for u in (-TW / 2 + 0.6, TW / 2 - 0.6):
        c = P(TX + nx * (TW / 2 + 0.03) + tx_ * u, ny * (TW / 2 + 0.03) + ty_ * u, (DECK + 8.0 + TH - 1.2) / 2)
        cubes(PNT['paintOchre'], c, (0.06 * S + abs(tx_) * 1.0 * S, 0.06 * S + abs(ty_) * 1.0 * S, (TH - 1.2 - DECK - 8.0) * S))
    for k, (z0, z1, col) in enumerate(((DECK + 9.0, DECK + 12.8, 'sceneA'), (DECK + 15.9, DECK + 18.9, 'sceneB'))):
        c = P(TX + nx * (TW / 2 + 0.03), ny * (TW / 2 + 0.03), (z0 + z1) / 2)        # its painted frame, then the scene
        cubes(PNT['paintOchre'], c, (0.06 * S + abs(tx_) * 6.8 * S, 0.06 * S + abs(ty_) * 6.8 * S, (z1 - z0 + 0.4) * S))
        c = P(TX + nx * (TW / 2 + 0.05), ny * (TW / 2 + 0.05), (z0 + z1) / 2)
        cubes(PNT[col], c, (0.06 * S + abs(tx_) * 6.0 * S, 0.06 * S + abs(ty_) * 6.0 * S, (z1 - z0 - 0.4) * S))
    c = P(TX + nx * (TW / 2 + 0.25), ny * (TW / 2 + 0.25), 0)                        # the clock
    rot = Vector((nx, ny, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cylinder(f'clock{nx}{ny}', M['white'], 1.6 * S, 0.3 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(Vector((c.x, c.y, Z0 + (TH - 3.4) * S))) @ rot)
    cylinder(f'clockRim{nx}{ny}', M['gold'], 1.85 * S, 0.2 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(Vector((c.x, c.y, Z0 + (TH - 3.4) * S)) - Vector((nx, ny, 0)) * 0.05 * S) @ rot)
for ny in (-1, 1):                                          # the balconies over the gates
    block(f'balcony{ny}', M['sandDark'], TX - 2.6, TX + 2.6, ny * TW / 2 + (0 if ny > 0 else -1.6), ny * TW / 2 + (1.6 if ny > 0 else 0), DECK + 8.6, DECK + 9.2, bevel=0)
    block(f'balconyRail{ny}', M['iron'], TX - 2.6, TX + 2.6, ny * (TW / 2 + 1.5) - 0.08, ny * (TW / 2 + 1.5) + 0.08, DECK + 9.2, DECK + 10.3, bevel=0)
TWIN = []
for nx, ny in ((0, -1), (-1, 0), (0, 1), (1, 0)):
    tx_, ty_ = (-ny, nx)
    for u in (-2.2, 2.2):
        c = P(TX + nx * (TW / 2 + 0.05) + tx_ * u, ny * (TW / 2 + 0.05) + ty_ * u, 0)
        TWIN.append((c.x, c.y, Z0 + (DECK + 13.2) * S, 1.4 * S, 2.4 * S, (nx, ny), 'rect'))
    c = P(TX + nx * (TW / 2 + 0.05), ny * (TW / 2 + 0.05), 0)
    TWIN.append((c.x, c.y, Z0 + (DECK + 9.4) * S, 1.6 * S, 3.0 * S, (nx, ny), 'round'))
# the cupola: drum, bell-shaped dome, lantern and its cap
lathe('towerDrum', M['fresco'], [(4.6 * S, 0.0), (4.6 * S, 3.0 * S), (4.9 * S, 3.0 * S), (4.9 * S, 3.6 * S), (0.0, 3.6 * S)], P(TX, 0.0, TH), segs=8)
lathe('cupolaBell', M['cupola'], [(4.7 * S, 0.0), (4.4 * S, 1.6 * S), (3.4 * S, 3.4 * S), (2.2 * S, 4.4 * S), (1.6 * S, 5.4 * S), (1.9 * S, 6.2 * S), (1.2 * S, 6.6 * S), (0.0, 6.7 * S)], P(TX, 0.0, TH + 3.6), segs=8, smooth=False)
lathe('lantern', M['fresco'], [(1.3 * S, 0.0), (1.3 * S, 2.6 * S), (0.0, 2.6 * S)], P(TX, 0.0, TH + 10.1), segs=8)
lathe('lanternCap', M['cupola'], [(1.6 * S, 0.0), (1.1 * S, 1.0 * S), (0.4 * S, 2.2 * S), (0.15 * S, 3.6 * S), (0.0, 4.0 * S)], P(TX, 0.0, TH + 12.7), segs=8)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.45 * S, matrix=Matrix.Translation(P(TX, 0.0, TH + 16.5)))
finish('orb', bm, M['gold'], smooth_sides=False)
for j in range(8):
    a = 2 * math.pi * j / 8 + math.pi / 8
    c = P(TX + 4.45 * math.cos(a), 4.45 * math.sin(a), 0)
    TWIN.append((c.x, c.y, Z0 + (TH + 0.6) * S, 1.0 * S, 1.8 * S, (math.cos(a), math.sin(a)), 'round'))

# ------------------------------------------------------------------ the main hall: painted walls, windows, a steep roof with dormers
HX0, HX1, HY = TX + TW / 2, IX1 - 4.0, 7.0
HH = ISL + 12.4
block('hall', M['fresco'], HX0, HX1, -HY, HY, ISL - 0.5, HH)
block('hallPlinth', M['sandstone'], HX0, HX1 + 0.25, -HY - 0.25, HY + 0.25, ISL - 0.5, ISL + 1.3, bevel=0)
block('hallCornice', M['sandDark'], HX0, HX1 + 0.45, -HY - 0.45, HY + 0.45, HH - 0.6, HH, bevel=0)
block('hallCourse', M['paintOchre'], HX0, HX1 + 0.1, -HY - 0.1, HY + 0.1, ISL + 4.6, ISL + 5.0, bevel=0)
gable_roof('hallRoof', M['tileB'], HX0 * S, (HX1 + 0.6) * S, (-HY - 0.6) * S, (HY + 0.6) * S, Z0 + (HH - 0.05) * S, 9.0 * S, over=0.0, along='x')
HWIN = []
n = 5
pitch = (HX1 - HX0) / n
for ny in (-1, 1):
    f = ny * (HY + 0.03)                                    # the paint's plane, then the scenes' a little proud of it
    for k in range(n):
        x = HX0 + pitch * (k + 0.5)
        for z, h in ((ISL + 1.8, 2.4), (ISL + 5.8, 2.6), (ISL + 9.2, 2.4)):
            c = P(x, ny * (HY + 0.05), 0)
            HWIN.append((c.x, c.y, Z0 + z * S, 1.3 * S, h * S, (0, ny), 'rect'))
            cubes(PNT['paintRose'], P(x, f, z + h / 2), (2.1 * S, 0.06 * S, (h + 0.7) * S))      # the painted surrounds
    for k in range(1, n):                                   # the frescoes between: figures in framed fields
        xm = HX0 + pitch * k
        cubes(PNT['paintOchre'], P(xm, f, ISL + 8.4), (2.3 * S, 0.06 * S, 6.4 * S))
        cubes(PNT['sceneA' if k % 2 else 'sceneB'], P(xm, ny * (HY + 0.05), ISL + 8.4), (1.9 * S, 0.06 * S, 5.8 * S))
        cubes(PNT['paintOchre'], P(xm, f, ISL + 3.0), (1.9 * S, 0.06 * S, 2.2 * S))
    cubes(PNT['paintOchre'], P(HX1 - 0.5, f, (ISL + 1.3 + HH - 0.6) / 2), (1.0 * S, 0.06 * S, (HH - 0.6 - ISL - 1.3) * S))
for x in (HX1 + 0.05,):                                     # the end wall's windows
    for y in (-3.4, 0.0, 3.4):
        for z, h in ((ISL + 1.8, 2.4), (ISL + 5.8, 2.6), (ISL + 9.2, 2.4), (HH + 2.0, 2.0)):
            if z > HH and abs(y) > 2.0:
                continue
            c = P(x, y, 0)
            HWIN.append((c.x, c.y, Z0 + z * S, 1.3 * S, h * S, (1, 0), 'rect'))
for k in range(4):                                           # dormers on the river side
    x = HX0 + 3.0 + k * (HX1 - HX0 - 6.0) / 3
    yf = -HY + 2.6
    block(f'dormer{k}', M['fresco'], x - 1.0, x + 1.0, yf - 1.2, yf + 1.4, HH + 1.2, HH + 3.8, bevel=0)
    gable_roof(f'dormerRoof{k}', M['tileB'], (x - 1.25) * S, (x + 1.25) * S, (yf - 1.4) * S, (yf + 1.6) * S, Z0 + (HH + 3.75) * S, 1.4 * S, over=0.0, along='y')
    c = P(x, yf - 1.25, 0)
    HWIN.append((c.x, c.y, Z0 + (HH + 1.6) * S, 1.0 * S, 1.6 * S, (0, -1), 'rect'))
glazed('hallWindows', HWIN + TWIN, M['sandDark'], depth=0.25 * S)

# ------------------------------------------------------------------ the link, and the half-timbered Rottmeisterhaus over the water
LX0, LX1 = -12.0, TX - TW / 2
block('link', M['fresco'], LX0, LX1, -6.0, 6.0, ISL - 0.5, ISL + 7.6)
block('linkCornice', M['sandDark'], LX0, LX1, -6.35, 6.35, ISL + 7.0, ISL + 7.6, bevel=0)
gable_roof('linkRoof', M['tileB'], LX0 * S, LX1 * S, -6.4 * S, 6.4 * S, Z0 + (ISL + 7.55) * S, 5.0 * S, over=0.0, along='x')
KW = []
for ny in (-1, 1):
    for xw in (LX0 + 1.8, LX1 - 1.8):
        for z, h in ((ISL + 1.4, 2.2), (ISL + 4.4, 2.0)):
            c = P(xw, ny * 6.05, 0)
            KW.append((c.x, c.y, Z0 + z * S, 1.2 * S, h * S, (0, ny), 'rect'))
            cubes(PNT['paintRose'], P(xw, ny * 6.03, z + h / 2), (1.9 * S, 0.06 * S, (h + 0.6) * S))
    cubes(PNT['paintOchre'], P((LX0 + LX1) / 2, ny * 6.03, ISL + 3.9), ((LX1 - LX0) * S, 0.06 * S, 0.35 * S))
glazed('linkWindows', KW, M['sandDark'], depth=0.25 * S)
RX0, RX1 = -30.0, -12.0              # the Rottmeisterhaus, its end over the river beyond the island's tip
RY = 6.2
TIM = bmesh.new()
LW = []
for fl, (z0, z1, out) in enumerate(((ISL - 0.5, ISL + 3.6, 0.0), (ISL + 3.6, ISL + 6.8, 0.5), (ISL + 6.8, ISL + 10.0, 1.0))):
    x0 = RX0 - out if fl else RX0 + 3.0
    block(f'rott{fl}', M['plasterB'] if fl else M['sandstone'], x0, RX1, -RY - out, RY + out, z0, z1, bevel=0.0002)
    if fl == 0:
        continue
    for k in range(int((RX1 - x0) / 1.6) + 1):                                    # posts on the river face
        x = x0 + 1.6 * k
        cubes(TIM, P(x, -RY - out - 0.05, (z0 + z1) / 2), (0.28 * S, 0.12 * S, (z1 - z0) * S))
    for k in range(int(2 * (RY + out) / 1.6) + 1):                                 # and on the end
        y = -RY - out + 1.6 * k
        cubes(TIM, P(x0 - 0.05, y, (z0 + z1) / 2), (0.12 * S, 0.28 * S, (z1 - z0) * S))
    for z in (z0 + 0.12, z0 + 1.0, z1 - 0.12):                                     # rails
        cubes(TIM, P((x0 + RX1) / 2, -RY - out - 0.06, z), ((RX1 - x0) * S, 0.14 * S, 0.24 * S))
        cubes(TIM, P(x0 - 0.06, 0.0, z), (0.14 * S, 2 * (RY + out) * S, 0.24 * S))
    for k in range(int((RX1 - x0) / 3.2)):                                         # braces
        x = x0 + 3.2 * k + 1.6
        bmesh.ops.create_cube(TIM, size=1.0, matrix=Matrix.Translation(P(x, -RY - out - 0.07, z0 + 1.0 + (z1 - z0 - 1.0) / 2)) @ Matrix.Rotation(0.75, 4, 'Y') @ Matrix.Diagonal((0.22 * S, 0.12 * S, (z1 - z0) * 1.15 * S, 1)))
        c = P(x + 0.8, -RY - out - 0.05, 0)
        LW.append((c.x, c.y, Z0 + (z0 + 1.1) * S, 1.0 * S, 1.4 * S, (0, -1), 'rect'))
    for y in (-RY - out + 2.4, 0.0, RY + out - 2.4):
        c = P(x0 - 0.05, y, 0)
        LW.append((c.x, c.y, Z0 + (z0 + 1.1) * S, 1.0 * S, 1.4 * S, (-1, 0), 'rect'))
    for k in range(int(2 * (RY + out) / 1.6)):                                     # brackets under the jetty
        y = -RY - out + 0.8 + 1.6 * k
        bmesh.ops.create_cube(TIM, size=1.0, matrix=Matrix.Translation(P(x0 + 0.3, y, z0 - 0.4)) @ Matrix.Rotation(-0.7, 4, 'Y') @ Matrix.Diagonal((0.2 * S, 0.2 * S, 1.2 * S, 1)))
finish('timbers', TIM, M['timber'], smooth_sides=False)
gable_roof('rottRoof', M['tileB'], (RX0 - 1.5) * S, RX1 * S, (-RY - 1.6) * S, (RY + 1.6) * S, Z0 + (ISL + 9.95) * S, 7.0 * S, over=0.0, along='x')
bm = bmesh.new()                                    # its gable over the river, plastered and framed
sec = [(-RY - 1.0, ISL + 10.0), (RY + 1.0, ISL + 10.0), (0.0, ISL + 16.6)]
add_prism(bm, [bm.verts.new(P(RX0 - 1.65, y, z)) for y, z in sec], [bm.verts.new(P(RX0 - 0.4, y, z)) for y, z in sec])
finish('rottGable', bm, M['plasterB'], smooth_sides=False)
GT = bmesh.new()
for y in (-3.6, 0.0, 3.6):
    cubes(GT, P(RX0 - 1.7, y, ISL + 10.0 + (6.4 - abs(y) * 6.6 / (RY + 1.0)) / 2), (0.12 * S, 0.26 * S, (6.4 - abs(y) * 6.6 / (RY + 1.0)) * S))
cubes(GT, P(RX0 - 1.7, 0.0, ISL + 10.1), (0.14 * S, 2 * (RY + 1.0) * S, 0.24 * S))
cubes(GT, P(RX0 - 1.7, 0.0, ISL + 12.8), (0.14 * S, 2 * (RY + 1.0) * 0.6 * S, 0.22 * S))
for y in (-2.0, 2.0):
    c = P(RX0 - 1.7, y, 0)
    LW.append((c.x, c.y, Z0 + (ISL + 10.6) * S, 0.9 * S, 1.3 * S, (-1, 0), 'rect'))
finish('gableTimbers', GT, M['timber'], smooth_sides=False)
glazed('rottWindows', LW, M['timber'], depth=0.25 * S)
for col, bmx in PNT.items():
    finish(f'paint_{col}', bmx, M[col], smooth_sides=False)

# ------------------------------------------------------------------ the far bank's townhouses, the near quay's trees, people
x = -66.0
k = 0
HW, HD = [], []
SH, SC = bmesh.new(), bmesh.new()                           # shutters, and the floors' string courses
y0, y1 = RIVER[1] + 4.0, RIVER[1] + 14.0
while x < 66.0:
    w = rng.uniform(8.0, 10.5)
    xa, xb = x + 0.15, x + w - 0.15
    clear = xb < TX - 6.0 or xa > TX + 6.0                  # the street the bridge runs on into the town
    far = max(abs(xa), abs(xb))                             # near the rim a house is shallower, to stay on the base
    ye = math.sqrt(max(0.0, ((PLINTH_R - 0.06) / S) ** 2 - far ** 2)) - 0.5
    y1 = min(RIVER[1] + 14.0, ye)
    inside = y1 - y0 > 5.5
    if not (clear and inside):
        x += w if clear else 1.0
        continue
    h = rng.choice((9.5, 10.5, 11.5, 12.5))
    mat = HOUSES[k % len(HOUSES)]
    block(f'house{k}', mat, xa, xb, y0, y1, BANK - 0.5, BANK + h)
    block(f'houseCornice{k}', M['sandDark'], xa - 0.1, xb + 0.1, y0 - 0.3, y1, BANK + h - 0.45, BANK + h, bevel=0)
    block(f'housePlinth{k}', M['sandstone'], xa - 0.05, xb + 0.05, y0 - 0.12, y1, BANK - 0.5, BANK + 0.9, bevel=0)
    gabled = rng.random() < 0.5
    if gabled:                                              # its gable to the river
        rise = (xb - xa) * 0.75
        gable_roof(f'houseRoof{k}', M['tileB'], (xa - 0.2) * S, (xb + 0.2) * S, (y0 - 0.1) * S, (y1 + 0.2) * S, Z0 + (BANK + h - 0.05) * S, rise * S, over=0.0, along='y')
        bm = bmesh.new()
        tri = [(xa, BANK + h), (xb, BANK + h), ((xa + xb) / 2, BANK + h + rise - 0.2)]
        add_prism(bm, [bm.verts.new(P(xx, y0 - 0.2, z)) for xx, z in tri], [bm.verts.new(P(xx, y0 + 0.5, z)) for xx, z in tri])
        finish(f'houseGable{k}', bm, mat, smooth_sides=False)
        c = P((xa + xb) / 2, y0 - 0.3, 0)
        HW.append((c.x, c.y, Z0 + (BANK + h + 0.8) * S, 1.0 * S, 1.6 * S, (0, -1), 'rect'))
    else:
        gable_roof(f'houseRoof{k}', M['tileB'], (xa - 0.1) * S, (xb + 0.1) * S, (y0 - 0.5) * S, (y1 + 0.2) * S, Z0 + (BANK + h - 0.05) * S, 5.5 * S, over=0.0, along='x')
        xd = (xa + xb) / 2
        block(f'houseDormer{k}', mat, xd - 0.9, xd + 0.9, y0 + 0.9, y0 + 3.2, BANK + h + 0.6, BANK + h + 2.9, bevel=0)
        gable_roof(f'houseDormerRoof{k}', M['tileB'], (xd - 1.1) * S, (xd + 1.1) * S, (y0 + 0.7) * S, (y0 + 3.4) * S, Z0 + (BANK + h + 2.85) * S, 1.0 * S, over=0.0, along='y')
        c = P(xd, y0 + 0.85, 0)
        HW.append((c.x, c.y, Z0 + (BANK + h + 1.6) * S, 0.9 * S, 1.0 * S, (0, -1), 'rect'))
    cols = (0.2, 0.5, 0.8) if xb - xa > 9.0 else (0.28, 0.72)
    floors = int((h - 1.5) / 3.0)
    for fl in range(floors):
        zf = BANK + 1.4 + 3.0 * fl
        if fl:
            cubes(SC, P((xa + xb) / 2, y0 - 0.06, zf - 0.55), ((xb - xa) * S, 0.12 * S, 0.22 * S))
        for u in cols:
            xw = xa + (xb - xa) * u
            if fl == 0 and u == cols[len(cols) // 2] and len(cols) == 3:
                c = P(xw, y0 - 0.05, 0)                     # the front door
                HD.append((c.x, c.y, Z0 + (BANK + 0.05) * S, 1.3 * S, 2.6 * S, (0, -1), 'round'))
                continue
            c = P(xw, y0 - 0.05, 0)
            HW.append((c.x, c.y, Z0 + (zf + 0.2) * S, 1.1 * S, 1.8 * S, (0, -1), 'rect'))
            if fl:
                for sx in (-1, 1):
                    cubes(SH, P(xw + sx * 1.0, y0 - 0.04, zf + 1.1), (0.5 * S, 0.08 * S, 1.9 * S))
    if len(cols) == 2:
        c = P((xa + xb) / 2, y0 - 0.05, 0)
        HD.append((c.x, c.y, Z0 + (BANK + 0.05) * S, 1.2 * S, 2.5 * S, (0, -1), 'round'))
    k += 1
    x += w
finish('houseShutters', SH, M['shutter'], smooth_sides=False)
finish('houseCourses', SC, M['plasterB'], smooth_sides=False)
glazed('houseWindows', HW, M['plasterB'], depth=0.25 * S)
glazed('houseDoors', HD, M['sandDark'], glass=M['door'], depth=0.25 * S)
CROWNS = []
for j in range(9):
    xt = -44.0 + 11.0 * j
    yt = RIVER[0] - 5.0
    if abs(xt - TX) < 8.0 or math.hypot(xt, yt) * S > PLINTH_R - 0.12:
        continue
    cylinder(f'trunk{j}', M['trunk'], 0.35 * S, 4.5 * S, P(xt, yt, BANK), segs=8)
    CROWNS.append((P(xt, yt, BANK + 7.0).to_tuple(), rng.uniform(3.2, 3.8) * S, 1.0))
blob_cloud('quayTrees', M['leafB'], CROWNS)
LAMP, BENCH = bmesh.new(), bmesh.new()
for j in range(9):                                          # lamps between the trees, benches facing the river
    xl = -38.5 + 11.0 * j
    yl = RIVER[0] - 1.6
    if abs(xl - TX) < 7.0 or math.hypot(xl, yl) * S > PLINTH_R - 0.1:
        continue
    cylinder(f'lamp{j}', M['iron'], 0.12 * S, 4.2 * S, P(xl, yl, BANK + 0.3), segs=8)
    cubes(LAMP, P(xl, yl, BANK + 0.3 + 4.5), (0.55 * S, 0.55 * S, 0.7 * S))
    cubes(LAMP, P(xl, yl, BANK + 0.3 + 4.95), (0.75 * S, 0.75 * S, 0.14 * S))
    if j % 2 == 0 and math.hypot(xl, yl - 7.0) * S < PLINTH_R - 0.1:
        yb = yl - 7.0
        cubes(BENCH, P(xl, yb, BANK + 0.75), (2.2 * S, 0.6 * S, 0.12 * S))
        cubes(BENCH, P(xl, yb - 0.3, BANK + 1.15), (2.2 * S, 0.1 * S, 0.6 * S))
        for sx in (-0.9, 0.9):
            cubes(BENCH, P(xl + sx, yb - 0.05, BANK + 0.45), (0.12 * S, 0.6 * S, 0.6 * S))
finish('lanterns', LAMP, M['iron'], smooth_sides=False)
finish('benches', BENCH, M['wood'], smooth_sides=False)
for j in range(14):
    if j < 7:
        x, y, z = TX + rng.uniform(-2.5, 2.5), rng.choice((rng.uniform(-28.0, -8.0), rng.uniform(8.0, 28.0))), DECK + 0.05
    else:
        x, y, z = rng.uniform(-40.0, 40.0), RIVER[0] - rng.uniform(2.0, 12.0), BANK
        if math.hypot(x, y) * S > PLINTH_R - 0.08:
            continue
    c = P(x, y, z)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[j % 6], z=c.z, scale=0.8)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('bamberg')
