# Crespi d'Adda in the high-quality look (hq.py, parts.py), laid out in metres: the company town the
# Crespi family built beside their cotton mill on the Adda. At the back the mill's long front of plain
# warm brick, its tone drifting, damp at the foot and worn paler on top: two storeys of tall
# round-headed windows in terracotta frames between pilaster strips, a terracotta band between the
# floors, the little arched frieze and the cornice under its grey roof; in the middle the taller gate
# block, its great arched gateway with the iron gate, the name panel, the clock, the arched frieze and
# the battlements; behind them the weaving sheds under their saw-tooth roofs, their stepped brick end
# wall with its windows; and beside them the tall round brick chimney on its square base, banded and
# crowned. On the right the owners' villa built as a castle, in a deeper brick with pale stone
# corners, bands and window frames: its square tower with lancets and a pair of Gothic windows, the
# corbelled parapet and swallow-tail battlements round it and round the house, the Gothic paired
# windows, the pointed doorway under its balcony, the round turret on the corner under its slate cone,
# the chimneys; its park behind a brick wall with iron railings, the gravel forecourt, the fountain
# among shrubs and a tree. In front the row of identical workers' houses, each in its own garden: two
# storeys of pale ochre plaster with brick corners, plinth, band and dentilled cornice, windows in
# brick frames with green shutters, the side door under its little roof, the hipped tiled roof and two
# chimneys; the vegetable beds, a fruit tree, the path and the hedges round each plot; the street,
# lawns, trees and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P crespi-dadda.py -- crespi-dadda-1024.png 1024 crespi-dadda.blend [samples]
import os, sys, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(2.0, 0.0))
S = PL.S

MX0, MX1, MY0, MY1, MH = -10.0, 12.0, 6.0, 12.0, 9.6       # the mill's front range
GX0, GX1, GY0, GH = -2.0, 4.0, 4.8, 13.0                    # its gate block, standing forward of it
GC = (GX0 + GX1) / 2
F1 = 4.6                                                    # the band between the mill's floors
CLOCK = 9.4                                                 # the middle of the gate block's clock
SX0, SX1, SY0, SY1, TEETH = -11.5, 10.0, 11.9, 19.0, 4      # the weaving sheds and their saw-tooth roofs
CHX, CHY = 17.4, 14.8                                       # the chimney
CX0, CX1, CY0, CY1, CH = 13.0, 24.0, -3.0, 4.5, 10.0        # the castle: the house
TX0, TX1, TY0, TY1, TH = 12.2, 16.2, -4.0, 0.0, 17.5        # and its tower
DX = 19.75                                                  # its doorway
PLOTS = (-13.0, -6.0, 1.0)                                  # the gardens' west edges, each 7 m wide
PY0, PY1 = -19.0, -9.6                                      # their south and north edges
HW, HD, HH = 5.6, 4.4, 6.6                                  # a workers' house: width, depth, height to the eaves
FX, FY = 19.5, -12.0                                        # the fountain in the castle's park
WX = 9.6                                                    # the park's wall

M['cdBrick'] = cavity(material('cdBrick', '#b8744a', 0.92, vary='#ad6b43', vary_scale=9, bump=0.35, bump_scale=260), 0.04, 0.42)
M['cdBrickB'] = cavity(material('cdBrickB', '#a5643f', 0.92, vary='#9a5c3a', vary_scale=9, bump=0.35, bump_scale=260), 0.04, 0.42)
M['cdTerra'] = cavity(material('cdTerra', '#d49b69', 0.85, vary='#c99060', vary_scale=9, bump=0.3, bump_scale=260), 0.03, 0.48)
M['cdPlaster'] = cavity(material('cdPlaster', '#e8cf98', 0.88, vary='#e0c58c', vary_scale=10, bump=0.2, bump_scale=300), 0.03, 0.5)
M['cdStone'] = cavity(material('cdStone', '#e3d7bc', 0.75, vary='#d8cbae', vary_scale=12, bump=0.2, bump_scale=300), 0.03, 0.5)


def weather(mat, pale, tops):
    """Gives a plain material its life, no lines drawn: a broad drift of tone, some stretches darker
    and browner and some paler; the damp darkening the foot of the walls; the undersides of cornices
    and ledges darker; and with `tops` the worn tops paler."""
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


