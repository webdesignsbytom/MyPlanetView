# Sangay National Park in the high-quality look (hq.py, scenery.py): Sangay, Ecuador's restless volcano,
# 5,230 m, one of the most active on Earth, rising alone over the green páramo at the edge of the Amazon.
# Its cone nearly perfect but carved by gullies running from the summit, a deep ravine down its south-east
# flank where the lava and the hot avalanches run, a shoulder on its north-west side; the summit crater
# breathing a white plume of steam that drifts off east. Snow lies on the upper cone between the gullies,
# the ash darkening the gullies and greying the summit; below the snow bare dark ash and scree, then the
# tawny páramo with its tussock grass, a river meandering across the front, and the cloud forest climbing
# the foothills at the right and the left. Drawn in tile units; the cone's slopes steepened to read.
# Run: blender -b --factory-startup -P sangay-national-park.py -- sangay-national-park-1024.png 1024 sangay-national-park.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
CX, CY = 0.05, 0.15                                # the cone's centre (tile units)
RB, H = 1.25, 1.12                                 # its foot's radius and its height
TC = 0.075                                       # the crater's rim, as a share of the foot's radius
THR = -0.9                                        # the ravine's bearing from the summit: south-east, to the front right
SHX, SHY = CX + 0.5 * RB * math.cos(2.4), CY + 0.5 * RB * math.sin(2.4)


def nz(x, y, s):
    return mnoise.noise(Vector((x, y, s)))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


class Volcano:
    """Sangay's cone as a scenery feature: its height, and the snow, ash, rock and scree on it."""
    order = 0

    def __init__(self, land):
        self.i_snow = land.mat(material('sgSnow', '#f1f3f6', 0.6, vary='#e3e7ec', vary_scale=20.0, bump=0.2, bump_scale=200.0))
        self.i_ashsnow = land.mat(material('sgAshSnow', '#b9bbbd', 0.7, vary='#a7a9ab', vary_scale=25.0, bump=0.25, bump_scale=200.0))
        self.i_ash = land.mat(material('sgAsh', '#4f4a45', 0.9, vary='#5c564f', vary_scale=18.0, bump=0.4, bump_scale=260.0))
        self.i_scree = land.mat(material('sgScree', '#6a625a', 0.92, vary='#5a534c', vary_scale=14.0, bump=0.4, bump_scale=300.0))
        self.i_rock = land.mat(cavity(material('sgRock', '#58524c', 0.85, vary='#4a4540', vary_scale=30.0, bump=0.6, bump_scale=160.0), 0.02, 0.5))
        self.i_lava = land.mat(material('sgLava', '#3a3532', 0.9, vary='#463f3a', vary_scale=40.0, bump=0.5, bump_scale=220.0))
        self.cache = {}

    def field(self, x, y):
        """(height above the ground, how deep in a gully, how deep in the ravine, t: out from the summit 0..1)."""
        key = (round(x, 6), round(y, 6))
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        dx, dy = x - CX, y - CY
        rho = math.hypot(dx, dy)
        th = math.atan2(dy, dx)
        c, s = math.cos(th), math.sin(th)
        wob = 1.0 + 0.07 * nz(c * 1.3, s * 1.3, 3.1) + 0.03 * nz(c * 4.0, s * 4.0, 4.2)
        t = rho / (RB * wob)
        if t >= 1.0:
            out = (0.0, 0.0, 0.0, t)
            self.cache[key] = out
            return out
        # the cone: concave, steep near the summit and spreading in a long foot; the crater at the top
        rim = H * (1.0 - 0.025 * sst(0.4, 1.0, math.cos(th - THR)))      # the rim lower over the ravine
        if t < TC:
            z = rim - 0.075 * H * (1.0 - (t / TC) ** 2) ** 0.7
        else:
            z = rim * ((1.0 - t) / (1.0 - TC)) ** 1.4 + 0.012 * H * (1.0 - sst(TC, TC + 0.04, t))
        # gullies from the summit down, wandering and branching lower down, never even stripes
        thw = th + 0.32 * nz(rho * 4.0, th * 1.2, 7.7) + 0.08 * nz(rho * 14.0, th * 3.5, 8.1)
        amp = sst(-0.2, 0.45, nz(c * 3.2, s * 3.2, 9.3)) * (0.4 + 0.6 * sst(-0.2, 0.5, nz(rho * 4.0, th * 3.0, 9.9)))   # each gully its own depth, many fading out
        g1 = (1.0 - abs(math.sin(thw * 4.5))) ** 5
        g2 = (1.0 - abs(math.sin(thw * 9.5 + 1.3))) ** 5 * sst(0.5, 0.7, t)
        gully = max(g1, 0.6 * g2) * amp
        z -= H * 0.05 * gully * sst(TC + 0.02, 0.3, t) * (1.0 - sst(0.7, 1.0, t))
        # the ravine: a V notch down the south-east flank, curving as it falls
        d = math.atan2(math.sin(th - THR - 0.3 * (t - 0.4)), math.cos(th - THR - 0.3 * (t - 0.4))) * rho
        hw = 0.025 + 0.09 * t
        rv = max(0.0, 1.0 - (d / hw) ** 2) * sst(TC, TC + 0.12, t) * (1.0 - sst(0.75, 0.97, t))
        z -= 0.13 * H * rv * (0.6 + 0.4 * math.sin(math.pi * min(1.0, t / 0.8)))
        z += 0.07 * H * math.exp(-((x - SHX) ** 2 + (y - SHY) ** 2) / 0.018)             # the north-west shoulder
        z += 0.008 * H * nz(x * 14.0, y * 14.0, 5.5) * sst(0.0, 0.3, 1.0 - t)
        out = (max(0.0, z), gully, rv, t)
        self.cache[key] = out
        return out

    def shape(self, x, y, z):
        return z + self.field(x, y)[0]

    def pick(self, z, nzv, x, y):
        mz, gully, rv, t = self.field(x, y)
        if mz < 0.02 * H:
            return None
        rel = mz / H
        if t < TC:
            return self.i_ash
        if rv > 0.3 and rel > 0.06:
            return self.i_lava
        streak = nz(math.atan2(y - CY, x - CX) * 9.0, rel * 2.0, 6.6)                      # tones running downhill
        if rel > 0.84 + 0.04 * streak:
            return self.i_ash if gully > 0.6 else self.i_ashsnow
        sl = 0.5 + 0.07 * nz(x * 4.0, y * 4.0, 2.2) + 0.03 * nz(x * 14.0, y * 14.0, 2.9)
        if rel > sl:
            if gully > 0.55 or nzv < 0.45:
                return self.i_ash
            return self.i_snow
        if nzv < 0.55:
            return self.i_rock
        if rel > 0.13 + 0.05 * streak:
            return self.i_ash if streak > 0.1 else self.i_scree
        return None

    def clear(self, x, y, r):
        return self.field(x, y)[0] < 0.1 * H

    def dress(self):
        pass


