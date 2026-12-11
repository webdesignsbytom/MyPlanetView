# The Jameh Mosque of Yazd in the high-quality look (hq.py), laid out in metres (the mosque drawn
# shorter than it is, the town packed close round it): the great entrance portal faced in blue and
# turquoise tiles, framed by calligraphy, its deep pointed vault with a muqarnas hood, and on top
# of it the two slender tiled minarets, the tallest in Iran; behind it the courtyard with its tiled
# arcades and pool, the main iwan, and the dome chamber with its turquoise tiled dome on a drum;
# round it the old town of mud brick: flat roofs with parapets, little mud domes and the tall
# windcatchers with their slatted tops; a few trees and people.
# Run: blender -b --factory-startup -P yazd.py -- yazd-1024.png 1024 yazd.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1365)
M['brickJ'] = cavity(material('yazdBrick', '#d3ae7d', 0.88, vary='#c6a170', vary_scale=40, bump=0.18, bump_scale=300), 0.02, 0.45)
M['tileJ'] = mosaic('yazdTile', [(6, '#21509e'), (4, '#2aa3c2'), (1, '#f0e4c4'), (1, '#e2b23e'), (3, '#16306e')], scale=120, mortar='#1d3f7a', rough=0.35)
M['vaultJ'] = mosaic('yazdVault', [(4, '#2aa3c2'), (3, '#21509e'), (2, '#e2b23e'), (2, '#f0e4c4'), (1, '#16306e')], scale=150, mortar='#21509e', rough=0.4)
M['callig'] = mosaic('yazdCalligraphy', [(7, '#122760'), (2, '#f4ecd4')], scale=300, mortar='#122760', rough=0.35)
M['minaretJ'] = banded(mosaic('yazdMinaret', [(4, '#2aa3c2'), (4, '#21509e'), (2, '#d3ae7d'), (1, '#f0e4c4')], scale=120, mortar='#1d3f7a', rough=0.35), 'Z', 70.0, 0.3)
M['domeY'] = banded(mosaic('yazdDome', [(7, '#2fb0c2'), (3, '#1f5aa6'), (1, '#f0e4c4'), (1, '#16306e')], scale=140, mortar='#2aa3c2', rough=0.3), 'Z', 40.0, 0.25)
M['recessJ'] = material('yazdRecess', '#233a5c', 0.6, vary='#1d3150', vary_scale=20)
M['courtJ'] = masonry('yazdCourt', '#e0d2b2', '#b8a886', scale=90, rough=0.85, vary='#d6c7a5')
M['poolJ'] = material('yazdPool', '#3f9cb8', 0.05, vary='#4aa8c2', vary_scale=6, coat=0.8)
M['dust'] = material('yazdDust', '#cdb085', 0.95, vary='#c1a377', vary_scale=10, bump=0.2, bump_scale=500)
M['mudDoor'] = material('yazdDoor', '#5a3b22', 0.6, vary='#4a3019', vary_scale=40)
MUD = [cavity(material(f'yazdMud{k}', c, 0.92, vary=v, vary_scale=18, bump=0.25, bump_scale=260), 0.02, 0.5) for k, (c, v) in enumerate((
    ('#cfab7b', '#c29e6e'), ('#c8a271', '#bb9564'), ('#d6b688', '#caa97b'), ('#c19a6a', '#b48d5e')))]
bpy.data.objects['turf'].data.materials[0] = M['dust']

S = 0.024               # metres to the tile's units
Y0 = -6.0               # the mosque's middle, metres in front of the tile's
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


def turned(c, nrm, size):
    return Matrix.Translation(c) @ Matrix.Rotation(math.atan2(nrm.y, nrm.x), 4, 'Z'), size