weather(M['cdBrick'], '#ecc8a0', True)
weather(M['cdBrickB'], '#e2b791', True)
weather(M['cdTerra'], '#eec39a', False)
weather(M['cdPlaster'], '#f6e6c0', False)
M['cdRecess'] = material('cdRecess', '#8c5434', 0.9)
M['cdTile'] = cavity(material('cdTile', '#b4694a', 0.85, vary='#a65f43', vary_scale=10, bump=0.5, bump_scale=300), 0.03, 0.5)
M['cdSlate'] = cavity(material('cdSlate', '#71767c', 0.6, vary='#686d73', vary_scale=12, bump=0.25, bump_scale=300), 0.03, 0.5)
M['cdPane'] = material('cdPane', '#4f6779', 0.45, vary='#5d7689', vary_scale=4)
M['cdShutter'] = material('cdShutter', '#5d7a55', 0.7, vary='#55704e', vary_scale=20)
M['cdShade'] = material('cdShade', '#3a2c22', 0.9)
M['cdIron'] = material('cdIron', '#5a5f5b', 0.5, metallic=0.5)
M['cdClock'] = material('cdClock', '#f2ede0', 0.5)
M['cdLawn'] = material('cdLawn', '#7fa04c', 0.92, vary='#8aab56', vary_scale=30, bump=0.3, bump_scale=500)
M['cdRoad'] = material('cdRoad', '#a9a397', 0.95, vary='#a09a8d', vary_scale=40, bump=0.25, bump_scale=400)
M['cdPath'] = material('cdPath', '#d6cbb0', 0.95, vary='#ccc0a3', vary_scale=40, bump=0.3, bump_scale=400)
M['cdSoil'] = material('cdSoil', '#7f6246', 0.97, vary='#735740', vary_scale=20, bump=0.5, bump_scale=500)
M['cdHedge'] = material('cdHedge', '#4d7a36', 0.85, vary='#5a8740', vary_scale=40, bump=0.5, bump_scale=600)
M['cdVeg'] = material('cdVeg', '#78a446', 0.85, vary='#86b052', vary_scale=20, bump=0.4, bump_scale=600)
M['cdLeaf'] = material('cdLeaf', '#55843a', 0.8, vary='#629044', vary_scale=20)


# ------------------------------------------------------------------ the ground: lawns, the street, paths, gravel, the vegetable beds
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    for px in PLOTS:
        if px + 1.4 < X < px + 5.3 and -18.6 < Y < -15.0:                  # the vegetable beds
            return 3
        if px + 0.3 < X < px + 1.0 and PY0 + 0.3 < Y < PY1:                # the garden paths
            return 2
    if -9.2 < Y < -7.4 and X < 14.0:                                       # the street, on through the park's gate
        return 1
    if -12.8 < X < -11.6 and -7.4 < Y < 0.8:                               # the path up to the mill
        return 2
    if -12.0 < X < 12.0 and 0.8 < Y < 6.2:                                 # the mill's forecourt
        return 2
    if 12.0 < X < 23.0 and -7.4 < Y < -3.0:                                # the castle's forecourt
        return 2
    if math.hypot(X - FX, Y - FY) < 2.8:                                   # round the fountain
        return 2
    return 0


land = ground_tile(lambda x, y: 0.0, [M['cdLawn'], M['cdRoad'], M['cdPath'], M['cdSoil']], pick, rings=300, segs=900, side=3)
K = Kit(PL)


def lesena(role, x, y, nx, ny, z0, z1, w=0.55, out=0.25):
    """A pilaster strip on a wall with its base and capital."""
    K.relief(role, x, y, nx, ny, -0.2, out, [(-w / 2, z0 + 0.2), (w / 2, z0 + 0.2), (w / 2, z1 - 0.2), (-w / 2, z1 - 0.2)])
    K.relief(role, x, y, nx, ny, -0.2, out + 0.15, [(-w / 2 - 0.1, z0), (w / 2 + 0.1, z0), (w / 2 + 0.1, z0 + 0.45), (-w / 2 - 0.1, z0 + 0.45)])
    K.relief(role, x, y, nx, ny, -0.2, out + 0.2, [(-w / 2 - 0.15, z1 - 0.45), (w / 2 + 0.15, z1 - 0.45), (w / 2 + 0.15, z1), (-w / 2 - 0.15, z1)])


