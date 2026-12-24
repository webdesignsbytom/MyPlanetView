# Biertan fortified church, Romania, in the high-quality look (hq.py, parts.py), laid out in metres, its
# hill and its rings drawn smaller and closer. On the hill's flat top the Gothic hall church: its white
# walls, stepped buttresses, tall pointed windows of three lights, the west portal in its orders and the
# south door, the steep tiled roof and its gable, the narrower choir with its three-sided end. Round it the
# inner ring of walls with loopholes and a tiled coping, the gatehouse, the bell tower and the clock
# tower with their timber galleries and steep roofs (the clock tower's spire with its four corner
# turrets and its clock faces), two more towers behind; gravestones in the churchyard. Lower down the
# slope the outer ring with its gate tower and two more towers. The covered wooden stair climbing its
# bank from the village square to the gate: its steps, posts, side boards and shingled roof. At the
# hill's foot Saxon houses, gable end to the street, in their colours, with a gateway between two of
# them; the cobbled street and square, lime trees, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P biertan.py -- biertan-1024.png 1024 biertan.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.042, origin=(2.0, 2.0))
S = PL.S
M['btWall'] = cavity(rubble('btWall', '#d9d0be', '#beb39e', 0.7, 0.45, S, vary='#cfc5b0'), 0.03, 0.4)
M['btPlaster'] = cavity(material('btPlaster', '#eee8dc', 0.75, vary='#e4ddcf', vary_scale=12, bump=0.1, bump_scale=200), 0.02, 0.35)
M['btTrim'] = cavity(material('btTrim', '#cdbf9f', 0.7, vary='#c0b291', vary_scale=20, bump=0.15, bump_scale=150), 0.02, 0.4)
M['btTiles'] = banded(material('btTiles', '#a95e42', 0.7, vary='#b86c4d', vary_scale=24, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.25 * S), strength=0.25)
M['btShingle'] = banded(material('btShingle', '#6f5038', 0.8, vary='#7d5c41', vary_scale=24, bump=0.2, bump_scale=200), 'Z', 0.314 / (0.2 * S), strength=0.3)
M['btGrass'] = material('btGrass', '#7fae4e', 0.9, vary='#729f46', vary_scale=7, bump=0.4, bump_scale=300)
M['btSlope'] = material('btSlope', '#6e9c45', 0.9, vary='#7aa84c', vary_scale=9, bump=0.5, bump_scale=300)
M['btCobble'] = cavity(rubble('btCobble', '#bdb3a2', '#968c7b', 0.35, 0.3, S, vary='#ada392'), 0.02, 0.4)
M['btEarth'] = material('btEarth', '#b49f7f', 0.95, vary='#a69173', vary_scale=12, bump=0.5, bump_scale=400)
M['btClock'] = material('btClock', '#f2efe6', 0.5)
for name, colour, vary in (('hYellow', '#e8d08f', '#dec584'), ('hGreen', '#b5c9a0', '#a9bd94'), ('hBlue', '#a9bfd2', '#9db3c6'), ('hPeach', '#ebcaa9', '#e0be9c')):
    M[name] = cavity(material(name, colour, 0.8, vary=vary, vary_scale=12, bump=0.1, bump_scale=200), 0.02, 0.35)
Z0 = 0.05
HC, A, B = (2.0, 6.5), 22.5, 17.0              # the hill's middle and the outer ring's half-widths
HT, HO = 7.0, 5.0                               # the hill's flat top and the ledge of the outer ring
SA, SB = (-6.5, -20.5), (4.5, -13.5)           # the covered stair's foot and top
SL = math.hypot(SB[0] - SA[0], SB[1] - SA[1])
SU = ((SB[0] - SA[0]) / SL, (SB[1] - SA[1]) / SL)
SN = (-SU[1], SU[0])


def tq(x, y):
    return math.hypot((x - HC[0]) / A, (y - HC[1]) / B)


def hill(x, y):
    t = tq(x, y)
    if t <= 0.74:
        return HT
    if t <= 0.97:
        return HT - (HT - HO) * (t - 0.74) / 0.23
    if t <= 1.05:
        return HO
    if t <= 1.4:
        return HO * (0.5 + 0.5 * math.cos(math.pi * (t - 1.05) / 0.35))
    return 0.0


def along(x, y):
    """Where a point lies along the covered stair (0 at its foot, 1 at its top) and how far from its middle."""
    return ((x - SA[0]) * SU[0] + (y - SA[1]) * SU[1]) / SL, abs((x - SA[0]) * SN[0] + (y - SA[1]) * SN[1])