def iwan(name, F, facing, W, H, w, hs, depth, portal_back=-0.2):
    """An iwan: the deep pointed vault, its portal (pishtaq) framed in calligraphy, the muqarnas hood
    at its back and the door below it; F the portal's face, `facing` out of it."""
    nrm = Vector((facing[0], facing[1], 0.0))
    tan = Vector((-nrm.y, nrm.x, 0.0))
    Hb = min(H - 1.0, hs + 0.742 * w + 3.0)              # the vault's mass behind, lower than its portal
    prism_on(name + 'Vault', M['brickJ'], u_outline(W - 1.0, Hb, w, hs), F, facing, -depth, 0.0)
    prism_on(name + 'Lining', M['vaultJ'], u_outline(w + 0.4, hs + 0.742 * w + 0.3, w - 0.2, hs - 0.05), F, facing, -depth + 0.05, 0.3)
    prism_on(name + 'Portal', M['tileJ'], u_outline(W, H, w + 1.6, hs + 0.4), F, facing, portal_back, 0.9)
    f = P(F[0], F[1], 0) - nrm * (depth / 2 - 0.45) * S
    box_m(name + 'Floor', M['courtJ'], *turned(Vector((f.x, f.y, Z0 - 0.09 * S)), nrm, ((depth + 0.9) * S, (w + 1.8) * S, 0.42 * S)))
    b = P(F[0], F[1], 0) - nrm * (depth - 0.2) * S
    apex = hs + 0.742 * w
    box_m(name + 'Back', M['tileJ'], *turned(Vector((b.x, b.y, Z0 + apex / 2 * S)), nrm, (0.6 * S, (w + 0.4) * S, (apex + 0.2) * S)))
    d = P(F[0], F[1], 0) - nrm * (depth - 0.55) * S
    ARCH.append((d.x, d.y, Z0, w * 0.42 * S, hs * 0.85 * S, (nrm.x, nrm.y), 'pointed'))
    for k in range(3):                                  # the niches either side of the door
        for s in (-1, 1):
            e = d + tan * s * w * 0.32 * S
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
        box_m(f'{name}Band{s}', M['callig'], *turned(Vector((p.x, p.y, Z0 + (H - 1.0) / 2 * S)), nrm, (0.2 * S, 1.6 * S, (H - 1.4) * S)))
        p = P(F[0], F[1], 0) + (tan * s * (w / 2 + 1.25) + nrm * 0.95) * S
        box_m(f'{name}Inner{s}', M['callig'], *turned(Vector((p.x, p.y, Z0 + (hs + 0.2) / 2 * S)), nrm, (0.2 * S, 0.6 * S, (hs + 0.2) * S)))
    p = P(F[0], F[1], 0) + nrm * 0.95 * S
    box_m(name + 'BandTop', M['callig'], *turned(Vector((p.x, p.y, Z0 + (H - 1.6) * S)), nrm, (0.2 * S, (W - 0.8) * S, 1.6 * S)))
    p = P(F[0], F[1], 0) - nrm * (depth / 2 - 0.45) * S
    box_m(name + 'Roof', M['brickJ'], *turned(Vector((p.x, p.y, Z0 + Hb * S)), nrm, ((depth - 0.2) * S, (W - 0.6) * S, 1.0 * S)))
    p = P(F[0], F[1], 0) + nrm * (portal_back + 0.9) / 2 * S
    box_m(name + 'Cornice', M['tileJ'], *turned(Vector((p.x, p.y, Z0 + (H + 0.25) * S)), nrm, ((1.4 - portal_back) * S, (W + 0.4) * S, 0.5 * S)))
    return nrm, tan


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the mosque: ranges round the courtyard, its pool and arcades
OX, OY0, OY1 = 26.0, -28.0, 40.0                        # the outer walls
CX, CY0, CY1 = 17.0, -18.0, 12.0                        # the courtyard
ZR = 11.0                                               # the ranges' roofs
block('court', M['courtJ'], -CX, CX, CY0, CY1, -0.3, 0.1)
cylinder('pool', M['poolJ'], 3.0 / math.cos(math.pi / 8) * S, 0.42 * S, P(0.0, -3.0, 0.0), segs=8)
annulus('poolRim', M['courtJ'], 3.7 / math.cos(math.pi / 8) * S, 2.95 / math.cos(math.pi / 8) * S, Z0, Z0 + 0.75 * S, segs=8, center=(0.0, (-3.0 + Y0) * S))
for s in (-1, 1):
    block(f'sideRange{s}', M['brickJ'], *sorted((s * CX, s * OX)), CY0, CY1, -0.3, ZR)
    block(f'frontRange{s}', M['brickJ'], *sorted((s * 7.6, s * OX)), OY0 + 0.4, CY0, -0.3, ZR)
    block(f'backRange{s}', M['brickJ'], *sorted((s * 11.0, s * OX)), CY1, OY1, -0.3, ZR + 0.02 * s)
    block(f'frontBand{s}', M['tileJ'], *sorted((s * 7.6, s * (OX + 0.15))), OY0 + 0.25, OY0 + 0.6, ZR - 1.0, ZR - 0.3)