def arched(x, y, z, w, h, nx, ny):
    """A tall round-headed mill window: its terracotta frame, glazing bars and sill."""
    K.window(x, y, z, w, h, nx, ny, 'round', frame='terra', glass='pane', sill=False, bars=False, depth=0.3)
    spring = h - w / 2
    K.opening('terra', x, y, z, 0.08, spring, nx, ny, 'rect', 0.42)
    for t in (0.5, 1.0):
        K.opening('terra', x, y, z + spring * t - 0.04, w, 0.08, nx, ny, 'rect', 0.44)
    K.relief('terra', x, y, nx, ny, -0.1, 0.38, [(-w / 2 - 0.3, z - 0.38), (w / 2 + 0.3, z - 0.38), (w / 2 + 0.3, z - 0.05), (-w / 2 - 0.3, z - 0.05)])


def disc(role, z, r, out):
    """A round plate on the gate block's front, about the clock's middle."""
    K.relief(role, GC, GY0, 0, -1, -0.1, out, [(r * math.sin(2 * math.pi * k / 32), z + r * math.cos(2 * math.pi * k / 32)) for k in range(32)])


def hand(angle, length, width, out):
    """A clock hand from the middle of the clock, `angle` degrees round from twelve."""
    a = math.radians(angle)
    du, dz = math.sin(a), math.cos(a)
    pu, pz = dz * width / 2, -du * width / 2
    bu, bz = -du * 0.12, CLOCK - dz * 0.12
    tu, tz = du * length, CLOCK + dz * length
    K.relief('iron', GC, GY0, 0, -1, -0.1, out, [(bu - pu, bz - pz), (bu + pu, bz + pz), (tu + pu, tz + pz), (tu - pu, tz - pz)])


def quoins(x, y, sx, sy, z0, z1):
    """The long and short stone blocks up a corner at (x, y), the building lying towards (sx, sy)."""
    for k in range(int((z1 - z0) / 0.6)):
        lx, ly = (0.7, 0.4) if k % 2 else (0.4, 0.7)
        K.box('stone', x - 0.06 * sx, y - 0.06 * sy, x + lx * sx, y + ly * sy, z0 + 0.6 * k, z0 + 0.6 * (k + 1))


def chimney(x, y, z0, h, w, role, cap):
    """A chimney stack with its cap and pot, no two tops in one plane."""
    K.box(role, x - w / 2, y - w / 2, x + w / 2, y + w / 2, z0, z0 + h - 0.1)
    K.box(cap, x - w / 2 - 0.12, y - w / 2 - 0.12, x + w / 2 + 0.12, y + w / 2 + 0.12, z0 + h - 0.25, z0 + h)
    K.box(cap, x - w * 0.15, y - w * 0.15, x + w * 0.15, y + w * 0.15, z0 + h - 0.05, z0 + h + 0.35)


def edges(outline):
    for k in range(len(outline)):
        (ax, ay), (bx, by) = outline[k], outline[(k + 1) % len(outline)]
        length = math.hypot(bx - ax, by - ay)
        yield ax, ay, bx, by, length, (by - ay) / length, -(bx - ax) / length


