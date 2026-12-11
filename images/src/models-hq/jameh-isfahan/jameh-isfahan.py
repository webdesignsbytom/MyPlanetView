# The Jameh Mosque of Isfahan in the high-quality look (hq.py), laid out in metres (the prayer halls drawn
# shallower than they are, and the north side lower, so the courtyard shows): the great courtyard with
# its pool, the four iwans facing each other across it, each a deep pointed vault behind a tall portal
# faced in blue tiles, framed by bands of calligraphy, with a stepped muqarnas hood at its back; the
# south iwan the tallest, with its two minarets, and the brick dome of Nizam al-Mulk rising behind it;
# two storeys of tile-framed arches round the courtyard between them, the little brick domes of the
# prayer halls over the roofs, and round the mosque the old town's flat roofs and courtyards; people.
# Run: blender -b --factory-startup -P jameh-isfahan.py -- jameh-isfahan-1024.png 1024 jameh-isfahan.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1086)
M['brickJ'] = cavity(material('jamehBrick', '#cdaa7b', 0.88, vary='#c09c6d', vary_scale=40, bump=0.18, bump_scale=300), 0.02, 0.45)
M['domeBrick'] = cavity(ashlar('nizamDome', '#c49f70', '#a9855a', '#b8935f', 0.7, 0.3, 0.02, rough=0.9), 0.03, 0.4)
M['tileJ'] = mosaic('jamehTile', [(5, '#2a5fae'), (4, '#2fa0c6'), (1, '#f0e4c4'), (1, '#e2b23e'), (2, '#1d3c80')], scale=120, mortar='#24467f', rough=0.35)
M['vaultJ'] = mosaic('jamehVault', [(4, '#2fa0c6'), (3, '#2a5fae'), (2, '#e2b23e'), (2, '#f0e4c4'), (1, '#1d3c80')], scale=150, mortar='#2a5fae', rough=0.4)
M['callig'] = mosaic('jamehCalligraphy', [(7, '#142a5e'), (2, '#f4ecd4')], scale=300, mortar='#142a5e', rough=0.35)
M['minaretJ'] = banded(mosaic('jamehMinaret', [(5, '#2fa0c6'), (3, '#2a5fae'), (1, '#f0e4c4')], scale=120, mortar='#24467f', rough=0.35), 'Z', 90.0, 0.3)
M['recessJ'] = material('jamehRecess', '#233a5c', 0.6, vary='#1d3150', vary_scale=20)
M['courtJ'] = masonry('jamehCourt', '#ddd0b3', '#b7a888', scale=90, rough=0.85, vary='#d3c5a6')
M['poolJ'] = material('jamehPool', '#3f9cb8', 0.05, vary='#4aa8c2', vary_scale=6, coat=0.8)
M['townGround'] = material('isfahanDust', '#d8c7a4', 0.95, vary='#cdbb96', vary_scale=10, bump=0.2, bump_scale=500)
HOUSE = [material(f'isfahanHouse{k}', c, 0.9, vary=v, vary_scale=20, bump=0.12, bump_scale=300) for k, (c, v) in enumerate((
    ('#d6bc8e', '#cab082'), ('#cfb185', '#c2a578'), ('#dcc59c', '#d0b98f'), ('#c9a87b', '#bd9c6f')))]
bpy.data.objects['turf'].data.materials[0] = M['townGround']

S = 0.02                # metres to the tile's units
Y0 = -4.0               # the courtyard's middle, metres in front of the tile's
Z0 = G + 0.004
RC = 1.48 / S