land = Land(grass=('#86914a', '#949a55'), earth='#6e5d45')
land.add(Volcano(land))
meander_river(land, [(-1.62, -0.35), (-1.05, -0.85), (-0.45, -1.13), (0.25, -1.2), (0.85, -1.08), (1.3, -0.8), (1.62, -0.55)], width=0.07, wiggle=0.7, seed=5, bar='pebble')
land.build(rings=340, segs=1100)
wood(land, (1.05, -0.62, 0.42), kind='broadleaf', size=0.04, seed=4, cap=150)
wood(land, (-1.12, -0.45, 0.36), kind='broadleaf', size=0.038, seed=6, cap=90)
wood(land, (-0.1, -1.25, 0.28), kind='broadleaf', size=0.036, seed=11, cap=40)
grass_drifts(land, size=0.026, cap=900, seed=8, colours=('#a39a55', '#b3a862', '#8f9147'))


# ------------------------------------------------------------------ the plume: white steam from the crater, drifting east
def ranged(mat, src, lo, hi, amount):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def steam_mat(name, alpha, z0, z1):
    """White, translucent steam: thinning at its edges, where it is seen edge-on, and fading as it rises from z0 to z1."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = lin('#ffffff')
    bsdf.inputs['Roughness'].default_value = 0.9
    bsdf.inputs['Emission Color'].default_value = lin('#ffffff')
    bsdf.inputs['Emission Strength'].default_value = 1.0
    edge = ranged(mat, n.new('ShaderNodeLayerWeight').outputs['Facing'], 0.75, 0.0, alpha)
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    fade = ranged(mat, sep.outputs['Z'], z1, z0, 1.0)
    m = n.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    l.new(edge, m.inputs[0])
    l.new(fade, m.inputs[1])
    l.new(m.outputs['Value'], bsdf.inputs['Alpha'])
    return mat


rng = random.Random(839603)
TOP = G + H - 0.03
PLUME = []
for k in range(30):
    h = 0.02 + 0.013 * k
    a = rng.uniform(0.0, 2 * math.pi)
    spread = rng.uniform(0.0, 0.015 + 0.004 * k)
    PLUME.append((Vector((CX + 0.9 * h + spread * math.cos(a), CY + 0.25 * h + spread * math.sin(a), TOP + h * (1.0 - 0.35 * h))),
                  0.035 + 0.0035 * k, 0.8))
while len(PLUME) < 38:                            # wisps tearing off its edges
    h = rng.uniform(0.12, 0.4)
    a = rng.uniform(0.0, 2 * math.pi)
    spread = 0.05 + 0.08 * h
    PLUME.append((Vector((CX + 0.9 * h + spread * math.cos(a), CY + 0.25 * h + spread * math.sin(a), TOP + h * (1.0 - 0.35 * h))),
                  rng.uniform(0.025, 0.045), 0.7))
blob_cloud('sgPlume', steam_mat('sgSteam', 0.85, TOP, TOP + 0.42), PLUME, subdivisions=2).visible_shadow = False

bpy.context.scene.cycles.transparent_max_bounces = 48   # the plume's layers, so none goes dark
render('sangay-national-park')