block('frontRangeMid', M['brickJ'], -7.6, 7.6, OY0 + 9.0, CY0, -0.3, ZR - 0.01)


def arcade(face, along, fixed, a0, a1, gaps):
    """The tile-framed arches along a courtyard face: `face` its outward normal, bays every 5 metres."""
    n = int((a1 - a0) / 5.0)
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        if any(g0 < a < g1 for g0, g1 in gaps):
            continue
        x, y = (a, fixed) if along == 'x' else (fixed, a)
        c = P(x, y, 0) + Vector((face[0], face[1], 0)) * 0.02 * S
        ARCH.append((c.x, c.y, Z0 + 0.4 * S, 3.2 * S, 6.4 * S, face, 'pointed'))


arcade((-1, 0), 'y', CX, CY0, CY1, [])
arcade((1, 0), 'y', -CX, CY0, CY1, [])
arcade((0, -1), 'x', CY1, -CX, CX, [(-12.0, 12.0)])
for s in (-1, 1):                                       # the tiled bands over the arcades
    block(f'arcadeBand{s}', M['tileJ'], *sorted((s * CX, s * (CX - 0.15))), CY0, CY1, 7.6, 8.3)
    block(f'arcadeBandBack{s}', M['tileJ'], *sorted((s * 12.0, s * CX)), CY1 - 0.15, CY1, 7.6, 8.3)

# ------------------------------------------------------------------ the entrance portal and its two minarets, the main iwan
PW, PH = 16.0, 30.0
nrm, tan = iwan('portal', (0.0, OY0), (0, -1), PW, PH, 7.0, 13.0, 8.0)
for s in (-1, 1):
    m = P(0.0, OY0, 0) + (tan * s * (PW / 2 - 1.7) + nrm * 0.35) * S
    lathe(f'minaretFoot{s}', M['tileJ'], [(1.75 * S, 0.0), (1.75 * S, 0.9 * S), (1.45 * S, 1.4 * S)], (m.x, m.y, Z0 + (PH + 0.4) * S), segs=24)
    cylinder(f'minaret{s}', M['minaretJ'], 1.45 * S, 22.0 * S, (m.x, m.y, Z0 + (PH + 1.4) * S), segs=24, r2=1.2 * S)
    lathe(f'minaretBalcony{s}', M['vaultJ'], [(1.2 * S, 0.0), (1.6 * S, 0.5 * S), (2.0 * S, 1.0 * S), (2.2 * S, 1.4 * S), (2.2 * S, 1.8 * S)], (m.x, m.y, Z0 + (PH + 23.2) * S), segs=24)
    annulus(f'minaretRail{s}', M['tileJ'], 2.2 * S, 2.0 * S, Z0 + (PH + 25.0) * S, Z0 + (PH + 25.7) * S, segs=24, center=(m.x, m.y))
    cylinder(f'minaretTop{s}', M['minaretJ'], 1.0 * S, 3.6 * S, (m.x, m.y, Z0 + (PH + 25.0) * S), segs=20)
    lathe(f'minaretCap{s}', M['tileJ'], [(1.2 * S, 0.0), (1.2 * S, 0.5 * S), (0.8 * S, 1.6 * S), (0.0, 2.8 * S)], (m.x, m.y, Z0 + (PH + 28.6) * S), segs=20, smooth=True)
    cylinder(f'minaretSpike{s}', M['brickJ'], 0.08 * S, 1.2 * S, (m.x, m.y, Z0 + (PH + 31.2) * S), segs=8)
