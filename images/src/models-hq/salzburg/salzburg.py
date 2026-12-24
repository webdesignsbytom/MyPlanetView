# Salzburg in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres with the town and the hill drawn
# closer together, to fit, as a museum model. Hohensalzburg along the top of the Festungsberg: the long white north
# range over the town with its rows of framed windows on a battered stone footing, buttresses running down the rock
# beneath it; the Hoher Stock rising behind with its windows, quoins, cornice and dormered hipped roof; the round
# bell tower, the square keep, the Reckturm with its corbelled gallery and corner turrets under a tall roof, the
# square tower, the round corner bastions with their gun ports and low caps, and the curtain walls round the back
# under their roofed wall-walks. The hill in two steps of Nagelfluh cliff, the wooded slopes between and round its
# ends. Below, the old town: the cathedral's pale front between its twin towers, their belfry stages with louvred
# arches, clock faces and onion caps, the three portals, the nave and transept with their round-headed windows, the
# apses, and over the crossing the octagonal drum with its windows and the ribbed green dome and lantern; the
# Kollegienkirche's towers and dome; the Residenz fountain; rows of tall pastel houses, their windows framed with sills,
# string courses and cornices, arcades on some ground floors, roofs in courses with dormers and chimneys. The Salzach
# between stone embankments with their copings and railings, the Makartsteg arching over it, trees on the far bank's
# promenade, and people. The ground is one piece with the base (ground_tile, through scenery.py's Land).
# Run: blender -b --factory-startup -P salzburg.py -- salzburg-1024.png 1024 salzburg.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.0145)
S = PL.S
YR, HWR = -68.0, 11.0                           # the Salzach's line and half its width (metres)
LEVEL = -0.045                                  # the water, tile units below the town
QT = -YR - HWR                                  # unused placeholder removed below
YQ, YF = YR + HWR + 0.2, YR - HWR - 0.2         # the faces of the town's and the far bank's embankment walls
XQ, XF = 70.0, 44.0                             # how far each wall runs either way from the middle
FX, DX, DY = -40.0, 4.0, -12.0                  # the cathedral: its front, the crossing's middle
KX, KY = -68.0, 4.0                             # the Kollegienkirche
BX = 22.0                                       # the Makartsteg
CL_LO = [(-38.0, 20.0), (-16.0, 18.5), (6.0, 19.0), (26.0, 21.0)]                         # the lower step of cliff
CL_HI = [(-52.0, 32.0), (-30.0, 29.5), (-8.0, 29.0), (14.0, 29.5), (34.0, 31.0), (50.0, 36.0)]   # the upper, the fortress above it
