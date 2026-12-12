# Quito in the high-quality look (hq.py), laid out in metres (the basilica drawn lower and shorter than it
# is, El Panecillo and the volcano's flank brought close): the Basílica del Voto Nacional in grey
# concrete, its two front towers with clocks, open belfries, corner pinnacles and tall spires, the
# porches and rose window between them, the nave's flying buttresses, the transept with its rose and
# the Condor tower over the crossing, the apse; the old town's white houses with blue-painted windows
# and red-tiled roofs on their grid of streets, rising up the green flank of Pichincha; El Panecillo's
# hill with the winged aluminium Virgin on her globe; eucalyptus, the plaza before the basilica; people.
# Run: blender -b --factory-startup -P quito.py -- quito-1024.png 1024 quito.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup(top='paving')
rng = random.Random(1892)
S = 0.0135
TURN = math.radians(-6.0)

M['voto'] = material('votoNacional', '#a7a49d', 0.75, vary='#97948d', vary_scale=22, bump=0.2, bump_scale=260)
M['votoShade'] = material('votoShade', '#8f8c86', 0.78, vary='#817e78', vary_scale=22, bump=0.2, bump_scale=260)
M['votoDark'] = material('votoDark', '#27282e', 0.6)
M['votoRoof'] = banded(material('votoRoof', '#545c66', 0.6, vary='#4a525c', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 120.0, 0.3)
M['clock'] = material('clockFace', '#f3efe4', 0.5)
M['setts'] = masonry('quitoSetts', '#b3aca1', '#8e877c', scale=1 / (0.8 * S), rough=0.85, vary='#aba398')
M['plazaQ'] = material('quitoPlaza', '#cfc8bb', 0.8, vary='#c1b9aa', vary_scale=50, bump=0.15, bump_scale=300)
M['paramo'] = material('pichincha', '#6f9a45', 0.88, vary='#5f8a3a', vary_scale=6, bump=0.3, bump_scale=200)
M['hillGrass'] = material('panecillo', '#77a84a', 0.85, vary='#6a9a40', vary_scale=7, bump=0.25, bump_scale=300)
M['earthQ'] = material('quitoEarth', '#8a7a60', 0.9, vary='#77684f', vary_scale=5, bump=0.4, bump_scale=60)
M['tiles'] = banded(material('quitoTiles', '#b85a38', 0.7, vary='#a64e31', vary_scale=40, bump=0.2, bump_scale=300), 'X', 1 / (0.3 * S), 0.3)
M['tilesY'] = banded(material('quitoTilesY', '#b85a38', 0.7, vary='#a64e31', vary_scale=40, bump=0.2, bump_scale=300), 'Y', 1 / (0.3 * S), 0.3)
M['blueFrame'] = material('quitoBlue', '#2f6fa8', 0.55)
M['alu'] = material('aluminium', '#d3d6da', 0.3, vary='#c4c7cc', vary_scale=20, metallic=0.85)
HOUSE = [material(f'quitoHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=300)
         for k, c in enumerate(('#f4f1ea', '#f1ede4', '#f6f3ee', '#efe3c4', '#f2d98c', '#d9e6ee', '#f0e9dc'))]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def xy(x, y):
    p = P(x, y, 0)
    return (p.x, p.y)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def gable_y(bm, x0, x1, y0, y1, z0, h):
    xc = (x0 + x1) / 2
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in ((x0, z0), (x1, z0), (xc, z0 + h))], [bm.verts.new(P(x, y1, z)) for x, z in ((x0, z0), (x1, z0), (xc, z0 + h))])


def gable_x(bm, y0, y1, x0, x1, z0, h):
    yc = (y0 + y1) / 2
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in ((y0, z0), (y1, z0), (yc, z0 + h))], [bm.verts.new(P(x1, y, z)) for y, z in ((y0, z0), (y1, z0), (yc, z0 + h))])


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the ground: the old town level, El Panecillo's hill, Pichincha's flank behind
PANE = (-62.0, -50.0)                                 # El Panecillo
PANE_R, PANE_H = 31.0, 24.0


def rim(x, y, w):
    return smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / w)


def mountain(x, y):
    u = 0.44 * x + 0.9 * y
    return 62.0 * smooth((u - 56.0) / 40.0) + 3.0 * math.sin(x * 0.11) * math.sin(y * 0.09) * smooth((u - 56.0) / 20.0)