iwan('mainIwan', (0.0, CY1 + 1.5), (0, -1), 22.0, 25.0, 10.0, 10.0, 10.0, portal_back=-1.0)

# ------------------------------------------------------------------ the dome chamber and its turquoise dome
DY = 31.0
block('domeChamber', M['brickJ'], -11.0, 11.0, DY - 9.5, DY + 9.0, -0.3, 18.0)
block('domeChamberCornice', M['tileJ'], -11.3, 11.3, DY - 9.8, DY + 9.3, 17.4, 18.15)
C8 = math.cos(math.pi / 8)
c = P(0.0, DY, 18.0)
lathe('domeOctagon', M['brickJ'], [(9.4 / C8 * S, 0.0), (9.4 / C8 * S, 3.0 * S), (8.9 / C8 * S, 3.6 * S)], (0.0, 0.0, c.z), segs=8,
      matrix=Matrix.Translation((c.x, c.y, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
cylinder('domeDrum', M['brickJ'], 8.6 * S, 3.2 * S, P(0.0, DY, 21.5), segs=48)
cylinder('domeDrumBand', M['callig'], 8.66 * S, 0.9 * S, P(0.0, DY, 23.6), segs=48)
lathe('yazdDome', M['domeY'], [(r * S, z * S) for r, z in ((8.6, 0.0), (8.6, 1.2), (8.2, 4.0), (7.0, 7.2), (5.0, 10.0), (2.7, 12.2), (0.9, 13.4), (0.0, 13.7))], P(0.0, DY, 24.6), segs=64, smooth=True)
lathe('domeFinial', M['brickJ'], [(0.6 * S, 0.0), (0.6 * S, 0.8 * S), (0.3 * S, 1.6 * S), (0.0, 2.8 * S)], P(0.0, DY, 38.2), segs=12)
WIN2 = []
for k in range(8):
    a = 2 * math.pi * k / 8 + math.pi / 8
    p = P(8.62 * math.cos(a), DY + 8.62 * math.sin(a), 0)
    WIN2.append((p.x, p.y, Z0 + 21.7 * S, 1.2 * S, 1.7 * S, (math.cos(a), math.sin(a)), 'pointed'))
glazed('drumWindows', WIN2, M['brickJ'], glass=M['recessJ'], depth=0.25 * S, bars=False)

# ------------------------------------------------------------------ the little domes over the prayer halls, the outer walls' windows
DOMES = bmesh.new()


def dome_field(x0, x1, y0, y1, z, skip):
    nx_, ny_ = int((x1 - x0) / 5.0), int((y1 - y0) / 5.0)
    for i in range(nx_):
        for j in range(ny_):
            x, y = x0 + (x1 - x0) * (i + 0.5) / nx_, y0 + (y1 - y0) * (j + 0.5) / ny_
            if any(a <= x <= b and c <= y <= d for a, b, c, d in skip):
                continue
            add_dome(DOMES, P(x, y, z), 1.9 * S, 1.3 * S)


for s in (-1, 1):
    dome_field(*sorted((s * (CX + 1.0), s * (OX - 1.0))), CY0, CY1, ZR + 0.02 * s, [])
    dome_field(*sorted((s * 12.0, s * (OX - 1.0))), CY1 + 1.0, OY1 - 1.0, ZR + 0.02 * s, [])
    dome_field(*sorted((s * 8.6, s * (OX - 1.0))), OY0 + 1.0, CY0 - 1.0, ZR, [])
finish('hallDomes', DOMES, M['brickJ'], smooth_sides=False)
OUT = []
for x in (-22.0, -16.0, -10.5, 10.5, 16.0, 22.0):
    c = P(x, OY0 + 0.38, 0)
    OUT.append((c.x, c.y, Z0 + 3.0 * S, 1.4 * S, 3.2 * S, (0, -1), 'pointed'))
for k in range(9):
    y = OY0 + 4.0 + k * 7.2
    for s in (-1, 1):
        c = P(s * (OX + 0.02), y, 0)
        OUT.append((c.x, c.y, Z0 + 3.0 * S, 1.4 * S, 3.2 * S, (s, 0), 'pointed'))
glazed('outerWindows', OUT, M['brickJ'], glass=M['recessJ'], depth=0.3 * S, bars=False)
glazed('arches', ARCH, M['tileJ'], glass=M['recessJ'], depth=0.4 * S, bars=False)

# ------------------------------------------------------------------ the square before the portal
SQ = (-13.0, 13.0, OY0 - 13.0, OY0)
block('square', M['courtJ'], SQ[0], SQ[1], SQ[2], SQ[3] - 0.9, -0.3, 0.06)

# ------------------------------------------------------------------ the old town: mud-brick houses, parapets, mud domes, windcatchers
TOWN = [bmesh.new() for _ in MUD]
TDOMES = bmesh.new()
WIND = bmesh.new()
SLOTS, DOORS = [], []


def free(x0, x1, y0, y1):
    if max(math.hypot(xx, yy + Y0) for xx in (x0, x1) for yy in (y0, y1)) > RC - 2.5:
        return False
    if x1 > -OX - 3.0 and x0 < OX + 3.0 and y1 > OY0 - 3.0 and y0 < OY1 + 3.0:
        return False
    if x1 > SQ[0] - 1.0 and x0 < SQ[1] + 1.0 and y1 > SQ[2] - 1.0 and y0 < SQ[3]:
        return False
    return True


def windcatcher(x, y, z0, h, w, d):
    """A badgir: a tall mud tower on a roof, its top cut into slots that catch the wind, a cap over."""
    bmesh.ops.create_cube(WIND, size=1.0, matrix=Matrix.Translation(P(x, y, z0 + h / 2 - 0.3)) @ Matrix.Diagonal((w * S, d * S, (h + 0.6) * S, 1)))
    bmesh.ops.create_cube(WIND, size=1.0, matrix=Matrix.Translation(P(x, y, z0 + h + 0.25)) @ Matrix.Diagonal(((w + 0.6) * S, (d + 0.6) * S, 0.5 * S, 1)))
    bmesh.ops.create_cube(WIND, size=1.0, matrix=Matrix.Translation(P(x, y, z0 + h - 4.6)) @ Matrix.Diagonal(((w + 0.3) * S, (d + 0.3) * S, 0.35 * S, 1)))
    sh = min(3.8, h * 0.4)
    n = max(3, int(w / 0.8))
    for k in range(n):
        c = P(x - w / 2 + w * (k + 0.5) / n, y - d / 2 - 0.02, 0)
        SLOTS.append((c.x, c.y, Z0 + (z0 + h - 0.3 - sh) * S, w / n * 0.55 * S, sh * S, (0, -1), 'rect'))
    n = max(2, int(d / 0.8))
    for k in range(n):
        c = P(x - w / 2 - 0.02, y - d / 2 + d * (k + 0.5) / n, 0)
        SLOTS.append((c.x, c.y, Z0 + (z0 + h - 0.3 - sh) * S, d / n * 0.55 * S, sh * S, (-1, 0), 'rect'))


CELL = 9.8
HOUSES = []
for i in range(-8, 9):
    for j in range(-8, 9):
        cx, cy = i * CELL + rng.uniform(-0.4, 0.4), j * CELL + rng.uniform(-0.4, 0.4)
        w, d = rng.uniform(7.2, 8.9), rng.uniform(7.2, 8.9)
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
        if not free(x0, x1, y0, y1):
            continue
        h = rng.uniform(4.5, 8.0)
        HOUSES.append((x0, x1, y0, y1, h))
        bm = TOWN[rng.randrange(len(TOWN))]
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(cx, cy, h / 2 - 0.2)) @ Matrix.Diagonal((w * S, d * S, (h + 0.4) * S, 1)))
        for (ax, bx, ay, by) in ((x0, x1, y0, y0 + 0.35), (x0, x1, y1 - 0.35, y1), (x0, x0 + 0.35, y0, y1), (x1 - 0.35, x1, y0, y1)):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((ax + bx) / 2, (ay + by) / 2, h + 0.4)) @ Matrix.Diagonal(((bx - ax) * S, (by - ay) * S, 0.8 * S, 1)))
        if rng.random() < 0.55:                         # a door on the lane
            c = P(cx + rng.uniform(-w / 4, w / 4), y0 - 0.02, 0)
            DOORS.append((c.x, c.y, Z0, 1.2 * S, 2.3 * S, (0, -1), 'rect'))
        r = rng.random()
        if r < 0.3:
            add_dome(TDOMES, P(cx + rng.uniform(-1.0, 1.0), cy + rng.uniform(-1.0, 1.0), h), min(w, d) * 0.3 * S, min(w, d) * 0.22 * S, segs=16)
        elif r < 0.68:
            ww, dd = rng.choice(((3.0, 2.0), (2.4, 2.4), (3.4, 2.2)))
            windcatcher(rng.uniform(x0 + ww / 2 + 0.5, x1 - ww / 2 - 0.5), rng.uniform(y0 + dd / 2 + 0.5, y1 - dd / 2 - 0.5), h, rng.uniform(6.0, 9.5), ww, dd)
