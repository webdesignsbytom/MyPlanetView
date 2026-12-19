# My Planet View HQ mini-diorama, metre-based original geometry.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
def landform(pl,name,cx,cy,rx,ry,profile,mats,pick,seed=1,segs=80,rough=.06,base=0,smooth=True):
    """Closed irregular ring mesh from a profile of fractional radius and height in metres.
    Radius goes from outside at bottom to inside at top, including stepped/indented crater rims."""
    lr=random.Random(seed);vs=[];fs=[];mi=[];ph=[lr.uniform(0,math.tau) for _ in range(4)]
    for i,(r,z) in enumerate(profile):
        for k in range(segs):
            a=k*math.tau/segs;wav=.55*math.sin(5*a+ph[0])+.27*math.sin(9*a+ph[1])+.18*math.sin(17*a+ph[2]);dr=1+rough*wav*(.4+.6*r)
            dz=rough*.35*(profile[-1][1]-profile[0][1])*math.sin(7*a+ph[3])*r*min(1,i*.5)
            vs.append(tuple(pl.p(cx+rx*r*dr*math.cos(a),cy+ry*r*dr*math.sin(a),base+z+dz)))
    for i in range(len(profile)-1):
        for k in range(segs):
            j=(k+1)%segs;fs.append((i*segs+k,i*segs+j,(i+1)*segs+j,(i+1)*segs+k));mi.append(pick(i,(k+.5)*math.tau/segs,(profile[i][0]+profile[i+1][0])/2,(profile[i][1]+profile[i+1][1])/2))
    fs.append(tuple(reversed(range(segs))));mi.append(pick(0,0,1,0))
    fs.append(tuple(range((len(profile)-1)*segs,len(profile)*segs)));mi.append(pick(len(profile)-1,0,profile[-1][0],profile[-1][1]))
    return mesh_obj(name,vs,fs,mats,mi,smooth)

def mesh_obj(name,verts,faces,mats,indices=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    for mat in mats:me.materials.append(mat)
    for i,f in enumerate(me.polygons):
        f.material_index=indices[i] if indices is not None else 0
        f.use_smooth=smooth
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    return ob

def role_materials(K,extra=None):
    out={'stone':M['limestone'],'trim':M['whiteStone'],'shade':M['travertineDark'],'roof':M['slate'],'glass':M['window'],'door':M['door'],'dark':M['shadow'],'recess':M['shadow'],'palm':M['leaf'],'iron':M['iron'],'lampGlass':M['white'],'brick':M['brick'],'white':M['white'],'wood':M['wood'],'gold':M['gold'],'green':M['leaf'],'steel':M['steel']}
    out.update(extra or {});return out

def surface_z(pl,x,y):
    sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    hit=sc.ray_cast(dg,pl.p(x,y,1000),Vector((0,0,-1)))
    return (hit[1].z-G)/pl.S if hit[0] else None

# Volunteer Point, East Falkland: king penguin colony on low grassy coastal plain,
# white sand beach and clear blue sea with a few gentle breaking waves.
def ellipsoid(name,mat,pl,x,y,z,rx,ry,rz,angle=0,subdivisions=2):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=subdivisions,radius=1,matrix=Matrix.Translation(pl.p(x,y,z))@Matrix.Rotation(angle,4,'Z')@Matrix.Diagonal((rx*pl.S,ry*pl.S,rz*pl.S,1)))
    return finish(name,bm,mat,smooth_all=True)

setup('grass')
if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
    bpy.context.scene.cycles.use_denoising=False
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 48)
    bpy.context.scene.render.threads_mode='FIXED'
    bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