def panecillo(x, y):
    d = math.hypot(x - PANE[0], y - PANE[1])
    return PANE_H * smooth((PANE_R - d) / PANE_R) ** 0.85 if d < PANE_R else 0.0


def ground(x, y):
    return (mountain(x, y) + panecillo(x, y)) * rim(x, y, 0.34)


def H(x, y):
    return ground(x / S, y / S) * S - 0.0005


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    if z < 1.6 * S and nz > 0.9:
        return 0
    if math.hypot(X - PANE[0], Y - PANE[1]) < PANE_R + 2:
        return 1
    if nz < 0.6 and math.sin(X * 0.23 + Y * 0.07) * math.sin(Y * 0.19 - X * 0.05) > 0.55:
        return 3
    return 2


GROUND = terrain('ground', H, [M['setts'], M['hillGrass'], M['paramo'], M['earthQ']], pick, rings=200, segs=600)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['setts'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=600)
turf.data.materials.append(M['paramo'])
turf.data.materials.append(M['hillGrass'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim_pts = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    mx, my = sum(q.x for q in rim_pts) / len(rim_pts) / S, sum(q.y for q in rim_pts) / len(rim_pts) / S
    poly.material_index = 1 if mountain(mx, my) > 2.0 else (2 if panecillo(mx, my) > 1.0 else 0)
stone, shade, spires, roof, dark = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, OPEN, DOOR, FIN, CROCK = [], [], [], [], []


def win(x, y, z, w, h, n, shape='rect', kind=None):
    (WIN if kind is None else kind).append((*xy(x, y), G + z * S, w * S, h * S, n, shape))


def spire(cx, cy, z0, w, h, crockets=True):
    hw = w / 2
    b = [spires.verts.new(P(cx + dx, cy + dy, z0)) for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
    top = spires.verts.new(P(cx, cy, z0 + h))
    for k in range(4):
        spires.faces.new((b[k], b[(k + 1) % 4], top))
    spires.faces.new(list(reversed(b)))
    if crockets:
        for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)):
            for f in (0.3, 0.55, 0.78):
                q = P(cx + dx * (1 - f), cy + dy * (1 - f), z0 + h * f)
                CROCK.append(((q.x, q.y, q.z), w * 0.13 * S, 1.0))
        q = P(cx, cy, z0 + h + w * 0.12)
        FIN.append(((q.x, q.y, q.z), w * 0.16 * S, 1.2))


def pinnacle(cx, cy, z0, h, w):
    box(shade, cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, z0, z0 + 0.45 * h)
    box(stone, cx - w * 0.6, cy - w * 0.6, cx + w * 0.6, cy + w * 0.6, z0 + 0.45 * h, z0 + 0.45 * h + 0.3)
    spire(cx, cy, z0 + 0.45 * h + 0.3, w * 1.05, 0.55 * h - 0.3)


def rose(name, x, y, z, r, normal, spokes=16):
    nx, ny = normal
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(90.0), 4, 'X')
    cylinder(f'{name}glass', M['votoDark'], r * S, 0.5 * S, (0, 0, 0), segs=40, matrix=Matrix.Translation(P(x - nx * 0.25, y - ny * 0.25, z)) @ rot)
    annulus(f'{name}rim', M['votoShade'], (r + 0.9) * S, r * S, 0.0, 0.9 * S, segs=48, matrix=Matrix.Translation(P(x, y, z)) @ rot)
    annulus(f'{name}ring', M['voto'], r * 0.42 * S, r * 0.3 * S, 0.0, 0.6 * S, segs=32, matrix=Matrix.Translation(P(x, y, z)) @ rot)
    c = P(x + nx * 0.3, y + ny * 0.3, z)
    tan = Vector((-ny, nx, 0.0))
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        d = tan * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)
        bar(f'{name}spoke{k}', M['voto'], c + d * r * 0.36 * S, c + d * r * S, 0.3 * S)


