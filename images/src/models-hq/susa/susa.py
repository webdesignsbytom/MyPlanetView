# Susa in the high-quality look (hq.py, parts.py), laid out in metres: the old Elamite and Persian
# capital in Khuzestan. In front the shrine of the Tomb of Daniel: its buff walls with a frieze of
# turquoise tiles, arcades of pointed arches in tiled frames with small windows over them, the tall
# entrance portal with its great pointed arch, yellow tiled spandrels, the door and the grille over
# it, the inscription band; the domed chamber rising over the roofs with its tiled niches and band,
# the octagonal drum with its windows, and on it the tall white cone climbing in tiers of rounded
# cells like a pine cone, each tier's cells set between those below, to its gilded finial; its walled
# forecourt with the gateway and the pool, and pilgrims. Behind it on the ancient mound, its slopes
# eroded, the brick castle the French archaeologists built: walls with a battered foot, a dark brick
# band, arrow slits and battlements, the round towers at its front corners, the arched gateway
# reached by a path up the mound, the range inside along the back wall and the tall keep. The river
# along the left with its muddy banks, date palms, the dry grass of the plain.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P susa.py -- susa-1024.png 1024 susa.blend [samples]
import os, sys, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.065, origin=(-1.0, -3.0))
S = PL.S

BX0, BX1, BY0, BY1, BH = -12.0, 1.5, -9.0, 2.0, 6.0          # the shrine's buildings
DX, DY = -5.0, -3.5                                         # the domed chamber's middle, under the cone
CR, CH = 3.0, 10.0                                          # the chamber's half width and height
FY0 = -18.0                                                 # the forecourt's south wall
MT = 6.0                                                    # the height of the mound's top
MCX, MCY, MTOP, MFOOT = 11.75, 7.0, 7.2, 10.8                # the mound: its middle, where its top ends and its foot
KX0, KX1, KY0, KY1 = 8.0, 15.5, 4.0, 10.0                   # the castle's walls
GATE = 11.6                                                 # its gateway
TIERS = 14                                                  # the tiers of the cone

M['suWall'] = cavity(material('suWall', '#e3cfa5', 0.88, vary='#dac497', vary_scale=10, bump=0.25, bump_scale=300), 0.03, 0.5)
M['suBrick'] = cavity(material('suBrick', '#c58a55', 0.92, vary='#b97f4d', vary_scale=9, bump=0.35, bump_scale=260), 0.04, 0.42)


