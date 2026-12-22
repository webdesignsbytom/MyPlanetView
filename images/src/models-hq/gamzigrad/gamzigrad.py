# Gamzigrad-Romuliana, Serbia, in the high-quality look (hq.py, parts.py), laid out in metres (the
# fortress drawn much smaller round its towers, to fit): Galerius's palace, Felix Romuliana, inside its
# later walls of banded masonry, courses of pale stone between bands of brick. The front with the gate,
# its round arch of stone voussoirs between two great polygonal towers, the walls and towers standing
# highest there, where they were restored, and falling away in ruined steps round the circuit; ten-sided
# towers at the corners and along the sides, each on its plinth, with arched windows and a broken top.
# Inside, the lower ruins of the older fortification's wall with its small square towers; the temple of
# Jupiter on its high moulded podium with the stair up the front, the stumps of its four front columns
# and the cella's low walls; Galerius's palace in low walls: the peristyle court ringed with column
# stumps, the rooms round it and the apsed hall with its geometric mosaic floor. Gravel paths, grass,
# trees round about, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P gamzigrad.py -- gamzigrad-1024.png 1024 gamzigrad.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(305)
PL = Plan(0.028, origin=(0.0, 4.0))
S = PL.S

def tops_plain(mat, colour):
    """Gives a material's upward faces one plain colour (the broken tops of banded walls stay stone, not brick)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo, sep, cmp, mix = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMath'), n.new('ShaderNodeMix')
    cmp.operation = 'GREATER_THAN'
    cmp.inputs[1].default_value = 0.6
    mix.data_type = 'RGBA'
    l.new(geo.outputs['Normal'], sep.inputs[0])
    l.new(sep.outputs['Z'], cmp.inputs[0])
    l.new(cmp.outputs[0], mix.inputs['Factor'])
    l.new(src, mix.inputs[6])
    mix.inputs[7].default_value = lin(colour)
    l.new(mix.outputs[2], base)
    return mat


M['gzBand'] = cavity(tops_plain(banded(striped('gzBand', ['#d1c5a6', '#cbbf9f', '#d1c5a6', '#a5805f'], 'Z', 0.314 / (1.7 * S), rough=0.85), 'Z', 0.314 / (0.42 * S),
                                       strength=0.3), '#c9bd9e'), 0.03, 0.45)
M['gzStone'] = cavity(ashlar('gzStone', '#d6cbae', '#b4a78a', '#cbbf9f', 1.4, 0.55, S), 0.03, 0.45)
M['gzOld'] = cavity(rubble('gzOld', '#bfb196', '#968a73', 0.7, 0.35, S, vary='#ad9f84'), 0.03, 0.45)
M['gzMarble'] = material('gzMarble', '#ebe5d6', 0.45, vary='#dcd4c1', vary_scale=20, bump=0.05, bump_scale=200)
M['gzGrass'] = material('gzGrass', '#7ea24f', 0.9, vary='#6f9446', vary_scale=12, bump=0.25, bump_scale=200)
M['gzGravel'] = material('gzGravel', '#d8cbab', 0.95, vary='#cbbd99', vary_scale=14, bump=0.2, bump_scale=220)
M['gzSoil'] = material('gzSoil', '#bba27c', 0.95, vary='#ad936c', vary_scale=10, bump=0.25, bump_scale=200)
M['gzMosaic'] = mosaic('gzMosaic', ((0.55, '#ece0c4'), (0.2, '#d9a95a'), (0.15, '#c98a5a'), (0.1, '#9a9088')), scale=260.0, mortar='#e2d8c2')
M['gzDark'] = material('gzDark', '#4a4f57', 0.5, vary='#565b63', vary_scale=60)
M['gzOchre'] = material('gzOchre', '#d29a4c', 0.5, vary='#c58c40', vary_scale=60)

XW, YF, YK, WT = 34.0, -26.0, 26.0, 3.6        # the later walls: sides, front, back, thickness
GH = 2.4                                        # the gate's half width
TOWERS = [(-9.0, -28.6, 6.2, 12.0), (9.0, -28.6, 6.2, 11.5), (-21.5, -28.4, 5.6, 8.5), (21.5, -28.4, 5.6, 7.5),
          (-XW, YF, 6.8, 9.0), (XW, YF, 6.8, 7.0), (-XW - 2.4, 0.0, 6.0, 6.5), (XW + 2.4, 0.0, 6.0, 5.0),
          (-XW, YK, 6.8, 4.5), (XW, YK, 6.8, 3.8), (0.0, YK + 2.4, 6.0, 3.2)]
OX, OF, OK = 23.0, -13.0, 12.0                  # the older wall: sides, front, where its sides stop
TPX0, TPX1, TPY0, TPY1, TPZ = -18.0, -6.0, 3.0, 17.5, 3.0      # the temple's podium
PAL = (4.0, 21.0, 0.0, 19.0)                    # the palace's outer walls: x0, x1, y0, y1
APX, APY, APR = 13.0, 19.0, 4.0                 # the hall's apse
PATHS = [([(0.0, -64.0), (0.0, -24.0), (0.0, -8.0), (-12.0, -6.0), (-12.0, -1.0)], 4.0), ([(0.0, -8.0), (14.0, -6.0), (14.0, 2.0)], 3.0)]


# ------------------------------------------------------------------ the ground: grass, gravel, the excavated floors, the mosaic
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def gh(X, Y):
    d = math.hypot(max(0.0, abs(X) - XW - 9.0), max(0.0, YF - 9.0 - Y, Y - YK - 9.0))
    return (0.5 * math.sin(X * 0.11 + 0.6) * math.sin(Y * 0.09 + 1.3) + 0.4) * ease(d / 10.0)


def seg_dist(X, Y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - ax - t * dx, Y - ay - t * dy)


def in_hall(X, Y):
    return (PAL[0] + 2.0 < X < PAL[1] - 2.0 and 13.5 < Y < APY) or (Y >= APY and math.hypot(X - APX, Y - APY) < APR - 0.4)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if in_hall(X, Y):
        if X < PAL[0] + 2.6 or X > PAL[1] - 2.6 or Y < 14.1 or (Y >= APY and math.hypot(X - APX, Y - APY) > APR - 1.0):
            return 4
        u, v = (X - APX) / 1.5, (Y - 16.0) / 1.5
        if abs(u - round(u)) < 0.12 or abs(v - round(v)) < 0.12:
            return 4
        return 5 if (round(u) + round(v)) % 2 else 3
    if any(seg_dist(X, Y, *a, *b) < w / 2 for pts, w in PATHS for a, b in zip(pts, pts[1:])):
        return 1
    if PAL[0] - 1.0 < X < PAL[1] + 1.0 and PAL[2] - 1.0 < Y < PAL[3] + 1.0 or Y > PAL[3] and math.hypot(X - APX, Y - APY) < APR + 1.0:
        return 2
    if TPX0 - 1.5 < X < TPX1 + 1.5 and TPY0 - 6.5 < Y < TPY1 + 1.5:
        return 2
    return 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['gzGrass'], M['gzGravel'], M['gzSoil'], M['gzMosaic'], M['gzDark'], M['gzOchre']],
                   pick, rings=320, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def free_spans(ax, ay, bx, by):
    """The stretches of the line a-b outside the towers, so a wall stops inside each tower's ring and never rises through its middle."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    cut = []
    for cx, cy, R, _ in TOWERS:
        px, py = ax - cx, ay - cy
        b, c = px * ux + py * uy, px * px + py * py - (R - 1.2) ** 2
        if b * b - c > 0:
            s0, s1 = -b - math.sqrt(b * b - c), -b + math.sqrt(b * b - c)
            if s1 > 0 and s0 < L:
                cut.append((max(0.0, s0), min(L, s1)))
    spans, pos = [], 0.0
    for s0, s1 in sorted(cut):
        if s0 > pos + 0.3:
            spans.append((pos, s0))
        pos = max(pos, s1)
    if L > pos + 0.3:
        spans.append((pos, L))
    return spans