def P(x, y, z):
    return Vector((x * S, (y + Y0) * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def add_dome(bm, c, r, h, segs=12, rings=4):
    """A shallow dome into a shared mesh: c its centre at the foot."""
    rows = []
    for i in range(rings):
        ph = math.pi / 2 * i / rings
        rows.append([bm.verts.new((c.x + r * math.cos(ph) * math.cos(2 * math.pi * k / segs), c.y + r * math.cos(ph) * math.sin(2 * math.pi * k / segs), c.z + h * math.sin(ph))) for k in range(segs)])
    top = bm.verts.new((c.x, c.y, c.z + h))
    bm.faces.new(list(reversed(rows[0])))
    for a, b in zip(rows, rows[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k]))
    for k in range(segs):
        bm.faces.new((rows[-1][k], rows[-1][(k + 1) % segs], top))


def pointed_opening(w, hs, steps=8):
    """The (u, z) points of a pointed arch's opening from the left foot round to the right foot."""
    rr = 0.8 * w
    cxr = w / 2 - rr
    th = math.acos(-cxr / rr)
    right = [(cxr + rr * math.cos(th * k / steps), hs + rr * math.sin(th * k / steps)) for k in range(steps + 1)]
    left_up = [(-u, z) for u, z in right]
    return [(-w / 2, 0.0)] + left_up[:-1] + list(reversed(right)) + [(w / 2, 0.0)]


def u_outline(W, H, w, hs):
    """A wall W wide and H tall with a pointed opening w wide, springing at hs, from the ground."""
    return [(-W / 2, 0.0)] + pointed_opening(w, hs) + [(W / 2, 0.0), (W / 2, H), (-W / 2, H)]


def prism_on(name, mat, outline, F, facing, d0, d1):
    """An outline in (u, z) stood upright at F, facing `facing`, from d0 to d1 along it (positive is out)."""
    nrm = Vector((facing[0], facing[1], 0.0))
    tan = Vector((-nrm.y, nrm.x, 0.0))
    bm = bmesh.new()
    front = [bm.verts.new(P(F[0], F[1], z) + (tan * u + nrm * d1) * S) for u, z in outline]
    back = [bm.verts.new(P(F[0], F[1], z) + (tan * u + nrm * d0) * S) for u, z in outline]
    add_prism(bm, front, back)
    return finish(name, bm, mat, smooth_sides=False)


ARCH = []


def iwan(name, F, facing, W, H, w, hs, depth, minarets=False, portal_back=-0.2):
    """An iwan: the deep pointed vault, its portal (pishtaq) framed in calligraphy, the muqarnas hood
    at its back and the door below it; F the portal's face, `facing` towards the courtyard."""
    nrm = Vector((facing[0], facing[1], 0.0))
    tan = Vector((-nrm.y, nrm.x, 0.0))
    Hb = min(H - 1.0, hs + 0.742 * w + 3.0)              # the vault's mass behind, lower than its portal
    prism_on(name + 'Vault', M['brickJ'], u_outline(W - 1.0, Hb, w, hs), F, facing, -depth, 0.0)
    prism_on(name + 'Lining', M['vaultJ'], u_outline(w + 0.4, hs + 0.742 * w + 0.3, w - 0.2, hs - 0.05), F, facing, -depth + 0.05, 0.3)
    prism_on(name + 'Portal', M['tileJ'], u_outline(W, H, w + 1.6, hs + 0.4), F, facing, portal_back, 0.9)
    f = P(F[0], F[1], 0) - nrm * (depth / 2 - 0.45) * S
    box_m(name + 'Floor', M['courtJ'], Matrix.Translation((f.x, f.y, Z0 - 0.09 * S)) @ Matrix.Rotation(math.atan2(nrm.y, nrm.x), 4, 'Z'), ((depth + 0.9) * S, (w + 1.8) * S, 0.42 * S))
    b = P(F[0], F[1], 0) - nrm * (depth - 0.2) * S
    apex = hs + 0.742 * w
    box_m(name + 'Back', M['tileJ'], Matrix.Translation((b.x, b.y, Z0 + apex / 2 * S)) @ Matrix.Rotation(math.atan2(nrm.y, nrm.x), 4, 'Z'), (0.6 * S, (w + 0.4) * S, (apex + 0.2) * S))
    d = P(F[0], F[1], 0) - nrm * (depth - 0.55) * S
    ARCH.append((d.x, d.y, Z0, w * 0.42 * S, hs * 0.85 * S, (nrm.x, nrm.y), 'pointed'))
    for k in range(3):                                  # the niches either side of the door
        for s in (-1, 1):
            e = d + tan * s * w * (0.32 + 0.0 * k) * S
            ARCH.append((e.x, e.y, Z0 + (1.0 + k * hs * 0.3) * S, w * 0.13 * S, hs * 0.24 * S, (nrm.x, nrm.y), 'pointed'))
    steps, r0 = 6, w / 2 - 0.15                          # the stepped muqarnas hood over the back
    prof = []
    for k in range(steps):
        r = r0 * math.cos(math.pi / 2 * k / steps)
        z = r0 * 0.95 * math.sin(math.pi / 2 * k / steps)
        z2 = r0 * 0.95 * math.sin(math.pi / 2 * (k + 1) / steps)
        prof += [(r * S, z * S), (r * S, z2 * S)]
    prof.append((0.0, r0 * 0.95 * S))
    c = P(F[0], F[1], hs) - nrm * (depth - 0.5) * S
    lathe(name + 'Muqarnas', M['vaultJ'], prof, (c.x, c.y, c.z), segs=24)
    for s in (-1, 1):                                   # the calligraphy bands round the portal
        p = P(F[0], F[1], 0) + (tan * s * (W / 2 - 1.0) + nrm * 0.95) * S
        box_m(f'{name}Band{s}', M['callig'], Matrix.Translation((p.x, p.y, Z0 + (H - 1.0) / 2 * S)) @ Matrix.Rotation(math.atan2(nrm.y, nrm.x), 4, 'Z'), (0.2 * S, 1.6 * S, (H - 1.4) * S))
        p = P(F[0], F[1], 0) + (tan * s * (w / 2 + 1.25) + nrm * 0.95) * S
        box_m(f'{name}Inner{s}', M['callig'], Matrix.Translation((p.x, p.y, Z0 + (hs + 0.2) / 2 * S)) @ Matrix.Rotation(math.atan2(nrm.y, nrm.x), 4, 'Z'), (0.2 * S, 0.6 * S, (hs + 0.2) * S))
    p = P(F[0], F[1], 0) + nrm * 0.95 * S
    box_m(name + 'BandTop', M['callig'], Matrix.Translation((p.x, p.y, Z0 + (H - 1.6) * S)) @ Matrix.Rotation(math.atan2(nrm.y, nrm.x), 4, 'Z'), (0.2 * S, (W - 0.8) * S, 1.6 * S))
    p = P(F[0], F[1], 0) - nrm * (depth / 2 - 0.45) * S
    box_m(name + 'Roof', M['brickJ'], Matrix.Translation((p.x, p.y, Z0 + Hb * S)) @ Matrix.Rotation(math.atan2(nrm.y, nrm.x), 4, 'Z'), ((depth - 0.2) * S, (W - 0.6) * S, 1.0 * S))
    p = P(F[0], F[1], 0) + nrm * (portal_back + 0.9) / 2 * S
    box_m(name + 'Cornice', M['tileJ'], Matrix.Translation((p.x, p.y, Z0 + (H + 0.25) * S)) @ Matrix.Rotation(math.atan2(nrm.y, nrm.x), 4, 'Z'), ((1.4 - portal_back) * S, (W + 0.4) * S, 0.5 * S))
    if minarets:
        for s in (-1, 1):
            m = P(F[0], F[1], 0) + (tan * s * (W / 2 - 2.2) + nrm * (portal_back + 0.9) / 2) * S
            cylinder(f'{name}Minaret{s}', M['minaretJ'], 1.6 * S, 16.0 * S, (m.x, m.y, Z0 + (H + 0.4) * S), segs=24, r2=1.45 * S)
            lathe(f'{name}Balcony{s}', M['vaultJ'], [(1.45 * S, 0.0), (1.9 * S, 0.6 * S), (2.3 * S, 1.2 * S), (2.5 * S, 1.6 * S), (2.5 * S, 2.0 * S)], (m.x, m.y, Z0 + (H + 15.2) * S), segs=24)
            cylinder(f'{name}MinaretTop{s}', M['minaretJ'], 1.2 * S, 4.0 * S, (m.x, m.y, Z0 + (H + 17.2) * S), segs=20)
            lathe(f'{name}MinaretCap{s}', M['tileJ'], [(1.4 * S, 0.0), (1.4 * S, 0.6 * S), (0.9 * S, 1.8 * S), (0.0, 3.0 * S)], (m.x, m.y, Z0 + (H + 21.2) * S), segs=20, smooth=True)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the courtyard, its pool
CX, CY = 30.0, 30.0                                     # the courtyard's half-width and half-depth
OX, OY = 44.0, 42.0                                     # the outer walls'
block('court', M['courtJ'], -CX, CX, -CY, CY, -0.3, 0.1)
block('pool', M['poolJ'], -9.4, 9.4, -5.9, 5.9, 0.0, 0.42)
for s in (-1, 1):
    block(f'poolRimX{s}', M['courtJ'], *sorted((s * 9.3, s * 10.1)), -6.6, 6.6, 0.0, 0.7)
    block(f'poolRimY{s}', M['courtJ'], -9.35, 9.35, *sorted((s * 5.8, s * 6.6)), 0.0, 0.72)

# ------------------------------------------------------------------ the ranges round it: arcades in front, the prayer halls behind, their roofs of little domes
ZS, ZN = 13.0, 5.5                                      # the ranges' height; the north side's, lower
for s in (-1, 1):                                       # split round the iwans, whose vaults go back through them
    block(f'southRange{s}', M['brickJ'], *sorted((s * 12.4, s * OX)), CY, OY, -0.3, ZS)
    block(f'northRange{s}', M['brickJ'], *sorted((s * 6.4, s * OX)), -OY, -CY, -0.3, ZN)
    for t in (-1, 1):
        block(f'sideRange{s}{t}', M['brickJ'], *sorted((s * CX, s * OX)), *sorted((t * 8.9, t * CY)), -0.3, ZS + 0.02 * s)
    block(f'sideRangeBack{s}', M['brickJ'], *sorted((s * 38.4, s * OX)), -8.9, 8.9, -0.3, ZS + 0.02 * s)
block('southRangeBack', M['brickJ'], -12.4, 12.4, 41.4, OY, -0.3, ZS)
block('northRangeBack', M['brickJ'], -6.4, 6.4, -OY, -36.4, -0.3, ZN)
for z, nm in ((6.6, 'Mid'), (ZS - 0.7, 'Top')):           # the tile bands across the courtyard's faces
    for s in (-1, 1):
        block(f'band{nm}S{s}', M['tileJ'], *sorted((s * 13.0, s * (CX - 0.15))), CY - 0.15, CY, z, z + 0.6)
        for t in (-1, 1):
            block(f'band{nm}{s}{t}', M['tileJ'], *sorted((s * CX, s * (CX - 0.15))), *sorted((t * 9.5, t * (CY - 0.15))), z, z + 0.6)
for s in (-1, 1):
    block(f'bandTopN{s}', M['tileJ'], *sorted((s * 7.0, s * (CX - 0.15))), -CY, -CY + 0.15, ZN - 0.7, ZN - 0.1)


def arcade(face, along, fixed, a0, a1, storeys, gaps):
    """The tile-framed arches along a courtyard face: `face` its outward normal, bays every 5 metres."""
    n = int((a1 - a0) / 5.0)
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        if any(g0 < a < g1 for g0, g1 in gaps):
            continue
        x, y = (a, fixed) if along == 'x' else (fixed, a)
        c = P(x, y, 0) + Vector((face[0], face[1], 0)) * 0.02 * S
        ARCH.append((c.x, c.y, Z0 + 0.4 * S, 3.2 * S, (6.0 if storeys == 2 else 5.4) * S, face, 'pointed'))
        if storeys == 2:
            ARCH.append((c.x, c.y, Z0 + 7.5 * S, 3.0 * S, 4.4 * S, face, 'pointed'))


arcade((0, -1), 'x', CY, -CX, CX, 2, [(-14.0, 14.0)])
arcade((0, 1), 'x', -CY, -CX, CX, 1, [(-7.5, 7.5)])
arcade((1, 0), 'y', -CX, -CY, CY, 2, [(-10.0, 10.0)])
arcade((-1, 0), 'y', CX, -CY, CY, 2, [(-10.0, 10.0)])
iwan('southIwan', (0.0, CY - 1.5), (0, -1), 26.0, 30.0, 12.0, 12.0, 13.0, minarets=True, portal_back=-2.6)
iwan('northIwan', (0.0, -CY + 1.5), (0, 1), 13.0, 10.0, 6.5, 4.4, 8.0)
iwan('westIwan', (-CX + 1.5, 0.0), (1, 0), 19.0, 21.0, 9.5, 9.0, 10.0)
iwan('eastIwan', (CX - 1.5, 0.0), (-1, 0), 19.0, 21.0, 9.5, 9.0, 10.0)
DOMES = bmesh.new()


def dome_field(x0, x1, y0, y1, z, skip):
    nx_, ny_ = int((x1 - x0) / 5.0), int((y1 - y0) / 5.0)
    for i in range(nx_):
        for j in range(ny_):
            x, y = x0 + (x1 - x0) * (i + 0.5) / nx_, y0 + (y1 - y0) * (j + 0.5) / ny_
            if any(a <= x <= b and c <= y <= d for a, b, c, d in skip):
                continue
            add_dome(DOMES, P(x, y, z), 1.9 * S, 1.3 * S)


dome_field(-OX + 1.0, OX - 1.0, CY + 1.0, OY - 1.0, ZS, [(-15.0, 15.0, CY, OY)])
dome_field(-OX + 1.0, OX - 1.0, -OY + 1.0, -CY - 1.0, ZN, [(-8.0, 8.0, -OY, -CY)])
dome_field(-OX + 1.0, -CX - 1.0, -CY, CY, ZS, [(-OX, -CX, -11.0, 11.0)])
dome_field(CX + 1.0, OX - 1.0, -CY, CY, ZS + 0.02, [(CX, OX, -11.0, 11.0)])
finish('hallDomes', DOMES, M['brickJ'], smooth_sides=False)
OUT = []                                                # small windows in the outer walls
for k in range(9):
    x = -40.0 + k * 10.0
    if abs(x) < 6.0:
        continue
    c = P(x, -OY - 0.02, 0)
    OUT.append((c.x, c.y, Z0 + 1.5 * S, 1.4 * S, 3.0 * S, (0, -1), 'pointed'))
for k in range(6):
    y = -36.0 + k * 14.4
    for s in (-1, 1):
        c = P(s * (OX + 0.02), y, 0)
        OUT.append((c.x, c.y, Z0 + 3.0 * S, 1.4 * S, 3.4 * S, (s, 0), 'pointed'))
c = P(0.0, -OY - 0.62, 0)
OUT.append((c.x, c.y, Z0 + 0.0, 3.6 * S, 5.4 * S, (0, -1), 'pointed'))
glazed('outerWindows', OUT, M['brickJ'], glass=M['recessJ'], depth=0.3 * S, bars=False)
prism_on('northEntrance', M['tileJ'], u_outline(9.0, 9.0, 4.6, 4.0), (0.0, -OY), (0, -1), -0.3, 0.6)

# ------------------------------------------------------------------ the dome of Nizam al-Mulk behind the south iwan
DY = 52.0
block('domeChamber', M['brickJ'], -10.0, 10.0, DY - 10.0, DY + 10.0, -0.3, 19.0)
block('domeChamberCornice', M['tileJ'], -10.3, 10.3, DY - 10.3, DY + 10.3, 18.4, 19.15)
C8 = math.cos(math.pi / 8)
c = P(0.0, DY, 19.0)
lathe('domeOctagon', M['brickJ'], [(9.4 / C8 * S, 0.0), (9.4 / C8 * S, 3.4 * S), (8.9 / C8 * S, 4.0 * S)], (0.0, 0.0, c.z), segs=8,
      matrix=Matrix.Translation((c.x, c.y, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
cylinder('domeDrum', M['brickJ'], 8.6 * S, 2.4 * S, P(0.0, DY, 22.9), segs=48)
lathe('nizamDome', M['domeBrick'], [(r * S, z * S) for r, z in ((8.6, 0.0), (8.6, 1.4), (8.1, 4.2), (6.8, 7.4), (4.6, 10.2), (2.2, 12.2), (0.6, 13.0), (0.0, 13.1))], P(0.0, DY, 25.2), segs=64, smooth=True)
lathe('domeFinial', M['tileJ'], [(0.6 * S, 0.0), (0.6 * S, 0.8 * S), (0.3 * S, 1.6 * S), (0.0, 2.6 * S)], P(0.0, DY, 38.2), segs=12)
WIN2 = []
for k in range(8):
    a = 2 * math.pi * k / 8 + math.pi / 8
    p = P(8.62 * math.cos(a), DY + 8.62 * math.sin(a), 0)
    WIN2.append((p.x, p.y, Z0 + 23.3 * S, 1.2 * S, 1.8 * S, (math.cos(a), math.sin(a)), 'pointed'))
glazed('drumWindows', WIN2, M['brickJ'], glass=M['recessJ'], depth=0.25 * S, bars=False)
glazed('arches', ARCH, M['tileJ'], glass=M['recessJ'], depth=0.4 * S, bars=False)

# ------------------------------------------------------------------ the old town round it: flat roofs, courtyards, little domes, trees; people
TOWN = bmesh.new()
TOWN_DOMES = bmesh.new()
for k in range(900):
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    w, d = rng.uniform(7.0, 13.0), rng.uniform(7.0, 13.0)
    if max(math.hypot(x + sx * w / 2, y + sy * d / 2 + Y0) for sx in (-1, 1) for sy in (-1, 1)) > RC - 2.5:
        continue
    if (-OX - 4.0 - w / 2 < x < OX + 4.0 + w / 2 and -OY - 4.0 - d / 2 < y < OY + 4.0 + d / 2) or (abs(x) < 15.0 + w / 2 and 36.0 < y < 64.0 + d / 2) or (abs(x) < 6.0 + w / 2 and y < -OY):
        continue
    if rng.random() > 0.55:
        continue
    h = rng.uniform(4.5, 8.0)
    bmesh.ops.create_cube(TOWN, size=1.0, matrix=Matrix.Translation(P(x, y, h / 2 - 0.2)) @ Matrix.Diagonal((w * S, d * S, (h + 0.4) * S, 1)))
    if rng.random() < 0.3:
        add_dome(TOWN_DOMES, P(x + rng.uniform(-1.0, 1.0), y + rng.uniform(-1.0, 1.0), h), 2.2 * S, 1.6 * S)
finish('town', TOWN, HOUSE[0], smooth_sides=False)
finish('townDomes', TOWN_DOMES, M['brickJ'], smooth_sides=False)
for k in range(40):
    a = rng.uniform(0, 2 * math.pi)
    rr = rng.uniform(52.0, RC - 6.0)
    x, y = rr * math.cos(a), rr * math.sin(a) - Y0
    if -OX - 3.0 < x < OX + 3.0 and -OY - 3.0 < y < OY + 3.0 or (abs(x) < 13.0 and y > 36.0):
        continue
    c = P(x, y, 0)
    tree(f'tree{k}', c.x, c.y, h=0.11, r=0.04, z=Z0)
for k in range(26):
    zone = rng.random()
    if zone < 0.7:
        x, y = rng.uniform(-26.0, 26.0), rng.uniform(-26.0, 26.0)
        if abs(x) < 10.5 and abs(y) < 7.0:
            continue
    else:
        x, y = rng.uniform(-6.0, 6.0), rng.uniform(-54.0, -44.0)
    c = P(x, y, 0.1)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.8)

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('jameh-isfahan')
