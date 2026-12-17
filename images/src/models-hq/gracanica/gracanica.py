# Gračanica Monastery in the high-quality look (hq.py, parts.py), laid out in metres: King Milutin's
# church of the Dormition of 1321, the masterpiece of Serbo-Byzantine building; its mass rising in tiers
# like a pyramid, the low aisles round it, then the cross's four arms ending in round-arched gables under
# their barrel vaults, then the four corner domes on their drums and the tall central dome over all;
# walls of stone courses banded with brick, brick arches framing blind arcades and windows; the
# three-sided apse at the east and the side chapels' little apses; the narthex at the west; roofs and
# domes of lead; the monastery's wall and gate, cypresses, lawns, the path and people.
# Run: blender -b --factory-startup -P gracanica.py -- gracanica-1024.png 1024 gracanica.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(438)
PL = Plan(0.062, origin=(2.0, -1.0))
S = PL.S
M['gcWall'] = cavity(striped('gcWall', ('#c9b48e', '#c9b48e', '#ad5b3c', '#c4ae88', '#c4ae88', '#ad5b3c'), 'Z', 1.0 / (1.2 * S), rough=0.85), 0.02, 0.45)
M['gcBrick'] = cavity(ashlar('gcBrick', '#b3613f', '#9c5236', '#aa5a3a', 0.22, 0.07, S), 0.02, 0.45)
M['gcRecess'] = material('gcRecess', '#8c5a40', 0.9)
M['gcLead'] = banded(material('gcLead', '#7c838b', 0.5, vary='#737a82', vary_scale=10, metallic=0.3), 'X', 1.0 / (0.55 * S), strength=0.3)
M['gcLeadY'] = banded(material('gcLeadY', '#7c838b', 0.5, vary='#737a82', vary_scale=10, metallic=0.3), 'Y', 1.0 / (0.55 * S), strength=0.3)
M['gcStone'] = masonry('gcStone', '#cbbfa7', '#a0957e', scale=60.0, vary='#bdb19a')
M['gcTiles'] = banded(material('gcTiles', '#a24a33', 0.7, vary='#924230', vary_scale=14), 'Z', 1.0 / (0.3 * S), strength=0.35)
M['gcPath'] = material('gcPath', '#d6ccb6', 0.95, vary='#c9bea6', vary_scale=60, bump=0.15, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arc(c, r, n=12):
    """A half circle about c, from c + r over to c - r, as (u, z) points."""
    return [(c + r * math.cos(math.pi * k / n), r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def barrel(along_x, a0, a1, c, w, h):
    """A cross arm under its barrel vault from a0 to a1 along x (or along y), w wide about c: its walls
    to h, the vault's curved roof of lead, and at each end the round-arched gable with its brick arch
    and window."""
    r = w / 2
    wall = [(c - r, -0.2), (c + r, -0.2)] + [(u, h + z) for u, z in arc(c, r)]
    shell = [(u, h + z) for u, z in arc(c, r + 0.35)] + [(u, h + z) for u, z in reversed(arc(c, r))]
    band = [(u, h - 1.0 + zz) for u, zz in Kit.arch_band(w + 0.3, r + 1.15, w - 0.5, r + 0.75, 'round')]
    if along_x:
        K.prism_x('wall', a0, a1, wall)
        K.prism_x('lead', a0 - 0.35, a1 + 0.35, shell)
        ends = ((a0, c, -1.0, 0.0), (a1, c, 1.0, 0.0))
    else:
        K.prism_y('wall', a0, a1, wall)
        K.prism_y('leadY', a0 - 0.35, a1 + 0.35, shell)
        ends = ((c, a0, 0.0, -1.0), (c, a1, 0.0, 1.0))
    for x, y, nx, ny in ends:
        K.relief('brick', x, y, nx, ny, -0.1, 0.18, band)
        K.opening('brick', x, y, h - 0.8, 1.3, 2.7, nx, ny, 'round', 0.3)
        K.opening('dark', x, y, h - 0.65, 0.8, 2.3, nx, ny, 'round', 0.4)


def niches(x0, y0, x1, y1, n, z, w, h, window=False):
    """Blind arcades along a wall from (x0, y0) to (x1, y1) (its normal to the right): n niches under
    brick arches, a little window in each when asked."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    for k in range(n):
        x, y = x0 + ux * length * (k + 0.5) / n, y0 + uy * length * (k + 0.5) / n
        K.opening('recess', x, y, z, w, h, nx, ny, 'round', 0.12)
        K.relief('brick', x, y, nx, ny, -0.1, 0.16, [(u, z + zz) for u, zz in Kit.arch_band(w + 0.4, h + 0.2, w, h, 'round')])
        if window:
            K.opening('dark', x, y, z + h * 0.35, 0.4, h * 0.45, nx, ny, 'round', 0.3)


def drum(cx, cy, r, z0, z1, rise, name):
    """An octagonal drum with tall arched windows under brick arches and colonnettes on its corners,
    under a lead dome and its cross."""
    pts = [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid('wall', pts, z0, z1)
    K.band('brick', pts, z1 - 0.4, z1, 0.22)
    rin = r * math.cos(math.pi / 8)
    for k in range(8):
        a = k * math.pi / 4
        c, s_ = math.cos(a), math.sin(a)
        wh = (z1 - z0) * 0.55
        K.relief('brick', cx + rin * c, cy + rin * s_, c, s_, -0.1, 0.16, [(u, z0 + 0.8 + zz) for u, zz in Kit.arch_band(r * 0.62, wh + 0.3, r * 0.45, wh, 'round')])
        K.opening('dark', cx + rin * c, cy + rin * s_, z0 + 0.8, r * 0.28, wh - 0.2, c, s_, 'round', 0.35)
        bx, by = pts[k]
        K.relief('brick', bx, by, (bx - cx) / r, (by - cy) / r, -0.3, 0.1, [(-0.18, z0), (0.18, z0), (0.18, z1 - 0.4), (-0.18, z1 - 0.4)])
    lathe(f'{name}Dome', M['gcLead'], [((r + 0.3) * S, 0.0)] + [((r + 0.3) * math.cos(t) * S, rise * math.sin(t) * S) for t in [k * math.pi / 20 for k in range(1, 11)]],
          PL.p(cx, cy, z1 - 0.1), segs=32, smooth=True)
    K.spire(cx, cy, z1 + rise - 0.2, 0.05, 1.4, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name=f'{name}Cross')


# ------------------------------------------------------------------ the aisles round the church, and the apses
CORE, AISLE = 6.95, 9.0
for x0, y0, x1, y1 in ((-AISLE, -AISLE, AISLE, -CORE), (-AISLE, CORE, AISLE, AISLE), (CORE, -CORE, AISLE, CORE)):
    K.box('wall', x0, y0, x1, y1, -0.2, 6.5)
K.plinth('brick', [(-AISLE, -AISLE), (AISLE, -AISLE), (AISLE, AISLE), (-AISLE, AISLE), (-AISLE, CORE), (-CORE, CORE), (-CORE, -CORE), (-AISLE, -CORE)], h=0.6, out=0.2)
for sy in (-1.0, 1.0):                                                                            # their lean-to roofs
    K.prism_x('lead', -AISLE - 0.5, AISLE + 0.5, [(sy * (AISLE + 0.6), 6.25), (sy * CORE, 8.6), (sy * CORE, 8.9), (sy * (AISLE + 0.6), 6.55)])
K.prism_y('leadY', -CORE, CORE, [(AISLE + 0.6, 6.25), (CORE, 8.6), (CORE, 8.9), (AISLE + 0.6, 6.55)])
niches(-AISLE + 0.3, -AISLE, AISLE - 0.3, -AISLE, 7, 0.9, 1.5, 3.6, window=True)
niches(-AISLE, AISLE - 0.3, -AISLE, CORE + 0.2, 1, 0.9, 1.3, 3.4, window=True)
niches(-AISLE, -CORE - 0.2, -AISLE, -AISLE + 0.3, 1, 0.9, 1.3, 3.4, window=True)
K.lombard([(-AISLE, -AISLE), (AISLE, -AISLE), (AISLE, AISLE), (-AISLE, AISLE), (-AISLE, CORE), (-CORE, CORE), (-CORE, -CORE), (-AISLE, -CORE)], 6.45,
          size=0.9, h=0.45, role='brick', course=True)
K.apse(-CORE, 0.0, 3.0, 9.2, 2.2, 180.0, wall='wall', roof='lead', trim='brick', sides=3, frieze=2, windows=(0.0,), window_w=0.5, window_h=2.2)
for sy in (-1.0, 1.0):
    K.apse(-AISLE, sy * 8.0, 0.95, 5.2, 1.0, 180.0, wall='wall', roof='lead', trim='brick', sides=3, windows=(0.0,), window_w=0.3, window_h=1.2, plinth=0.6)

# ------------------------------------------------------------------ the core, the cross's arms and the domes
K.box('wall', -CORE, -CORE, CORE, CORE, -0.2, 9.6)
K.lombard(rect(-CORE, -CORE, CORE, CORE), 9.55, size=0.9, h=0.45, role='brick', course=True)
barrel(True, -7.0, 7.0, 0.0, 6.0, 11.0)
barrel(False, -7.0, 7.0, 0.0, 6.0, 11.0)
for sx in (-1.0, 1.0):                                                                            # the corner domes
    for sy in (-1.0, 1.0):
        xa, xb = sorted((sx * 3.0, sx * CORE))
        ya, yb = sorted((sy * 3.0, sy * CORE))
        K.hip('leadY', xa, ya, xb, yb, 9.55, 1.2, over=0.3)
        cx, cy = sx * 4.8, sy * 4.8
        K.box('wall', cx - 1.7, cy - 1.7, cx + 1.7, cy + 1.7, 9.5, 12.2)
        K.cornice('brick', rect(cx - 1.7, cy - 1.7, cx + 1.7, cy + 1.7), 12.2, out=0.25, h=0.4)
        drum(cx, cy, 1.55, 12.0, 16.8, 1.7, f'corner{sx:+.0f}{sy:+.0f}')
K.box('wall', -3.3, -3.3, 3.3, 3.3, 13.0, 15.9)                                                  # the central dome
K.cornice('brick', rect(-3.3, -3.3, 3.3, 3.3), 15.9, out=0.35, h=0.5)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    K.relief('brick', 3.3 * nx, 3.3 * ny, nx, ny, -0.1, 0.16, [(u, 13.4 + zz) for u, zz in Kit.arch_band(4.4, 2.3, 3.8, 2.0, 'round')])
drum(0.0, 0.0, 2.9, 15.7, 22.6, 2.6, 'central')

# ------------------------------------------------------------------ the narthex
NX0, NX1 = AISLE, 14.5
K.box('wall', NX0, -CORE, NX1, CORE, -0.2, 9.0)
K.plinth('brick', rect(NX0, -CORE, NX1, CORE), h=0.6, out=0.2)
K.lombard(rect(NX0, -CORE, NX1, CORE), 8.95, size=0.9, h=0.45, role='brick', course=True)
barrel(False, -7.0, 7.0, (NX0 + NX1) / 2, NX1 - NX0, 9.0)
niches(NX0 + 0.3, -CORE, NX1 - 0.3, -CORE, 2, 0.9, 1.4, 3.6, window=True)
K.portal(NX1, 0.0, 0.0, 2.2, 3.8, 1.0, 0.0, orders=2, shape='round', frame='brick', inner='shade', step=0.3)

# ------------------------------------------------------------------ the monastery's wall and gate, the path, cypresses and people
WALL = [(2.0 + 21.0 * math.cos(math.pi / 8 + k * math.pi / 4), -1.0 + 21.0 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
INNER, OUTER = offset_outline(WALL, -0.4), offset_outline(WALL, 0.4)
CAP_IN, CAP_OUT = offset_outline(WALL, -0.55), offset_outline(WALL, 0.55)


def along(pts, k, t):
    (xa, ya), (xb, yb) = pts[k], pts[(k + 1) % 8]
    return (xa + (xb - xa) * t, ya + (yb - ya) * t)


def wall_piece(k, t0, t1, z0, z1, role, inner, outer):
    """A piece of the wall's ring along side k from t0 to t1 (anticlockwise, so its faces point out)."""
    K.solid(role, [along(inner, k, t0), along(outer, k, t0), along(outer, k, t1), along(inner, k, t1)], z0, z1)


for k in range(8):
    spans = ((0.0, 0.42), (0.58, 1.0)) if k == 5 else ((0.0, 1.0),)                              # the gateway in the front side
    for t0, t1 in spans:
        wall_piece(k, t0, t1, -0.2, 2.8, 'stone', INNER, OUTER)
        wall_piece(k, t0, t1, 2.8, 3.0, 'tiles', CAP_IN, CAP_OUT)
wall_piece(5, 0.4, 0.6, 2.8, 4.6, 'stone', offset_outline(WALL, -0.6), offset_outline(WALL, 0.6))   # the arch over the gateway
wall_piece(5, 0.38, 0.62, 4.6, 4.85, 'tiles', offset_outline(WALL, -0.8), offset_outline(WALL, 0.8))
GX, GY = (WALL[5][0] + WALL[6][0]) / 2, (WALL[5][1] + WALL[6][1]) / 2
slab('path', M['gcPath'], [PL.xy(x, y) for x, y in ((GX - 1.4, GY), (GX + 1.4, GY), (NX1 + 2.0, -2.0), (NX1 + 2.0, 2.0), (NX1 - 0.5, 2.0), (GX - 1.4, GY + 2.0))],
     G - 0.003, G, margin=0.005)
for x, y in ((-14.0, 8.0), (-14.5, 2.0), (-8.0, 15.0), (12.0, 15.0), (19.0, 8.0), (19.5, -6.0)):
    if PL.r(x, y) + 1.5 < PL.reach - 2.0:
        cypress(f'cypress{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(8.0, 10.0) * S, r=1.0 * S)
K.people([(rng.uniform(GX - 1.0, GX + 1.0), rng.uniform(GY + 1.0, GY + 4.0)) for _ in range(3)] + [(rng.uniform(NX1 + 0.5, NX1 + 2.0), rng.uniform(-2.0, 2.0)) for _ in range(3)]
         + [(rng.uniform(-6.0, 8.0), rng.uniform(-13.5, -11.0)) for _ in range(4)], PL.people_scale(), seed=438)

K.build({'wall': M['gcWall'], 'brick': M['gcBrick'], 'recess': M['gcRecess'], 'lead': M['gcLead'], 'leadY': M['gcLeadY'], 'stone': M['gcStone'],
         'tiles': M['gcTiles'], 'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('gracanica')