def clock(name, x, y, z, r, normal):
    nx, ny = normal
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(90.0), 4, 'X')
    cylinder(f'{name}Face', M['clock'], r * S, 0.4 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(P(x + nx * 0.1, y + ny * 0.1, z)) @ rot)
    annulus(f'{name}Rim', M['votoDark'], (r + 0.25) * S, r * S, 0.0, 0.55 * S, segs=32, matrix=Matrix.Translation(P(x + nx * 0.05, y + ny * 0.05, z)) @ rot)
    c = P(x + nx * 0.35, y + ny * 0.35, z)
    tan = Vector((-ny, nx, 0.0))
    bar(f'{name}Hour', M['votoDark'], c, c + (tan * 0.35 + Vector((0, 0, 0.5))) * r * S, 0.18 * S)
    bar(f'{name}Minute', M['votoDark'], c, c + (tan * -0.75 + Vector((0, 0, 0.35))) * r * S, 0.14 * S)


# ------------------------------------------------------------------ the basilica: the front's two towers, porches, rose and gable
FY = -46.0
for side, (x0, x1) in (('L', (-17.0, -6.0)), ('R', (6.0, 17.0))):
    xm, ym = (x0 + x1) / 2, FY + 5.5
    box(stone, x0, FY, x1, FY + 11.0, 0.0, 40.0)
    for bx, by in ((x0, FY), (x1, FY), (x0, FY + 11.0), (x1, FY + 11.0)):     # the corner buttresses, stepping in as they rise
        box(shade, bx - 1.3, by - 1.3, bx + 1.3, by + 1.3, 0.0, 22.0)
        box(shade, bx - 0.9, by - 0.9, bx + 0.9, by + 0.9, 22.0, 39.0)
    for z in (14.0, 39.0):
        box(shade, x0 - 0.4, FY - 0.4, x1 + 0.4, FY + 11.4, z, z + 1.0)
    for z in (5.0, 17.0, 27.0):
        win(xm, FY, z, 2.2, 6.0 if z > 5 else 4.6, (0, -1), 'pointed', OPEN)
        win(x0, ym, z, 2.2, 6.0 if z > 5 else 4.6, (-1, 0), 'pointed', OPEN)
        if side == 'R':
            win(x1, ym, z, 2.2, 6.0, (1, 0), 'pointed', OPEN)
    box(stone, x0 + 0.6, FY + 0.6, x1 - 0.6, FY + 10.4, 40.0, 46.0)              # the clock stage
    for n, (cx, cy) in (((0, -1), (xm, FY + 0.6)), ((-1, 0), (x0 + 0.6, ym)), ((1, 0), (x1 - 0.6, ym))):
        clock(f'clock{side}{n[0]}{n[1]}', cx, cy, 43.0, 2.3, n)
    box(shade, x0 + 0.2, FY + 0.2, x1 - 0.2, FY + 10.8, 46.0, 47.0)
    b0, b1, c0, c1 = x0 + 1.2, x1 - 1.2, FY + 1.2, FY + 9.8                     # the open belfry
    box(stone, b0, c0, b1, c1, 47.0, 58.0)
    for u in (0.3, 0.7):
        win(b0 + (b1 - b0) * u, c0, 48.0, 2.1, 8.4, (0, -1), 'pointed', OPEN)
        win(b0, c0 + (c1 - c0) * u, 48.0, 2.1, 8.4, (-1, 0), 'pointed', OPEN)
        win(b1, c0 + (c1 - c0) * u, 48.0, 2.1, 8.4, (1, 0), 'pointed', OPEN)
    for u in (0.3, 0.7):                                                      # little gables over the belfry's openings
        gable_y(shade, b0 + (b1 - b0) * u - 1.7, b0 + (b1 - b0) * u + 1.7, c0 - 0.6, c0 + 0.4, 57.0, 3.0)
        gable_x(shade, c0 + (c1 - c0) * u - 1.7, c0 + (c1 - c0) * u + 1.7, b0 - 0.6, b0 + 0.4, 57.0, 3.0)
    box(shade, b0 - 0.5, c0 - 0.5, b1 + 0.5, c1 + 0.5, 58.0, 59.0)
    for px, py in ((x0 + 0.7, FY + 0.7), (x1 - 0.7, FY + 0.7), (x0 + 0.7, FY + 10.3), (x1 - 0.7, FY + 10.3)):
        pinnacle(px, py, 39.0, 21.0, 1.6)
    spire(xm, ym, 59.0, 8.8, 19.0)
