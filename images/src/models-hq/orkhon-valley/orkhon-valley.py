# The Orkhon Valley's Erdene Zuu monastery in the high-quality look (hq.py, parts.py), laid out in metres,
# its square drawn smaller than it is: the long white wall round the square on its stone footing under a
# grey coping, white stupas standing on it all the way round, each on its pier with its stepped base, its
# bell-shaped dome, its small box, its ringed spire and its gilt top; a gatehouse under a green tiled roof
# in the middle of the front wall and of the left one. Inside, the low white wall round the temples' court
# with its own roofed gate, and the three Zuu temples side by side on their stone platforms: the middle
# one the largest, under two tiers of roof, each with its veranda of dark timber columns before its
# doors and lattice windows, the painted beams and brackets under the eaves, the green glazed hip-and-gable
# roofs with their curling corners, tile rolls, dragon-tail ridge ends and gilt finials. The white
# Tibetan-style Lavrin temple with its rows of dark windows, its dark frieze and its gilt banners; the
# Golden Stupa on its stepped white base, its spire gilded. Gravel paths across the grass; outside, the
# steppe with three white gers, their orange doors and stovepipes, and the track to the gate; visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P orkhon-valley.py -- orkhon-valley-1024.png 1024 orkhon-valley.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.0267)
S = PL.S
rng = random.Random(4720)

H = 34.0                      # the monastery wall's outer face, each way from the middle
WT = 1.2                      # its thickness
WH = 3.2                      # its height
Z0 = 0.05                     # the ground inside
NSTUPA = 10                   # stupas along each side, the corners counted
GATE_X, GATE_Y = 0.0, -4.0    # the gates: in the front wall (-y) at this x, in the left one (-x) at this y
GW = 4.6                      # a gate's opening
PH = 1.0                      # the temples' platforms
RIM = (PLINTH_R - 0.01) / S   # the base's rim (m), where the ground meets the turf's top

M['ezWhite'] = cavity(material('ezWhite', '#efeadf', 0.8, vary='#e5dfd1', vary_scale=12, bump=0.15, bump_scale=220), 0.02, 0.35)
M['ezCoping'] = cavity(material('ezCoping', '#8d8a84', 0.8, vary='#807d77', vary_scale=20, bump=0.2, bump_scale=300), 0.02, 0.4)
M['ezStone'] = cavity(material('ezStone', '#a8a194', 0.85, vary='#9a9387', vary_scale=10, bump=0.35, bump_scale=160), 0.03, 0.45)
M['ezTimber'] = material('ezTimber', '#5a3d2b', 0.7, vary='#4f3524', vary_scale=30, bump=0.15, bump_scale=300)
M['ezShade'] = material('ezShade', '#2c241f', 0.9)
M['ezBeam'] = material('ezBeam', '#3f6f74', 0.6, vary='#386569', vary_scale=40)
M['ezBracket'] = material('ezBracket', '#5a8250', 0.6, vary='#517748', vary_scale=40)
M['ezRoof'] = material('ezRoof', '#3e7a4b', 0.35, vary='#356c41', vary_scale=14, bump=0.1, bump_scale=200, coat=0.3)
M['ezGold'] = material('ezGold', '#dcab48', 0.28, vary='#c99634', vary_scale=20, metallic=1.0)
M['ezFrieze'] = cavity(material('ezFrieze', '#4f4036', 0.85, vary='#45372e', vary_scale=40, bump=0.3, bump_scale=300), 0.02, 0.4)
M['ezFelt'] = material('ezFelt', '#f2eee6', 0.9, vary='#e8e3d8', vary_scale=10, bump=0.2, bump_scale=200)
M['ezRope'] = material('ezRope', '#86735a', 0.8)
M['ezDoor'] = material('ezDoor', '#d9822b', 0.55, vary='#cc7524', vary_scale=30)
M['ezCrown'] = material('ezCrown', '#6b543f', 0.7)
M['ezIron'] = material('ezIron', '#55524e', 0.5, metallic=0.6)
M['ezGrass'] = material('ezGrass', '#88a751', 0.95, vary='#7c9b4a', vary_scale=18, bump=0.4, bump_scale=500)
M['ezSteppe'] = material('ezSteppe', '#9cab5a', 0.95, vary='#a8b064', vary_scale=9, bump=0.45, bump_scale=500)
M['ezGravel'] = material('ezGravel', '#d2c7ab', 0.95, vary='#c4b99c', vary_scale=40, bump=0.5, bump_scale=600)
M['ezTrack'] = material('ezTrack', '#b6a682', 0.95, vary='#a99877', vary_scale=30, bump=0.5, bump_scale=500)
M['ezEarth'] = material('ezEarth', '#a99a74', 0.95, vary='#9b8c69', vary_scale=30, bump=0.5, bump_scale=500)
M['ezSide1'] = material('ezSide1', '#7d6a50', 0.95, vary='#715f47', vary_scale=20, bump=0.4, bump_scale=300)
M['ezSide2'] = material('ezSide2', '#6c5b44', 0.95, vary='#62523d', vary_scale=20, bump=0.4, bump_scale=300)