def swallowtails(outline, z, keep):
    """The swallow-tail merlons along a parapet that stands 0.6 m out, those where keep(x, y)."""
    for ax, ay, bx, by, length, nx, ny in edges(offset_outline(outline, 0.3)):
        n = max(1, int(length / 1.5))
        for j in range(n):
            t = (j + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if keep(x, y):
                K.relief('castle', x, y, nx, ny, -0.22, 0.22, [(-0.42, z), (0.42, z), (0.42, z + 1.25), (0.0, z + 0.8), (-0.42, z + 1.25)])


def corbels(a, b, z, keep):
    """The stone corbels under a parapet that stands 0.6 m out, along a wall from a to b (its face to the right)."""
    (ax, ay), (bx, by) = a, b
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    n = int(length / 0.9)
    for j in range(n):
        t = (j + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if keep(x, y):
            K.side_prism('stone', x, y, nx, ny, 0.32, [(-0.1, z - 1.0), (0.12, z - 1.0), (0.55, z + 0.05), (-0.1, z + 0.05)])


# ------------------------------------------------------------------ the mill: its front range
mill = [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)]
K.box('brick', MX0, MY0, MX1, MY1, -0.2, MH)
K.band('stone', mill, -0.2, 0.9, 0.18)
K.string_course('terra', mill, F1, out=0.3, h=0.35)
K.lombard(mill, MH - 0.8, size=1.1, h=0.6, role='terra', recess='recess')
K.cornice('terra', mill, MH, out=0.7, h=0.8)
K.hip('slate', MX0, MY0, MX1, MY1, MH - 0.05, 2.2, 0.9)
west_bays = [MX0 + (GX0 - MX0) * k / 3 for k in range(4)]
east_bays = [GX1 + (MX1 - GX1) * k / 3 for k in range(4)]
for bays in (west_bays, east_bays):
    for a, b in zip(bays, bays[1:]):
        arched((a + b) / 2, MY0, 1.3, 1.2, 2.8, 0, -1)
        arched((a + b) / 2, MY0, 5.3, 1.2, 2.4, 0, -1)
for x in west_bays[:3] + east_bays[1:]:
    lesena('brick', x, MY0, 0, -1, 0.7, 7.85)
for y in (7.5, 10.5):                                                      # its west end
    arched(MX0, y, 1.3, 1.2, 2.8, -1, 0)
    arched(MX0, y, 5.3, 1.2, 2.4, -1, 0)
lesena('brick', MX0, (MY0 + MY1) / 2, -1, 0, 0.7, 7.85)

# ------------------------------------------------------------------ the gate block: the gateway and its iron gate, the name panel, the clock, the battlements
gate = [(GX0, GY0), (GX1, GY0), (GX1, MY1), (GX0, MY1)]
K.box('brick', GX0, GY0, GX1, MY1, -0.2, GH)
K.box('stone', GX0 - 0.18, GY0 - 0.18, GC - 1.4, GY0, -0.2, 1.0)            # its plinth, broken by the gateway
K.box('stone', GC + 1.4, GY0 - 0.18, GX1 + 0.18, GY0, -0.2, 1.0)
K.box('stone', GX0 - 0.18, GY0, GX0, MY0, -0.2, 1.0)
for x in (GX0, GX1):
    lesena('terra', x, GY0, 0, -1, 0.8, GH - 1.6, w=0.6, out=0.3)
K.portal(GC, GY0, 0.0, 2.8, 4.4, 0, -1, orders=2, shape='round', frame='terra', inner='brick', door='shade')
for k in range(11):
    u = -1.25 + 0.25 * k
    K.box('iron', GC + u - 0.035, GY0 - 0.2, GC + u + 0.035, GY0 - 0.14, 0.0, 3.0 + math.sqrt(1.4 ** 2 - u ** 2) - 0.06)
K.box('iron', GC - 1.38, GY0 - 0.22, GC + 1.38, GY0 - 0.12, 2.0, 2.12)
K.relief('terra', GC, GY0, 0, -1, -0.1, 0.18, [(-2.1, 5.95), (2.1, 5.95), (2.1, 6.95), (-2.1, 6.95)])
K.relief('stone', GC, GY0, 0, -1, -0.1, 0.26, [(-1.85, 6.12), (1.85, 6.12), (1.85, 6.78), (-1.85, 6.78)])
K.string_course('terra', gate, 7.4, out=0.25, h=0.3)
disc('terra', CLOCK, 1.3, 0.2)
disc('clock', CLOCK, 1.05, 0.28)
for k in range(12):
    a = 2 * math.pi * k / 12
    u, z = 0.85 * math.sin(a), CLOCK + 0.85 * math.cos(a)
    K.relief('iron', GC, GY0, 0, -1, -0.1, 0.31, [(u - 0.05, z - 0.05), (u + 0.05, z - 0.05), (u + 0.05, z + 0.05), (u - 0.05, z + 0.05)])
hand(-60, 0.5, 0.12, 0.33)
hand(60, 0.8, 0.08, 0.35)
for s in (-1, 1):
    arched(GC + s * 1.95, GY0, 8.4, 0.6, 1.7, 0, -1)
K.lombard(gate, GH, size=0.9, h=0.5, role='terra', recess='recess')
K.band('brick', gate, GH - 0.05, GH + 0.7, 0.35)
K.merlons(offset_outline(gate, 0.2), GH + 0.6, closed=True, w=0.7, h=1.0, step=1.3, depth=0.26, role='brick')
K.hip('slate', GX0 + 0.2, GY0 + 0.2, GX1 - 0.2, MY1 - 0.2, GH - 0.05, 1.4, 0.0)

# ------------------------------------------------------------------ the weaving sheds: the saw-tooth roofs, the stepped end wall and its windows
shed = [(SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)]
K.box('brick', SX0, SY0, SX1, SY1, -0.2, 6.0)
K.band('stone', shed, -0.2, 0.7, 0.15)
K.string_course('terra', shed, 5.5, out=0.2, h=0.3)
tooth = (SY1 - SY0) / TEETH
for k in range(TEETH):
    ya = SY0 + k * tooth
    K.prism_x('slate', SX0 + 0.1, SX1 + 0.25, [(ya, 5.95), (ya + tooth, 5.95), (ya + tooth, 8.0)])
    arched(SX0, ya + tooth / 2, 1.2, 0.9, 3.0, -1, 0)
ym = (SY0 + SY1) / 2
gable = [(ym - SY0, 5.8), (ym - SY1, 5.8)]
for k in range(TEETH, 0, -1):
    gable += [(ym - (SY0 + k * tooth), 8.15), (ym - (SY0 + (k - 1) * tooth), 6.1)]
K.relief('brick', SX0, ym, -1, 0, -0.2, 0.15, gable)

# ------------------------------------------------------------------ the chimney: its square base, the round shaft with its bands, the crown
chim = [(CHX - 1.4, CHY - 1.4), (CHX + 1.4, CHY - 1.4), (CHX + 1.4, CHY + 1.4), (CHX - 1.4, CHY + 1.4)]
K.box('brick', CHX - 1.4, CHY - 1.4, CHX + 1.4, CHY + 1.4, -0.2, 4.4)
K.band('stone', chim, -0.2, 0.8, 0.15)
K.cornice('terra', chim, 4.4, out=0.35, h=0.6)
K.opening('recess', CHX, CHY - 1.4, 1.1, 1.3, 2.4, 0, -1, 'round', 0.12)
K.opening('recess', CHX - 1.4, CHY, 1.1, 1.3, 2.4, -1, 0, 'round', 0.12)
cp = PL.p(CHX, CHY, 0.0)
lathe('cdShaft', M['cdBrick'], [(1.15 * S, 4.3 * S), (0.75 * S, 23.0 * S)], cp, segs=40)
for k, z in enumerate((8.0, 12.5, 17.0, 21.0)):
    r = 1.15 - 0.4 * (z - 4.3) / 18.7 + 0.08
    lathe(f'cdShaftBand{k}', M['cdTerra'], [(r * S, (z - 0.2) * S), (r * S, (z + 0.2) * S)], cp, segs=40)
lathe('cdCrown', M['cdTerra'], [(0.74 * S, 22.6 * S), (1.0 * S, 23.3 * S), (1.0 * S, 24.2 * S), (0.92 * S, 24.4 * S), (0.6 * S, 24.4 * S)], cp, segs=40)
lathe('cdFlue', M['cdShade'], [(0.55 * S, 24.3 * S), (0.55 * S, 24.43 * S)], cp, segs=24)


# ------------------------------------------------------------------ the castle: the house, its tower and turret
def clear_of_tower_and_turret(x, y):
    return not (TX0 - 0.8 < x < TX1 + 0.8 and TY0 - 0.8 < y < TY1 + 0.8) and math.hypot(x - CX1, y - CY0) > 2.0


body = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.box('castle', CX0, CY0, CX1, CY1, -0.2, CH)
K.box('stone', CX0, CY0 - 0.2, DX - 0.7, CY0, -0.2, 0.9)                     # its plinth, broken by the doorway
K.box('stone', DX + 0.7, CY0 - 0.2, CX1, CY0, -0.2, 0.9)
K.box('stone', CX0 - 0.2, CY0, CX0, CY1 + 0.2, -0.2, 0.9)
K.string_course('stone', body, 4.15, out=0.2, h=0.3)
quoins(CX0, CY1, 1, -1, 0.8, CH - 1.5)
K.band('castle', body, CH - 0.4, CH + 0.7, 0.6)
corbels((CX0, CY0), (CX1, CY0), CH - 0.4, clear_of_tower_and_turret)
corbels((CX0, CY1), (CX0, CY0), CH - 0.4, clear_of_tower_and_turret)
swallowtails(body, CH + 0.6, clear_of_tower_and_turret)
K.hip('slate', CX0 + 0.3, CY0 + 0.3, CX1 - 0.3, CY1 - 0.3, CH - 0.05, 2.4, 0.0)
for x in (16.8, 21.8):
    chimney(x, 2.8, CH, 4.2, 0.8, 'castle', 'stone')
K.portal(DX, CY0, 0.0, 1.4, 2.7, 0, -1, orders=2, shape='pointed', frame='stone', inner='castle', door='door')
K.box('stone', DX - 2.05, CY0 - 0.95, DX + 2.05, CY0 + 0.05, -0.1, 0.22)    # its step
K.balcony(DX, CY0, 4.4, 2.4, 0, -1, depth=0.9, slab='stone', rail='iron')
K.opening('stone', DX, CY0, 4.3, 1.5, 2.75, 0, -1, 'pointed', 0.16)
K.opening('door', DX, CY0, 4.4, 1.0, 2.4, 0, -1, 'pointed', 0.22)
for x in (17.85, 21.55):
    K.gothic_window(x, CY0, 6.0, 0.8, 1.9, 0, -1, 2, frame='stone', glass='pane')
for x in (17.3, 22.2):
    K.window(x, CY0, 1.4, 0.55, 1.6, 0, -1, 'pointed', frame='stone', glass='pane', bars=False, depth=0.3)
for z in (1.6, 6.0):
    K.gothic_window(CX0, 2.7, z, 0.8, 1.9, -1, 0, 2, frame='stone', glass='pane')

tower = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('castle', TX0, TY0, TX1, TY1, -0.2, TH)
K.band('stone', tower, -0.2, 1.1, 0.25)
for z in (5.0, 9.6, 14.2):
    K.string_course('stone', tower, z, out=0.22, h=0.3)
for x, y, sx, sy in ((TX0, TY0, 1, 1), (TX1, TY0, -1, 1), (TX0, TY1, 1, -1)):
    quoins(x, y, sx, sy, 0.9, TH - 1.5)
for x, y, nx, ny in (((TX0 + TX1) / 2, TY0, 0, -1), (TX0, (TY0 + TY1) / 2, -1, 0)):
    for z in (2.0, 6.3):
        K.window(x, y, z, 0.55, 1.8, nx, ny, 'pointed', frame='stone', glass='pane', bars=False, depth=0.3)
    K.gothic_window(x, y, 10.6, 1.0, 2.2, nx, ny, 2, frame='stone', glass='pane')
K.band('castle', tower, TH - 0.4, TH + 0.7, 0.6)
corbels((TX0, TY0), (TX1, TY0), TH - 0.4, lambda x, y: True)
corbels((TX0, TY1), (TX0, TY0), TH - 0.4, lambda x, y: True)
swallowtails(tower, TH + 0.6, lambda x, y: True)
K.hip('slate', TX0 + 0.25, TY0 + 0.25, TX1 - 0.25, TY1 - 0.25, TH - 0.05, 2.0, 0.0)

tp = PL.p(CX1, CY0, 0.0)                                                   # the turret, corbelled out from the corner
lathe('cdTurret', M['cdBrickB'], [(0.25 * S, 3.0 * S), (1.3 * S, 4.8 * S), (1.3 * S, 12.0 * S)], tp, segs=40)
lathe('cdTurretBand', M['cdStone'], [(1.45 * S, 11.8 * S), (1.45 * S, 12.3 * S)], tp, segs=40)
lathe('cdTurretRoof', M['cdSlate'], [(1.6 * S, 12.25 * S), (0.0, 15.8 * S)], tp, segs=40)
for z in (5.4, 8.2):
    ox, oy = CX1 - 0.6 * 1.3, CY0 - 0.8 * 1.3
    K.opening('stone', ox, oy, z - 0.15, 0.75, 1.75, -0.6, -0.8, 'pointed', 0.26)
    K.opening('pane', ox, oy, z, 0.45, 1.4, -0.6, -0.8, 'pointed', 0.34)


# ------------------------------------------------------------------ the castle's park: its wall and railings, the gate piers, the fountain
def park_wall(ya, yb, piers):
    K.box('brick', WX - 0.2, ya, WX + 0.2, yb, -0.2, 0.8)
    K.box('stone', WX - 0.26, ya, WX + 0.26, yb, 0.78, 0.92)
    n = round((yb - ya) / 0.3)
    for k in range(1, n):
        y = ya + (yb - ya) * k / n
        K.box('iron', WX - 0.025, y - 0.025, WX + 0.025, y + 0.025, 0.9, 1.8)
    K.box('iron', WX - 0.04, ya, WX + 0.04, yb, 1.74, 1.82)
    for y in piers:
        K.box('brick', WX - 0.3, y - 0.3, WX + 0.3, y + 0.3, -0.2, 2.0)
        K.box('stone', WX - 0.38, y - 0.38, WX + 0.38, y + 0.38, 2.0, 2.16)


park_wall(-18.6, -9.4, (-18.6, -15.53, -12.47))
park_wall(-7.2, -1.0, (-4.1, -1.0))
for y in (-9.4, -7.2):
    K.box('brick', WX - 0.36, y - 0.36, WX + 0.36, y + 0.36, -0.2, 2.6)
    K.box('stone', WX - 0.44, y - 0.44, WX + 0.44, y + 0.44, 2.6, 2.78)
    K.blob('stone', WX, y, 3.05, 0.3)
fp = PL.p(FX, FY, 0.0)
lathe('cdBasin', M['cdStone'], [(1.6 * S, -0.1 * S), (1.6 * S, 0.55 * S), (1.38 * S, 0.55 * S), (1.38 * S, 0.25 * S)], fp, segs=48)
lathe('cdPool', M['water'], [(1.36 * S, 0.2 * S), (1.36 * S, 0.42 * S)], fp, segs=48)
lathe('cdFountain', M['cdStone'], [(0.24 * S, 0.3 * S), (0.18 * S, 1.0 * S), (0.65 * S, 1.15 * S), (0.7 * S, 1.3 * S), (0.0, 1.3 * S)], fp, segs=32)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.blob('hedge', FX + 3.1 * math.cos(a), FY + 3.1 * math.sin(a), 0.3, 0.45, 0.8)


# ------------------------------------------------------------------ the workers' houses, each in its garden
def shuttered(x, y, z, nx, ny):
    """A house window in its brick frame with a sill, its glazing bars, and the green shutters open beside it."""
    K.window(x, y, z, 0.95, 1.5, nx, ny, frame='brick', glass='pane', bars=False, depth=0.2)
    K.opening('brick', x, y, z, 0.07, 1.5, nx, ny, 'rect', 0.32)
    K.opening('brick', x, y, z + 0.95, 0.95, 0.07, nx, ny, 'rect', 0.34)
    for s in (-1, 1):
        u = s * 0.9
        K.opening('shutter', x - ny * u, y + nx * u, z - 0.05, 0.42, 1.6, nx, ny, 'rect', 0.22)


def house(px):
    x0, x1, y1 = px + 1.1, px + 1.1 + HW, PY1 - 0.6
    y0 = y1 - HD
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('plaster', x0, y0, x1, y1, -0.2, HH)
    K.band('brick', out, -0.2, 0.55, 0.1)                                  # the brick plinth, band and cornice
    K.band('brick', out, 3.3, 3.55, 0.1)
    K.band('brick', out, HH - 0.45, HH - 0.2, 0.18)
    K.band('brick', out, HH - 0.2, HH, 0.32)
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1)):
        K.box('brick', cx - 0.08 * sx, cy - 0.08 * sy, cx + 0.3 * sx, cy + 0.3 * sy, 0.5, HH - 0.45)
    for k in range(10):                                                    # the dentils under the cornice
        x = x0 + 0.6 + (HW - 1.2) * k / 9
        K.box('brick', x - 0.1, y0 - 0.12, x + 0.1, y0 + 0.1, HH - 0.7, HH - 0.45)
    for k in range(8):
        y = y0 + 0.6 + (HD - 1.2) * k / 7
        K.box('brick', x0 - 0.12, y - 0.1, x0 + 0.1, y + 0.1, HH - 0.7, HH - 0.45)
    for z in (0.95, 4.0):
        for u in (-1.35, 1.35):
            shuttered(x0 + HW / 2 + u, y0, z, 0, -1)
    dy = y0 + HD / 2                                                       # the side door, its frame, step and little roof
    shuttered(x0, dy, 4.0, -1, 0)
    K.opening('door', x0, dy, 0.0, 1.0, 2.25, -1, 0, 'rect', 0.26)
    K.relief('brick', x0, dy, -1, 0, -0.1, 0.16, [(-0.75, 0.0), (-0.5, 0.0), (-0.5, 2.25), (0.5, 2.25), (0.5, 0.0), (0.75, 0.0), (0.75, 2.5), (-0.75, 2.5)])
    K.box('stone', x0 - 0.55, dy - 0.7, x0 + 0.05, dy + 0.7, -0.1, 0.18)
    K.side_prism('tile', x0, dy, -1, 0, 1.9, [(-0.1, 3.05), (0.95, 2.7), (0.95, 2.58), (-0.1, 2.93)])
    for s in (-1, 1):
        K.side_prism('iron', x0, dy + s * 0.75, -1, 0, 0.08, [(-0.1, 2.0), (0.06, 2.0), (0.85, 2.62), (-0.1, 2.62)])
    K.hip('tile', x0, y0, x1, y1, HH - 0.05, 1.7, 0.5)
    for cx in (x0 + 1.5, x1 - 1.5):
        chimney(cx, dy + 0.6, HH, 2.8, 0.5, 'brick', 'brick')