# the middle: the deep central porch, the gallery of niches, the rose, the gable with its pinnacle
box(stone, -6.0, FY + 1.0, 6.0, FY + 11.0, 0.0, 34.0)
box(stone, -4.6, FY - 3.2, 4.6, FY + 1.0, 0.0, 14.0)
gable_y(shade, -4.9, 4.9, FY - 3.5, FY - 2.0, 14.0, 6.0)
gable_y(stone, -4.6, 4.6, FY - 2.0, FY + 1.0, 14.0, 5.6)
win(0.0, FY - 3.2, 0.0, 5.2, 11.6, (0, -1), 'pointed', DOOR)
ARCV = []
for k in range(3):                                     # the porch's archivolts round the door
    win(0.0, FY - 3.2, 0.0, 5.9 + 0.7 * k, 12.3 + 0.7 * k, (0, -1), 'pointed', ARCV)
for x in (-5.0, 5.0):
    pinnacle(x, FY - 2.8, 13.0, 8.0, 1.2)
for k in range(7):
    win(-5.0 + 10.0 * (k + 0.5) / 7, FY + 1.0, 16.5, 1.0, 3.4, (0, -1), 'pointed', OPEN)
box(shade, -6.2, FY + 0.4, 6.2, FY + 1.6, 15.6, 16.2)
box(shade, -6.2, FY + 0.4, 6.2, FY + 1.6, 20.4, 21.0)
rose('rose', 0.0, FY + 1.0, 26.5, 4.4, (0, -1), spokes=16)
box(shade, -6.4, FY + 0.4, 6.4, FY + 1.8, 33.4, 34.4)
gable_y(stone, -6.0, 6.0, FY + 1.0, FY + 11.0, 34.0, 9.0)
gable_y(shade, -6.3, 6.3, FY + 0.5, FY + 1.6, 34.0, 9.6)
pinnacle(0.0, FY + 1.0, 42.8, 7.0, 1.2)
for x in (-11.5, 11.5):                                # the side doors in the towers
    win(x, FY - 1.3, 0.0, 3.4, 8.0, (0, -1), 'pointed', DOOR)
    gable_y(shade, x - 2.6, x + 2.6, FY - 1.8, FY - 0.6, 8.6, 3.6)

# ------------------------------------------------------------------ the nave, its aisles and flying buttresses, the transept, the Condor tower and the apse
NY0, NY1 = FY + 11.0, 40.0
box(stone, -6.0, NY0, 6.0, NY1, 0.0, 32.0)
gable_y(roof, -6.6, 6.6, NY0, NY1, 32.0, 8.5)
for sx in (-1, 1):
    xa, xb = sorted((sx * 6.0, sx * 13.0))
    box(stone, xa, NY0, xb, NY1, 0.0, 18.0)
    bm_pts = [(sx * 13.6, 18.0), (sx * 6.0, 22.5), (sx * 6.0, 18.0)]
    add_prism(roof, [roof.verts.new(P(u, NY0, v)) for u, v in bm_pts], [roof.verts.new(P(u, NY1, v)) for u, v in bm_pts])
y = NY0 + 3.0
while y < NY1 - 1.0:
    win(-6.0, y + 3.0, 22.8, 2.2, 7.2, (-1, 0), 'pointed', OPEN)
    win(-13.0, y + 3.0, 5.0, 2.2, 8.0, (-1, 0), 'pointed', OPEN)
    box(shade, -14.4, y - 0.7, -13.0, y + 0.7, 0.0, 24.0)
    pinnacle(-13.7, y, 24.0, 6.0, 1.2)
    bar(f'flyer{y}', M['votoShade'], P(-13.6, y, 22.6), P(-6.0, y, 28.6), 0.7 * S)
    bar(f'flyerTop{y}', M['votoShade'], P(-13.6, y, 23.8), P(-6.0, y, 29.8), 0.4 * S)
    y += 6.0
TY0, TY1 = NY1, NY1 + 13.0
box(stone, -27.0, TY0, 27.0, TY1, 0.0, 30.0)
gable_x(roof, TY0 - 0.6, TY1 + 0.6, -27.0, 27.0, 30.0, 8.0)
for sx in (-1, 1):
    gable_x(shade, TY0 - 0.3, TY1 + 0.3, sx * 27.0 - 0.6, sx * 27.0 + 0.6, 30.0, 8.6)
    for sy in (TY0, TY1):
        box(shade, sx * 27.0 - 1.2, sy - 1.2, sx * 27.0 + 1.2, sy + 1.2, 0.0, 31.0)
        pinnacle(sx * 27.0, sy, 31.0, 9.0, 1.4)
