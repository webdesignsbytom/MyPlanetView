# The Menin Gate in the high-quality look (hq.py), laid out in metres with the moat to the south: the
# memorial's great arch of Portland stone through Ypres' ramparts, its archivolt and keystone, the paired
# Doric columns either side, the entablature with its triglyphs, the attic with its inscription panel
# (the lion on top left out, as there's no scan of it), the Hall of Memory's lead-roofed vault behind, the
# loggias on its flanks at the ramparts' level, wreaths of poppies at its foot; the road over the
# moat on its bridge of three arches with its balustrades, the moat's brick walls, the ramparts with
# their grass and rows of lime trees, the far bank, the town's stepped-gabled brick houses behind; people.
# Run: blender -b --factory-startup -P menin-gate.py -- menin-gate-1024.png 1024 menin-gate.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1927)
S = 0.029
TURN = math.radians(-14.0)
R_EDGE = PLINTH_R - 0.04

M['portland'] = cavity(ashlar('portland', '#ece6d8', '#cdc5b3', '#e2dbcb', 1.8, 0.6, S, rough=0.7), 0.02, 0.5)
M['rustic'] = cavity(ashlar('portlandRustic', '#e6dfcf', '#b9b09c', '#dbd3c1', 1.4, 0.9, S, rough=0.75), 0.03, 0.45)
M['trim'] = cavity(material('portlandTrim', '#f2ede1', 0.55, vary='#e6dfd0', vary_scale=24, bump=0.08, bump_scale=260), 0.015, 0.55)
M['panel'] = material('meninPanel', '#6f6a60', 0.5, vary='#635e55', vary_scale=40)
M['vaultLead'] = material('meninLead', '#9aa0a2', 0.45, vary='#8b9193', vary_scale=10, bump=0.05, metallic=0.3)
M['brick'] = cavity(ashlar('yprBrick', '#a8573e', '#d6c6b0', '#984c35', 0.25, 0.075, S, rough=0.8), 0.02, 0.5)
M['revet'] = cavity(ashlar('moatBrick', '#9b5a40', '#7c4a36', '#8c4f38', 0.5, 0.2, S, rough=0.85), 0.02, 0.5)
M['road'] = material('meninRoad', '#6e6c6a', 0.8, vary='#646260', vary_scale=30, bump=0.1, bump_scale=300)
M['setts'] = masonry('meninSetts', '#8d8780', '#5f5a55', scale=1.0 / (0.5 * S), rough=0.85, vary='#827c75')
M['moat'] = material('meninMoat', '#3f6f6e', 0.08, vary='#4b807d', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['poppy'] = material('poppy', '#c8231d', 0.6, vary='#a81a16', vary_scale=60)
M['frame'] = material('yprFrame', '#f2ede2', 0.5)
HOUSE = [cavity(ashlar(f'yprHouse{k}', c, '#d9cbb6', v, 0.25, 0.075, S, rough=0.82), 0.02, 0.5) for k, (c, v) in enumerate((
    ('#a8573e', '#984c35'), ('#b5674a', '#a55a3f'), ('#93503a', '#844530'), ('#c07a55', '#b06c49')))]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def prism_xz(bm, outline, y0, y1):
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in outline], [bm.verts.new(P(x, y1, z)) for x, z in outline])


def prism_yz(bm, outline, x0, x1):
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in outline], [bm.verts.new(P(x1, y, z)) for y, z in outline])


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the ground: the town's level, the moat, the ramparts either side of the gate
Z0 = 3.0                         # the road's and the town's level
GF, GB, GW = -17.0, 17.0, 20.0   # the gate's front, back and half-width
MY1, MY0 = -18.6, -34.0           # the moat: the ramparts' wall and the far bank


RIM = 0.1                         # the ground's fall to the turf at the base's edge
RC = PLINTH_R - 0.012             # how far out the walls, the water and the road run


def rim_at(x, y):
    """The ground's share of its height at (x, y) in metres: 1 inland, 0 at the base's edge."""
    return smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / RIM)