for k, px in enumerate(PLOTS):
    house(px)
    for j in range(4):                                                     # the vegetables in rows
        for i in range(7):
            K.blob('veg', px + 1.85 + 0.5 * i, -18.1 + 0.85 * j, 0.1, 0.22, 0.75)
    tree(f'cdFruit{k}', *PL.xy(px + 6.0, -17.9), 3.2 * S, 1.1 * S, mat='cdLeaf')
for x in PLOTS + (PLOTS[-1] + 7.0,):                                       # the hedges between and round the gardens
    K.box('hedge', x - 0.22, PY0, x + 0.22, PY1, -0.1, 0.9)
K.box('hedge', PLOTS[0] - 0.25, PY0 - 0.25, PLOTS[-1] + 7.25, PY0 + 0.25, -0.1, 1.0)
gaps = [PLOTS[0] - 0.25] + [g for px in PLOTS for g in (px + 0.25, px + 1.05)] + [PLOTS[-1] + 7.25]
for xa, xb in zip(gaps[::2], gaps[1::2]):
    K.box('hedge', xa, PY1 - 0.25, xb, PY1 + 0.25, -0.1, 1.0)
for px in PLOTS:                                                           # the gate piers
    for x in (px + 0.25, px + 1.05):
        K.box('brick', x - 0.2, PY1 - 0.2, x + 0.2, PY1 + 0.2, -0.1, 1.3)