S=.035;PL=Plan(S);K=Kit(PL)
M['grass2']=material('Low maritime Falklands grass','#88a45b',.89,vary='#aeb77a',vary_scale=11,bump=.3,bump_scale=155)
M['sand2']=material('Pale white Volunteer Beach sand','#e5dfc7',.90,vary='#f0ead3',vary_scale=13,bump=.22,bump_scale=150)
M['water2']=material('Cold clear coastal water','#3b8c9f',.23,vary='#75b7bc',vary_scale=8,bump=.11,bump_scale=30,coat=.19)
M['foam']=material('White sea foam','#e5eeeb',.76)
M['darkPenguin']=material('Blue-black penguin back','#354346',.69,vary='#687376',vary_scale=25,bump=.13,bump_scale=180)
M['headPenguin']=material('Dark king penguin hood','#293436',.72,vary='#475154',vary_scale=30,bump=.08)
M['whitePenguin']=material('Warm white penguin breast','#f0eee2',.71,vary='#deded5',vary_scale=39,bump=.07)
M['goldPenguin']=material('Golden-orange king penguin neck markings','#f4ae35',.70,vary='#e48a26',vary_scale=32)
M['beakPenguin']=material('Dark grey penguin beak','#4d5656',.66)
M['footPenguin']=material('Small grey flippers and feet','#596160',.76)
M['eyePenguin']=material('Penguin eyes','#253131',.32,coat=.22)
M['tussock']=material('Tussock grass','#a1aa63',.9,vary='#bbc68a')
bpy.data.objects['turf'].data.materials[0]=M['grass2']
def shore(x):return -18.3+4.4*math.sin(x/17)-1.6*math.cos(x/7.5)
xs=[-50+i*1.25 for i in range(81)]
slab('Broad white sand beach',M['sand2'],[PL.xy(x,shore(x)+9) for x in xs]+[PL.xy(x,shore(x)-6) for x in reversed(xs)],G-.004,G+.008,margin=.008,ground=True)
slab('Cold Atlantic sea',M['water2'],[PL.xy(x,shore(x)-5.8) for x in xs]+[PL.xy(50,-52),PL.xy(-50,-52)],G-.004,G+.005,margin=.008,ground=True)
for k in range(3):
    for i in range(17):
        x=-38+i*4.6;pts=[]
        for j in range(9):
            xx=x+j*.44;y=shore(xx)-6.2-k*2.6+math.sin(j*.8+k)*.22
            if PL.r(xx,y)<41.3:pts.append(PL.p(xx,y,.24))
        if len(pts)>3:tube('Thin foam wave crest',M['foam'],pts,(.075 if k else .11)*S,1)
# Low rolling grassy banks behind the coastline, softly merging with the pasture.
landform(PL,'Low rounded grassy bank',-10,19,24,14,[(1,-.15),(.95,.10),(.80,.55),(.60,1.35),(.30,2.0),(.05,2.1)],[M['grass2']],lambda *a:0,seed=6,segs=80,rough=.08,smooth=True)
landform(PL,'Low second grassy bank',15,18,18,13,[(1,-.15),(.94,.15),(.76,.63),(.46,1.15),(.12,1.4)],[M['grass2']],lambda *a:0,seed=8,segs=72,rough=.09,smooth=True)
# Foreground sand and grassy verge texture, low wind-swept tussocks; no trees.
rng=random.Random(41);bl=[]
for i in range(130):
    x=rng.uniform(-41,41);y=rng.uniform(-4,40);r=rng.uniform(.35,.70)
    if PL.r(x,y)+r>41 or y<shore(x)+10 or (abs(x)<24 and -3<y<28):continue
    for j in range(12):
        a=rng.uniform(0,math.tau);rr=r*rng.uniform(.14,.75)
        bl.append((PL.p(x+rr*math.cos(a),y+rr*math.sin(a),.20+rng.uniform(.2,.6)*r),r*rng.uniform(.24,.43)*S,rng.uniform(.9,1.9)))
if bl:blob_cloud('Low clusters of coastal grass',M['tussock'],bl,subdivisions=3)
# Detailed editable geometry grouped by material; dark head/back, white breast,
# golden auricular and throat patches, black slender beak, long flippers and feet.
B={}
def penguin(x,y,f,a,kind='king',lying=False):
    ca=math.cos(a);sa=math.sin(a);z0=surface_z(PL,x,y) or (.23 if y<shore(x)+9 else .05)
    def P(q):
        u,v,w=q
        if lying:v,w=w-1.65,-v+.53
        return PL.p(x+(u*ca-v*sa)*f,y+(u*sa+v*ca)*f,z0+w*f)
    def E(k,q,rr,rot=None,sub=3):
        bm=B.setdefault(k,bmesh.new());m=Matrix.Translation(P(q))@Matrix.Rotation(a,4,'Z')
        if lying:m=m@Matrix.Rotation(math.pi/2,4,'X')
        if rot is not None:m=m@rot
        bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1,matrix=m@Matrix.Diagonal((*[r*f*S for r in rr],1)))
    E('darkPenguin',(0,.04,1.79),(.56,.56,1.13))
    E('whitePenguin',(0,-.30,1.73),(.456,.31,1.02))
    E('darkPenguin',(0,.005,2.67),(.35,.34,.60))
    E('headPenguin',(0,-.01,3.07),(.33,.37,.37))
    # Golden chest and orange auricular patches at the black head's lower edge.
    if kind=='king':E('goldPenguin',(0,-.267,2.63),(.255,.145,.33))
    else:E('whitePenguin',(0,-.03,3.22),(.30,.35,.12))
    for sg in (-1,1):
        E('goldPenguin' if kind=='king' else 'whitePenguin',(sg*.279,-.037,2.96 if kind=='king' else 3.20),(.090,.17,.219 if kind=='king' else .10))
        E('eyePenguin',(sg*.257,-.22,3.16),(.055,.047,.052),sub=2)
        E('footPenguin',(sg*.21,-.07,.13),(.24,.40,.12),sub=2)
        # Long tapering flippers with natural outward tilt.
        E('darkPenguin',(sg*.57,.06,1.70),(.14,.28,.64),Matrix.Rotation(sg*-.16,4,'Y'))
    E('beakPenguin' if kind=='king' else 'goldPenguin',(0,-.46,3.05),(.107,.33,.085),sub=2)
    E('goldPenguin',(0,-.55,3.012),(.070,.225,.033),sub=2)
    E('darkPenguin',(0,.45,.86),(.25,.36,.16),sub=2)