def gh(x, y):
    """The ground's height in metres: the hill, and the bank the covered stair climbs."""
    h = hill(x, y)
    s, d = along(x, y)
    if -0.05 < s < 1.15:
        h = max(h, HO * min(1.0, max(0.0, s)) - 0.35 - max(0.0, d - 1.8) * 1.1)
    return h


def near_church(x, y, m):
    return -11.0 - m < x < 15.5 + m and 1.5 - m < y < 11.5 + m


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if -27.5 < my < -22.0 or (my < -18.0 and -10.0 < mx < -3.0):
        return 1
    s, d = along(mx, my)
    if -0.05 < s < 1.15 and d < 2.4:
        return 3
    if tq(mx, my) < 0.74 and (near_church(mx, my, 1.4) or (abs(mx - 4.8) < 0.9 and my < 1.5)):
        return 3
    if nz < 0.82:
        return 2
    return 0


land = ground_tile(lambda x, y: (Z0 + gh(x / S + PL.ox, y / S + PL.oy)) * S, [M['btGrass'], M['btCobble'], M['btSlope'], M['btEarth']], pick,
                   rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ellipse(a, b, ang):
    return HC[0] + a * math.cos(ang), HC[1] + b * math.sin(ang)


# ------------------------------------------------------------------ the rings of walls, their loopholes and tiled copings
def ring_wall(t, z0, z1, n, thick=1.0):
    a, b = A * t, B * t
    roof = K.bm('tiles')
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        o0, o1 = ellipse(a + thick / 2, b + thick / 2, a0), ellipse(a + thick / 2, b + thick / 2, a1)
        i0, i1 = ellipse(a - thick / 2, b - thick / 2, a0), ellipse(a - thick / 2, b - thick / 2, a1)
        K.solid('wall', [o0, o1, i1, i0], z0, z1)
        loops = []
        for ang in (a0, a1):
            pts = [ellipse(a + thick / 2 + 0.35, b + thick / 2 + 0.35, ang), ellipse(a - thick / 2 - 0.35, b - thick / 2 - 0.35, ang)]
            mid = ellipse(a, b, ang)
            loops.append([roof.verts.new(PL.p(*pts[0], z1 - 0.1)), roof.verts.new(PL.p(*pts[1], z1 - 0.1)), roof.verts.new(PL.p(*mid, z1 + 0.75))])
        add_prism(roof, loops[0], loops[1])
        if k % 2 == 0:
            am = (a0 + a1) / 2
            x, y = ellipse(a + thick / 2, b + thick / 2, am)
            nx, ny = math.cos(am) / (a + thick / 2), math.sin(am) / (b + thick / 2)
            ln = math.hypot(nx, ny)
            K.opening('shadow', x, y, z1 - 1.9, 0.3, 0.9, nx / ln, ny / ln, 'rect', 0.3)


ring_wall(0.72, HT - 1.2, HT + 5.0, 64)
ring_wall(1.0, HO - 1.0, HO + 4.2, 80)


# ------------------------------------------------------------------ the towers, their timber galleries and steep roofs
def tower(cx, cy, w, z0, zs, gallery, rise, slits=3):
    K.box('wall', cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, z0, zs)
    K.band('trim', rect(cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2), zs - 0.35, zs, 0.15)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)):
        for k in range(slits):
            K.opening('shadow', cx + nx * w / 2, cy + ny * w / 2, z0 + 2.5 + (zs - z0 - 4.0) * (k + 0.5) / slits, 0.3, 1.1, nx, ny, 'rect', 0.3)
    top = zs
    if gallery:
        g = w / 2 + 0.6
        K.box('wood', cx - g, cy - g, cx + g, cy + g, zs, zs + gallery)
        for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
            for u in (-w / 3, 0.0, w / 3):
                K.opening('shadow', cx + nx * g - ny * u, cy + ny * g + nx * u, zs + gallery * 0.35, 0.55, gallery * 0.4, nx, ny, 'rect', 0.25)
                K.box('wood', cx + nx * (w / 2) - ny * u - 0.15 + nx * 0.3, cy + ny * (w / 2) + nx * u - 0.15 + ny * 0.3,
                      cx + nx * (w / 2) - ny * u + 0.15 + nx * 0.3, cy + ny * (w / 2) + nx * u + 0.15 + ny * 0.3, zs - 0.7, zs)
        top = zs + gallery
        w = 2 * g
    K.hip('tiles', cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, top, rise, over=0.45)
    return top