GERS = [(-13.0, -45.0, 3.3), (12.0, -44.0, 3.0), (-45.0, -13.0, 3.2)]    # (x, y, radius)


# ------------------------------------------------------------------ the ground: grass and gravel paths inside, the steppe outside
def segment_d(x, y, a, b):
    """Distance from (x, y) to the segment a-b."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


PATHS = [((0.0, -H - 1.0), (0.0, -4.0), 1.8), ((-H - 1.0, -4.0), (0.0, -4.0), 1.5), ((-6.0, -4.0), (-6.0, 4.0), 1.8), ((0.0, -4.0), (13.0, -11.0), 1.3),
         ((0.0, -4.0), (25.0, 2.0), 1.3), ((25.0, 2.0), (27.0, 16.0), 1.3), ((-19.0, -4.0), (-19.0, -9.0), 1.2)]
TRACK = [(0.0, -H - 0.5), (1.5, -42.0), (-2.0, -50.0), (-4.0, -60.0)]


def inside(x, y, m=0.0):
    return abs(x) < H - m and abs(y) < H - m


def height(x, y):
    if inside(x, y, -2.5):
        return Z0
    roll = 0.4 * math.sin(x / 17.0 + 1.0) * math.sin(y / 13.0 + 0.4) + 0.25 * math.sin(x / 7.3 - y / 9.1)
    edge = max(abs(x), abs(y)) - H
    rim = min(1.0, max(0.0, (RIM - math.hypot(x, y)) / 6.0))         # the roll dies away over the last 6 m, so the steppe meets the rim level
    return Z0 + roll * min(1.0, max(0.0, (edge - 2.5) / 6.0)) * rim


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    if inside(mx, my):
        return 1 if any(segment_d(mx, my, a, b) < w for a, b, w in PATHS) else 0
    if any(segment_d(mx, my, a, b) < 1.7 for a, b in zip(TRACK, TRACK[1:])):
        return 3
    if any(math.hypot(mx - gx, my - gy) < r + 1.6 for gx, gy, r in GERS):
        return 4
    return 2


def side(z, x, y):
    return 5 if int(z / S / 0.8) % 2 == 0 else 6


ground_tile(lambda x, y: height(x / S, y / S) * S, [M['ezGrass'], M['ezGravel'], M['ezSteppe'], M['ezTrack'], M['ezEarth'], M['ezSide1'], M['ezSide2']],
            pick, rings=300, segs=900, side=side, side_rows=12)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def lath(name, mat, prof, x, y, z, segs=16):
    """A turned piece from (radius, height) pairs in metres."""
    lathe(name, mat, [(r * S, h * S) for r, h in prof], PL.p(x, y, z), segs=segs, smooth=True)


def finial(name, x, y, z, k=1.0):
    """A gilt finial: a lotus foot, a vase, a ball and a tapering point."""
    lath(name, M['ezGold'], [(r * k, h * k) for r, h in ((0.0, 0.0), (0.45, 0.0), (0.5, 0.2), (0.25, 0.45), (0.38, 0.8), (0.3, 1.1), (0.12, 1.25),
                                                        (0.2, 1.45), (0.1, 1.7), (0.03, 2.3), (0.0, 2.35))], x, y, z, 12)


# ------------------------------------------------------------------ the monastery wall and its stupas
def stupa(name, x, y, k=1.0, base=WH + 0.5, spire_mat=None):
    """A white stupa: its stepped base, its bell-shaped dome, the small box over it, the ringed spire and a
    gilt top. Its base starts at `base` metres up (on a wall's pier)."""
    z = base
    for w, h in ((1.4, 0.15), (1.2, 0.35), (1.05, 0.3), (0.9, 0.25)):
        K.box('coping' if h < 0.2 else 'white', x - w * k, y - w * k, x + w * k, y + w * k, z, z + h * k)
        z += h * k
    lath(name + 'Dome', M['ezWhite'], [(r * k, h * k) for r, h in ((0.0, 0.0), (0.72, 0.0), (0.82, 0.18), (0.97, 0.55), (1.02, 0.9), (0.92, 1.15),
                                                                   (0.6, 1.36), (0.0, 1.42))], x, y, z)
    z += 1.36 * k
    K.box('white', x - 0.42 * k, y - 0.42 * k, x + 0.42 * k, y + 0.42 * k, z, z + 0.32 * k)
    K.box('coping', x - 0.5 * k, y - 0.5 * k, x + 0.5 * k, y + 0.5 * k, z + 0.32 * k, z + 0.42 * k)
    z += 0.42 * k
    rings = []
    for i in range(7):
        r = 0.4 - 0.27 * i / 6
        rings += [(r, 0.24 * i), (r * 0.78, 0.24 * i + 0.13)]
    lath(name + 'Spire', spire_mat or M['ezWhite'], [(0.0, 0.0)] + [(r * k, h * k) for r, h in rings] + [(0.0, 1.6 * k)], x, y, z, 12)
    lath(name + 'Shade', M['ezGold'], [(r * k, h * k) for r, h in ((0.0, 0.0), (0.36, 0.02), (0.38, 0.08), (0.12, 0.14), (0.0, 0.16))], x, y, z + 1.5 * k, 12)
    finial(name + 'Top', x, y, z + 1.62 * k, 0.28 * k)


C = H - WT / 2                                                       # the wall's middle line


def at_gate(x, y):
    return (abs(y + C) < 0.1 and abs(x - GATE_X) < GW) or (abs(x + C) < 0.1 and abs(y - GATE_Y) < GW)


SP = [round(-C + 2 * C * i / (NSTUPA - 1), 3) for i in range(NSTUPA)]
STUPAS = sorted(p for p in {(u, -C) for u in SP} | {(u, C) for u in SP} | {(-C, u) for u in SP} | {(C, u) for u in SP} if not at_gate(*p))
for k, (x, y) in enumerate(STUPAS):
    K.box('white', x - 1.25, y - 1.25, x + 1.25, y + 1.25, -0.2, WH + 0.5)        # its pier, wider than the wall and rising over it
    K.box('coping', x - 1.35, y - 1.35, x + 1.35, y + 1.35, WH + 0.35, WH + 0.5)
    K.box('stone', x - 1.4, y - 1.4, x + 1.4, y + 1.4, -0.2, 0.45)
    stupa(f'ezWallStupa{k}', x, y)


def wall_run(x0, y0, x1, y1, h=WH, t=WT, name='wall'):
    """A straight white wall on its stone footing under its grey coping, from (x0, y0) to (x1, y1)."""
    if abs(x1 - x0) > abs(y1 - y0):
        lo, hi = sorted((x0, x1))
        K.box('stone', lo, y0 - t / 2 - 0.15, hi, y0 + t / 2 + 0.15, -0.2, 0.45)
        K.box('white', lo, y0 - t / 2, hi, y0 + t / 2, 0.3, h)
        K.box('coping', lo, y0 - t / 2 - 0.12, hi, y0 + t / 2 + 0.12, h, h + 0.22)
    else:
        lo, hi = sorted((y0, y1))
        K.box('stone', x0 - t / 2 - 0.15, lo, x0 + t / 2 + 0.15, hi, -0.2, 0.45)
        K.box('white', x0 - t / 2, lo, x0 + t / 2, hi, 0.3, h)
        K.box('coping', x0 - t / 2 - 0.12, lo, x0 + t / 2 + 0.12, hi, h, h + 0.22)


wall_run(-C, -C, GATE_X - GW / 2, -C)                                # the front, its gate
wall_run(GATE_X + GW / 2, -C, C, -C)
wall_run(-C, C, C, C)
wall_run(-C, -C, -C, GATE_Y - GW / 2)                                # the left, its gate
wall_run(-C, GATE_Y + GW / 2, -C, C)
wall_run(C, -C, C, C)


def turned(build, cx, cy, deg):
    """Makes something with build(), then turns what it made about (cx, cy)."""
    before = set(bpy.data.objects)
    build()
    c = PL.p(cx, cy, 0.0)
    rot = Matrix.Translation((c.x, c.y, 0.0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation((-c.x, -c.y, 0.0))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = rot @ ob.matrix_world


def gatehouse(name, cx, cy, along_x):
    """A gate through the wall: its white piers on their stone feet, the passage between them, the painted
    beam and the brackets over it, and a green tiled hip-and-gable roof along the wall."""
    w, d = 8.4, 4.2

    def bx(role, u0, v0, u1, v1, z0, z1):                            # u along the wall, v across it
        if along_x:
            K.box(role, cx + u0, cy + v0, cx + u1, cy + v1, z0, z1)
        else:
            K.box(role, cx + v0, cy + u0, cx + v1, cy + u1, z0, z1)

    for sx in (-1, 1):
        u0, u1 = sorted((sx * GW / 2, sx * w / 2))
        bx('white', u0, -d / 2, u1, d / 2, 0.0, 4.6)
        bx('stone', u0 - 0.2, -d / 2 - 0.2, u1 + 0.2, d / 2 + 0.2, -0.2, 0.6)
    bx('beam', -w / 2, -d / 2, w / 2, d / 2, 4.6, 5.5)
    bx('bracket', -w / 2 - 0.35, -d / 2 - 0.35, w / 2 + 0.35, d / 2 + 0.35, 5.5, 5.9)

    def roof():
        K.east_roof(name, M['ezRoof'], cx, cy, 5.85, w + 2.4, d + 2.2, w * 0.5, 2.6, 0.7, gable=0.5, gable_mat=M['ezBeam'], ends='chiwen',
                    ends_mat=M['ezGold'], ridge_h=0.8, roll_r=0.13, roll_step=0.8)
        finial(name + 'Finial', cx, cy, 8.95, 0.5)

    if along_x:
        roof()
    else:
        turned(roof, cx, cy, 90.0)


gatehouse('ezGateFront', GATE_X, -C, True)
gatehouse('ezGateLeft', -C, GATE_Y, False)


# ------------------------------------------------------------------ the temples
def hall(name, cx, cy, w, d, h, roof_h, tiers=1):
    """A Chinese-style temple hall facing the front (-y): on its stone platform with steps, its white walls,
    the veranda of dark timber columns before its doors and lattice windows, the painted beam and the
    brackets under the eaves, and its green tiled hip-and-gable roof (with tiers=2, a skirt roof round a
    raised upper hall first)."""
    K.box('stone', cx - w / 2 - 1.6, cy - d / 2 - 2.2, cx + w / 2 + 1.6, cy + d / 2 + 1.4, -0.2, PH)
    K.box('coping', cx - w / 2 - 1.7, cy - d / 2 - 2.3, cx + w / 2 + 1.7, cy + d / 2 + 1.5, PH - 0.15, PH + 0.05)
    for i, (hw, y0) in enumerate(((2.6, -3.4), (2.4, -2.9))):                        # the steps up to it
        K.box('stone', cx - hw, cy - d / 2 + y0, cx + hw, cy - d / 2 - 2.2, -0.2, PH * (i + 1) / 3)
    fy = cy - d / 2 + 1.8                                                         # the front wall, behind the veranda
    top = PH + h
    K.box('white', cx - w / 2, fy, cx + w / 2, cy + d / 2, PH, top)
    for sx in (-1, 1):                                                            # the side walls run forward to the veranda's front
        x0, x1 = sorted((cx + sx * w / 2, cx + sx * (w / 2 - 0.8)))
        K.box('white', x0, cy - d / 2, x1, fy, PH, top)
    K.box('beam', cx - w / 2 + 0.8, cy - d / 2, cx + w / 2 - 0.8, fy, top - 1.0, top)     # the painted beam over the veranda
    K.band('beam', rect(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2), top - 1.0, top, 0.06)
    K.band('bracket', rect(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2), top, top + 0.5, 0.45)
    n = max(3, int((w - 1.6) / 2.6) + 1)
    for k in range(n):                                                            # the veranda's columns
        x = cx - w / 2 + 1.3 + (w - 2.6) * k / (n - 1)
        cylinder(f'{name}Col{k}', M['ezTimber'], 0.22 * S, (h - 1.0) * S, PL.p(x, cy - d / 2 + 0.4, PH), segs=12)
        K.box('stone', x - 0.35, cy - d / 2 + 0.05, x + 0.35, cy - d / 2 + 0.75, PH, PH + 0.18)
    K.opening('timber', cx, fy, PH, 2.6, min(3.4, h - 1.4), 0.0, -1.0, 'rect', 0.2)          # the doors, their lattice above, the windows
    K.opening('shade', cx, fy, PH + min(3.4, h - 1.4) * 0.55, 2.2, min(3.4, h - 1.4) * 0.38, 0.0, -1.0, 'rect', 0.3)
    for sx in (-1, 1):
        for u in (0.3, 0.68):
            x = cx + sx * (1.6 + (w / 2 - 2.2) * u)
            if abs(x - cx) < w / 2 - 1.3:
                K.opening('timber', x, fy, PH + 1.0, 1.5, 1.9, 0.0, -1.0, 'rect', 0.2)
                K.opening('shade', x, fy, PH + 1.15, 1.2, 1.6, 0.0, -1.0, 'rect', 0.3)
    for v in (-0.25, 0.25):                                                       # small windows in the left wall
        K.opening('timber', cx - w / 2, cy + d * v, PH + 1.6, 1.0, 1.4, -1.0, 0.0, 'rect', 0.2)
        K.opening('shade', cx - w / 2, cy + d * v, PH + 1.7, 0.8, 1.2, -1.0, 0.0, 'rect', 0.3)
    z = top + 0.45
    if tiers == 2:
        K.east_roof(name + 'Skirt', M['ezRoof'], cx, cy, z, w + 3.2, d + 3.0, w * 0.75, 2.2, 0.8, ridge_h=0.6, roll_r=0.15, roll_step=0.9)
        uw, ud = w - 4.4, d - 4.6
        K.box('white', cx - uw / 2, cy - ud / 2, cx + uw / 2, cy + ud / 2, z, z + 3.8)
        K.band('beam', rect(cx - uw / 2, cy - ud / 2, cx + uw / 2, cy + ud / 2), z + 3.0, z + 3.8, 0.06)
        K.band('bracket', rect(cx - uw / 2, cy - ud / 2, cx + uw / 2, cy + ud / 2), z + 3.8, z + 4.25, 0.4)
        for k in range(5):
            K.opening('shade', cx - uw / 2 + uw * (k + 0.5) / 5, cy - ud / 2, z + 1.4, 0.9, 1.2, 0.0, -1.0, 'rect', 0.3)
        z += 4.25
        w, d = uw, ud
    K.east_roof(name + 'Roof', M['ezRoof'], cx, cy, z, w + 3.2, d + 3.0, w * 0.55, roof_h, 0.9, gable=0.5, gable_mat=M['ezBeam'], ends='chiwen',
                ends_mat=M['ezGold'], ridge_h=1.0, roll_r=0.16, roll_step=0.9)
    finial(name + 'Finial', cx, cy, z + roof_h + 0.6, 0.9)


CY0, CY1, CX0, CX1, CG = 5.0, 32.0, -32.2, 20.2, -6.0                        # the temples' court, its gate's x
for (x0, y0, x1, y1) in ((CX0, CY0, CG - 2.5, CY0), (CG + 2.5, CY0, CX1, CY0), (CX0, CY1, CX1, CY1), (CX0, CY0, CX0, CY1), (CX1, CY0, CX1, CY1)):
    wall_run(x0, y0, x1, y1, h=2.4, t=0.8)
for sx in (-1, 1):                                                             # its gate, under a little roof
    x0, x1 = sorted((CG + sx * 2.1, CG + sx * 2.9))
    K.box('white', x0, CY0 - 1.2, x1, CY0 + 1.2, 0.0, 3.6)
K.box('beam', CG - 2.9, CY0 - 1.2, CG + 2.9, CY0 + 1.2, 3.6, 4.2)
K.east_roof('ezCourtGate', M['ezRoof'], CG, CY0, 4.2, 7.6, 3.8, 3.4, 1.8, 0.5, gable=0.5, gable_mat=M['ezBeam'], ridge_h=0.6, roll_r=0.11,
            roll_step=0.7)
hall('ezWestZuu', -23.5, 20.5, 12.0, 10.0, 5.4, 3.8)
hall('ezGolZuu', -6.0, 21.5, 16.0, 12.5, 5.8, 4.0, tiers=2)
hall('ezEastZuu', 11.5, 20.5, 12.0, 10.0, 5.4, 3.8)
for x in (-12.0, 0.0):                                                         # two small stupas before the middle temple
    K.box('stone', x - 1.0, 9.6 - 1.0, x + 1.0, 9.6 + 1.0, -0.2, 0.5)
    stupa(f'ezCourtStupa{x}', x, 9.6, 0.75, 0.5)
for k, x in enumerate((-26.0, -19.5)):                                         # the khans' tomb stupas outside the court
    K.box('stone', x - 2.0, 0.0, x + 2.0, 3.6, -0.2, 0.7)
    stupa(f'ezTomb{k}', x, 1.8, 1.05, 0.7)
hall('ezDalaiLama', -19.0, -16.5, 9.0, 7.0, 4.4, 3.0)                           # the Dalai Lama temple


def footing(name, cx, cy, w, d):
    """The stone footing of a temple long gone: its low platform, grass on it, the bases of its columns."""
    K.band('stone', rect(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2), -0.2, 0.55, 0.6)
    for i in range(4):
        for j in range(3):
            if (i + j) % 3:
                x, y = cx - w / 2 + 1.2 + (w - 2.4) * i / 3, cy - d / 2 + 1.2 + (d - 2.4) * j / 2
                K.box('stone', x - 0.35, y - 0.35, x + 0.35, y + 0.35, -0.1, 0.35 + 0.25 * ((i * 7 + j * 3) % 3))


footing('ezRuin0', 7.5, -24.0, 9.0, 7.0)
footing('ezRuin1', -26.5, -27.5, 7.0, 6.0)

# the Lavrin temple, in the Tibetan manner: white walls, rows of dark windows, the dark frieze, gilt banners
LX, LY, LW, LD, LH = 26.8, 22.0, 9.5, 9.0, 8.6
K.box('white', LX - LW / 2, LY - LD / 2, LX + LW / 2, LY + LD / 2, -0.2, LH)
K.band('stone', rect(LX - LW / 2, LY - LD / 2, LX + LW / 2, LY + LD / 2), -0.2, 0.6, 0.15)
K.band('frieze', rect(LX - LW / 2, LY - LD / 2, LX + LW / 2, LY + LD / 2), LH - 1.2, LH - 0.2, 0.08)
K.band('coping', rect(LX - LW / 2, LY - LD / 2, LX + LW / 2, LY + LD / 2), LH - 0.2, LH + 0.3, 0.2)
K.box('coping', LX - LW / 2 + 0.3, LY - LD / 2 + 0.3, LX + LW / 2 - 0.3, LY + LD / 2 - 0.3, LH - 0.3, LH + 0.1)
for zz in (1.6, 4.6):
    for k in range(4):
        x = LX - LW / 2 + LW * (k + 0.5) / 4
        if zz > 2 or k in (0, 3):
            K.opening('frieze', x, LY - LD / 2, zz - 0.1, 1.3, 1.9, 0.0, -1.0, 'trap', 0.2)
            K.opening('shade', x, LY - LD / 2, zz, 1.0, 1.6, 0.0, -1.0, 'trap', 0.3)
    for k in range(3):
        y = LY - LD / 2 + LD * (k + 0.5) / 3
        K.opening('frieze', LX - LW / 2, y, zz - 0.1, 1.3, 1.9, -1.0, 0.0, 'trap', 0.2)
        K.opening('shade', LX - LW / 2, y, zz, 1.0, 1.6, -1.0, 0.0, 'trap', 0.3)
K.box('timber', LX - 1.9, LY - LD / 2 - 1.6, LX + 1.9, LY - LD / 2, 2.9, 3.3)          # the porch over its door
for sx in (-1, 1):
    cylinder(f'ezLavrinCol{sx}', M['ezTimber'], 0.18 * S, 2.9 * S, PL.p(LX + sx * 1.6, LY - LD / 2 - 1.3, 0.0), segs=10)
K.opening('timber', LX, LY - LD / 2, 0.0, 1.8, 2.6, 0.0, -1.0, 'rect', 0.25)
for sx in (-1, 1):
    for sy in (-1, 1):
        lath(f'ezBanner{sx}{sy}', M['ezGold'], ((0.0, 0.0), (0.32, 0.0), (0.34, 0.2), (0.3, 1.1), (0.4, 1.2), (0.12, 1.35), (0.05, 1.6), (0.0, 1.62)),
             LX + sx * (LW / 2 - 0.6), LY + sy * (LD / 2 - 0.6), LH + 0.1, 12)
finial('ezLavrinTop', LX, LY, LH + 0.1, 0.8)

# the Golden Stupa on its stepped white base, its spire gilded
GX, GY = 18.0, -14.0
for w, z0, z1 in ((4.6, -0.2, 1.0), (3.9, 1.0, 2.0), (3.4, 2.0, 2.7), (3.0, 2.7, 3.2)):
    K.box('white', GX - w, GY - w, GX + w, GY + w, z0, z1)
for k in range(4):                                                             # a gilt plaque on each face of its base
    a = k * math.pi / 2
    nx, ny = round(math.cos(a)), round(math.sin(a))
    K.opening('gold', GX + nx * 3.9, GY + ny * 3.9, 1.25, 1.0, 0.6, nx, ny, 'round', 0.2)
stupa('ezGolden', GX, GY, 2.0, 3.2, M['ezGold'])

# ------------------------------------------------------------------ the gers outside on the steppe
for k, (gx, gy, r) in enumerate(GERS):
    z = PL.p(gx, gy, height(gx, gy)).z
    cylinder(f'ezGer{k}', M['ezFelt'], r * S, 1.75 * S, (*PL.xy(gx, gy), z), segs=40)
    for zz in (0.45, 1.25):
        cylinder(f'ezGerRope{k}{zz}', M['ezRope'], (r + 0.04) * S, 0.1 * S, (*PL.xy(gx, gy), z + zz * S), segs=40)
    lath(f'ezGerRoof{k}', M['ezFelt'], ((r + 0.15, 0.0), (r + 0.12, 0.1), (r * 0.6, 0.62), (0.75, 1.12), (0.6, 1.16)), gx, gy, height(gx, gy) + 1.65, 40)
    lath(f'ezGerCrown{k}', M['ezCrown'], ((0.78, 0.0), (0.78, 0.16), (0.55, 0.2), (0.0, 0.2)), gx, gy, height(gx, gy) + 2.7, 24)
    cylinder(f'ezGerPipe{k}', M['ezIron'], 0.1 * S, 1.3 * S, PL.p(gx + 0.3, gy + 0.2, height(gx, gy) + 2.6), segs=10)
    nx, ny = -0.45, -0.89                                                      # its door, turned to the south (toward the camera)
    K.opening('timber', gx + nx * r, gy + ny * r, height(gx, gy), 1.2, 1.55, nx, ny, 'rect', 0.3)
    K.opening('door', gx + nx * r, gy + ny * r, height(gx, gy) + 0.05, 0.9, 1.35, nx, ny, 'rect', 0.4)

# ------------------------------------------------------------------ visitors and monks
def stand(x, y):
    """Where a figure stands: on a temple's platform, or on the ground."""
    if 13.0 < y < 29.0 and -31.0 < x < 19.0:
        return height(x, y) + PH
    return height(x, y)


spots = [(0.5, -39.0), (-1.0, -27.0), (1.2, -15.0), (-3.0, -4.5), (-6.5, 1.5), (-9.0, 8.0), (-5.0, 12.5), (12.0, -10.5), (23.5, -16.5), (-30.0, -3.5),
         (-10.0, -43.0), (9.0, -41.0), (-41.5, -15.0), (26.0, 15.5), (-21.0, 14.0), (-19.0, -9.0)]
K.people([(x, y, stand(x, y)) for x, y in spots], PL.people_scale(), seed=4720)
K.build({'white': M['ezWhite'], 'coping': M['ezCoping'], 'stone': M['ezStone'], 'timber': M['ezTimber'], 'shade': M['ezShade'], 'beam': M['ezBeam'],
         'bracket': M['ezBracket'], 'gold': M['ezGold'], 'frieze': M['ezFrieze'], 'door': M['ezDoor']})
render('orkhon-valley')