def ruin_run(role, ax, ay, bx, by, t, hfun, z0=-0.5, step=2.4, q=0.55, avoid=False, off=0.0):
    """A wall from a to b, t thick, in blocks about `step` long, each topped at hfun(fraction along)
    cut to whole courses (shifted by `off`): a ruined top in steps. With `avoid` it leaves out the towers' insides."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    for sa, sb in (free_spans(ax, ay, bx, by) if avoid else [(0.0, L)]):
        cuts = [sa]
        while cuts[-1] < sb - 1.4 * step:
            cuts.append(cuts[-1] + step * rng.uniform(0.6, 1.4))
        cuts.append(sb)
        for ta, tb in zip(cuts, cuts[1:]):
            top = max(q, round((hfun((ta + tb) / 2 / L) + rng.uniform(-0.4, 0.4)) / q) * q) + off
            K.solid(role, [(ax + ux * s + uy * o, ay + uy * s - ux * o) for s, o in ((ta, -t / 2), (tb, -t / 2), (tb, t / 2), (ta, t / 2))], z0, top)


def polygon(cx, cy, r, n=10, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


# ------------------------------------------------------------------ the polygonal towers: plinth, banded body, broken top, arched windows
for i, (cx, cy, R, top) in enumerate(TOWERS):
    n, rot = 10, math.pi / 10
    pts = polygon(cx, cy, R, n, rot)
    K.band('stone', pts, -0.5, 0.9, 0.4)
    K.band('stone', pts, 0.85, 1.2, 0.2)
    hs = [max(1.65, round((top - rng.uniform(0.0, 2.6) * (1.0 if k % 3 else 0.5)) / 0.55) * 0.55) for k in range(n)]
    K.solid('band', polygon(cx, cy, R - 2.2, n, rot), -0.5, min(hs) - 0.68)
    for k, h in enumerate(hs):
        a0, a1 = rot + 2 * math.pi * k / n, rot + 2 * math.pi * (k + 1) / n
        K.solid('band', [(cx + r * math.cos(a), cy + r * math.sin(a)) for r, a in ((R - 2.2, a0), (R, a0), (R, a1), (R - 2.2, a1))], -0.5, h)
        am = (a0 + a1) / 2
        nx, ny = math.cos(am), math.sin(am)
        rm = R * math.cos(math.pi / n)
        if top > 7.0 and h > top - 2.0 and -0.21 * nx - 0.98 * ny > 0.35:
            K.window(cx + rm * nx, cy + rm * ny, top - 5.0, 1.0, 2.0, nx, ny, shape='round', frame='stone', glass='shade', bars=False)

# ------------------------------------------------------------------ the later walls: the front with the gate, the sides, the back
for sx in (-1, 1):
    ruin_run('band', sx * GH, YF, sx * XW, YF, WT, lambda t: 9.0 - 3.6 * t, avoid=True, off=0.17)
    ruin_run('band', sx * XW, YF, sx * XW, YK, WT, lambda t: 6.6 - 4.2 * t + 0.5 * math.sin(9.0 * t), avoid=True, off=0.17)
    ruin_run('band', 0.0, YK, sx * XW, YK, WT, lambda t: 2.2 + 0.6 * math.sin(7.0 * t), avoid=True, off=0.17)
    K.box('stone', sx * GH, YF - WT / 2 - 0.4, sx * XW, YF - WT / 2 + 0.1, -0.5, 0.9)
K.box('stone', -XW - WT / 2 - 0.4, YF, -XW - WT / 2 + 0.1, YK, -0.5, 0.9)
# the gate: the wall over the passage, the arch of stone voussoirs, the dark way through, the threshold
K.box('band', -GH, YF - WT / 2, GH, YF + WT / 2, 4.4, 9.35)
K.relief('stone', 0.0, YF - WT / 2, 0.0, -1.0, -0.2, 0.35, Kit.arch_band(GH * 2 + 1.6, 7.1, GH * 2, 6.3, 'round'))
K.opening('shade', 0.0, YF - WT / 2, 0.0, GH * 2, 6.3, 0.0, -1.0, 'round', 0.3)
K.box('stone', -GH - 0.1, YF - WT / 2 - 0.3, GH + 0.1, YF + WT / 2, -0.4, 0.06)
K.relief('stone', 0.0, YF - WT / 2, 0.0, -1.0, -0.2, 0.3, [(-GH - 2.2, 8.9), (GH + 2.2, 8.9), (GH + 2.2, 9.5), (-GH - 2.2, 9.5)])
K.opening('shade', 0.0, YF - WT / 2, 7.6, 0.9, 1.1, 0.0, -1.0, 'round', 0.25)

# ------------------------------------------------------------------ the older fortification: its low ruined wall and small square towers
for sx in (-1, 1):
    ruin_run('old', sx * 2.0, OF, sx * OX, OF, 2.4, lambda t: 2.0 - 0.8 * t, step=1.8, q=0.4, off=0.07)
    ruin_run('old', sx * OX, OF, sx * OX, OK, 2.4, lambda t: 1.8 - 1.2 * t + 0.4 * math.sin(11.0 * t), step=1.8, q=0.4, off=0.07)
    for x, y in ((sx * 12.0, OF - 2.6), (sx * OX, OF), (sx * (OX + 2.6), 2.0)):
        K.box('old', x - 2.6, y - 2.6, x + 2.6, y + 2.6, -0.5, rng.choice((1.5, 1.9, 2.3, 2.7)))

# ------------------------------------------------------------------ the temple of Jupiter: the podium, its stair, the front columns, the cella
def moulding(role, outline, z0, z1, out, skip=()):
    """A band round an outline like Kit.band, leaving out the edges in `skip` (where a stair cuts through)."""
    outer = offset_outline(outline, out)
    for k in range(len(outline)):
        if k not in skip:
            j = (k + 1) % len(outline)
            K.solid(role, [outline[k], outline[j], outer[j], outer[k]], z0, z1)


pod = [(TPX0, TPY0), (TPX0 + 2.2, TPY0), (TPX1 - 2.2, TPY0), (TPX1, TPY0), (TPX1, TPY1), (TPX0, TPY1)]
K.box('stone', TPX0, TPY0, TPX1, TPY1, -0.4, TPZ)
moulding('stone', pod, -0.2, 0.6, 0.35, skip=(1,))
moulding('stone', pod, 0.59, 0.8, 0.18, skip=(1,))
for z0, z1, out in ((TPZ - 0.6, TPZ - 0.36, 0.16), (TPZ - 0.36, TPZ - 0.15, 0.32), (TPZ - 0.15, TPZ, 0.45)):
    moulding('stone', pod, z0, z1, out, skip=(1,))
for k in range(10):
    y0 = TPY0 - 5.0 + 0.5 * k
    K.box('stone', TPX0 + 2.2, y0, TPX1 - 2.2, y0 + 0.5, -0.4, 0.3 * (k + 1))
for sx in (TPX0 + 1.45, TPX1 - 1.45):
    K.prism_x('stone', sx - 0.8, sx + 0.8, [(TPY0 - 5.2, -0.4), (TPY0 + 0.1, -0.4), (TPY0 + 0.1, TPZ + 0.3), (TPY0 - 0.6, TPZ + 0.3), (TPY0 - 5.2, 0.9)])
for k, (x, hc) in enumerate(((-16.4, 2.6), (-13.3, 1.2), (-10.7, 3.4), (-7.6, 0.9))):
    K.box('stone', x - 0.75, TPY0 + 1.0, x + 0.75, TPY0 + 2.5, TPZ - 0.1, TPZ + 0.45)
    cylinder(f'templeCol{k}', M['gzMarble'], 0.55 * S, hc * S, PL.p(x, TPY0 + 1.75, TPZ + 0.45), segs=18, r2=0.52 * S)
for x0, y0, x1, y1, hf in ((TPX0 + 0.9, 7.0, TPX0 + 0.9, TPY1 - 0.9, lambda t: TPZ + 1.4 + 0.8 * t), (TPX1 - 0.9, 7.0, TPX1 - 0.9, TPY1 - 0.9, lambda t: TPZ + 1.0 + 0.6 * t),
                           (TPX0 + 0.9, TPY1 - 0.9, TPX1 - 0.9, TPY1 - 0.9, lambda t: TPZ + 1.8 - 0.4 * t), (TPX0 + 0.9, 7.0, -13.6, 7.0, lambda t: TPZ + 1.2),
                           (-10.4, 7.0, TPX1 - 0.9, 7.0, lambda t: TPZ + 0.9)):
    ruin_run('stone', x0, y0, x1, y1, 0.9, hf, z0=TPZ - 0.2, step=1.3, q=0.3)

# ------------------------------------------------------------------ Galerius's palace: the peristyle, the rooms, the apsed hall
X0, X1, Y0, Y1 = PAL
for x0, y0, x1, y1, hf in ((X0, Y0, X1, Y0, lambda t: 1.0 + 0.4 * math.sin(9.0 * t)), (X0, Y0, X0, Y1, lambda t: 1.2), (X1, Y0, X1, Y1, lambda t: 0.9),
                           (X0, Y1, APX - APR, Y1, lambda t: 1.4), (APX + APR, Y1, X1, Y1, lambda t: 1.3), (X0, 12.8, X1, 12.8, lambda t: 0.8 + 0.4 * math.sin(6.0 * t)),
                           (X0 + 3.4, Y0, X0 + 3.4, 4.5, lambda t: 0.7), (X1 - 3.4, Y0, X1 - 3.4, 4.5, lambda t: 0.7)):
    ruin_run('old', x0, y0, x1, y1, 0.8, hf, z0=-0.4, step=1.4, q=0.3)
for k in range(15):
    a0, a1 = math.pi * k / 15, math.pi * (k + 1) / 15
    K.solid('old', [(APX + r * math.cos(a), APY + r * math.sin(a)) for r, a in ((APR - 0.4, a0), (APR + 0.4, a0), (APR + 0.4, a1), (APR - 0.4, a1))], -0.4,
            round((1.2 + 0.5 * math.sin(3.0 * k)) / 0.3) * 0.3)
K.box('stone', 7.5, 3.0, 18.5, 3.6, -0.3, 0.25)
K.box('stone', 7.5, 10.6, 18.5, 11.2, -0.3, 0.25)
K.box('stone', 7.5, 3.6, 8.1, 10.6, -0.3, 0.25)
K.box('stone', 17.9, 3.6, 18.5, 10.6, -0.3, 0.25)
for k, (x, y) in enumerate([(7.8 + 2.14 * i, 3.3) for i in range(6)] + [(7.8 + 2.14 * i, 10.9) for i in range(6)] + [(7.8, 5.8), (7.8, 8.3), (18.2, 5.8), (18.2, 8.3)]):
    cylinder(f'palaceCol{k}', M['gzMarble'], 0.24 * S, rng.choice((0.5, 0.8, 1.1, 1.6, 2.4)) * S, PL.p(x, y, 0.25), segs=14)

# ------------------------------------------------------------------ trees, people
for k, (x, y, h, r) in enumerate(((-46.0, 14.0, 9.0, 3.2), (45.0, 15.0, 9.5, 3.3), (-22.0, 42.0, 9.0, 3.3), (-6.0, 44.0, 8.5, 3.1), (16.0, 43.0, 9.0, 3.2),
                                  (30.0, 36.0, 8.0, 3.0), (-36.0, 33.0, 8.5, 3.1), (44.0, -18.0, 7.5, 2.8))):
    p = PL.p(x, y, gh(x, y))
    tree(f'tree{k}', p.x, p.y, h=h * S, r=r * S, z=p.z, mat='leaf' if k % 3 else 'leafDark')
K.people([(0.6, -44.0), (-0.8, -37.0), (0.5, -31.0), (-0.4, -22.0), (-12.0, -3.5), (-12.0, 5.0, TPZ), (13.0, 7.0), (12.0, 16.0), (16.0, -4.0),
          (-4.0, -8.0)], PL.people_scale(), seed=305)
K.build({'band': M['gzBand'], 'stone': M['gzStone'], 'old': M['gzOld'], 'shade': M['shadow']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('gamzigrad')