def drape(name, mat, x0, x1, y0, y1, lo, hi, along='x', n=90, m=8):
    """A strip from x0..x1 by y0..y1 (metres), long along `along` in n pieces and m across, cut to the
    base's edge, its bottom lo(x, y) and top hi(x, y) in metres: walls and a road that follow the
    ground down to the edge."""
    bm = bmesh.new()
    rows = []
    c0, c1 = (y0, y1) if along == 'x' else (x0, x1)
    for j in range(m + 1):
        c = c0 + (c1 - c0) * j / m
        lim = math.sqrt(max(RC ** 2 - (c * S) ** 2, 0.0)) / S
        a, b = (x0, x1) if along == 'x' else (y0, y1)
        a, b = max(a, -lim), min(b, lim)
        row = []
        for i in range(n + 1):
            u = a + (b - a) * i / n
            x, y = (u, c) if along == 'x' else (c, u)
            row.append((bm.verts.new(P(x, y, lo(x, y))), bm.verts.new(P(x, y, hi(x, y)))))
        rows.append(row)
    for A, B in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((A[i][1], A[i + 1][1], B[i + 1][1], B[i][1]))
            bm.faces.new((A[i][0], B[i][0], B[i + 1][0], A[i + 1][0]))
        for i in (0, n):
            bm.faces.new((A[i][0], A[i][1], B[i][1], B[i][0]))
    for row in (rows[0], rows[-1]):
        for i in range(n):
            bm.faces.new((row[i][0], row[i + 1][0], row[i + 1][1], row[i][1]))
    return finish(name, bm, mat, smooth_sides=False)


def H(x, y):
    mx, my = x / S, y / S
    rim = rim_at(mx, my)
    if MY0 - 0.4 < my < MY1 + 0.4:
        h = 0.0
    else:
        h = Z0
        if my > MY1 + 0.4:
            side = smooth((abs(mx) - GW - 0.3) / 0.6)
            back = 1.0 - smooth((my - 10.0) / 16.0)
            h += 9.0 * side * back
    return h * S * rim


def pick(z, nz, x, y):
    my = y / S
    if z > (Z0 + 0.4) * S and nz > 0.2:
        return 1
    return 0


terrain('ground', H, [M['grass'], M['lawn']], pick, rings=230, segs=640)
# the moat's water, level with the turf, so it runs out to the base's edge without standing on the grass
slab('moat', M['moat'], [(-80.0 * S, (MY0 + 0.4) * S), (80.0 * S, (MY0 + 0.4) * S), (80.0 * S, (MY1 - 0.4) * S), (-80.0 * S, (MY1 - 0.4) * S)], G - 0.001, G + 0.12 * S, margin=PLINTH_R - RC)
# the ramparts' wall and the far bank's wall run to the base's edge, coming down with the ground there;
# the far bank's wall stops at the bridge
WALL_LO = lambda x, y: -0.05
RAMPART_TOP = lambda x, y: (Z0 + 9.0) * rim_at(x, y) + 0.3
BANK_TOP = lambda x, y: Z0 * rim_at(x, y) + 0.3
for s in (-1, 1):
    xa, xb = sorted((s * GW, s * 80.0))
    drape(f'rampartWall{s}', M['revet'], xa, xb, MY1 - 0.6, MY1 + 1.6, WALL_LO, RAMPART_TOP)
    drape(f'rampartCope{s}', M['trim'], xa, xb, MY1 - 0.8, MY1 + 0.6, RAMPART_TOP, lambda x, y: RAMPART_TOP(x, y) + 0.5)
    xa, xb = sorted((s * 8.8, s * 80.0))
    drape(f'bankWall{s}', M['revet'], xa, xb, MY0 - 1.4, MY0 + 0.6, WALL_LO, BANK_TOP)
    drape(f'bankCope{s}', M['trim'], xa, xb, MY0 - 1.2, MY0 + 0.8, BANK_TOP, lambda x, y: BANK_TOP(x, y) + 0.3)
for s in (-1, 1):                                                   # the quay in front of the gate, either side of the bridge
    xa, xb = sorted((s * 8.6, s * GW))
    slab(f'quay{s}', M['revet'], [(xa * S, (MY1 - 0.6) * S), (xb * S, (MY1 - 0.6) * S), (xb * S, (GF - 0.2) * S), (xa * S, (GF - 0.2) * S)], G - 0.001, G + (Z0 + 0.1) * S, margin=0.05)
    slab(f'quayCope{s}', M['trim'], [(xa * S, (MY1 - 0.8) * S), (xb * S, (MY1 - 0.8) * S), (xb * S, (MY1 + 0.4) * S), (xa * S, (MY1 + 0.4) * S)], G + (Z0 + 0.1) * S, G + (Z0 + 0.4) * S, margin=0.05)
    QR = bmesh.new()
    for i in range(int((GW - 8.6) / 0.7)):
        cube(QR, s * (8.9 + i * 0.7), MY1 - 0.2, Z0 + 0.9, 0.3, 0.3, 0.9)
    cube(QR, s * (8.6 + GW) / 2, MY1 - 0.2, Z0 + 1.45, GW - 8.6, 0.45, 0.25)
    finish(f'quayRail{s}', QR, M['trim'], smooth_sides=False)
