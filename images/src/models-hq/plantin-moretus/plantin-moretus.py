# The Plantin-Moretus Museum in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the
# printing house of Plantin and the Moretus family on the Vrijdagmarkt in Antwerp, drawn round its Renaissance
# courtyard, the court's open side to the camera behind a low brick wall and its stone gateway. On the left the
# front to the Vrijdagmarkt in greyish-yellow sandstone (1761-63): its bluestone plinth, string course and
# cornice, the tall windows in moulded frames with ears, keystones and white glazing bars, the quoins, the
# middle frontispiece with its arched gateway, fanlight and panelled doors, the stone cartouche of the Golden
# Compasses over it, and the high stone dormer breaking the eaves with its scrolls, segmental pediment and urns;
# slate dormers on the roof. Round the court, the wings in brick dressed with sandstone: the north wing's
# gallery of Tuscan columns under round arches with their voussoirs and keystones, two storeys of cross windows
# in stone frames with leaded panes, relieving arches and stone bands, the stepped-gable dormers on the slates;
# the east wing the same over its doorway; the vines climbing their walls; the stepped gables with their stone
# copings, kneelers, wall anchors and finials on the wing ends. Slate roofs laid in courses with chimneys. The
# court's box-edged parterre with its gravel walks and stone urn, two vine arbours; setts on the square, the
# court and the street, bluestone flags along the fronts, lindens in groups, lamps, visitors.
# Laid out with x along the court (the Vrijdagmarkt front at x = -24, facing west, to the picture's left) and y
# towards the gallery wing at the court's far end; the court's open side faces the camera.
# Run: blender -b --factory-startup -P plantin-moretus.py -- plantin-moretus-1024.png 1024 plantin-moretus.blend 256
import itertools, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import Land, wood, RIM_IN
import scenery

setup(base=False)
PL = Plan(0.040, origin=(-3.0, -2.0))
S = PL.S
UID = itertools.count()
rng = random.Random(1576)