bx, by = ellipse(A * 0.72, B * 0.72, math.radians(135.0))                 # the bell tower
tower(bx, by, 6.0, HT - 2.5, HT + 12.0, 2.8, 8.0, slits=4)
cx_, cy_ = ellipse(A * 0.72, B * 0.72, math.radians(-35.0))               # the clock tower, its spire and corner turrets, its clock faces
ctop = tower(cx_, cy_, 5.0, HT - 2.0, HT + 12.0, 2.4, 1.3)
K.hip('tiles', cx_ - 1.9, cy_ - 1.9, cx_ + 1.9, cy_ + 1.9, ctop + 0.6, 10.5, over=0.2)
for dx in (-2.75, 2.75):
    for dy in (-2.75, 2.75):
        K.hip('tiles', cx_ + dx - 0.55, cy_ + dy - 0.55, cx_ + dx + 0.55, cy_ + dy + 0.55, ctop - 0.1, 3.2, over=0.08)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    q = (cx_ + nx * 2.55, cy_ + ny * 2.55, HT + 9.6)
    cylinder(f'clock{nx:+.0f}{ny:+.0f}', M['btClock'], 1.0 * S, 0.12 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(PL.p(*q)) @ rot)
    annulus(f'clockRim{nx:+.0f}{ny:+.0f}', M['iron'], 1.1 * S, 0.95 * S, 0.0, 0.16 * S, segs=32, matrix=Matrix.Translation(PL.p(*q)) @ rot)
    c = PL.p(q[0] + nx * 0.2, q[1] + ny * 0.2, q[2])
    bar(f'clockHour{nx:+.0f}{ny:+.0f}', M['iron'], c, PL.p(q[0] + nx * 0.2 - ny * 0.45, q[1] + ny * 0.2 + nx * 0.45, q[2] + 0.2), 0.1 * S)
    bar(f'clockMinute{nx:+.0f}{ny:+.0f}', M['iron'], c, PL.p(q[0] + nx * 0.2, q[1] + ny * 0.2, q[2] + 0.75), 0.08 * S)
for ang, w, zs, rise in ((95.0, 4.5, HT + 8.0, 5.0), (60.0, 4.5, HT + 9.0, 6.0)):
    x, y = ellipse(A * 0.72, B * 0.72, math.radians(ang))
    tower(x, y, w, HT - 1.5, zs, 0.0, rise, slits=2)
gx, gy = ellipse(A, B, math.radians(-80.0))                                 # the outer gate tower
tower(gx, gy, 6.5, 2.0, HO + 9.0, 2.5, 7.0, slits=2)
for nx, ny in ((0.0, -1.0), (0.0, 1.0)):
    K.opening('trim', gx, gy + ny * 3.25, HO - 0.1, 3.0, 4.0, nx, ny, 'round', 0.3)
    K.opening('shadow', gx, gy + ny * 3.25, HO, 2.4, 3.6, nx, ny, 'round', 0.42)
for ang, zs in ((-30.0, HO + 8.0), (-165.0, HO + 7.0)):
    x, y = ellipse(A, B, math.radians(ang))
    tower(x, y, 5.0, HO - 2.0, zs, 2.0, 6.0, slits=2)
ix, iy = ellipse(A * 0.72, B * 0.72, math.radians(-80.0))                  # the inner gatehouse
K.box('wall', ix - 1.6, iy - 1.2, ix + 1.6, iy + 1.2, HT - 1.5, HT + 6.5)
K.hip('tiles', ix - 1.6, iy - 1.2, ix + 1.6, iy + 1.2, HT + 6.5, 2.4, over=0.4)
K.opening('shadow', ix, iy - 1.2, HT - 0.3, 1.8, 3.0, 0.0, -1.0, 'round', 0.4)