# the road: over the bridge, through the gate and on into the town
drape('road', M['road'], -5.0, 5.0, -70.0, 70.0, lambda x, y: Z0 * rim_at(x, y) - 0.3, lambda x, y: Z0 * rim_at(x, y) + 0.12, along='y', n=160)
for s in (-1, 1):
    xa, xb = sorted((s * 5.0, s * 8.5))
    drape(f'pavement{s}', M['setts'], xa, xb, -70.0, 70.0, lambda x, y: Z0 * rim_at(x, y) - 0.3, lambda x, y: Z0 * rim_at(x, y) + 0.25, along='y', n=160)
# the bridge: its deck over three arches, its balustrades
bm = bmesh.new()
spans = [(-33.4, -29.4), (-28.2, -24.2), (-23.0, -19.0)]
outline = [(MY0 - 1.0, Z0), (MY1 + 0.5, Z0), (MY1 + 0.5, -0.2)]
for a, b in reversed(spans):
    c, r = (a + b) / 2, (b - a) / 2
    outline.append((b, -0.2))
    for q in range(1, 12):
        t = math.pi * q / 12
        outline.append((c + r * math.cos(t), min(Z0 - 0.4, 0.6 + r * 0.9 * math.sin(t))))
    outline.append((a, -0.2))
outline.append((MY0 - 1.0, -0.2))
prism_yz(bm, list(reversed(outline)), -8.8, 8.8)
finish('bridge', bm, M['portland'], smooth_sides=False)
BAL = bmesh.new()
for s in (-1, 1):
    x = s * 8.5
    cube(BAL, x, (MY0 + MY1) / 2, Z0 + 1.05, 0.6, MY1 - MY0 + 1.6, 0.3)
    cube(BAL, x, (MY0 + MY1) / 2, Z0 + 0.75, 0.5, MY1 - MY0 + 1.6, 0.3)
    n = int((MY1 - MY0) / 0.7)
    for i in range(n):
        cube(BAL, x, MY0 + 0.35 + i * 0.7, Z0 + 0.75, 0.32, 0.32, 0.9)
    for y in (MY0 - 0.6, (MY0 + MY1) / 2, MY1 + 0.1):
        cube(BAL, x, y, Z0 + 0.8, 0.9, 0.9, 1.6)
finish('bridgeBalustrades', BAL, M['trim'], smooth_sides=False)

# ------------------------------------------------------------------ the gate: its body with the arch through it, the front's columns, entablature and attic
AR, AZ = 5.6, 11.6                 # the arch's radius and springing
bm = bmesh.new()
arc = [(AR * math.cos(math.pi - math.pi * k / 20), AZ + AR * math.sin(math.pi - math.pi * k / 20)) for k in range(1, 20)]
outline = [(-GW, Z0), (-AR, Z0)] + [(x, Z0 + z) for x, z in [(-AR, AZ)] + arc + [(AR, AZ)]] + [(AR, Z0), (GW, Z0), (GW, Z0 + 15.6), (-GW, Z0 + 15.6)]
prism_xz(bm, outline, GF, GB)
finish('gateBody', bm, M['rustic'], smooth_sides=False)
for s in (-1, 1):
    block(f'gatePlinth{s}', M['trim'], min(s * AR, s * (GW + 0.3)), max(s * AR, s * (GW + 0.3)), GF - 0.3, GB + 0.3, Z0 - 0.2, Z0 + 1.4)