def nm(prefix):
    return f'{prefix}{next(UID)}'


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ materials
def setts(name, tones, joint, size):
    """Granite setts: each stone its own tone, domed, the joints dark between them."""
    mat = material(name, tones[0], 0.85)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    sc = n.new('ShaderNodeVectorMath')
    sc.operation = 'SCALE'
    sc.inputs['Scale'].default_value = 1.0 / (size * S)
    l.new(coord.outputs['Object'], sc.inputs[0])
    cell, edge = n.new('ShaderNodeTexVoronoi'), n.new('ShaderNodeTexVoronoi')
    edge.feature = 'DISTANCE_TO_EDGE'
    for v in (cell, edge):
        v.inputs['Scale'].default_value = 1.0
        v.inputs['Randomness'].default_value = 0.25
        l.new(sc.outputs['Vector'], v.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateColor')
    l.new(cell.outputs['Color'], sep.inputs['Color'])
    tone = n.new('ShaderNodeValToRGB')
    tone.color_ramp.interpolation = 'CONSTANT'
    els = tone.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(tones[0])
    els[1].position, els[1].color = 1.0 / len(tones), lin(tones[1])
    for k in range(2, len(tones)):
        els.new(k / len(tones)).color = lin(tones[k])
    l.new(sep.outputs['Red'], tone.inputs['Fac'])
    jr = n.new('ShaderNodeValToRGB')
    jr.color_ramp.elements[0].position, jr.color_ramp.elements[0].color = 0.0, lin(joint)
    jr.color_ramp.elements[1].position, jr.color_ramp.elements[1].color = 0.08, (1, 1, 1, 1)
    l.new(edge.outputs['Distance'], jr.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(tone.outputs['Color'], mix.inputs['A'])
    l.new(jr.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    dome = n.new('ShaderNodeMapRange')
    dome.interpolation_type = 'SMOOTHSTEP'
    dome.inputs['From Min'].default_value = 0.0
    dome.inputs['From Max'].default_value = 0.22
    l.new(edge.outputs['Distance'], dome.inputs['Value'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.7
    bump.inputs['Distance'].default_value = 0.12 * S
    l.new(dome.outputs['Result'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def soften(mat, k):
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeBump' and abs(nd.inputs['Distance'].default_value - 0.0015) < 1e-6:
            nd.inputs['Strength'].default_value = k
    return mat


SETT = setts('pmSett', ('#8f877d', '#9a9186', '#867f77', '#a1978a', '#938a80', '#8a8279'), '#5d5852', 0.95)
FLAG = soften(ashlar('pmFlag', '#9c9b96', '#72716c', '#93928c', 1.3, 0.9, S), 0.3)
GRAVEL = material('pmGravel', '#cfc2a3', 0.95, vary='#bfb292', vary_scale=60, bump=0.3, bump_scale=600)
BRICK = cavity(soften(ashlar('pmBrick', '#ab573b', '#d7cbb2', '#9b4b33', 0.7, 0.3, S), 0.35), 0.02, 0.5)
SAND = cavity(soften(ashlar('pmSand', '#d4c296', '#b6a57c', '#cbb88c', 1.3, 0.55, S), 0.3), 0.02, 0.45)
TRIM = cavity(material('pmTrim', '#ece4ce', 0.72, vary='#e2d9c1', vary_scale=14, bump=0.1, bump_scale=200), 0.02, 0.45)
BLUE = cavity(material('pmBlue', '#72767b', 0.7, vary='#696d72', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.5)
SLATE = cavity(material('pmSlate', '#525c69', 0.55, vary='#48515d', vary_scale=12, bump=0.12, bump_scale=220), 0.02, 0.55)
GLASS = ashlar('pmGlass', '#3c4955', '#23282e', '#46545f', 0.42, 0.42, S, rough=0.28)
for nd in GLASS.node_tree.nodes:
    if nd.bl_idname == 'ShaderNodeTexBrick':
        nd.offset = 0.0                            # leaded lights in a square grid, not bricks
SASH = material('pmSash', '#eeeae0', 0.6)
DOOR = material('pmDoor', '#4a3528', 0.7, vary='#3f2d22', vary_scale=30)
DOORD = material('pmDoorD', '#37271d', 0.7)
IRON = material('pmIron', '#2f2d2b', 0.5, metallic=0.5)
GILT = material('pmGilt', '#c9a14a', 0.35, metallic=0.7)
WOOD = material('pmWood', '#6f4d33', 0.8, vary='#5f412b', vary_scale=24, bump=0.15, bump_scale=200)
LAMPG = material('pmLampGlass', '#f3e6c2', 0.3)
SHADE = material('pmShade', '#4a443d', 0.95)
HEDGE = material('pmHedge', '#3f6b2e', 0.85, vary='#365e28', vary_scale=40, bump=0.4, bump_scale=400)
VINE = [material(f'pmVine{k}', c, 0.85, vary=v, vary_scale=40, bump=0.5, bump_scale=420)
        for k, (c, v) in enumerate((('#3f6a2c', '#375f27'), ('#4c7a33', '#436d2d'), ('#5b873a', '#507a33')))]
ROLES = {'brick': BRICK, 'sand': SAND, 'trim': TRIM, 'blue': BLUE, 'slate': SLATE, 'glass': GLASS, 'sash': SASH, 'door': DOOR,
         'doorD': DOORD, 'iron': IRON, 'gilt': GILT, 'wood': WOOD, 'lantern': LAMPG, 'shade': SHADE, 'hedge': HEDGE}

# ------------------------------------------------------------------ the plan (metres)
FX0, FX1 = -24.0, -15.0            # the front range: the Vrijdagmarkt front at x = FX0
RX0, RX1 = 15.0, 23.0              # the east wing
BY0, BY1, BYG = 13.0, 22.0, 16.0   # the gallery wing: its court face, its back, the gallery's back wall
NY = -22.0                         # the wing ends and the court's wall
H_F, H_R, H_B = 10.4, 9.6, 13.0     # the eaves
SL_F, SL_R, SL_B = 1.15, 1.15, 1.1  # the roofs' slopes
R_F = H_F - 0.15 + 5.2 * SL_F
R_R = H_R - 0.15 + 4.6 * SL_R
R_B = H_B - 0.15 + 5.1 * SL_B
SPRING = 2.9                       # the gallery's arches spring here
PX0, PX1, PY0, PY1 = -3.0, 12.0, -12.0, 2.0      # the parterre
PCX, PCY = (PX0 + PX1) / 2, (PY0 + PY1) / 2
BEDS = [(PX0 + 1.1, PY0 + 1.1, PCX - 0.85, PCY - 0.85), (PCX + 0.85, PY0 + 1.1, PX1 - 1.1, PCY - 0.85),
        (PX0 + 1.1, PCY + 0.85, PCX - 0.85, PY1 - 1.1), (PCX + 0.85, PCY + 0.85, PX1 - 1.1, PY1 - 1.1)]
FOOT = [(FX0, NY, FX1, BY1), (FX1 - 1.0, BY0, RX1, BY1), (RX0, NY, RX1, BY0), (FX1, NY + 0.3, RX0, NY + 0.9)]
FLAGS = [(FX0 - 2.4, NY, FX0, BY1), (FX1, BY0 - 1.3, RX0, BYG), (RX0 - 1.4, NY + 0.9, RX0, BY0), (FX0, NY - 1.6, RX1, NY + 0.3)]


def in_rect(xm, ym, r, m=0.0):
    return r[0] - m < xm < r[2] + m and r[1] - m < ym < r[3] + m


class Ground(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) >= RIM_IN:
            return ISETT
        xm, ym = to_m(x, y)
        if any(in_rect(xm, ym, b) for b in BEDS):
            return 0
        if in_rect(xm, ym, (PX0, PY0, PX1, PY1)):
            return IGRAV
        if any(in_rect(xm, ym, f) for f in FLAGS):
            return IFLAG
        return ISETT


land = Ground(base=lambda x, y: 0.0, grass=('#5d8a3b', '#679442'))
ISETT = land.mat(SETT)
IFLAG = land.mat(FLAG)
IGRAV = land.mat(GRAVEL)
ISIDE = land.mat(material('pmSettSide', '#878077', 0.9, vary='#807970', vary_scale=60, bump=0.15, bump_scale=300))
land.ob = ground_tile(land.z, land.mats, land.pick, rings=300, segs=900, side_as={ISETT: ISIDE})   # the setts' own colour, plain, over the edge
K = Kit(PL)


# ------------------------------------------------------------------ helpers on a wall: (x, y) a point on its face, (nx, ny) out of it, u along it
def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def slab(role, x, y, nx, ny, d0, d1, u0, z0, u1, z1):
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0, z0, u1, z1))


def band_shape(outer, inner):
    """The band between two outlines of window_outline's kind, as (u, z) points, open at the foot."""
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


def seg_outline(w, h, rise, steps=8):
    """A window with a segmental head: its sides h - rise high, the head rising `rise` more."""
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    for k in range(steps + 1):
        t = 1.0 - 2.0 * k / steps
        pts.append((t * w / 2, h - rise + rise * (1.0 - t * t)))
    return pts


def lift(pts, u, z):
    return [(a + u, b + z) for a, b in pts]


def arc(uc, zc, r, a0, a1, n):
    return [(uc + r * math.cos(a0 + (a1 - a0) * k / n), zc + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def strip(pts, inner, outer):
    """A band along an open (u, z) line, `outer` metres out from it (left of its travel) and `inner` in."""
    ns = []
    for a, b in zip(pts, pts[1:]):
        du, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(du, dz)
        ns.append((-dz / ln, du / ln))

    def off(k, o):
        if k == 0 or k == len(pts) - 1:
            nn = ns[0] if k == 0 else ns[-1]
            return pts[k][0] + nn[0] * o, pts[k][1] + nn[1] * o
        a, b = ns[k - 1], ns[k]
        dot = a[0] * b[0] + a[1] * b[1]
        return pts[k][0] + o * (a[0] + b[0]) / (1 + dot), pts[k][1] + o * (a[1] + b[1]) / (1 + dot)
    return [off(k, outer) for k in range(len(pts))] + [off(k, -inner) for k in reversed(range(len(pts)))]


def stepped_top(hw, foot, rise, steps):
    """A stepped gable's top line from (-hw, foot) up its steps and down to (hw, foot)."""
    sw, sh = hw / (steps + 0.5), rise / (steps + 1)
    top = [(-hw, foot)]
    for i in range(steps):
        top += [(-hw + i * sw, foot + (i + 1) * sh), (-hw + (i + 1) * sw, foot + (i + 1) * sh)]
    top += [(-sw * 0.5, foot + rise), (sw * 0.5, foot + rise)]
    for i in reversed(range(steps)):
        top += [(hw - (i + 1) * sw, foot + (i + 1) * sh), (hw - i * sw, foot + (i + 1) * sh)]
    top.append((hw, foot))
    return top


def cornice(role, x, y, nx, ny, u0, u1, z, out=0.6, h=0.75):
    """A cornice stepping out in three mouldings, its top at z."""
    for za, zb, o in ((z - h, z - h * 0.55, out * 0.35), (z - h * 0.55, z - h * 0.2, out * 0.7), (z - h * 0.2, z, out)):
        slab(role, x, y, nx, ny, -0.1, o, u0, za, u1, zb)


def quoins(x, y, nx, ny, u, z0, z1, side, role='trim', d1=0.14, wrap=0.12):
    """Quoins up a corner at u, long and short blocks by turns, reaching in towards `side` (+1 or -1) and wrapping
    `wrap` metres round the corner, so no face of theirs lies on the return's."""
    k, z = 0, z0
    while z + 0.5 < z1:
        wd = 0.85 if k % 2 == 0 else 0.5
        a, b = sorted((u - side * wrap, u + side * wd))
        slab(role, x, y, nx, ny, -0.1, d1, a, z + 0.03, b, z + 0.5)
        z += 0.53
        k += 1


HOLES = {}


def hole(key, u0, z0, u1, z1, m=0.25):
    HOLES.setdefault(key, []).append((u0 - m, z0 - m, u1 + m, z1 + m))


def xwin(key, x, y, nx, ny, u, z, w, h, relieving=True, proud=0.2):
    """A cross window: its stone frame and sill standing proud, the leaded glass set back, the stone mullion and
    transom standing out of it; over it a relieving arch of stone with its keystone."""
    px, py = at(x, y, nx, ny, u)
    b = 0.19
    K.relief('trim', px, py, nx, ny, -0.1, proud, lift(band_shape(window_outline(w + 2 * b, h + b, 'rect'), window_outline(w, h, 'rect')), 0.0, z))
    slab('trim', px, py, nx, ny, -0.1, proud + 0.1, -w / 2 - b - 0.12, z - 0.24, w / 2 + b + 0.12, z + 0.02)
    K.opening('glass', px, py, z, w, h, nx, ny, 'rect', 0.08)
    slab('trim', px, py, nx, ny, -0.05, proud - 0.04, -0.08, z, 0.08, z + h)
    slab('trim', px, py, nx, ny, -0.05, proud - 0.04, -w / 2, z + 0.6 * h - 0.08, w / 2, z + 0.6 * h + 0.08)
    top = z + h + b
    if relieving:
        ho, hi, ri, ro = w / 2 + b + 0.45, w / 2 + b + 0.05, 0.32, 0.62
        outer = [(t * ho, top + ro * (1.0 - t * t)) for t in [1.0 - 2.0 * k / 10 for k in range(11)]]
        inner = [(t * hi, top + ri * (1.0 - t * t)) for t in [-1.0 + 2.0 * k / 10 for k in range(11)]]
        K.relief('trim', px, py, nx, ny, -0.1, 0.1, outer + inner)
        K.relief('trim', px, py, nx, ny, -0.1, 0.2, [(-0.17, top + 0.2), (0.17, top + 0.2), (0.24, top + ro + 0.12), (-0.24, top + ro + 0.12)])
    hole(key, u - w / 2 - b, z - 0.25, u + w / 2 + b, top + (0.8 if relieving else 0.1))


def lwin(x, y, nx, ny, u, z, w, h, d=0.0):
    """A window of the Vrijdagmarkt front: a moulded stone frame with ears and a keystone round a segmental head,
    a bluestone sill, the glass set back behind white casements and glazing bars."""
    px, py = at(x, y, nx, ny, u, d)
    b, rise = 0.24, 0.3
    K.relief('trim', px, py, nx, ny, -0.1, 0.22, lift(band_shape(seg_outline(w + 2 * b, h + b, rise), seg_outline(w, h, rise)), 0.0, z))
    for s in (-1, 1):                              # the ears
        a, c = sorted((s * (w / 2 + b), s * (w / 2 + b + 0.16)))
        slab('trim', px, py, nx, ny, -0.1, 0.22, a, z + h - rise - 0.42, c, z + h - rise + b)
    K.relief('trim', px, py, nx, ny, -0.1, 0.36, [(-0.2, z + h - 0.1), (0.2, z + h - 0.1), (0.28, z + h + b + 0.28), (-0.28, z + h + b + 0.28)])
    slab('blue', px, py, nx, ny, -0.1, 0.34, -w / 2 - b - 0.1, z - 0.22, w / 2 + b + 0.1, z + 0.03)
    K.relief('glass', px, py, nx, ny, -0.06, 0.03, lift(seg_outline(w, h, rise), 0.0, z))
    K.relief('sash', px, py, nx, ny, -0.05, 0.09, lift(band_shape(seg_outline(w, h, rise), seg_outline(w - 0.2, h - 0.1, rise)), 0.0, z))
    slab('sash', px, py, nx, ny, -0.05, 0.1, -0.06, z, 0.06, z + h - 0.05)
    for t in (0.3, 0.56, 0.8):
        slab('sash', px, py, nx, ny, -0.05, 0.08, -w / 2, z + h * t - 0.04, w / 2, z + h * t + 0.04)


def door_panels(x, y, nx, ny, u, z, w, h, d):
    """A pair of doors' raised panels."""
    for s in (-1, 1):
        cu = u + s * w / 4
        for z0, z1 in ((z + 0.3, z + h * 0.42), (z + h * 0.5, z + h - 0.3)):
            slab('doorD', x, y, nx, ny, d - 0.05, d + 0.08, cu - w / 4 + 0.22, z0, cu + w / 4 - 0.22, z1)


# ------------------------------------------------------------------ stepped gables and dormers
def stepped_gable(x, y, nx, ny, hw, z_low, foot, rise, steps, role='brick', d0=-0.8, d1=0.1, top_window=True):
    """A stepped gable on a wing's end: its wall from z_low up past the eaves to the foot of the steps, each step
    capped in stone, kneelers at its feet, a finial on top, wall anchors, and windows in the gable."""
    top = stepped_top(hw, foot, rise, steps)
    K.relief(role, x, y, nx, ny, d0, d1, [(-hw, z_low), (hw, z_low)] + list(reversed(top)))
    K.relief('trim', x, y, nx, ny, d0 - 0.1, d1 + 0.12, strip(top, 0.05, 0.2))
    for s in (-1, 1):
        a, b = sorted((s * (hw + 0.2), s * (hw - 0.7)))
        slab('trim', x, y, nx, ny, d0 - 0.1, d1 + 0.18, a, foot - 0.55, b, foot + 0.2)
    fx, fy = at(x, y, nx, ny, 0.0, (d0 + d1) / 2)
    lathe(nm('pmFinial'), TRIM, [(0.32 * S, 0.0), (0.32 * S, 0.18 * S), (0.18 * S, 0.3 * S), (0.12 * S, 1.2 * S), (0.0, 1.45 * S)], PL.p(fx, fy, foot + rise + 0.2),
          segs=8)
    K.blob('trim', fx, fy, foot + rise + 1.55, 0.2)
    if top_window:
        xwin(None, *at(x, y, nx, ny, 0.0, d1), nx, ny, 0.0, foot + 0.35, 1.2, 1.9, relieving=False, proud=0.18)
        K.opening('glass', *at(x, y, nx, ny, 0.0, d1), foot + rise * 0.62, 0.55, 0.9, nx, ny, 'round', 0.1)
        K.relief('trim', *at(x, y, nx, ny, 0.0, d1), nx, ny, -0.1, 0.12, lift(band_shape(window_outline(0.85, 1.05, 'round'), window_outline(0.55, 0.9, 'round')), 0.0,
                                                                              foot + rise * 0.62))
    for u, z in ((-hw * 0.55, foot - 1.4), (hw * 0.55, foot - 1.4), (-hw * 0.35, foot + rise * 0.45), (hw * 0.35, foot + rise * 0.45)):
        slab('iron', x, y, nx, ny, d1 - 0.05, d1 + 0.07, u - 0.06, z - 0.45, u + 0.06, z + 0.45)
        slab('iron', x, y, nx, ny, d1 - 0.05, d1 + 0.07, u - 0.22, z - 0.05, u + 0.22, z + 0.05)


def roof_z(H, slope, d, over=0.6):
    """A roof's height `d` metres out from its wall (inwards when negative), its eaves `over` beyond the wall."""
    return H - 0.15 + (over - d) * slope


def dormer_step(x, y, nx, ny, u, H, slope, w=2.3, h=2.3, d=-0.35, rise=1.9):
    """A brick dormer on a court roof, its front a little stepped gable capped in stone, a cross window in it, its
    slate roof running back into the slope."""
    zr = roof_z(H, slope, d)
    fx, fy = at(x, y, nx, ny, u, d)
    top = zr + h
    back = (h + rise + 0.6) / slope + 0.4
    K.side_prism('brick', fx, fy, nx, ny, w, [(-back, zr - 0.6), (0.0, zr - 0.6), (0.0, top), (-back, top)])
    line = stepped_top(w / 2, top - 0.25, rise, 2)
    K.relief('brick', fx, fy, nx, ny, -0.6, 0.06, line)
    K.relief('trim', fx, fy, nx, ny, -0.68, 0.16, strip(line, 0.04, 0.15))
    K.relief('slate', fx, fy, nx, ny, -back - 0.3, -0.4, [(-w / 2 - 0.14, top - 0.08), (w / 2 + 0.14, top - 0.08), (0.0, top + 0.86)])
    xwin(None, fx, fy, nx, ny, 0.0, zr + 0.45, 0.95, h - 0.95, relieving=False, proud=0.16)
    K.blob('trim', *at(fx, fy, nx, ny, 0.0, -0.25), top - 0.25 + rise + 0.22, 0.2)
    slab('trim', fx, fy, nx, ny, -0.1, 0.12, -w / 2 - 0.06, zr - 0.15, w / 2 + 0.06, zr + 0.12)


def lucarne(x, y, nx, ny, u, H, slope, w=1.8, h=2.1, d=-0.7):
    """A slate dormer of the Vrijdagmarkt roof: its stone front with pilasters, a segmental-headed window behind
    white glazing bars, a moulded pediment, its cheeks and roof in slate."""
    zr = roof_z(H, slope, d, over=0.7)
    fx, fy = at(x, y, nx, ny, u, d)
    top = zr + h
    back = (h + 1.2) / slope + 0.5
    K.side_prism('slate', fx, fy, nx, ny, w, [(-back, zr - 0.6), (0.0, zr - 0.6), (0.0, top), (-back, top)])
    for s in (-1, 1):
        slab('trim', fx, fy, nx, ny, -0.1, 0.14, s * (w / 2) - 0.18, zr - 0.1, s * (w / 2) + 0.02, top)
    slab('trim', fx, fy, nx, ny, -0.1, 0.2, -w / 2 - 0.12, top - 0.05, w / 2 + 0.12, top + 0.22)
    K.relief('trim', fx, fy, nx, ny, -0.1, 0.22, [(t * (w / 2 + 0.16), top + 0.2 + 0.55 * (1 - t * t)) for t in [1.0 - 2.0 * k / 10 for k in range(11)]])
    K.relief('slate', fx, fy, nx, ny, -back - 0.3, -0.3, [(-w / 2 - 0.1, top - 0.08), (w / 2 + 0.1, top - 0.08), (0.0, top + 1.0)])
    ww, wh = w - 0.65, h - 0.6
    K.relief('glass', fx, fy, nx, ny, -0.06, 0.03, lift(seg_outline(ww, wh, 0.2), 0.0, zr + 0.25))
    K.relief('sash', fx, fy, nx, ny, -0.05, 0.09, lift(band_shape(seg_outline(ww, wh, 0.2), seg_outline(ww - 0.16, wh - 0.08, 0.2)), 0.0, zr + 0.25))
    slab('sash', fx, fy, nx, ny, -0.05, 0.1, -0.05, zr + 0.25, 0.05, zr + 0.2 + wh)
    slab('sash', fx, fy, nx, ny, -0.05, 0.08, -ww / 2, zr + 0.25 + wh * 0.5 - 0.04, ww / 2, zr + 0.25 + wh * 0.5 + 0.04)
    slab('trim', fx, fy, nx, ny, -0.1, 0.12, -w / 2 - 0.08, zr - 0.15, w / 2 + 0.08, zr + 0.12)


def course(a0, a1, z0, ridge, z1):
    return coursed_profile(a0, a1, z0, ridge, z1, max(6, int(math.hypot(ridge - a0, z1 - z0) / 0.62)), lip=0.12)


# ------------------------------------------------------------------ the Vrijdagmarkt front (x = FX0, facing west)
FC = (FX0, 0.0)                                    # its middle; u runs along it to the south (towards the camera's side)
NF = (-1.0, 0.0)
K.box('sand', FX0, NY, FX1, BY1, -0.5, H_F)
slab('blue', *FC, *NF, -0.1, 0.16, -22.0, -0.3, 22.0, 0.85)
slab('trim', *FC, *NF, -0.1, 0.2, -22.0, 5.0, 22.0, 5.35)
cornice('trim', *FC, *NF, -22.05, 22.05, H_F, out=0.7, h=0.85)
for s in (-1, 1):
    quoins(*FC, *NF, s * 22.0, 0.85, H_F - 0.85, -s, role='trim', d1=0.12, wrap=0.2)
AC = at(*FC, *NF, 0.0, 0.45)                       # the middle frontispiece, standing 0.45 proud
K.relief('sand', *FC, *NF, -0.1, 0.45, rect(-6.0, -0.4, 6.0, H_F - 0.05))
slab('blue', *AC, *NF, -0.1, 0.16, -6.1, -0.3, 6.1, 0.85)
for a, b in ((-6.1, -1.35), (1.35, 6.1)):
    slab('trim', *AC, *NF, -0.1, 0.2, a, 5.0, b, 5.35)
    cornice('trim', *AC, *NF, a if a < 0 else 2.25, b if b > 0 else -2.25, H_F, out=0.7, h=0.85)
for s in (-1, 1):
    quoins(*AC, *NF, s * 6.0, 0.85, H_F - 0.85, -s, role='trim', d1=0.12)
for k in range(11):
    u = -20.0 + 4.0 * k
    if k == 5:
        continue
    d = 0.45 if 4 <= k <= 6 else 0.0
    lwin(*FC, *NF, u, 1.25, 1.5, 2.95, d=d)
    lwin(*FC, *NF, u, 6.2, 1.5, 2.6, d=d)
# the gateway: its rusticated arch and jambs, the doors and the fanlight
GW, GH = 3.0, 3.8
K.relief('trim', *AC, *NF, -0.1, 0.32, band_shape(window_outline(GW + 1.0, GH + 0.5, 'round'), window_outline(GW, GH, 'round')))
for k in range(5):
    z = 0.9 + 0.62 * k
    for s in (-1, 1):
        a, b = sorted((s * (GW / 2 + 0.45), s * (GW / 2 + (0.9 if k % 2 == 0 else 0.7))))
        slab('trim', *AC, *NF, -0.1, 0.4, a, z, b, z + 0.5)
K.relief('trim', *AC, *NF, -0.1, 0.5, [(-0.3, GH - 0.25), (0.3, GH - 0.25), (0.4, GH + 0.42), (-0.4, GH + 0.42)])
K.opening('door', *AC, 0.0, GW, GH - GW / 2, *NF, 'rect', 0.12)
door_panels(*AC, *NF, 0.0, 0.0, GW, GH - GW / 2, 0.06)
K.relief('glass', *AC, *NF, -0.06, 0.04, [(u, GH - GW / 2 + v) for u, v in arc(0.0, 0.0, GW / 2, 0.0, math.pi, 12)])
for k in range(1, 6):
    a = math.pi * k / 6
    K.relief('sash', *AC, *NF, -0.05, 0.1, [(0.07 * math.sin(a), GH - GW / 2 - 0.07 * math.cos(a)), (-0.07 * math.sin(a), GH - GW / 2 + 0.07 * math.cos(a)),
                                          (GW / 2 * math.cos(a) - 0.07 * math.sin(a), GH - GW / 2 + GW / 2 * math.sin(a) + 0.07 * math.cos(a)),
                                          (GW / 2 * math.cos(a) + 0.07 * math.sin(a), GH - GW / 2 + GW / 2 * math.sin(a) - 0.07 * math.cos(a))])
slab('sash', *AC, *NF, -0.05, 0.12, -GW / 2, GH - GW / 2 - 0.1, GW / 2, GH - GW / 2 + 0.05)
# the cartouche of the Golden Compasses over the gateway
CZ = 5.1
for sgn in (1, -1):
    K.relief('trim', *AC, *NF, -0.1, 0.42, [(1.05 * math.cos(a), CZ + sgn * 0.8 * math.sin(a)) for a in [math.pi * k / 16 for k in range(17)]]
             + [(0.82 * math.cos(a), CZ + sgn * 0.6 * math.sin(a)) for a in [math.pi * (16 - k) / 16 for k in range(17)]])
K.relief('blue', *AC, *NF, -0.1, 0.3, [(0.86 * math.cos(a), CZ + 0.64 * math.sin(a)) for a in [2 * math.pi * k / 24 for k in range(24)]])
for s in (-1, 1):                                  # the compasses' legs, open, and their hinge
    K.relief('gilt', *AC, *NF, -0.1, 0.44, [(-0.05, CZ + 0.42), (0.05, CZ + 0.42), (s * 0.4 + 0.05, CZ - 0.45), (s * 0.4 - 0.05, CZ - 0.45)])
K.relief('gilt', *AC, *NF, -0.1, 0.46, [(0.11 * math.cos(a), CZ + 0.42 + 0.11 * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]])
K.relief('gilt', *AC, *NF, -0.1, 0.45, [(u, CZ - 0.1 + 0.05 * math.cos(u * 2.5)) for u in (-0.3, 0.0, 0.3)] + [(0.3, CZ - 0.18), (-0.3, CZ - 0.18)])
for s in (-1, 1):
    K.relief('trim', *AC, *NF, -0.1, 0.36, [(s * 1.05 + s * 0.35 * math.cos(a), CZ + 0.35 * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]])
# the first floor's middle window
lwin(*FC, *NF, 0.0, 6.45, 1.6, 2.4, d=0.45)
# the high stone dormer breaking the eaves
DZ0, DZ1 = H_F - 0.6, H_F + 3.7
DB = at(*AC, *NF, 0.0, 0.05)
K.side_prism('sand', *DB, *NF, 4.2, [(-4.75, DZ0), (0.0, DZ0), (0.0, DZ1), (-4.75, DZ1)])
K.relief('trim', *DB, *NF, -0.1, 0.25, lift(band_shape(window_outline(1.75, 2.6, 'round'), window_outline(1.3, 2.4, 'round')), 0.0, H_F + 0.25))
K.opening('glass', *DB, H_F + 0.25, 1.3, 2.4, *NF, 'round', 0.08)
slab('sash', *DB, *NF, -0.05, 0.1, -0.05, H_F + 0.25, 0.05, H_F + 2.6)
slab('sash', *DB, *NF, -0.05, 0.09, -0.65, H_F + 1.65, 0.65, H_F + 1.73)
slab('blue', *DB, *NF, -0.1, 0.3, -0.95, H_F + 0.02, 0.95, H_F + 0.25)
for s in (-1, 1):
    slab('trim', *DB, *NF, -0.1, 0.18, s * 2.1 - 0.2, DZ0, s * 2.1 + 0.2, DZ1 - 0.4)
    K.relief('sand', *DB, *NF, -0.4, 0.12, [(s * 2.05, H_F - 0.05), (s * 3.3, H_F - 0.05)] + [(s * 2.05 + s * 1.25 * math.cos(a), H_F - 0.05 + 1.7 * math.sin(a))
                                                                                     for a in [math.pi / 2 * k / 8 for k in range(1, 9)]])
    K.relief('trim', *DB, *NF, -0.4, 0.22, [(s * 3.05 + 0.3 * math.cos(a), H_F + 0.32 + 0.3 * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]])
    fx, fy = at(*DB, *NF, s * 2.1, -0.1)
    lathe(nm('pmUrn'), TRIM, [(0.24 * S, 0.0), (0.24 * S, 0.15 * S), (0.12 * S, 0.25 * S), (0.3 * S, 0.55 * S), (0.26 * S, 0.8 * S), (0.1 * S, 0.95 * S),
                              (0.16 * S, 1.05 * S), (0.0, 1.25 * S)], PL.p(fx, fy, DZ1 + 0.22), segs=12, smooth=True)
slab('trim', *DB, *NF, -0.1, 0.3, -2.35, DZ1 - 0.4, 2.35, DZ1 + 0.02)
K.relief('trim', *DB, *NF, -0.1, 0.32, [(t * 2.45, DZ1 + 1.0 * (1 - t * t)) for t in [1.0 - 2.0 * k / 12 for k in range(13)]]
         + [(t * 2.0, DZ1 + 0.02 + 0.75 * (1 - t * t)) for t in [-1.0 + 2.0 * k / 12 for k in range(13)]])
K.relief('sand', *DB, *NF, -0.3, 0.12, [(t * 2.0, DZ1 + 0.02 + 0.75 * (1 - t * t)) for t in [1.0 - 2.0 * k / 12 for k in range(13)]])
fx, fy = at(*DB, *NF, 0.0, -0.1)
lathe(nm('pmUrn'), TRIM, [(0.3 * S, 0.0), (0.3 * S, 0.18 * S), (0.15 * S, 0.3 * S), (0.38 * S, 0.68 * S), (0.32 * S, 1.0 * S), (0.12 * S, 1.18 * S),
                          (0.2 * S, 1.3 * S), (0.0, 1.55 * S)], PL.p(fx, fy, DZ1 + 1.0), segs=12, smooth=True)
K.relief('slate', *DB, *NF, -4.75, -0.2, [(-2.2, DZ1 - 0.1), (2.2, DZ1 - 0.1), (0.0, DZ1 + 1.3)])
# the roof, its dormers and chimneys
K.prism_y('slate', NY + 0.4, BY1 + 0.6, course(FX0 - 0.7, FX1 + 0.7, H_F - 0.15, (FX0 + FX1) / 2, R_F))
for k in (1, 3, 7, 9):
    lucarne(*FC, *NF, -20.0 + 4.0 * k, H_F, SL_F)
for yc in (-12.0, 9.0):
    K.chimney((FX0 + FX1) / 2 + 0.6, yc, R_F - 1.6, 3.0, w=1.1, role='brick', cap='trim')
# its south end: a brick gable stepping up over the roof, sandstone quoins at the front's corner
EC = ((FX0 + FX1) / 2, NY)
NE = (0.0, -1.0)
K.relief('brick', *EC, *NE, -0.1, 0.08, rect(-4.45, -0.3, 4.4, H_F - 0.3))
slab('blue', *EC, *NE, -0.1, 0.2, -4.6, -0.3, 4.45, 0.85)
GF_F = roof_z(H_F, SL_F, 0.0, over=0.7) + 0.3
stepped_gable(*EC, *NE, 4.5, H_F - 0.4, GF_F, 6.0, 5, d1=0.12)
slab('trim', *EC, *NE, -0.1, 0.24, -4.6, H_F - 0.65, 4.6, H_F - 0.35)
for u in (-2.2, 2.2):
    xwin(None, *at(*EC, *NE, 0.0, 0.08), *NE, u, 1.1, 1.4, 2.5)
    xwin(None, *at(*EC, *NE, 0.0, 0.08), *NE, u, 5.6, 1.4, 2.3)
slab('trim', *EC, *NE, -0.1, 0.2, -4.45, 4.9, 4.4, 5.15)
# the court side of the front range (out of sight): its windows
for k in range(9):
    for z in (1.1, 5.6):
        K.opening('glass', FX1, -18.0 + 4.0 * k, z, 1.4, 2.4, 1.0, 0.0, 'rect', 0.08)

# ------------------------------------------------------------------ the gallery wing (its court face at y = BY0, facing south)
BC = (0.0, BY0)
NB = (0.0, -1.0)
K.box('brick', FX1 - 1.0, BYG, RX1, BY1, -0.5, H_B)
K.box('brick', FX1 - 1.0, BY0, RX1, BYG + 0.1, 4.7, H_B - 0.02)
K.box('brick', RX0, BY0 - 0.1, RX1, BYG + 0.1, -0.5, 4.8)
BAY = (RX0 - FX1) / 8
for k in range(8):                                 # the arcade: spandrels, voussoirs, keystones
    uc = FX1 + BAY * (k + 0.5)
    r = BAY / 2 - 0.36
    K.relief('brick', *BC, *NB, -0.5, 0.1, [(uc - BAY / 2 - 0.01, SPRING)] + arc(uc, SPRING, r, math.pi, 0.0, 14)
             + [(uc + BAY / 2 + 0.01, SPRING), (uc + BAY / 2 + 0.01, 5.15), (uc - BAY / 2 - 0.01, 5.15)])
    K.relief('trim', *BC, *NB, -0.1, 0.22, arc(uc, SPRING, r + 0.34, 0.0, math.pi, 14) + arc(uc, SPRING, r - 0.02, math.pi, 0.0, 14))
    K.relief('trim', *BC, *NB, -0.1, 0.32, [(uc - 0.2, SPRING + r - 0.1), (uc + 0.2, SPRING + r - 0.1), (uc + 0.28, SPRING + r + 0.5), (uc - 0.28, SPRING + r + 0.5)])
    hole('B', uc - r - 0.15, 0.0, uc + r + 0.15, SPRING + 0.5, m=0.0)
    hole('B', uc - r * 0.75, 0.0, uc + r * 0.75, SPRING + r + 0.15, m=0.0)
for k in range(1, 8):                              # the Tuscan columns
    x = FX1 + BAY * k
    y = BY0 + 0.2
    K.box('trim', x - 0.42, y - 0.42, x + 0.42, y + 0.42, -0.3, 0.22)
    prof = [(0.36, 0.2), (0.36, 0.28), (0.31, 0.38), (0.29, 0.44), (0.25, SPRING - 0.5), (0.29, SPRING - 0.46), (0.29, SPRING - 0.4), (0.25, SPRING - 0.36),
            (0.36, SPRING - 0.2), (0.0, SPRING - 0.2)]
    lathe(nm('pmCol'), TRIM, [(a * S, b * S) for a, b in prof], PL.p(x, y, 0.0), segs=16, smooth=True)
    K.box('trim', x - 0.44, y - 0.44, x + 0.44, y + 0.44, SPRING - 0.22, SPRING + 0.02)
for x in (FX1, RX0):                               # the responds against the walls at its ends
    s = 1.0 if x < 0 else -1.0
    K.box('trim', min(x, x + s * 0.45), BY0 - 0.1, max(x, x + s * 0.45), BYG, -0.3, SPRING + 0.02)
slab('trim', *BC, *NB, -0.1, 0.28, FX1, 5.05, RX1 - 0.3, 5.4)
for k in range(8):                                 # the gallery's back wall: doors and windows in stone frames
    uc = FX1 + BAY * (k + 0.5)
    gx, gy = uc, BYG
    if k in (1, 4, 6):
        K.relief('trim', gx, gy, *NB, -0.1, 0.18, lift(band_shape(window_outline(1.7, 2.9, 'rect'), window_outline(1.3, 2.7, 'rect')), 0.0, 0.0))
        K.opening('door', gx, gy, 0.0, 1.3, 2.7, *NB, 'rect', 0.1)
        door_panels(gx, gy, *NB, 0.0, 0.0, 1.3, 2.7, 0.05)
    else:
        xwin(None, gx, gy, *NB, 0.0, 0.9, 1.3, 1.9, relieving=False, proud=0.16)
# the two storeys over it
for k in range(8):
    uc = FX1 + BAY * (k + 0.5)
    xwin('B', *BC, *NB, uc, 5.95, 1.5, 2.45)
    xwin('B', *BC, *NB, uc, 9.75, 1.4, 2.2, relieving=False)
for z0, z1 in ((5.55, 5.78), (9.2, 9.48), (12.0, 12.2)):
    slab('trim', *BC, *NB, -0.1, 0.07, FX1, z0, RX0, z1)
cornice('trim', *BC, *NB, FX1 - 0.9, RX1 + 0.05, H_B, out=0.6, h=0.7)
K.prism_x('slate', FX1 - 0.6, RX1 + 0.6, course(BY0 - 0.6, BY1 + 0.6, H_B - 0.15, (BY0 + BY1) / 2, R_B))
for u in (-9.4, -1.9, 5.6, 12.4):
    dormer_step(*BC, *NB, u, H_B, SL_B)
for xc in (-5.5, 8.0):
    K.chimney(xc, (BY0 + BY1) / 2 + 0.6, R_B - 1.6, 3.2, w=1.1, role='brick', cap='trim')
# its west end, stepping up over the front range's roof
WC = (FX1 - 1.0, (BY0 + BY1) / 2)
NW = (-1.0, 0.0)
GF_B = roof_z(H_B, SL_B, 0.0) + 0.3
stepped_gable(*WC, *NW, 4.5, H_F, GF_B, 6.4, 5, top_window=True)

# ------------------------------------------------------------------ the east wing (its court face at x = RX0, facing west)
EW = (RX0, (NY + BY0) / 2)
K.box('brick', RX0, NY, RX1, BY0, -0.5, H_R)
slab('blue', *EW, *NF, -0.1, 0.14, -17.5, -0.3, 17.6, 0.75)
EBAY = (BY0 - NY) / 9
for k in range(9):
    u = -17.5 + EBAY * (k + 0.5)
    if k == 4:                                     # the doorway: an arched door in a stone surround under a pediment
        px, py = at(*EW, *NF, u)
        K.relief('trim', px, py, *NF, -0.1, 0.3, band_shape(window_outline(2.4, 3.5, 'round'), window_outline(1.7, 3.15, 'round')))
        K.opening('door', px, py, 0.0, 1.7, 3.15, *NF, 'round', 0.1)
        door_panels(px, py, *NF, 0.0, 0.0, 1.7, 2.3, 0.05)
        for s in (-1, 1):
            slab('trim', px, py, *NF, -0.1, 0.38, s * 1.4 - 0.22, 0.0, s * 1.4 + 0.22, 3.6)
        slab('trim', px, py, *NF, -0.1, 0.45, -1.75, 3.6, 1.75, 3.95)
        K.relief('trim', px, py, *NF, -0.1, 0.42, [(-1.85, 3.95), (1.85, 3.95), (0.0, 4.75)])
        hole('E', u - 1.9, 0.0, u + 1.9, 4.8)
    else:
        xwin('E', *EW, *NF, u, 1.0, 1.4, 2.5)
    xwin('E', *EW, *NF, u, 5.55, 1.4, 2.4)
for z0, z1 in ((4.45, 4.75), (5.15, 5.38)):
    slab('trim', *EW, *NF, -0.1, 0.07, -17.5, z0, 17.6, z1)
cornice('trim', *EW, *NF, -17.55, 17.5, H_R, out=0.6, h=0.7)
K.prism_y('slate', NY + 0.4, (BY0 + BY1) / 2, course(RX0 - 0.6, RX1 + 0.6, H_R - 0.15, (RX0 + RX1) / 2, R_R))
for u in (-13.0, -4.5, 4.0, 12.5):
    dormer_step(*EW, *NF, u, H_R, SL_R, w=2.1, h=2.1)
K.chimney((RX0 + RX1) / 2 + 0.5, -6.0, R_R - 1.5, 2.8, w=1.0, role='brick', cap='trim')
# its south end: the stepped gable to the street
SC = ((RX0 + RX1) / 2, NY)
slab('blue', *SC, *NE, -0.1, 0.16, -4.1, -0.3, 4.1, 0.75)
for s in (-1, 1):
    quoins(*SC, *NE, s * 4.0, 0.75, H_R - 0.3, -s, role='trim', d1=0.12)
for u in (-1.9, 1.9):
    xwin(None, *SC, *NE, u, 1.0, 1.35, 2.5)
    xwin(None, *SC, *NE, u, 5.55, 1.35, 2.3)
slab('trim', *SC, *NE, -0.1, 0.07, -4.0, 4.45, 4.0, 4.75)
GF_R = roof_z(H_R, SL_R, 0.0) + 0.3
stepped_gable(*SC, *NE, 4.0, H_R - 0.4, GF_R, 5.8, 5, d1=0.1)
slab('trim', *SC, *NE, -0.1, 0.22, -4.1, H_R - 0.65, 4.1, H_R - 0.35)

# ------------------------------------------------------------------ the court's wall to the street and its gateway
WY = NY + 0.3
CW = (0.0, WY)
K.box('brick', FX1 - 0.2, WY, RX0 + 0.2, WY + 0.6, -0.5, 3.2)
slab('blue', *CW, *NE, -0.1, 0.14, FX1, -0.3, RX0, 0.6)
for x0, x1 in ((FX1 - 0.1, -2.5), (2.5, RX0 + 0.1)):     # the coping, broken by the gateway
    K.box('trim', x0, WY - 0.18, x1, WY + 0.78, 3.15, 3.42)
    K.box('trim', x0, WY - 0.08, x1, WY + 0.68, 3.4, 3.55)
for u in (-11.0, -6.5, 6.5, 11.0):                 # brick piers with stone caps
    slab('brick', *CW, *NE, -0.1, 0.24, u - 0.35, -0.3, u + 0.35, 3.15)
    slab('trim', *CW, *NE, -0.1, 0.34, u - 0.45, 3.1, u + 0.45, 3.6)
    K.blob('trim', u, WY + 0.15, 3.9, 0.32)
# the gateway: a stone block standing proud of the wall, the arch in it, pilasters, entablature, segmental pediment
K.box('trim', -2.5, WY - 0.35, 2.5, WY + 0.95, -0.3, 4.4)
GB = at(*CW, *NE, 0.0, 0.35)
for s in (-1, 1):
    a, b = sorted((s * 1.6, s * 2.58))
    K.box('blue', a, WY - 0.43, b, WY + 1.03, -0.3, 0.55)
    slab('trim', *GB, *NE, -0.1, 0.16, s * 2.1 - 0.25, 0.55, s * 2.1 + 0.25, 4.4)
K.relief('trim', *GB, *NE, -0.1, 0.18, band_shape(window_outline(3.75, 4.0, 'round'), window_outline(3.2, 3.75, 'round')))
K.relief('trim', *GB, *NE, -0.1, 0.3, [(-0.25, 3.5), (0.25, 3.5), (0.32, 4.3), (-0.32, 4.3)])
K.opening('door', *GB, 0.0, 3.2, 3.75, *NE, 'round', 0.1)
door_panels(*GB, *NE, 0.0, 0.1, 3.2, 2.2, 0.05)
for u in (-1.2, -0.6, 0.0, 0.6, 1.2):
    slab('iron', *GB, *NE, -0.05, 0.1, u - 0.04, 2.45, u + 0.04, 2.45 + 1.2 * math.sqrt(max(0.0, 1.0 - (u / 1.6) ** 2)))
K.box('trim', -2.85, WY - 0.6, 2.85, WY + 1.15, 4.4, 4.9)
GP = at(*CW, *NE, 0.0, 0.6)
K.relief('trim', *GP, *NE, -1.6, 0.06, [(t * 2.85, 4.88 + 1.1 * (1 - t * t)) for t in [1.0 - 2.0 * k / 12 for k in range(13)]]
         + [(t * 2.25, 4.88 + 0.75 * (1 - t * t)) for t in [-1.0 + 2.0 * k / 12 for k in range(13)]])
K.relief('trim', *GP, *NE, -1.6, -0.1, [(t * 2.25, 4.88 + 0.75 * (1 - t * t)) for t in [1.0 - 2.0 * k / 12 for k in range(13)]])
hole('W', -2.7, 0.0, 2.7, 6.0, m=0.0)

# ------------------------------------------------------------------ the vines on the court's walls and the street wall
VB = [[], [], []]


def leaf_cloud(name, mat, leaves):
    """Leafy masses as one mesh: each an ellipsoid (its centre, its radii along x, y and z), so a vine lies flat on
    its wall."""
    tmpl = bmesh.new()
    bmesh.ops.create_icosphere(tmpl, subdivisions=2, radius=1.0)
    tv = [v.co.copy() for v in tmpl.verts]
    tf = [[v.index for v in f.verts] for f in tmpl.faces]
    tmpl.free()
    verts, faces = [], []
    for c, rx, ry, rz in leaves:
        base = len(verts)
        verts += [(c[0] + v.x * rx, c[1] + v.y * ry, c[2] + v.z * rz) for v in tv]
        faces += [[base + i for i in f] for f in tf]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def leaf(x, y, z, r, rz=None):
    return (PL.p(x, y, z), r * S, r * S, (rz if rz is not None else r) * S)


def vines(key, x, y, nx, ny, u0, u1, z0, z1, seed, cover=0.0, stems=(), step=0.34, fade=0.4):
    """A vine climbing a wall: overlapping leafy blobs pressed to it in patches that thin out upwards, thickest
    round its stems, keeping clear of the windows."""
    r_ = random.Random(seed)
    holes = HOLES.get(key, [])
    for i in range(int((u1 - u0) / step) + 1):
        for j in range(int((z1 - z0) / step) + 1):
            u = u0 + i * step + r_.uniform(-0.13, 0.13)
            z = z0 + j * step + r_.uniform(-0.13, 0.13)
            if any(a < u < c and b < z < d for a, b, c, d in holes):
                continue
            m = cover + 0.9 * scenery._nz(u * 0.17 + seed * 1.7, z * 0.24, seed * 0.31) + 0.35 * scenery._nz(u * 0.7, z * 0.7, seed + 2.2)
            if stems:
                m += max(0.0, 0.55 - min(abs(u - s) for s in stems) / 3.0)
            m -= fade * (z - z0) / max(1.0, z1 - z0)
            if m < 0.0 or u < u0 or u > u1 or z < z0:
                continue
            px, py = at(x, y, nx, ny, u, r_.uniform(0.03, 0.14))
            r, ru, rz = r_.uniform(0.22, 0.4), r_.uniform(1.0, 1.3), r_.uniform(0.8, 1.0)
            radii = (0.5 * r, ru * r, rz * r) if abs(nx) > 0.5 else (ru * r, 0.5 * r, rz * r)
            VB[r_.randrange(3)].append((PL.p(px, py, z), *(q * S for q in radii)))


vines('B', *at(*BC, *NB, 0.0, 0.1), *NB, FX1 + 0.4, RX0 - 0.4, 3.0, 12.0, 11, cover=0.05, stems=(-7.5, 3.75, 11.25))
vines('E', *EW, *NF, -17.2, 17.2, 0.5, 9.0, 23, cover=0.0, stems=(-14.0, -4.0, 9.5, 15.5))
vines('W', *CW, *NE, -14.6, 14.6, 0.3, 3.1, 37, cover=-0.05, stems=(-9.0, 4.5, 12.5), fade=0.1)
for k, x in enumerate((FX1 + BAY * 2, FX1 + BAY * 5)):     # up two of the columns into the spandrels
    for j in range(9):
        a = j * 1.4 + k
        VB[(j + k) % 3].append(leaf(x + 0.3 * math.cos(a), BY0 + 0.2 + 0.3 * math.sin(a), 0.3 + j * 0.32, 0.24))

# ------------------------------------------------------------------ the parterre, its urn, and the vine arbours
hedge = []
for bx0, by0, bx1, by1 in BEDS:
    for (ax, ay), (bx, by) in (((bx0, by0), (bx1, by0)), ((bx1, by0), (bx1, by1)), ((bx1, by1), (bx0, by1)), ((bx0, by1), (bx0, by0))):
        n = max(2, int(math.hypot(bx - ax, by - ay) / 0.3))
        for k in range(n):
            t = k / n
            hedge.append((PL.p(ax + (bx - ax) * t, ay + (by - ay) * t, 0.26), 0.3 * S, 0.95))
    for cx, cy in ((bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)):
        hedge.append((PL.p(cx, cy, 0.55), 0.48 * S, 1.0))
    mx, my = (bx0 + bx1) / 2, (by0 + by1) / 2
    hedge.append((PL.p(mx, my, 0.75), 0.7 * S, 1.05))
    hedge.append((PL.p(mx, my, 1.55), 0.45 * S, 1.0))
blob_cloud('pmHedge', HEDGE, hedge, subdivisions=2)
K.box('blue', PCX - 0.7, PCY - 0.7, PCX + 0.7, PCY + 0.7, -0.2, 0.25)
lathe(nm('pmUrn'), TRIM, [(0.5 * S, 0.0), (0.42 * S, 0.12 * S), (0.36 * S, 0.9 * S), (0.5 * S, 1.0 * S), (0.18 * S, 1.15 * S), (0.2 * S, 1.3 * S),
                          (0.62 * S, 1.7 * S), (0.58 * S, 2.1 * S), (0.4 * S, 2.25 * S), (0.0, 2.25 * S)], PL.p(PCX, PCY, 0.25), segs=16, smooth=True)
VB[0].append(leaf(PCX, PCY, 2.55, 0.4, 0.28))


def arbour(x, y, w=2.6, dd=2.6, h=2.5, seed=1):
    """A vine arbour: four oak posts, beams and slats, the vine over its top and hanging from its edges."""
    r_ = random.Random(seed)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('wood', x + sx * w / 2 - 0.1, y + sy * dd / 2 - 0.1, x + sx * w / 2 + 0.1, y + sy * dd / 2 + 0.1, -0.2, h)
        K.box('wood', x - w / 2 - 0.35, y + sx * dd / 2 - 0.09, x + w / 2 + 0.35, y + sx * dd / 2 + 0.09, h - 0.06, h + 0.16)
    for k in range(6):
        xs = x - w / 2 + w * k / 5
        K.box('wood', xs - 0.06, y - dd / 2 - 0.35, xs + 0.06, y + dd / 2 + 0.35, h + 0.12, h + 0.27)
    for i in range(8):
        for j in range(8):
            px, py = x - w / 2 - 0.3 + (w + 0.6) * i / 7, y - dd / 2 - 0.3 + (dd + 0.6) * j / 7
            if r_.random() < 0.85:
                r = r_.uniform(0.3, 0.42)
                VB[r_.randrange(3)].append(leaf(px + r_.uniform(-0.12, 0.12), py + r_.uniform(-0.12, 0.12), h + 0.42 + r_.uniform(-0.1, 0.15), r, 0.8 * r))
            if (i in (0, 7) or j in (0, 7)) and r_.random() < 0.5:
                r = r_.uniform(0.22, 0.32)
                VB[r_.randrange(3)].append(leaf(px, py, h - 0.1 - r_.uniform(0.0, 0.5), r, 1.2 * r))
    for sx, sy in ((-1, -1), (1, 1)):
        for j in range(7):
            VB[j % 3].append(leaf(x + sx * w / 2 + 0.1 * math.cos(j), y + sy * dd / 2 + 0.1 * math.sin(j), 0.3 + 0.33 * j, 0.2))


arbour(-6.5, -15.0, seed=3)
arbour(9.5, 7.5, seed=5)
for k in range(3):
    leaf_cloud(f'pmVines{k}', VINE[k], VB[k])


# ------------------------------------------------------------------ lamps on the square and the street
def lamp(x, y):
    lathe(nm('pmLampPost'), IRON, [(0.2 * S, 0.0), (0.2 * S, 0.3 * S), (0.1 * S, 0.45 * S), (0.07 * S, 3.4 * S), (0.13 * S, 3.5 * S), (0.13 * S, 3.6 * S)],
          PL.p(x, y, 0.0), segs=10, smooth=True)
    K.box('lantern', x - 0.22, y - 0.22, x + 0.22, y + 0.22, 3.6, 4.25)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('iron', x + sx * 0.24 - 0.04, y + sy * 0.24 - 0.04, x + sx * 0.24 + 0.04, y + sy * 0.24 + 0.04, 3.58, 4.27)
    lathe(nm('pmLampCap'), IRON, [(0.42 * S, 0.0), (0.0, 0.42 * S)], (0.0, 0.0, 0.0), segs=4,
          matrix=Matrix.Translation(PL.p(x, y, 4.25)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    K.blob('iron', x, y, 4.75, 0.09)


LAMPS = [(-29.0, -6.0), (-29.0, 9.0), (-12.0, -25.0), (12.0, -25.0)]
for lx, ly in LAMPS:
    lamp(lx, ly)

K.build(ROLES, 'pm')


# ------------------------------------------------------------------ lindens on the square and the street, visitors
def avoid(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 1.2
    if any(in_rect(xm, ym, f, m) for f in FOOT):
        return True
    return any(math.hypot(xm - lx, ym - ly) < 1.5 + r / S for lx, ly in LAMPS)


LINDEN = ('#4f7f37', '#5c8c3e', '#466f31')
for (gx, gy, gr), seed in (((-35.5, 13.0, 4.5), 61), ((29.0, -12.0, 4.5), 62), ((28.5, 1.0, 3.5), 63)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.075, density=2.0, cap=7, seed=seed, gaps=0.05, edge=0.2, colours=LINDEN, avoid=avoid)

SPOTS = [(-30.5, -10.0), (-31.8, -8.7), (-27.8, 3.0), (-33.0, -0.5), (-27.0, -16.5), (-36.0, -4.5), (-29.0, 14.5), (-33.5, 6.5), (-26.8, 0.8),
         (-10.0, -26.5), (-8.6, -27.8), (3.5, -25.5), (8.0, -29.0), (-18.0, -29.5), (18.5, -27.5), (0.6, -24.2),
         (1.0, -14.0), (2.3, -13.2), (6.0, 4.5), (7.4, 4.9), (-1.5, 8.0), (13.0, -6.0), (13.2, -4.6), (0.0, -2.0), (10.5, -16.0),
         (2.0, 14.6), (5.5, 15.0), (9.0, 14.2)]
K.people(SPOTS, PL.people_scale(exaggerate=1.5), seed=1555)

render('plantin-moretus')