# ------------------------------------------------------------------ the church: nave, choir, buttresses, windows, portals, the steep roof
NAVE = rect(-11.0, 1.5, 7.0, 11.5)
CHOIR = [(7.0, 2.5), (13.0, 2.5), (15.5, 4.8), (15.5, 8.2), (13.0, 10.5), (7.0, 10.5)]
K.box('plaster', -11.0, 1.5, 7.0, 11.5, HT - 0.6, HT + 10.0)
K.solid('plaster', CHOIR, HT - 0.6, HT + 9.4)
K.band('trim', NAVE, HT - 0.6, HT + 0.6, 0.15)
K.band('trim', NAVE, HT + 9.6, HT + 10.0, 0.3)
K.band('trim', CHOIR, HT - 0.6, HT + 0.6, 0.15)
K.band('trim', CHOIR, HT + 9.0, HT + 9.4, 0.3)
K.prism_x('tiles', -11.0, 7.4, [(1.0, HT + 9.9), (12.0, HT + 9.9), (6.5, HT + 18.5)])
K.prism_x('plaster', -11.4, -10.8, [(1.5, HT + 10.0), (11.5, HT + 10.0), (6.5, HT + 18.1)])
K.prism_x('tiles', 7.0, 13.0, [(2.1, HT + 9.3), (10.9, HT + 9.3), (6.5, HT + 16.0)])
K.polygon_roof('tiles', [(13.0, 2.1), (15.9, 4.65), (15.9, 8.35), (13.0, 10.9)], (13.0, 6.5, HT + 16.0), HT + 9.3)
for z, xs in ((12.6, (-8.5, -5.0, -1.5, 2.0, 5.5)), (15.4, (-6.75, -3.25, 0.25, 3.75))):   # the little dormers that air the roof
    for x in xs:
        K.dormer(x, 1.0 + (z - 9.9) / 1.5636, HT + z, 0.9, 0.75, 0.0, -1.0, wall='trim', roof='tiles', glass='shadow', out=1.0)
for x in (-10.6, -6.0, -1.5, 3.0, 6.6):
    K.buttress(x, 1.5, 0.0, -1.0, 1.0, 1.8, HT + 9.0, steps=3, role='trim', z0=HT - 0.4)
for y in (1.9, 11.1):
    K.buttress(-11.0, y, -1.0, 0.0, 1.0, 1.8, HT + 9.0, steps=3, role='trim', z0=HT - 0.4)
for x in (-8.3, 0.75, 4.8):
    K.gothic_window(x, 1.5, HT + 3.2, 2.0, 5.2, 0.0, -1.0, lights=3, frame='trim', glass='glass')
K.portal(-3.75, 1.5, HT, 1.5, 2.8, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='plaster', door='door')
K.gothic_window(-3.75, 1.5, HT + 5.4, 1.2, 2.8, 0.0, -1.0, lights=2, frame='trim', glass='glass')
K.portal(-11.0, 6.5, HT, 1.8, 3.4, -1.0, 0.0, orders=3, shape='pointed', frame='trim', inner='plaster', door='door')
K.gothic_window(-11.0, 6.5, HT + 5.4, 2.2, 3.8, -1.0, 0.0, lights=3, frame='trim', glass='glass')
for y, z in ((4.6, HT + 11.8), (8.4, HT + 11.8), (6.5, HT + 14.4)):
    K.opening('shadow', -11.4, y, z, 0.5, 1.2, -1.0, 0.0, 'rect', 0.3)
K.gothic_window(10.0, 2.5, HT + 3.0, 1.6, 5.0, 0.0, -1.0, lights=2, frame='trim', glass='glass')
K.gothic_window(14.25, 3.65, HT + 3.0, 1.4, 5.0, 0.677, -0.736, lights=2, frame='trim', glass='glass')
for x, y, nx, ny in ((13.0, 2.5, 0.0, -1.0), (15.5, 4.8, 0.95, -0.3)):
    K.buttress(x, y, nx, ny, 0.9, 1.5, HT + 8.4, steps=3, role='trim', z0=HT - 0.4)
for k in range(10):                                                         # gravestones in the churchyard
    x, y = -9.0 + 1.9 * k, -1.4 - 0.9 * (k % 2)
    K.box('trim', x - 0.35, y - 0.1, x + 0.35, y + 0.1, HT - 0.2, HT + 0.85)


# ------------------------------------------------------------------ the covered stair: steps, posts, side boards, shingled roof
def sweep(role, prof):
    """A shape across the stair, (across, up) points, run from its foot to its top."""
    bm = K.bm(role)
    loops = []
    for (px, py), pz in ((SA, Z0), (SB, HO)):
        loops.append([bm.verts.new(PL.p(px + SN[0] * u, py + SN[1] * u, pz + v)) for u, v in prof])
    add_prism(bm, loops[0], loops[1])


N_STEPS = 24
for k in range(N_STEPS):
    s = (k + 0.5) / N_STEPS
    z = Z0 + (HO - Z0) * (k + 1) / N_STEPS
    K.turned_box('wood', SA[0] + SU[0] * SL * s, SA[1] + SU[1] * SL * s, SL / N_STEPS + 0.02, 2.2, z - 0.6, z, math.atan2(SU[1], SU[0]))