# two tall windcatchers on the mosque's own roof, as the town's have
for s in (-1, 1):
    windcatcher(s * 21.5, OY1 - 4.0, ZR, 12.0, 3.4, 2.4)
for k, bm in enumerate(TOWN):
    finish(f'town{k}', bm, MUD[k], smooth_sides=False)
finish('townDomes', TDOMES, MUD[1], smooth_sides=False)
finish('windcatchers', WIND, MUD[2], smooth_sides=False)
glazed('windSlots', SLOTS, MUD[2], glass=M['recessJ'], depth=0.25 * S, bars=False)
glazed('townDoors', DOORS, MUD[0], glass=M['mudDoor'], depth=0.2 * S, bars=False)

# ------------------------------------------------------------------ a few trees in the lanes and in the courtyard; people
for k in range(34):
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if not free(x - 2.0, x + 2.0, y - 2.0, y + 2.0) or any(a - 1.5 < x < b + 1.5 and c - 1.5 < y < d + 1.5 for a, b, c, d, _ in HOUSES):
        continue
    c = P(x, y, 0)
    if rng.random() < 0.4:
        cypress(f'cyp{k}', c.x, c.y, h=rng.uniform(7.0, 10.0) * S, r=1.2 * S, z=Z0)
    else:
        tree(f'tree{k}', c.x, c.y, h=rng.uniform(5.0, 7.0) * S, r=rng.uniform(2.0, 2.8) * S, z=Z0)
for k, (x, y) in enumerate(((-11.0, -12.0), (11.0, -12.0), (-11.0, 7.0), (11.0, 7.0))):
    c = P(x, y, 0.1)
    tree(f'courtTree{k}', c.x, c.y, h=5.5 * S, r=2.0 * S, z=c.z)
for k in range(24):
    if k < 12:
        x, y = rng.uniform(-14.0, 14.0), rng.uniform(CY0 + 1.0, CY1 - 1.0)
        if math.hypot(x, y + 3.0) < 4.5:
            continue
    else:
        x, y = rng.uniform(SQ[0] + 1.0, SQ[1] - 1.0), rng.uniform(SQ[2] + 1.0, SQ[3] - 2.0)
    c = P(x, y, 0.1)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.85)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('yazd')