rose('transRose', -27.0, (TY0 + TY1) / 2, 20.0, 4.0, (-1, 0), spokes=14)
win(-27.0, (TY0 + TY1) / 2, 0.0, 3.6, 9.0, (-1, 0), 'pointed', DOOR)
for x in (-21.0, -15.0, 15.0, 21.0):
    win(x, TY0, 12.0, 2.2, 8.0, (0, -1), 'pointed', OPEN)
CX, CY = 0.0, (TY0 + TY1) / 2                          # the Condor tower over the crossing
box(stone, CX - 5.0, CY - 5.0, CX + 5.0, CY + 5.0, 30.0, 52.0)
for bx, by in ((CX - 5.0, CY - 5.0), (CX + 5.0, CY - 5.0), (CX - 5.0, CY + 5.0), (CX + 5.0, CY + 5.0)):
    box(shade, bx - 0.8, by - 0.8, bx + 0.8, by + 0.8, 30.0, 52.0)
    pinnacle(bx, by, 52.0, 9.0, 1.3)
for n, (cx, cy) in (((0, -1), (CX, CY - 5.0)), ((-1, 0), (CX - 5.0, CY)), ((1, 0), (CX + 5.0, CY))):
    win(cx, cy, 39.0, 2.4, 10.0, n, 'pointed', OPEN)
box(shade, CX - 5.4, CY - 5.4, CX + 5.4, CY + 5.4, 52.0, 53.0)
spire(CX, CY, 53.0, 7.6, 15.0)
AY = TY1 + 10.0
box(stone, -6.0, TY1, 6.0, AY, 0.0, 30.0)
gable_y(roof, -6.6, 6.6, TY1, AY, 30.0, 8.0)
apse = [(6.0 * math.cos(a), AY + 6.0 * math.sin(a)) for a in [math.pi * k / 4 for k in range(5)]]
prism(stone, apse, 0.0, 30.0)
add_prism(roof, [roof.verts.new(P(x, y, 30.0)) for x, y in apse], [roof.verts.new(P(0.0, AY, 38.0 - 0.001 * k)) for k, _ in enumerate(apse)])
for a in [math.pi * (k + 0.5) / 4 for k in range(4)]:
    win(6.0 * math.cos(a), AY + 6.0 * math.sin(a), 10.0, 2.0, 12.0, (math.cos(a), math.sin(a)), 'pointed', OPEN)
for sx in (-1, 1):
    for y in (TY1 + 3.0, AY):
        box(shade, sx * 6.0 - 0.8, y - 0.8, sx * 6.0 + 0.8, y + 0.8, 0.0, 31.0)
        pinnacle(sx * 6.0, y, 31.0, 7.0, 1.2)
finish('stone', stone, M['voto'], smooth_sides=False)
finish('shade', shade, M['votoShade'], smooth_sides=False)
finish('spires', spires, M['votoShade'], smooth_sides=False)
finish('roofs', roof, M['votoRoof'], smooth_sides=False)
blob_cloud('crockets', M['votoShade'], CROCK, subdivisions=1)
blob_cloud('finials', M['voto'], FIN, subdivisions=2)

# ------------------------------------------------------------------ the plaza before the basilica
slab('plaza', M['plazaQ'], [xy(-24.0, -82.0), xy(26.0, -82.0), xy(26.0, FY - 0.5), xy(-24.0, FY - 0.5)], G - 0.002, G + 0.15 * S, margin=0.012)
for k, (x, y) in enumerate(((-20.0, -72.0), (22.0, -72.0), (-20.0, -80.0), (22.0, -80.0))):
    tree(f'plazaTree{k}', *xy(x, y), h=8.5 * S, r=3.2 * S, mat='leaf', z=G + 0.15 * S)

# ------------------------------------------------------------------ the old town: white houses, blue windows and balconies, red-tiled roofs, on a grid of streets
BAL = bmesh.new()