# ------------------------------------------------------------------ trees, people
for k, (x, y, h, r) in enumerate(((-18.5, -3.5, 6.0, 2.0), (-17.0, 3.0, 5.0, 1.7), (-16.0, -12.5, 4.5, 1.6), (20.0, 7.5, 7.5, 2.3))):
    tree(f'cdTree{k}', *PL.xy(x, y), h * S, r * S, mat='cdLeaf')
K.people([(0.2, 3.4), (2.4, 2.4), (-12.2, -3.5), (-9.4, -17.68), (-2.3, -16.83), (4.6, -17.68), (11.2, -8.3), (16.4, -5.8), (18.4, -9.6)],
         PL.people_scale(), seed=1878)
K.build({'brick': M['cdBrick'], 'castle': M['cdBrickB'], 'terra': M['cdTerra'], 'recess': M['cdRecess'], 'stone': M['cdStone'],
         'plaster': M['cdPlaster'], 'tile': M['cdTile'], 'slate': M['cdSlate'], 'pane': M['cdPane'], 'shutter': M['cdShutter'],
         'door': M['door'], 'shade': M['cdShade'], 'iron': M['cdIron'], 'clock': M['cdClock'], 'hedge': M['cdHedge'], 'veg': M['cdVeg']})
render('crespi-dadda')