def weather(mat, pale, tops):
    """Gives a plain material its life, no lines drawn: a broad drift of tone, some stretches darker
    and browner and some paler; the damp darkening the foot of the walls; the undersides of ledges
    darker; and with `tops` the worn tops paler."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    pos = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], pos.inputs['Vector'])
    nor = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], nor.inputs['Vector'])

    def mix(kind, fac, a, b):
        m = n.new('ShaderNodeMix')
        m.data_type, m.blend_type = 'RGBA', kind
        if isinstance(fac, float):
            m.inputs['Factor'].default_value = fac
        else:
            l.new(fac, m.inputs['Factor'])
        for idx, v in ((6, a), (7, b)):
            if isinstance(v, tuple):
                m.inputs[idx].default_value = v
            else:
                l.new(v, m.inputs[idx])
        return m.outputs[2]

    def ranged(sock, a, b, lo, hi):
        r = n.new('ShaderNodeMapRange')
        r.clamp = True
        l.new(sock, r.inputs['Value'])
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = a, b
        r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = lo, hi
        return r.outputs['Result']

    drift = n.new('ShaderNodeTexNoise')
    l.new(geo.outputs['Position'], drift.inputs['Vector'])
    drift.inputs['Scale'].default_value = 1.0 / (6.0 * S)
    drift.inputs['Detail'].default_value = 2.0
    tone = mix('MIX', ranged(drift.outputs['Fac'], 0.36, 0.64, 0.0, 1.0), mix('MULTIPLY', 1.0, src, (0.82, 0.77, 0.72, 1.0)), mix('MIX', 0.24, src, lin(pale)))
    tone = mix('MULTIPLY', ranged(pos.outputs['Z'], G, G + 1.0 * S, 1.0, 0.0), tone, (0.6, 0.55, 0.52, 1.0))
    tone = mix('MULTIPLY', ranged(nor.outputs['Z'], -0.1, -0.8, 0.0, 1.0), tone, (0.66, 0.62, 0.58, 1.0))
    if tops:
        tone = mix('MIX', ranged(nor.outputs['Z'], 0.6, 0.95, 0.0, 0.28), tone, lin(pale))
    l.new(tone, base)


weather(M['suWall'], '#f4e6c6', True)
weather(M['suBrick'], '#e6c39c', True)
M['suDark'] = cavity(material('suDark', '#94653f', 0.9, vary='#8a5e3b', vary_scale=9, bump=0.3, bump_scale=260), 0.03, 0.45)
M['suTile'] = cavity(material('suTile', '#3e9fb2', 0.45, vary='#3592a6', vary_scale=14, bump=0.15, bump_scale=500), 0.02, 0.55)
M['suTileY'] = cavity(material('suTileY', '#d6a648', 0.5, vary='#cc9c40', vary_scale=14, bump=0.15, bump_scale=500), 0.02, 0.55)
M['suNiche'] = material('suNiche', '#c9b286', 0.9)
M['suCone'] = cavity(material('suCone', '#f3f0e8', 0.75, vary='#ebe7dc', vary_scale=8, bump=0.15, bump_scale=300), 0.05, 0.62)
M['suShade'] = material('suShade', '#3a2f28', 0.9)
M['suStone'] = cavity(material('suStone', '#ddd5c2', 0.8, vary='#d3cab5', vary_scale=12, bump=0.2, bump_scale=300), 0.03, 0.5)
M['suPlain'] = material('suPlain', '#b3b277', 0.95, vary='#a8a86c', vary_scale=30, bump=0.35, bump_scale=500)
M['suMound'] = material('suMound', '#a99a68', 0.95, vary='#9e8f5f', vary_scale=14, bump=0.5, bump_scale=420)
M['suPath'] = material('suPath', '#ddd2b8', 0.95, vary='#d4c8ac', vary_scale=40, bump=0.3, bump_scale=400)
M['suTrack'] = material('suTrack', '#c5b088', 0.95, vary='#bba67f', vary_scale=30, bump=0.4, bump_scale=400)
M['suBank'] = material('suBank', '#9b8664', 0.95, vary='#907b5b', vary_scale=20, bump=0.4, bump_scale=500)
M['suEarth'] = material('suEarth', '#a58d68', 0.95)
M['suPalm'] = material('suPalm', '#4f8a3e', 0.8, vary='#5c9648', vary_scale=20)


# ------------------------------------------------------------------ the ground: the plain, the mound, the river, paths
def river_x(Y):
    return -19.5 + 1.2 * math.sin(Y / 6.0)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def mound(X, Y):
    """How far up the mound (0 at its foot, 1 on its top), its edge eroded, brought down near the rim."""
    a = math.atan2(Y - MCY, X - MCX)
    d = math.hypot(X - MCX, Y - MCY) + 0.4 * math.sin(5 * a + 0.6) + 0.2 * math.sin(11 * a + 2.0)
    # down to the turf top well inside the rim, a slope and not a wall at the edge (28 Dec 2026, the user's rule)
    return smooth((MFOOT - d) / (MFOOT - MTOP)) * smooth((PL.reach - 0.6 - PL.r(X, Y)) / 3.0)


def height_m(X, Y):
    up = mound(X, Y)
    a = math.atan2(Y - MCY, X - MCX)
    gullies = 0.5 * up * (1 - up) * (0.5 + 0.5 * math.sin(13 * a))
    # the river's channel rising to the turf top at the rim, so the water meets the edge level with the land (28 Dec 2026)
    dip = 0.6 * smooth((3.4 - abs(X - river_x(Y))) / 1.4) * smooth((PL.reach - 0.3 - PL.r(X, Y)) / 2.0)
    return MT * up - gullies - dip


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def on_path(X, Y):
    ax, ay, bx, by = GATE, KY0 - 0.6, 4.5, -3.5
    t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)) < 1.1


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    q = abs(X - river_x(Y))
    if q < 2.3:
        return 3
    if q < 3.6:
        return 4
    if BX0 < X < BX1 and FY0 < Y < BY0:                                    # the forecourt's paving
        return 2
    if on_path(X, Y):
        return 6
    if mound(X, Y) > 0.06:
        return 1
    return 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['suPlain'], M['suMound'], M['suPath'], M['water'], M['suBank'], M['suEarth'], M['suTrack']],
                   pick, rings=320, segs=960, side=5)
K = Kit(PL)


def framed_arch(x, y, nx, ny, w, h):
    """An arch of the arcades: the dark pointed opening in a tiled frame, yellow tiles in the spandrels,
    and a small pointed window over it."""
    fw = w / 2 + 0.03
    K.relief('tile', x, y, nx, ny, -0.1, 0.14, [(-fw - 0.22, 0.0), (-fw, 0.0), (-fw, h + 0.35), (fw, h + 0.35), (fw, 0.0), (fw + 0.22, 0.0),
                                                (fw + 0.22, h + 0.57), (-fw - 0.22, h + 0.57)])
    K.relief('tileY', x, y, nx, ny, -0.1, 0.05, [(-fw, h - w * 0.62), (fw, h - w * 0.62), (fw, h + 0.35), (-fw, h + 0.35)])
    K.opening('shade', x, y, 0.2, w, h - 0.2, nx, ny, 'pointed', 0.2)
    K.opening('tile', x, y, 4.05, 0.9, 1.0, nx, ny, 'pointed', 0.12)
    K.opening('shade', x, y, 4.15, 0.6, 0.8, nx, ny, 'pointed', 0.2)


# ------------------------------------------------------------------ the shrine: its buildings, arcades and tiled frieze
shrine = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
K.box('wall', BX0, BY0, BX1, BY1, -0.2, BH)
K.band('tile', shrine, 5.3, 5.8, 0.05)
K.band('wall', shrine, BH, BH + 0.6, -0.3)                                 # the parapet round the roofs
for x in (-10.8, -8.5, -1.6, 0.5):
    framed_arch(x, BY0, 0, -1, 1.5, 3.4)
for y in (-7.7, -5.0, -2.3, 0.4):
    framed_arch(BX0, y, -1, 0, 1.5, 3.4)

# the entrance portal: its great pointed arch in a tiled frame, the door and the grille over it, the inscription band
K.box('wall', DX - 2.2, BY0 - 0.7, DX + 2.2, BY0 + 0.1, -0.2, 8.6)
PY = BY0 - 0.7
K.relief('tile', DX, PY, 0, -1, -0.1, 0.12, [(-1.85, 0.0), (-1.5, 0.0), (-1.5, 6.85), (1.5, 6.85), (1.5, 0.0), (1.85, 0.0), (1.85, 7.2), (-1.85, 7.2)])
K.relief('tileY', DX, PY, 0, -1, -0.1, 0.06, [(-1.5, 4.0), (1.5, 4.0), (1.5, 6.85), (-1.5, 6.85)])
K.opening('shade', DX, PY, 0.0, 2.8, 6.4, 0, -1, 'pointed', 0.2)
K.opening('door', DX, PY, 0.0, 1.4, 2.6, 0, -1, 'pointed', 0.26)
K.opening('tileY', DX, PY, 3.4, 1.2, 1.6, 0, -1, 'pointed', 0.24)
K.relief('tile', DX, PY, 0, -1, -0.1, 0.1, [(-2.05, 7.4), (2.05, 7.4), (2.05, 8.1), (-2.05, 8.1)])
K.relief('wall', DX, PY, 0, -1, -0.1, 0.25, [(-2.3, 8.3), (2.3, 8.3), (2.3, 8.6), (-2.3, 8.6)])

# the domed chamber over the roofs: its tiled niches, band and cornice
chamber = [(DX - CR, DY - CR), (DX + CR, DY - CR), (DX + CR, DY + CR), (DX - CR, DY + CR)]
K.box('wall', DX - CR, DY - CR, DX + CR, DY + CR, -0.2, CH)
for u in (-1.8, 0.0, 1.8):
    for x, y, nx, ny in ((DX + u, DY - CR, 0, -1), (DX - CR, DY - u, -1, 0)):
        K.opening('tile', x, y, 6.9, 1.3, 1.9, nx, ny, 'pointed', 0.12)
        K.opening('niche', x, y, 7.05, 0.95, 1.6, nx, ny, 'pointed', 0.2)
K.band('tile', chamber, 8.9, 9.4, 0.06)
K.band('wall', chamber, 9.6, CH, 0.25)

# the octagonal drum and its windows
octagon = [(DX + 3.0 * math.cos(math.radians(22.5 + 45 * k)), DY + 3.0 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
K.solid('wall', octagon, CH - 0.05, 11.4)
K.band('tile', octagon, 10.85, 11.3, 0.06)
for a in (180, 225, 270):
    nx, ny = math.cos(math.radians(a)), math.sin(math.radians(a))
    K.opening('shade', DX + 2.77 * nx, DY + 2.77 * ny, 10.1, 0.45, 0.62, nx, ny, 'pointed', 0.16)


# the cone: tiers of rounded cells, each tier's cells between those below, drawing in to the finial
def tier(name, z0, h, r0, phase):
    bm = bmesh.new()
    rings = []
    for frac, rr in ((0.0, r0), (0.55, r0 * 0.97), (1.0, r0 * 0.84)):
        ring = []
        for k in range(64):
            a = 2 * math.pi * k / 64
            rb = rr * (0.93 + 0.07 * math.cos(16 * a + phase))
            ring.append(bm.verts.new(PL.p(DX + rb * math.cos(a), DY + rb * math.sin(a), z0 + frac * h)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(64):
            bm.faces.new((ra[k], ra[(k + 1) % 64], rb[(k + 1) % 64], rb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish(name, bm, M['suCone'])


z = 11.35
for k in range(TIERS):
    tier(f'suTier{k}', z, 1.12, 2.65 - 2.15 * k / (TIERS - 1), math.pi * (k % 2))
    z += 1.02
fp = PL.p(DX, DY, 0.0)
lathe('suFinialStem', M['gold'], [(0.14 * S, (z - 0.1) * S), (0.08 * S, (z + 0.55) * S)], fp, segs=16)
lathe('suFinialBall', M['gold'], [(0.0, (z + 0.45) * S), (0.2 * S, (z + 0.55) * S), (0.28 * S, (z + 0.75) * S), (0.2 * S, (z + 0.95) * S), (0.0, (z + 1.05) * S)], fp, segs=20)
lathe('suFinialSpike', M['gold'], [(0.06 * S, (z + 1.0) * S), (0.0, (z + 1.7) * S)], fp, segs=10)

# the forecourt: its walls and coping, the gateway, the pool
for x0, y0, x1, y1 in ((BX0 - 0.2, FY0 - 0.2, DX - 2.0, FY0 + 0.2), (DX + 2.0, FY0 - 0.2, BX1 + 0.2, FY0 + 0.2),
                       (BX0 - 0.2, FY0 + 0.2, BX0 + 0.2, BY0 + 0.1), (BX1 - 0.2, FY0 + 0.2, BX1 + 0.2, BY0 + 0.1)):
    K.box('wall', x0, y0, x1, y1, -0.2, 1.8)
for x0, y0, x1, y1 in ((BX0 - 0.26, FY0 - 0.26, DX - 2.0, FY0 + 0.26), (DX + 2.0, FY0 - 0.26, BX1 + 0.26, FY0 + 0.26),
                       (BX0 - 0.26, FY0 + 0.26, BX0 + 0.26, BY0 + 0.1), (BX1 - 0.26, FY0 + 0.26, BX1 + 0.26, BY0 + 0.1)):
    K.box('stone', x0, y0, x1, y1, 1.78, 1.94)
K.box('wall', DX - 2.0, FY0 - 0.35, DX + 2.0, FY0 + 0.35, -0.2, 4.2)
K.relief('tile', DX, FY0 - 0.35, 0, -1, -0.1, 0.12, [(-1.65, 0.0), (-1.3, 0.0), (-1.3, 3.55), (1.3, 3.55), (1.3, 0.0), (1.65, 0.0), (1.65, 3.9), (-1.65, 3.9)])
K.opening('shade', DX, FY0 - 0.35, 0.0, 2.2, 3.2, 0, -1, 'pointed', 0.2)
K.relief('wall', DX, FY0 - 0.35, 0, -1, -0.1, 0.2, [(-2.15, 3.95), (2.15, 3.95), (2.15, 4.2), (-2.15, 4.2)])
pool = [(DX - 2.8, -15.6), (DX + 2.8, -15.6), (DX + 2.8, -12.8), (DX - 2.8, -12.8)]
K.band('stone', pool, -0.1, 0.35, 0.3)
K.box('water', DX - 2.8, -15.6, DX + 2.8, -12.8, -0.1, 0.22)

# ------------------------------------------------------------------ the castle on the mound
castle = [(KX0, KY0), (KX1, KY0), (KX1, KY1), (KX0, KY1)]
K.box('brick', KX0, KY0, KX1, KY1, MT - 0.6, MT + 6.0)
K.box('brick', KX0 - 0.45, KY0 - 0.45, GATE - 1.6, KY0, MT - 0.6, MT + 1.0)   # its battered foot, broken by the gateway
K.box('brick', GATE + 1.6, KY0 - 0.45, KX1 + 0.45, KY0, MT - 0.6, MT + 1.0)
K.box('brick', KX0 - 0.45, KY0, KX0, KY1 + 0.45, MT - 0.6, MT + 1.0)
K.box('brick', KX0 - 0.25, KY0 - 0.25, GATE - 1.6, KY0, MT + 0.99, MT + 1.3)
K.box('brick', GATE + 1.6, KY0 - 0.25, KX1 + 0.25, KY0, MT + 0.99, MT + 1.3)
K.box('brick', KX0 - 0.25, KY0, KX0, KY1 + 0.25, MT + 0.99, MT + 1.3)
K.band('dark', castle, MT + 4.8, MT + 5.2, 0.06)
K.band('brick', castle, MT + 5.6, MT + 6.4, 0.3)
for ax, ay, bx, by, length, nx, ny in ((KX0, KY0, KX1, KY0, KX1 - KX0, 0, -1), (KX0, KY1, KX0, KY0, KY1 - KY0, -1, 0),
                                        (KX1, KY0, KX1, KY1, KY1 - KY0, 1, 0), (KX1, KY1, KX0, KY1, KX1 - KX0, 0, 1)):
    n = int(length / 1.3)
    for j in range(n):
        t = (j + 0.5) / n
        x, y = ax + (bx - ax) * t + nx * 0.15, ay + (by - ay) * t + ny * 0.15
        if min(math.hypot(x - KX0, y - KY0), math.hypot(x - KX1, y - KY0)) > 2.2:
            K.box('brick', x - 0.35 + 0.22 * abs(nx), y - 0.35 + 0.22 * abs(ny), x + 0.35 - 0.22 * abs(nx), y + 0.35 - 0.22 * abs(ny), MT + 6.3, MT + 7.3)
K.portal(GATE, KY0, MT, 2.0, 3.0, 0, -1, orders=2, shape='round', frame='dark', inner='brick', door='door')
for y in (7.0, 8.6):
    K.opening('shade', KX0, y, MT + 3.0, 0.2, 1.2, -1, 0, 'rect', 0.16)
for k, x in enumerate((KX0, KX1)):                                         # the round towers at its front corners
    tp = PL.p(x, KY0, 0.0)
    lathe(f'suTower{k}', M['suBrick'], [(1.75 * S, (MT - 0.6) * S), (1.5 * S, (MT + 1.5) * S), (1.5 * S, (MT + 7.0) * S)], tp, segs=40)
    lathe(f'suTowerBand{k}', M['suDark'], [(1.56 * S, (MT + 4.8) * S), (1.56 * S, (MT + 5.2) * S)], tp, segs=40)
    lathe(f'suTowerTop{k}', M['suBrick'], [(1.75 * S, (MT + 6.9) * S), (1.75 * S, (MT + 7.6) * S)], tp, segs=40)
    for j in range(10):
        a = 2 * math.pi * (j + 0.5) / 10
        K.turned_box('brick', x + 1.55 * math.cos(a), KY0 + 1.55 * math.sin(a), 0.3, 0.55, MT + 7.5, MT + 8.3, a)
    for a in (200, 250):
        nx, ny = math.cos(math.radians(a)), math.sin(math.radians(a))
        K.opening('shade', x + 1.5 * nx, KY0 + 1.5 * ny, MT + 3.2, 0.2, 1.1, nx, ny, 'rect', 0.2)

# the range inside along the back wall, and the keep
K.box('brick', KX0 + 0.3, 7.6, 11.2, KY1 - 0.1, MT, MT + 8.2)
K.band('brick', [(KX0 + 0.3, 7.6), (11.2, 7.6), (11.2, KY1 - 0.1), (KX0 + 0.3, KY1 - 0.1)], MT + 8.2, MT + 8.7, -0.25)
for x in (9.5, 10.6):
    for zz in (MT + 4.3, MT + 6.4):
        K.opening('shade', x, 7.6, zz, 0.6, 1.1, 0, -1, 'round', 0.16)
keep = [(11.6, 6.2), (14.8, 6.2), (14.8, 9.4), (11.6, 9.4)]
K.box('brick', 11.6, 6.2, 14.8, 9.4, MT, MT + 12.6)
for zz in (MT + 6.5, MT + 10.0):
    K.band('dark', keep, zz, zz + 0.4, 0.06)
for x, y, nx, ny in ((13.2, 6.2, 0, -1), (11.6, 7.8, -1, 0)):
    for zz in (MT + 7.4, MT + 10.7):
        K.opening('shade', x, y, zz, 0.7, 1.3, nx, ny, 'round', 0.16)
K.band('brick', keep, MT + 12.0, MT + 12.8, 0.35)
K.merlons(offset_outline(keep, 0.17), MT + 12.7, closed=True, w=0.6, h=0.9, step=1.1, depth=0.26, role='brick')

# ------------------------------------------------------------------ palms, people
for k, (x, y, h) in enumerate(((-16.5, 2.0, 9.0), (-13.5, 6.0, 8.0), (-9.5, 7.5, 9.5), (7.0, -12.0, 8.5), (11.0, -7.0, 9.0), (16.0, -10.0, 8.0), (4.0, -15.5, 7.5), (8.5, -16.0, 9.0))):
    K.palm(x, y, h, height_m(x, y), name=f'suPalm{k}')
K.people([(-8.5, -14.0), (-3.0, -11.0), (-6.2, -16.6), (0.0, -15.8), (-10.6, -10.4), (8.0, 0.0, height_m(8.0, 0.0)), (4.5, -10.0),
          (-16.2, -6.0)], PL.people_scale(), seed=1936)
K.build({'wall': M['suWall'], 'brick': M['suBrick'], 'dark': M['suDark'], 'tile': M['suTile'], 'tileY': M['suTileY'], 'niche': M['suNiche'],
         'shade': M['suShade'], 'door': M['door'], 'stone': M['suStone'], 'water': M['water'], 'palm': M['suPalm']})
render('susa')
