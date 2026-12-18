# The Jesuit Mission of La Santísima Trinidad de Paraná in the high-quality look (hq.py, parts.py), laid out in
# metres: the reduction in Paraguay's south, built by the Jesuits and the Guaraní from 1706. The roofless church
# of red sandstone: its front with three arched doorways in their carved surrounds, pilasters and niches, the
# gable broken off; its long side walls with their arched windows the sky shows through, pilasters between; the
# stumps of the pillars down its nave; the famous frieze of musician angels along the presbytery walls; the back
# wall and the sacristy beside it; the square stone bell tower standing apart with its open belfry and bell; the
# arcades of stone pillars left of the Guaraní houses round the plaza, their low broken walls; the lawn, the red
# earth path, trees and people. The church is drawn much shorter than it is, and the plaza much smaller.
# Run: blender -b --factory-startup -P trinidad-mission.py -- trinidad-mission-1024.png 1024 trinidad-mission.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(top='grass')
rng = random.Random(1706)
PL = Plan(0.046, origin=(-2.0, 3.0))
S = PL.S
M['trStone'] = cavity(ashlar('trStone', '#a65d40', '#91503a', '#97573b', 0.9, 0.45, S, rough=0.9), 0.04, 0.35)
M['trTrim'] = cavity(material('trTrim', '#b96f4f', 0.85, vary='#a86246', vary_scale=10, bump=0.3, bump_scale=200), 0.03, 0.4)
M['trCarve'] = cavity(material('trCarve', '#c07a58', 0.8, vary='#ad6a4b', vary_scale=6, bump=0.5, bump_scale=300), 0.02, 0.3)
M['trEarth'] = material('trEarth', '#b26a45', 0.95, vary='#a05f3e', vary_scale=60, bump=0.3, bump_scale=500)
M['trBronze'] = material('trBronze', '#6b4f2e', 0.4, metallic=0.7)
M['trLeaf'] = material('trLeaf', '#3f7a34', 0.85, vary='#336b2c', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def wall(role, x, y, nx, ny, L, zs, top, wins, t):
    """A stretch of wall `t` thick along its line from (x, y), its face to (nx, ny), from zs up to the
    `top` line of (u, z) points; each of `wins` (u, w, h, shape, sill) an opening rising from zs, open to the sky."""
    pts = [(-L / 2, zs)] + top + [(L / 2, zs)]
    for u, w, h, shape, sill in sorted(wins, reverse=True):
        ol = window_outline(w, h, shape)
        pts += [(u + a, zs + b) for a, b in ol[1:] + ol[:1]]
    K.relief(role, x, y, nx, ny, -t / 2, t / 2, pts)
    for u, w, h, shape, sill in wins:
        if sill:
            K.relief('trim', x, y, nx, ny, t / 2 - 0.05, t / 2 + 0.16, [(u - w / 2 - 0.16, zs - 0.16), (u + w / 2 + 0.16, zs - 0.16),
                                                                       (u + w / 2 + 0.16, zs + 0.05), (u - w / 2 - 0.16, zs + 0.05)])


def broken(L, z, dips):
    """A wall's top from end to end at z, broken down in places by up to `dips` metres."""
    n = max(2, int(L / 1.3))
    return [(-L / 2 + L * k / n, z - (rng.uniform(0.0, dips) if 0 < k < n and rng.random() < 0.55 else 0.0)) for k in range(n + 1)]


def surround(x, y, nx, ny, u, z, w, h, out=0.3, band=0.5):
    """A carved surround round an arched opening at u along a wall."""
    pts = [(a + u, b + z) for a, b in Kit.arch_band(w + 2 * band, h + band, w, h, 'round')]
    K.relief('carve', x, y, nx, ny, -0.1, out, pts)
    K.relief('carve', x, y, nx, ny, -0.1, out + 0.08, [(u - w / 2 - band - 0.12, z - 0.2), (u + w / 2 + band + 0.12, z - 0.2), (u + w / 2 + band + 0.12, z + 0.2),
                                                      (u - w / 2 - band - 0.12, z + 0.2)])


# ------------------------------------------------------------------ the red earth path, the church's nave floor
slab('path', M['trEarth'], [PL.xy(x, y) for x, y in ((-2.2, -11.0), (2.2, -11.0), (3.4, -40.0), (-3.4, -40.0))], G - 0.002, G + 0.0011, margin=0.006)

# ------------------------------------------------------------------ the church: side walls with their windows, pilasters
CX0, CX1, CY0, CY1, T = -7.0, 7.0, -10.0, 24.0, 1.2
LS = CY1 - CY0
BAYS = [-LS / 2 + LS * (k + 0.5) / 7 for k in range(7)]
for nx, xc in ((-1.0, CX0 + T / 2), (1.0, CX1 - T / 2)):
    yc = (CY0 + CY1) / 2
    K.relief('stone', xc, yc, nx, 0.0, -T / 2, T / 2, [(-LS / 2, -0.2), (LS / 2, -0.2), (LS / 2, 1.52), (-LS / 2, 1.52)])
    wall('stone', xc, yc, nx, 0.0, LS, 1.5, broken(LS, 10.6, 2.6), [(u, 1.7, 3.4, 'round', True) for u in BAYS], T)
    ex = xc + nx * T / 2
    for k in range(8):                                                                             # the pilasters between the windows
        u = -LS / 2 + 0.5 + (LS - 1.0) * k / 7
        top = 7.6 + rng.uniform(-0.6, 0.6)
        K.relief('trim', ex, yc, nx, 0.0, -0.1, 0.35, [(u - 0.45, -0.2), (u + 0.45, -0.2), (u + 0.45, top), (u - 0.45, top)])
        K.relief('trim', ex, yc, nx, 0.0, -0.1, 0.5, [(u - 0.6, -0.2), (u + 0.6, -0.2), (u + 0.6, 0.6), (u - 0.6, 0.6)])
    ix = xc - nx * T / 2                                                                           # the angels' frieze inside the presbytery
    for v0 in (14.6,):
        K.relief('carve', ix, yc, -nx, 0.0, -0.05, 0.14, [(v0 - yc, 6.6), (CY1 - T - yc, 6.6), (CY1 - T - yc, 7.7), (v0 - yc, 7.7)])
        for j in range(12):
            u = v0 - yc + 0.4 + (CY1 - T - v0 - 0.8) * j / 11
            K.relief('carve', ix, yc, -nx, 0.0, 0.1, 0.32, [(u - 0.18, 6.75), (u + 0.18, 6.75), (u + 0.22, 7.2), (u + 0.1, 7.55), (u - 0.1, 7.55), (u - 0.22, 7.2)])
        K.relief('trim', ix, yc, -nx, 0.0, -0.05, 0.28, [(v0 - yc, 7.7), (CY1 - T - yc, 7.7), (CY1 - T - yc, 8.0), (v0 - yc, 8.0)])

# ------------------------------------------------------------------ the front: three doorways in carved surrounds, niches, a broken gable
LF = CX1 - CX0 - 2 * T
FY = CY0 + T / 2
FRONT = [(-L, z) for L, z in ()]
top = [(-LF / 2, 12.2), (-4.2, 12.6), (-3.4, 13.4), (-1.4, 14.6), (-0.2, 13.0), (0.6, 12.1), (2.2, 12.9), (3.6, 11.4), (LF / 2, 11.0)]
wall('stone', 0.0, FY, 0.0, -1.0, LF, -0.2, top, [(0.0, 3.0, 5.4, 'round', False), (-3.9, 1.6, 3.8, 'round', False), (3.9, 1.6, 3.8, 'round', False)], T)
for u, w, h in ((0.0, 3.0, 5.4), (-3.9, 1.6, 3.8), (3.9, 1.6, 3.8)):
    surround(0.0, CY0, 0.0, -1.0, u, -0.2, w, h + 0.2, band=0.45 if w > 2 else 0.32)
for u in (-3.9, 3.9):                                                                              # the niches over the side doors
    K.opening('carve', u, CY0, 5.6, 1.3, 2.4, 0.0, -1.0, 'round', 0.3)
    K.opening('dark', u, CY0, 5.8, 0.8, 1.9, 0.0, -1.0, 'round', 0.42)
K.opening('carve', 0.0, CY0, 7.4, 1.6, 2.6, 0.0, -1.0, 'round', 0.3)
K.opening('dark', 0.0, CY0, 7.6, 1.0, 2.1, 0.0, -1.0, 'round', 0.42)
for u in (-LF / 2 - 0.2, -2.2, 2.2, LF / 2 + 0.2):                                                 # its pilasters and the cornice's broken stretch
    K.relief('trim', 0.0, CY0, 0.0, -1.0, -0.1, 0.4, [(u - 0.5, -0.2), (u + 0.5, -0.2), (u + 0.5, 10.4), (u - 0.5, 10.4)])
K.relief('trim', 0.0, CY0, 0.0, -1.0, -0.1, 0.55, [(-LF / 2 - 0.8, 10.4), (1.4, 10.4), (1.4, 10.95), (-LF / 2 - 0.8, 10.95)])

# ------------------------------------------------------------------ the back wall, the sacristy, the nave's pillar stumps
wall('stone', 0.0, CY1 - T / 2, 0.0, 1.0, LF, -0.2, broken(LF, 11.2, 1.8), [(0.0, 1.6, 3.2, 'round', False)], T)
SX0, SX1, SY0, SY1 = CX1, CX1 + 5.5, 15.0, CY1
K.relief('stone', SX1 - 0.45, (SY0 + SY1) / 2, 1.0, 0.0, -0.45, 0.45, [(u, z) for u, z in [(-(SY1 - SY0) / 2, -0.2), ((SY1 - SY0) / 2, -0.2)] + list(reversed(broken(SY1 - SY0, 6.0, 2.0)))])
K.relief('stone', (SX0 + SX1) / 2 + 0.0, SY1 - 0.45, 0.0, 1.0, -0.45, 0.45, [(-(SX1 - SX0 - 0.9) / 2, -0.2), ((SX1 - SX0 - 0.9) / 2, -0.2), ((SX1 - SX0 - 0.9) / 2, 5.6),
                                                                            (-(SX1 - SX0 - 0.9) / 2, 4.2)])
wall('stone', (SX0 + SX1 - 0.9) / 2, SY0 + 0.45, 0.0, -1.0, SX1 - SX0 - 0.9, -0.2, broken(SX1 - SX0 - 0.9, 5.0, 1.6), [(0.0, 1.2, 2.6, 'round', False)], 0.9)
for k in range(6):
    for x in (-2.8, 2.8):
        y = CY0 + 3.0 + k * 3.6
        K.box('trim', x - 0.55, y - 0.55, x + 0.55, y + 0.55, -0.2, 0.4)
        K.box('stone', x - 0.42, y - 0.42, x + 0.42, y + 0.42, 0.35, rng.uniform(0.9, 2.4))