for side in (-1.0, 1.0):
    sweep('wood', [(side * 1.1, -0.5), (side * 1.28, -0.5), (side * 1.28, 1.0), (side * 1.1, 1.0)])
    for k in range(7):
        s = k / 6
        x, y, z = SA[0] + SU[0] * SL * s + SN[0] * side * 1.2, SA[1] + SU[1] * SL * s + SN[1] * side * 1.2, Z0 + (HO - Z0) * s
        K.box('wood', x - 0.13, y - 0.13, x + 0.13, y + 0.13, z - 0.4, z + 2.6)
sweep('shingle', [(-1.75, 2.5), (1.75, 2.5), (1.75, 2.62), (0.0, 3.55), (-1.75, 2.62)])


# ------------------------------------------------------------------ the Saxon houses at the hill's foot, the gateway, lime trees, people
def house(x0, x1, y0, y1, h, wall):
    xc, rise = (x0 + x1) / 2, (x1 - x0) * 0.62
    K.box(wall, x0, y0, x1, y1, -0.3, h)
    K.band('trim', rect(x0, y0, x1, y1), -0.3, 0.6, 0.1)
    K.prism_y(wall, y0 - 0.15, y0 + 0.4, [(x0, h - 0.05), (x1, h - 0.05), (xc, h + rise - 0.45)])
    K.prism_y('tiles', y0, y1 + 0.5, [(x0 - 0.45, h - 0.1), (x1 + 0.45, h - 0.1), (xc, h + rise + 0.1)])
    for u in (-1.4, 1.4):
        K.window(xc + u, y0, 1.1, 0.9, 1.3, 0.0, -1.0, 'rect', frame='trim', glass='glass', depth=0.2)
    K.window(xc, y0 - 0.15, h + 0.8, 0.6, 0.8, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=False, depth=0.2)
    for k in range(int((y1 - y0 - 2.0) / 3.0)):
        K.window(x0, y0 + 2.5 + 3.0 * k, 1.1, 0.9, 1.3, -1.0, 0.0, 'rect', frame='trim', glass='glass', depth=0.2)


for x0, x1, y0, y1, wall in ((-22.5, -17.0, -21.5, -12.5, 'hYellow'), (-15.0, -10.0, -22.0, -15.5, 'hBlue'), (12.0, 17.0, -21.0, -13.5, 'hGreen'),
                             (19.5, 25.0, -19.0, -10.5, 'hPeach')):
    house(x0, x1, y0, y1, 3.6, wall)
K.box('hPeach', -17.0, -21.2, -15.0, -20.8, -0.3, 3.0)                     # the gateway between two houses
K.opening('wood', -16.0, -21.2, 0.0, 1.6, 2.5, 0.0, -1.0, 'round', 0.3)
K.prism_x('tiles', -17.1, -14.9, [(-21.5, 2.95), (-20.5, 2.95), (-21.0, 3.5)])
for k, (x, y, h, r) in enumerate(((-26.0, -6.0, 8.5, 2.8), (28.0, -2.0, 8.0, 2.7), (-20.0, 20.0, 8.0, 2.8), (24.0, 18.0, 8.0, 2.7), (8.5, -24.5, 6.5, 2.2))):
    tree(f'lime{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='leaf', z=PL.p(0, 0, Z0 + gh(x, y)).z)
SPOTS = [(-7.5, -24.0), (-3.0, -25.0), (2.0, -26.0), (-14.0, -24.5), (16.0, -24.0), (-1.0, -2.2), (9.0, -2.5), (12.0, -7.5), (-12.0, -4.0), (5.0, -4.0)]
SPOTS = [(x, y, Z0 + gh(x, y)) for x, y in SPOTS]
for s in (0.3, 0.7):
    SPOTS.append((SA[0] + SU[0] * SL * s, SA[1] + SU[1] * SL * s, Z0 + (HO - Z0) * (math.floor(s * N_STEPS) + 1) / N_STEPS))
K.people(SPOTS, PL.people_scale(), seed=910)
K.build({'wall': M['btWall'], 'plaster': M['btPlaster'], 'trim': M['btTrim'], 'tiles': M['btTiles'], 'shingle': M['btShingle'], 'wood': M['wood'],
         'door': M['door'], 'glass': M['glass'], 'shadow': M['shadow'], 'hYellow': M['hYellow'], 'hGreen': M['hGreen'], 'hBlue': M['hBlue'],
         'hPeach': M['hPeach']})

# turned so the church's south side, the stair and the gate face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('biertan')