def casa(k, x0, x1, y0, y1, storeys):
    corners = [ground(xx, yy) for xx in (x0, x1) for yy in (y0, y1)]
    zb, zt = min(corners) - 0.6, max(corners)
    h = 3.4 * storeys + 0.6
    mat = HOUSE[0] if rng.random() < 0.55 else rng.choice(HOUSE)
    block_ = bmesh.new()
    box(block_, x0, y0, x1, y1, zb, zt + h)
    finish(f'casa{k}', block_, mat, smooth_sides=False)
    long_x = (x1 - x0) >= (y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, d = x1 - x0 + 0.8, y1 - y0 + 0.8
    hip_roof(f'casaRoof{k}', M['tiles'] if long_x else M['tilesY'], P(cx, cy, 0).x, P(cx, cy, 0).y, G + (zt + h) * S, w * S, d * S, min(w, d) * 0.33 * S, over=0.0)
    for f in range(storeys):
        z = zt + 0.9 + 3.4 * f
        for (fx, fy, n, L) in ((None, y0, (0, -1), x1 - x0), (x0, None, (-1, 0), y1 - y0)):
            m = max(1, int(L / 3.2))
            for j in range(m):
                t = (j + 0.5) / m
                px = x0 + (x1 - x0) * t if fx is None else fx
                py = y0 + (y1 - y0) * t if fy is None else fy
                win(px, py, z, 1.1, 1.9 if f else 1.7, n)
                if f > 0 and (j + k) % 2 == 0:
                    if n == (0, -1):
                        box(BAL, px - 0.8, py - 0.7, px + 0.8, py, z - 0.15, z)
                        box(BAL, px - 0.8, py - 0.72, px + 0.8, py - 0.62, z, z + 0.9)
                    else:
                        box(BAL, px - 0.7, py - 0.8, px, py + 0.8, z - 0.15, z)
                        box(BAL, px - 0.72, py - 0.8, px - 0.62, py + 0.8, z, z + 0.9)


k = 0
STEP, STREET = 19.0, 4.5
for i in range(-6, 7):
    for j in range(-6, 7):
        bx0, by0 = i * STEP + STREET / 2 - 2.0, j * STEP + STREET / 2 + 1.0
        bx1, by1 = bx0 + STEP - STREET, by0 + STEP - STREET
        if bx1 > -30.0 and bx0 < 30.0 and by1 > FY - 2.0 and by0 < 62.0:
            continue                                  # the basilica
        if bx1 > -26.0 and bx0 < 28.0 and by1 > -82.0 and by0 < FY:
            continue                                  # its plaza
        if math.hypot((bx0 + bx1) / 2 - PANE[0], (by0 + by1) / 2 - PANE[1]) < PANE_R + 3.0:
            continue
        half = (bx1 - bx0) / 2
        for qx in (0, 1):
            for qy in (0, 1):
                x0, x1 = bx0 + qx * half + 0.25, bx0 + (qx + 1) * half - 0.25
                y0, y1 = by0 + qy * half + 0.25, by0 + (qy + 1) * half - 0.25
                if rng.random() < 0.12:
                    continue
                if max(math.hypot(xx, yy) for xx in (x0, x1) for yy in (y0, y1)) > 104.0:
                    continue
                if max(ground(xx, yy) for xx in (x0, x1) for yy in (y0, y1)) > 22.0:
                    continue
                casa(k, x0, x1, y0, y1, rng.choice((2, 2, 2, 3)))
                k += 1
finish('balconies', BAL, M['blueFrame'], smooth_sides=False)

# ------------------------------------------------------------------ El Panecillo: the winged Virgin on her globe, the eucalyptus on the hill
VX, VY = PANE
VZ = panecillo(VX, VY)
lathe('virginBase', M['plazaQ'], [(6.0 * S, 0), (6.0 * S, 3.2 * S), (4.2 * S, 3.2 * S), (4.2 * S, 7.0 * S), (2.8 * S, 7.6 * S), (2.6 * S, 9.4 * S), (0.0, 9.4 * S)], P(VX, VY, VZ - 1.0), segs=8)
GZ = VZ + 8.4
K = 1.5                                               # the Virgin drawn larger than the base
bmesh_globe = bmesh.new()
bmesh.ops.create_uvsphere(bmesh_globe, u_segments=24, v_segments=14, radius=2.2 * K * S, matrix=Matrix.Translation(P(VX, VY, GZ + 2.0 * K)))
finish('virginGlobe', bmesh_globe, M['alu'], smooth_all=True)
lathe('virginRobe', M['alu'], [(r * K * S, z * K * S) for r, z in ((1.7, 0.0), (1.55, 2.0), (1.15, 4.6), (0.85, 6.2), (0.95, 6.9), (0.55, 7.4), (0.0, 7.5))], P(VX, VY, GZ + 3.8 * K), segs=24, smooth=True)
hd = bmesh.new()
bmesh.ops.create_uvsphere(hd, u_segments=16, v_segments=10, radius=0.62 * K * S, matrix=Matrix.Translation(P(VX, VY, GZ + 11.8 * K)))
finish('virginHead', hd, M['alu'], smooth_all=True)
annulus('virginCrown', M['alu'], 1.1 * K * S, 0.95 * K * S, G + (GZ + 12.5 * K) * S, G + (GZ + 12.7 * K) * S, segs=24, center=xy(VX, VY))
for s in (-1, 1):                                     # her wings, spread behind her shoulders
    bm = bmesh.new()
    wing = [P(VX + s * 0.4 * K, VY + 0.6 * K, GZ + 9.2 * K), P(VX + s * 3.2 * K, VY + 1.2 * K, GZ + 8.2 * K), P(VX + s * 4.4 * K, VY + 1.5 * K, GZ + 11.0 * K),
            P(VX + s * 3.6 * K, VY + 1.3 * K, GZ + 13.6 * K), P(VX + s * 1.0 * K, VY + 0.8 * K, GZ + 11.4 * K)]
    add_prism(bm, [bm.verts.new(q) for q in wing], [bm.verts.new(q + Vector((0, 0.25 * S, 0))) for q in wing])
    finish(f'virginWing{s}', bm, M['alu'], smooth_sides=False)
bar('virginChain', M['votoDark'], P(VX - 1.8 * K, VY - 1.0 * K, GZ + 1.2 * K), P(VX + 1.9 * K, VY - 0.8 * K, GZ + 2.6 * K), 0.25 * K * S)
for k in range(46):
    a = rng.uniform(0, 2 * math.pi)
    d = rng.uniform(13.0, PANE_R - 4.0)
    x, y = VX + d * math.cos(a), VY + d * math.sin(a)
    if math.hypot(x, y) > 88.0:
        continue
    tree(f'eucalyptus{k}', *xy(x, y), h=rng.uniform(8.0, 12.0) * S, r=rng.uniform(2.4, 3.4) * S, mat=rng.choice(('leaf', 'leafDark')), z=G + (ground(x, y) - 0.4) * S)
FOREST = []
for k in range(700):                                  # woods on the volcano's flank
    x, y = rng.uniform(-40, 110), rng.uniform(-10, 110)
    g = ground(x, y)
    if g < 22.0 or math.hypot(x, y) > 100.0 or math.sin(x * 0.08 + 1.0) * math.sin(y * 0.07) < -0.1:
        continue
    r = rng.uniform(1.6, 2.8)
    FOREST.append((P(x, y, g + r * 0.4), r * S, 1.0))
blob_cloud('forest', M['leafDark'], FOREST)

windows('archivolts', M['votoShade'], ARCV, depth=0.08 * S)
glazed('windows', WIN, M['blueFrame'], depth=0.08 * S)
windows('openings', M['votoDark'], OPEN, depth=0.12 * S)
glazed('doors', DOOR, M['votoShade'], glass=M['door'], depth=0.12 * S, bars=False)

# ------------------------------------------------------------------ people on the plaza and the streets
SPOTS = [(-8.0, -54.0), (4.0, -56.0), (10.0, -62.0), (-14.0, -66.0), (2.0, -72.0), (16.0, -76.0), (-6.0, -78.0), (12.0, -60.0), (-2.0, -51.0), (6.0, -51.5),
         (36.0, -20.0), (-35.0, 10.0), (38.0, 30.0), (-30.0, -15.0), (60.0, -22.0)]
for k, (x, y) in enumerate(SPOTS):
    c = P(x, y, ground(x, y) + 0.15)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.4)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('quito')