for yf, s in ((GF, -1), (GB, 1)):                                 # both fronts
    bm = bmesh.new()                                               # the archivolt and its keystone
    outer = [((AR + 1.0) * math.cos(math.pi - math.pi * k / 20), Z0 + AZ + (AR + 1.0) * math.sin(math.pi - math.pi * k / 20)) for k in range(21)]
    inner = [(AR * math.cos(math.pi * k / 20), Z0 + AZ + AR * math.sin(math.pi * k / 20)) for k in range(21)]
    prism_xz(bm, outer + inner, yf + s * 0.5, yf)
    finish(f'archivolt{s}', bm, M['trim'], smooth_sides=False)
    block(f'keystone{s}', M['trim'], -0.9, 0.9, yf - 0.8 if s < 0 else yf, yf if s < 0 else yf + 0.8, Z0 + AZ + AR - 0.4, Z0 + AZ + AR + 1.6)
    COLS = bmesh.new()
    for x in (-10.0, -7.6, 7.6, 10.0):
        yc = yf + s * 0.9
        cube(COLS, x, yc, Z0 + 2.2, 2.0, 1.9, 1.6)                  # pedestal
        bmesh.ops.create_cone(COLS, cap_ends=True, segments=16, radius1=0.8 * S, radius2=0.7 * S, depth=10.6 * S, matrix=Matrix.Translation(P(x, yc, Z0 + 8.3)))
        cube(COLS, x, yc, Z0 + 13.75, 1.9, 1.9, 0.5)                # capital's abacus
        cube(COLS, x, yc, Z0 + 3.15, 1.8, 1.8, 0.3)
    finish(f'columns{s}', COLS, M['trim'], smooth_sides=True)
    for x in (-16.2, 16.2):                                         # blind niches with roundels in the flanks
        p = P(x, yf + s * 0.04, 0)
        windows(f'niche{s}{x:.0f}', M['shadow'], [(p.x, p.y, G + (Z0 + 3.2) * S, 2.6 * S, 6.2 * S, (0, s), 'round')], depth=0.2 * S)
        windows(f'nicheFrame{s}{x:.0f}', M['trim'], [(p.x, p.y, G + (Z0 + 2.9) * S, 3.4 * S, 6.9 * S, (0, s), 'round')], depth=0.12 * S)
        c = P(x, yf + s * 0.15, Z0 + 11.6)
        rot = Vector((0, s, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        cylinder(f'roundel{s}{x:.0f}', M['trim'], 1.4 * S, 0.3 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(c) @ rot)
        annulus(f'wreath{s}{x:.0f}', M['leafDark'], 1.25 * S, 0.85 * S, 0.0, 0.45 * S, segs=24, matrix=Matrix.Translation(c) @ rot)
    # the entablature: architrave, a frieze of triglyphs, the cornice
    ye = yf + s * 0.6
    block(f'architrave{s}', M['trim'], -GW - 0.6, GW + 0.6, min(yf, ye + s * 0.9) - 0.0, max(yf, ye + s * 0.9), Z0 + 14.0, Z0 + 15.2)
    block(f'cornice{s}', M['trim'], -GW - 0.9, GW + 0.9, min(yf, ye + s * 1.4), max(yf, ye + s * 1.4), Z0 + 16.4, Z0 + 17.2)
    block(f'frieze{s}', M['portland'], -GW - 0.4, GW + 0.4, min(yf, ye + s * 0.6), max(yf, ye + s * 0.6), Z0 + 15.2, Z0 + 16.4)
    TRI = bmesh.new()
    for i in range(27):
        x = -GW + 0.75 + i * (2 * GW - 1.5) / 26
        cube(TRI, x, ye + s * 0.65, Z0 + 15.8, 0.55, 0.15, 1.1)
    finish(f'triglyphs{s}', TRI, M['trim'], smooth_sides=False)
    # the attic with its inscription panel
    ya, yb = (yf, yf + 5.0) if s < 0 else (yf - 5.0, yf)
    block(f'attic{s}', M['portland'], -13.5, 13.5, ya, yb, Z0 + 17.2, Z0 + 23.0)
    block(f'atticCornice{s}', M['trim'], -14.0, 14.0, ya - 0.4, yb + 0.4, Z0 + 23.0, Z0 + 23.8)
    block(f'atticPlinth{s}', M['trim'], -13.8, 13.8, ya - 0.2, yb + 0.2, Z0 + 17.2, Z0 + 17.8)
    block(f'inscription{s}', M['panel'], -9.5, 9.5, yf + s * 0.06 - (0.1 if s < 0 else -0.1), yf + s * 0.06, Z0 + 18.6, Z0 + 21.8)
    for x in (-11.8, 11.8):
        block(f'atticPier{s}{x:.0f}', M['trim'], x - 0.9, x + 0.9, (yf - 0.3) if s < 0 else yf, yf if s < 0 else yf + 0.3, Z0 + 17.8, Z0 + 23.0)
block('atticCap', M['trim'], -2.6, 2.6, GB - 3.4, GB - 1.0, Z0 + 23.8, Z0 + 25.4)   # the sarcophagus on the town side
block('atticCapLid', M['trim'], -2.9, 2.9, GB - 3.7, GB - 0.7, Z0 + 25.4, Z0 + 26.0)
# the Hall of Memory's roof: a lead vault between the attics, flat roofs with balustrades over the flanks
bm = bmesh.new()
outline = [(-11.0, Z0 + 15.6)] + [(-11.0 * math.cos(math.pi * k / 16), Z0 + 15.6 + 6.4 * math.sin(math.pi * k / 16)) for k in range(1, 16)] + [(11.0, Z0 + 15.6)]
add_prism(bm, [bm.verts.new(P(x, GF + 4.8, z)) for x, z in outline], [bm.verts.new(P(x, GB - 4.8, z)) for x, z in outline])
finish('hallVault', bm, M['vaultLead'], smooth_sides=True)
for y in (-6.0, 0.0, 6.0):
    bm = bmesh.new()
    rib = [(-11.2, Z0 + 15.5)] + [(-11.2 * math.cos(math.pi * k / 16), Z0 + 15.5 + 6.6 * math.sin(math.pi * k / 16)) for k in range(1, 16)] + [(11.2, Z0 + 15.5)]
    add_prism(bm, [bm.verts.new(P(x, y - 0.25, z)) for x, z in rib], [bm.verts.new(P(x, y + 0.25, z)) for x, z in rib])
    finish(f'vaultRib{y:.0f}', bm, M['vaultLead'], smooth_sides=False)
for s in (-1, 1):
    BALU = bmesh.new()
    x = s * (GW - 0.4)
    cube(BALU, x, 0.0, Z0 + 17.0, 0.5, GB - GF - 10.0, 0.25)
    for i in range(36):
        cube(BALU, x, GF + 5.4 + i * (GB - GF - 10.8) / 35, Z0 + 16.4, 0.25, 0.25, 1.0)
    finish(f'roofBalustrade{s}', BALU, M['trim'], smooth_sides=False)
# the loggias on the flanks, at the ramparts' level: columns before a shaded wall, under an entablature
for s in (-1, 1):
    x = s * (GW + 0.9)
    LOG = bmesh.new()
    for i in range(7):
        y = GF + 6.0 + i * (GB - GF - 12.0) / 6
        bmesh.ops.create_cone(LOG, cap_ends=True, segments=12, radius1=0.45 * S, radius2=0.4 * S, depth=4.6 * S, matrix=Matrix.Translation(P(x, y, Z0 + 11.9)))
    cube(LOG, x, 0.0, Z0 + 14.6, 2.0, GB - GF - 10.0, 0.8)
    finish(f'loggia{s}', LOG, M['trim'], smooth_sides=True)
    block(f'loggiaFloor{s}', M['trim'], min(x, s * GW) - 1.0, max(x, s * GW) + 1.0, GF + 4.0, GB - 4.0, Z0 + 9.0, Z0 + 9.6)
    block(f'loggiaShade{s}', M['shadow'], s * GW - 0.04 if s < 0 else s * GW, s * GW + 0.04 if s > 0 else s * GW, GF + 5.0, GB - 5.0, Z0 + 9.6, Z0 + 14.2)
# the poppy wreaths at the gate's foot
POP, RING = [], []
for k, x in enumerate((-12.5, -10.5, -8.5, 8.5, 10.5, 12.5, -15.5, 15.5)):
    y = GF - 1.1
    for q in range(14):
        a = 2 * math.pi * q / 14
        POP.append((tuple(P(x + 0.75 * math.cos(a), y, Z0 + 1.5 + 0.75 * math.sin(a))), 0.24 * S, 1.0))
    RING.append((x, y))
blob_cloud('poppies', M['poppy'], POP, subdivisions=1)
for k, (x, y) in enumerate(RING):
    c = P(x, y - 0.05, Z0 + 1.5)
    rot = Vector((0, -1, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    annulus(f'wreathRing{k}', M['leafDark'], 0.9 * S, 0.55 * S, 0.0, 0.25 * S, segs=16, matrix=Matrix.Translation(c) @ rot)
    block(f'wreathStand{k}', M['wood'], x - 0.06, x + 0.06, y + 0.1, y + 0.2, Z0, Z0 + 1.0)

# ------------------------------------------------------------------ the ramparts' lime trees, away from the gate
for k, (y, x0) in enumerate(((-9.0, 36.0), (2.0, 33.0), (12.0, 38.0))):   # kept clear of the gate's flanks
    for s in (-1, 1):
        x = x0 + (4.0 if s < 0 else 0.0)
        i = 0
        while True:
            xx = s * x
            if math.hypot(xx * S, y * S) > R_EDGE - 0.12:
                break
            h0 = H(xx * S, y * S) / S
            c = P(xx, y, h0 - 0.3)
            tree(f'lime{k}{s}{i}', c.x, c.y, h=rng.uniform(8.0, 10.0) * S, r=rng.uniform(2.6, 3.2) * S, mat='leaf' if (i + k) % 2 else 'leafDark', z=c.z)
            x += 8.0
            i += 1

# ------------------------------------------------------------------ the town behind: stepped-gabled brick houses facing the road
HW, HD = [], []
STEP = bmesh.new()
k = 0
for side in (-1, 1):
    x = 10.0
    while x < 60.0:
        w = rng.uniform(6.0, 8.5)
        x0, x1 = side * x, side * (x + w)
        xa, xb = min(x0, x1), max(x0, x1)
        y0, y1 = 26.0, 26.0 + rng.uniform(9.0, 12.0)
        x += w + 0.2
        if max(math.hypot(xx * S, yy * S) for xx in (xa, xb) for yy in (y0, y1)) > R_EDGE - 0.03:
            continue
        hh = rng.choice((7.0, 8.5, 10.0))
        mat = HOUSE[k % len(HOUSE)]
        block(f'townHouse{k}', mat, xa, xb, y0, y1, Z0 - 0.3, Z0 + hh)
        gable_roof(f'townRoof{k}', M['slate'], xa * S, xb * S, y0 * S, y1 * S, G + (Z0 + hh) * S, (xb - xa) * 0.55 * S, over=0.2 * S, along='y')
        steps = 5
        outline = []
        for q in range(steps + 1):                                   # the stepped gable on the front
            u = (xb - xa) / 2 * (1 - q / steps)
            zq = Z0 + hh + (xb - xa) * 0.62 * q / steps
            outline += [(xa + (xb - xa) / 2 - u, zq)]
            if q < steps:
                outline += [(xa + (xb - xa) / 2 - u, zq + (xb - xa) * 0.62 / steps)]
        right = [(xa + xb - x_, z) for x_, z in reversed(outline)]
        poly = [(xa, Z0 + hh)] + outline[1:] + right[1:-1] + [(xb, Z0 + hh)]
        prism_xz(STEP, poly, y0 - 0.1, y0 + 0.6)
        for f in range(int(hh / 3.0)):
            for u in (0.28, 0.72):
                p = P(xa + (xb - xa) * u, y0 - 0.14, 0)
                if f == 0 and u == 0.28:
                    HD.append((p.x, p.y, G + Z0 * S, 1.2 * S, 2.4 * S, (0, -1), 'rect'))
                    continue
                HW.append((p.x, p.y, G + (Z0 + f * 3.0 + 0.8) * S, 1.2 * S, 1.8 * S, (0, -1), 'rect'))
        p = P((xa + xb) / 2, y0 - 0.14, 0)
        HW.append((p.x, p.y, G + (Z0 + hh + 1.0) * S, 1.0 * S, 1.4 * S, (0, -1), 'rect'))
        k += 1
finish('stepGables', STEP, HOUSE[0], smooth_sides=False)
glazed('townWindows', HW, M['frame'], depth=0.25 * S)
glazed('townDoors', HD, M['frame'], glass=M['door'], depth=0.3 * S, bars=False)

# ------------------------------------------------------------------ people at the gate, on the bridge and the far bank
for k, (x, y) in enumerate(((-6.8, GF - 2.0), (7.0, GF - 3.0), (-7.2, GF - 9.0), (6.6, -26.0), (-6.8, -30.0), (-7.0, -40.0), (7.5, -44.0), (-12.0, -40.0),
                            (12.0, -39.0), (-6.5, 2.0), (6.5, -6.0), (-1.5, GF - 1.6), (1.8, GF - 1.4))):
    z = Z0 + 0.25 if abs(x) > 5.0 else Z0 + 0.12
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.62)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('menin-gate')