# Individuals vary in size, direction and position; a dense colony toward grassy back.
spots=[]
for i in range(3400):
    x=rng.uniform(-30,30);y=rng.uniform(-16,32)
    if PL.r(x,y)>38 or y<shore(x)-2 or any((x-a)**2+(y-b)**2<3.5**2 for a,b in spots):continue
    if y>3 and not (((x+7)/22)**2+((y-16)/15)**2<1.05 or ((x-19)/12)**2+((y-12)/13)**2<1.05):continue
    if y<3 and rng.random()<.91:continue
    if y>8 and abs(x)>20 and rng.random()<.55:continue
    spots.append((x,y))
    if len(spots)==58:break
for i,(x,y) in enumerate(spots):
    f=rng.uniform(1.12,1.43) if y>7 else rng.uniform(1.48,1.7)
    penguin(x,y,f,rng.uniform(-1.8,1.9),lying=(i%12==0))
# Three especially readable kings on the front beach; facing slightly different directions.
for x,y,f,a in [(-12,-17,1.8,-.30),(-5,-15,1.95,.25),(2,-17,1.8,.85),(10,-11,1.62,-.45)]:
    if y>shore(x)-5:penguin(x,y,f,a)
# Small separate gentoo group, smaller bodies and characteristic white head stripes.
for i,(x,y) in enumerate([(22,-3),(27,-1),(28,4),(22,5),(31,2),(26,10)]):
    penguin(x,y,1.02+(.12*(i%3)),.25*(i-3),kind='gentoo',lying=i==2)
# Brown down king-penguin chicks at the colony's edge.
M['chick']=material('Fluffy brown king penguin chick down','#835638',.96,vary='#b08454',bump=.38,bump_scale=140)
for i,(x,y) in enumerate([(-20,4),(-17,2),(-11,5),(-17,9),(-23,9)]):
    z=surface_z(PL,x,y) or 0
    ellipsoid('Round fluffy king chick body',M['chick'],PL,x,y,z+1.1,.75,.76,1.05,subdivisions=3)
    ellipsoid('Chick fluffy head',M['chick'],PL,x,y-.15,z+2.05,.56,.61,.62,subdivisions=3)
    ellipsoid('Chick dark beak',M['beakPenguin'],PL,x,y-.71,z+2.00,.14,.30,.10,subdivisions=2)
# White-painted stones mark the colony boundary, not a fence.
for i in range(48):
    a=i*math.tau/48;x=-5+28*math.cos(a);y=15+19*math.sin(a)
    if PL.r(x,y)>39:continue
    z=surface_z(PL,x,y) or 0
    ellipsoid('White painted boundary stone',M['whiteStone'],PL,x,y,z+.18,.52,.35,.26,subdivisions=1)
# Warden's white cottage and track at the far side: one modest building only.
M['track']=material('Twinning Land Rover track','#ac9f7c',.95,vary='#c0b291')
for sg in (-1,1):
    xx=-33+sg*.67
    slab('Worn Land Rover tyre track',M['track'],[PL.xy(xx-.33,10),PL.xy(xx+.33,10),PL.xy(xx+.33,43),PL.xy(xx-.33,43)],G-.004,G+.009,margin=.008,ground=True)
x0,y0,x1,y1=-32,19,-24,26
zz=surface_z(PL,-28,22) or 0
K.box('white',x0,y0,x1,y1,zz-.2,zz+3.0)
K.prism_y('roof',y0-.25,y1+.25,[(x0-.26,zz+3.0),(x1+.26,zz+3.0),(-28,zz+4.65)])
K.portal(-28,y0,zz,1.1,2.12,0,-1,orders=1,shape='rect',frame='white',inner='trim',door='door',step=.10)
for x in (-30.5,-25.5):K.window(x,y0,zz+1.1,1.1,1.3,0,-1,frame='white',glass='glass',depth=.17)
for k,bm in B.items():finish('King penguin colony – '+k,bm,M[k],smooth_all=True)
K.build(role_materials(K));render('volunteer-point')
