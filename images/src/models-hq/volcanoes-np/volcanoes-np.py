# My Planet View HQ mini-diorama, metre-based original geometry.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
def blendcol(a,b,t):
    a=lin(a) if isinstance(a,str) else a;b=lin(b) if isinstance(b,str) else b
    t=min(1,max(0,t));return tuple(a[i]*(1-t)+b[i]*t for i in range(4))

def color_terrain(ob, mat, colorfn):
    """Interpolated point colour mixed with the physically based surface's noise texture.
    This keeps geology and vegetation transitions organic, avoiding material-index stripes."""
    mat=mat.copy()
    me=ob.data
    attr=me.color_attributes.new(name='Landform colour',type='FLOAT_COLOR',domain='POINT')
    for i,v in enumerate(me.vertices):
        attr.data[i].color=colorfn(v.co)
    me.materials.clear();me.materials.append(mat)
    for p in me.polygons:p.material_index=0
    nt=mat.node_tree;n,l=nt.nodes,nt.links
    node=next((q for q in n if q.label=='Continuous landform tint'),None)
    if node is None:
        b=n['Principled BSDF'];color=b.inputs['Base Color'];source=color.links[0].from_socket if color.is_linked else None
        va=n.new('ShaderNodeVertexColor');va.layer_name='Landform colour';va.label='Continuous landform tint'
        mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.32
        l.new(va.outputs['Color'],mix.inputs[1])
        if source:l.new(source,mix.inputs[2])
        else:mix.inputs[2].default_value=(.75,.75,.75,1)
        l.new(mix.outputs['Color'],color)

def forest(pl,spots,seed=11,tree_h=5,radius=2,colors=('leaf','leafDark'),trunks=False,surface=True):
    """Bunched smooth crowns; all positions are in metres and may be draped over the landform."""
    rng=random.Random(seed);blobs={c:[] for c in colors};bpy.context.view_layer.update()
    for i,spot in enumerate(spots):
        x,y=spot[:2];r=spot[2] if len(spot)>2 else radius
        if pl.r(x,y)+r*1.2>pl.reach-1:continue
        z=surface_z(pl,x,y) if surface else 0
        if z is None:continue
        h=tree_h*(r/radius)*rng.uniform(.76,1.18);c=rng.choice(colors)
        if trunks:cylinder('Tree trunk',M['trunk'],r*.11*pl.S,h*.7*pl.S,pl.p(x,y,z-.1),segs=8,r2=r*.07*pl.S)
        for k in range(6):
            a=k*math.tau/6+rng.uniform(-.25,.25);rad=r*rng.uniform(.44,.68)
            ctr=pl.p(x+r*.42*math.cos(a),y+r*.42*math.sin(a),z+h*.60+rng.uniform(-.04,.22)*h)
            blobs[c].append((ctr,rad*pl.S,rng.uniform(.86,1.13)))
        blobs[c].append((pl.p(x,y,z+h*.85),r*.56*pl.S,1.12))
    for c,bl in blobs.items():
        if bl:blob_cloud('Canopy '+c,M[c],bl,subdivisions=3)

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

def random_spots(pl,n,area,keep,rmin,rmax,seed=5,min_dist=0):
    lr=random.Random(seed);out=[]
    for _ in range(n*25):
        x=lr.uniform(area[0],area[1]);y=lr.uniform(area[2],area[3]);r=lr.uniform(rmin,rmax)
        if pl.r(x,y)+r*1.15 >pl.reach-1 or not keep(x,y) or any((x-a)**2+(y-b)**2<(min_dist+(r+c)*.19)**2 for a,b,c in out):continue
        out.append((x,y,r))
        if len(out)==n:break
    return out

def role_materials(K,extra=None):
    out={'stone':M['limestone'],'trim':M['whiteStone'],'shade':M['travertineDark'],'roof':M['slate'],'glass':M['window'],'door':M['door'],'dark':M['shadow'],'recess':M['shadow'],'palm':M['leaf'],'iron':M['iron'],'lampGlass':M['white'],'brick':M['brick'],'white':M['white'],'wood':M['wood'],'gold':M['gold'],'green':M['leaf'],'steel':M['steel']}
    out.update(extra or {});return out

def surface_z(pl,x,y):
    sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    hit=sc.ray_cast(dg,pl.p(x,y,1000),Vector((0,0,-1)))
    return (hit[1].z-G)/pl.S if hit[0] else None

def terrain_tile(pl,height,pick,mats,radial=44,segs=160):
    """The tile top and rim are one terrain, with edge colours continuously down its side."""
    R=PLINTH_R-.008
    cylinder('plinth',M['wood'],PLINTH_R,.085,(0,0,G-.17),segs=160,bevel=.008)
    vs=[tuple(pl.p(pl.ox,pl.oy,height(pl.ox,pl.oy)))]
    for i in range(1,radial+1):
        r=R*i/radial
        for k in range(segs):
            a=k*math.tau/segs;x=pl.ox+r*math.cos(a)/pl.S;y=pl.oy+r*math.sin(a)/pl.S
            vs.append(tuple(pl.p(x,y,height(x,y))))
    fs=[];mi=[]
    def face(ids):
        fs.append(ids);x=sum(vs[i][0] for i in ids)/len(ids)/pl.S+pl.ox;y=sum(vs[i][1] for i in ids)/len(ids)/pl.S+pl.oy
        mi.append(pick(x,y))
    for k in range(segs):face((0,1+k,1+(k+1)%segs))
    for i in range(radial-1):
        a=1+i*segs;b=a+segs
        for k in range(segs):
            j=(k+1)%segs;face((a+k,b+k,b+j,a+j))
    topcount=len(fs);edge=1+(radial-1)*segs;low=len(vs)
    for k in range(segs):
        a=math.tau*k/segs;vs.append((PLINTH_R*math.cos(a),PLINTH_R*math.sin(a),G-.085))
    for k in range(segs):
        j=(k+1)%segs;face((edge+j,edge+k,low+k,low+j))
    fs.append(tuple(reversed(range(low,low+segs))));mi.append(0)
    ob=mesh_obj('turf',vs,fs,mats,mi,True)
    for p in ob.data.polygons:
        if p.index>=topcount:p.use_smooth=False
    return ob

# Rwanda's Volcanoes National Park: densely vegetated volcanic peaks and a mountain-gorilla family
# in a bamboo-forest clearing. No lava: distinct from the Nyiragongo Virunga model.
setup('grass',base=False)
if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
    bpy.context.scene.cycles.use_denoising=False
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 48)
    bpy.context.scene.render.threads_mode='FIXED'
    bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
S=.014;PL=Plan(S);K=Kit(PL)
M['meadow']=material('Montane forest floor','#74964e',.89,vary='#98b569',vary_scale=8,bump=.34,bump_scale=130)
M['soil']=material('Damp earth in forest clearing','#9e8b65',.91,vary='#bca17a',vary_scale=14,bump=.27,bump_scale=120)
M['mountain']=material('Dense green montane slope','#71934c',.91,vary='#9db16c',vary_scale=12,bump=.54,bump_scale=60)
M['mountain'].node_tree.nodes.get('Bump').inputs['Distance'].default_value=.018
M['leaf']=material('Lush Rwandan evergreen canopy','#527f3e',.88,vary='#83a750')
M['leafDark']=material('Deep shadowed forest foliage','#355f35',.88,vary='#547d41')
M['leafLight']=material('Fresh bamboo leaves','#92b85a',.87,vary='#b1c47a')
M['bamboo']=material('Golden green bamboo canes','#9ba15a',.72,vary='#c1ba72')
M['bambooDark']=material('Bamboo node','#6f8547',.83)
M['gorilla']=material('Dark charcoal gorilla fur','#3d4140',.89,vary='#555a56',vary_scale=28,bump=.35,bump_scale=195)
M['silver']=material('Silverback light grey dorsal coat','#888b85',.9,vary='#a6aaa0',vary_scale=24,bump=.30,bump_scale=190)
M['furDark']=material('Dark extremities','#303837',.88,vary='#484d49',vary_scale=27,bump=.27,bump_scale=180)
M['face']=material('Gorilla facial skin','#444947',.74,vary='#555b56',vary_scale=50,bump=.13,bump_scale=180)
M['muzzle']=material('Gorilla muzzle and eyelids','#353938',.76,vary='#4d504b')
M['eye']=material('Small brown reflective eyes','#2b241f',.29,coat=.22)
M['nostril']=material('Dark nostrils','#242a29',.88)
def kind(x,y):return 1 if ((x+4)/43)**2+((y+51)/26)**2<1 else 0
def height(x,y):return .9+.7*math.sin(x*.05)*math.sin(y*.06)
terrain_tile(PL,height,kind,[M['meadow'],M['soil']],radial=110,segs=300)
# Individually recognisable volcanoes, with deep radial erosion, crater lake and jagged summit.
M['stoneR']=material('Dark exposed volcanic rock','#646e5e',.92,vary='#859174',bump=.34)
M['lakeR']=material('Bisoke crater lake','#53888c',.27,vary='#7db0ad',coat=.30,bump=.07)
def peak(name,x,y,rx,ry,h,seed,kind):
    if kind=='lake':
        p=[(1,0),(1.02,3),(.92,h*.13),(.81,h*.27),(.67,h*.43),(.56,h*.58),(.45,h*.78),(.40,h*.93),(.35,h),(.30,h*.98),(.27,h*.89),(.24,h*.78),(.17,h*.76),(.03,h*.76)]
    elif kind=='jagged':
        p=[(1,0),(1.01,3),(.93,h*.15),(.82,h*.29),(.70,h*.43),(.60,h*.56),(.44,h*.71),(.38,h*.82),(.27,h*.93),(.12,h),(.035,h*.99)]
    else:
        p=[(1,0),(1.03,3),(.94,h*.14),(.86,h*.26),(.74,h*.37),(.66,h*.49),(.52,h*.63),(.38,h*.78),(.25,h*.90),(.15,h*.97),(.08,h)]
    N=100;vv=[];ff=[];phase=seed*0.17
    for j,(r,z) in enumerate(p):
        for k in range(N):
            a=k*math.tau/N
            g=.12*math.sin(a*7+phase)+.065*math.sin(a*13+phase*.8)-.11*max(0,math.cos(a*9+phase))**6
            rr=r*(1+g)
            zz=z+r*1.8*math.sin(a*7+phase)
            if kind=='lake':
                # lower front crater rim but keep it continuous and distinctly bowl-shaped
                zz-=h*.13*(1-math.cos(a-.95))/2*math.exp(-((z/h-.94)/.14)**2)
            if kind=='jagged' and z>h*.67:
                zz+=h*.19*math.sin(a*3+phase)*math.sin((z/h-.66)/.34*math.pi/2)
            vv.append(tuple(PL.p(x+rx*rr*math.cos(a),y+ry*rr*math.sin(a),zz)))
    for j in range(len(p)-1):
        for k in range(N):m=(k+1)%N;ff.append((j*N+k,j*N+m,(j+1)*N+m,(j+1)*N+k))
    ff.append(tuple(range((len(p)-1)*N,len(p)*N)))
    ob=mesh_obj(name,vv,ff,[M['mountain']],smooth=False)
    def tint(v):
        a=math.atan2(v.y/S-y,v.x/S-x);zz=(v.z-G)/S
        t=.40+.26*math.sin(a*6+zz*.16)+.14*math.sin(a*14+zz*.31)
        forest=blendcol('#365e34','#8cb060',t)
        return blendcol(forest,'#6f8163',max(0,min(.70,(zz/h-.65)*1.8)))
    color_terrain(ob,M['mountain'],tint)
    if kind=='lake':
        lakeZ=h*.81
        pts=[(x+rx*.267*math.cos(j*math.tau/80),y+ry*.267*math.sin(j*math.tau/80)) for j in range(80)]
        slab('Bisoke crater lake',M['lakeR'],[PL.xy(xx,yy) for xx,yy in pts],PL.p(0,0,lakeZ-.12).z,PL.p(0,0,lakeZ).z,margin=.004,ground=False)
peak('Karisimbi broad volcanic cone',-40,38,45,41,57,41,'cone')
peak('Bisoke volcanic crater lake',24,31,38,34,57,92,'lake')
peak('Sabyinyo fractured broad massif',58,31,29,30,40,9,'jagged')
# Three connected rocky summit teeth atop the broad eroded Sabyinyo massif.
for i,(x,y,z,rx,ry,h) in enumerate([(45,30,26,11,10,25),(57,35,32,10,9,29),(69,37,24,10,9,22)]):
    landform(PL,'Sabyinyo jagged summit tooth',x,y,rx,ry,[(1,0),(.85,h*.31),(.55,h*.61),(.35,h*.84),(.07,h)],[M['mountain'],M['stoneR']],lambda j,a,r,z:1 if z>h*.68 else 0,seed=81+i,segs=17,rough=.35,base=z,smooth=False)
# Mature Hagenia trees with branching crowns and hanging lichen, then lower bamboo.
spots=random_spots(PL,385,(-101,101,-92,96),lambda x,y:(((x+3)/51)**2+((y+50)/34)**2>1.05) and (y>-23 or abs(x)>43),1.2,3.8,seed=61,min_dist=2.0)
forest(PL,spots,seed=26,tree_h=5.4,radius=2.4,colors=('leaf','leafDark','leafLight'),trunks=True)
M['lichen']=material('Hanging pale green old-growth lichen','#9ba274',.94,vary='#c4c29b')
for i,(x,y) in enumerate([(-63,-15),(-48,2),(44,-10),(58,-9),(-75,10),(78,4)]):
    z=surface_z(PL,x,y)
    if z is None:continue
    r=3.7+(i%3)*.7;h=8.5+i%3
    tube('Hagenia crooked main trunk',M['trunk'],[PL.p(x,y,z),PL.p(x-.7,y+.4,z+h*.47),PL.p(x+.2,y,z+h*.83)],.28*S,2)
    cl=[]
    for j in range(6):
        a=j*math.tau/6;cx=x+r*.7*math.cos(a);cy=y+r*.7*math.sin(a);cz=z+h*(.73+.06*(j%3))
        tube('Hagenia spreading branches',M['trunk'],[PL.p(x-.4,y,z+h*.46),PL.p((x+cx)/2,(y+cy)/2,cz-.65),PL.p(cx,cy,cz)],.16*S,2)
        for k in range(5):
            cl.append((PL.p(cx+.78*math.cos(k*2.1),cy+.78*math.sin(k*2.1),cz+.4),1.24*S,.8))
        tube('Hanging beard lichen',M['lichen'],[PL.p(cx,cy,cz),PL.p(cx+.18,cy,cz-1.1),PL.p(cx+.09,cy+.12,cz-2.0)],.10*S,1)
    blob_cloud('Hagenia leafy crown',M['leafDark'],cl,subdivisions=2)
# Giant lobelia: tall upright spikes with a rosette of lanceolate leaves.
for i,(x,y) in enumerate([(-48,30),(-28,42),(-31,65),(22,17),(45,30),(49,48),(67,31)]):
    z=surface_z(PL,x,y)
    if z is None:continue
    h=3.8+i%3*.6
    cylinder('Lobelia tall flower spike',M['leafDark'],.25*S,h*S,PL.p(x,y,z),segs=12,r2=.08*S)
    for j in range(11):
        a=j*math.tau/11
        tube('Lobelia rosette leaf',M['leafLight'],[PL.p(x,y,z+.9),PL.p(x+1.1*math.cos(a),y+1.1*math.sin(a),z+1.45),PL.p(x+1.7*math.cos(a),y+1.7*math.sin(a),z+1.18)],.11*S,1)
# Stands of leafy bamboo along left/right border of clearing.
rng=random.Random(9);bmb=[bmesh.new(),bmesh.new()]
for cx,cy in [(-60,-37),(-50,-16),(44,-20),(62,-30),(-42,0),(39,0),(60,17)]:
    for j in range(6):
        x=cx+rng.uniform(-4,4);y=cy+rng.uniform(-4,4);z=surface_z(PL,x,y)
        if z is None or PL.r(x,y)>96:continue
        hh=rng.uniform(8,13);dx=rng.uniform(-2.1,2.1);dy=rng.uniform(-2,2)
        tube('Bamboo cane',M['bamboo'],[PL.p(x+dx*t,y+dy*t,z+hh*t) for t in [0,.3,.6,1]],.125*S,2)
        for i in range(1,9):
            t=i/9;c=PL.p(x+dx*t,y+dy*t,z+hh*t)
            cylinder('Bamboo node',M['bambooDark'],.163*S,.055*S,c,segs=12)
            if i<4:continue
            for sg in (-1,1):
                a=rng.uniform(0,math.tau);l=rng.uniform(1.5,3)
                mid=c+Vector((sg*l*.55*math.cos(a)*S,sg*l*.55*math.sin(a)*S,.32*l*S));tip=c+Vector((sg*l*math.cos(a)*S,sg*l*math.sin(a)*S,-.13*l*S))
                w=Vector((-.20*l*math.sin(a)*S,.20*l*math.cos(a)*S,0));bm=bmb[(i+j)%2]
                va=[bm.verts.new(q) for q in [c,mid+w,mid,mid-w,tip]]
                for face in [(0,1,2),(1,4,2),(0,2,3),(2,4,3)]:bm.faces.new([va[k] for k in face])
for i,bm in enumerate(bmb):
    ob=finish('Bamboo lanceolate leaves',bm,M[('leaf','leafLight')[i]],smooth_all=True);sol=ob.modifiers.new('Leaf thickness','SOLIDIFY');sol.thickness=.0016
# Anatomically modelled miniature mountain gorillas with wide chests, low-set
# heads, long bent forelimbs, knuckles, short legs, ears and broad muzzle.
B={}
def ell(k,center,scale,angle=0,rot=None,sub=3):
    bm=B.setdefault(k,bmesh.new())
    ma=Matrix.Translation(center)@(rot if rot is not None else Matrix.Rotation(angle,4,'Z'))@Matrix.Diagonal((*scale,1))
    bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1,matrix=ma)
def gorilla(x,y,f,angle,silver=False,young=False,mother=False):
    z0=height(x,y);c=math.cos(angle);s=math.sin(angle)
    def P(q):
        u,v,w=q;return PL.p(x+f*(u*c-v*s),y+f*(u*s+v*c),z0+f*w)
    def E(k,q,rr,sub=3):ell(k,P(q),tuple(r*f*S for r in rr),angle,sub=sub)
    def limb(k,a,b,wx,wy):
        pa,pb=P(a),P(b);length=(pb-pa).length;rot=(pb-pa).to_track_quat('Z','Y').to_matrix().to_4x4()
        ell(k,(pa+pb)*.5,(wx*f*S,wy*f*S,length*.66),rot=rot,sub=3)
    E('gorilla',(0,.8,4.9),(3.02,3.75,2.72))
    E('gorilla',(0,-1.00,5.77),(3.72,2.68,2.72))
    E('gorilla',(0,2.7,4.1),(2.65,2.05,2.25))
    if silver:E('silver',(0,1.40,6.40),(2.94,3.05,1.55))
    # Neck and heavily muscled head; ears, brow, broad forward mouth and nose.
    E('gorilla',(0,-2.6,6.22),(2.17,1.78,2.05))
    E('gorilla',(0,-3.73,7.03),(1.98,1.69,1.98))
    E('gorilla',(0,-3.48,8.09),(1.10,1.13,1.27 if silver else .79))
    E('face',(0,-4.94,6.93),(1.67,.88,1.54))
    E('muzzle',(0,-5.49,6.39),(1.26,.75,.77))
    E('face',(0,-5.37,6.85),(.80,.66,.63))
    E('muzzle',(0,-5.89,6.84),(.64,.28,.34))
    for sg in (-1,1):
        E('furDark',(sg*1.62,-3.94,6.9),(.43,.29,.48))
        E('face',(sg*1.67,-4.04,6.92),(.30,.12,.32))
        E('muzzle',(sg*.80,-5.36,7.66),(.78,.34,.25))
        E('eye',(sg*.72,-5.61,7.42),(.15,.115,.13),sub=2)
        E('nostril',(sg*.31,-6.11,6.79),(.14,.095,.11),sub=2)
        E('gorilla',(sg*2.72,-.83,5.72),(1.72,1.55,1.88))
        limb('gorilla',(sg*2.94,-1.1,5.55),(sg*3.95,-2.13,2.87),1.16,1.25)
        limb('furDark',(sg*3.95,-2.13,2.87),(sg*3.73,-3.56,.75),.85,.84)
        E('furDark',(sg*3.74,-3.76,.53),(.84,1.05,.55))
        for i in range(3):E('face',(sg*3.74+(i-1)*.38,-4.15,.37),(.22,.42,.30),sub=2)
        limb('gorilla',(sg*1.7,2.75,4.28),(sg*2.47,3.40,2.23),1.29,1.2)
        limb('furDark',(sg*2.47,3.40,2.23),(sg*1.92,2.49,.55),.72,.75)
        E('furDark',(sg*2.0,2.37,.40),(.73,1.04,.42))
    if mother:
        # Infant clinging onto mother's back, little head peering over a shoulder,
        # grasping long dark arms and legs curled around torso.
        E('gorilla',(.20,.85,8.03),(1.12,1.48,.95))
        E('gorilla',(.18,-.49,8.94),(.74,.72,.78))
        E('face',(.18,-1.03,8.90),(.58,.35,.57))
        for sg in (-1,1):
            limb('furDark',(sg*.84,.18,8.32),(sg*1.8,-.02,7.08),.28,.30)
            limb('furDark',(sg*.65,1.65,7.98),(sg*1.42,1.2,7.03),.32,.31)
gorilla(-21,-51,2.65,.95,True)
gorilla(21,-39,2.05,.94,False,mother=True)
gorilla(7,-69,1.16,.45,False,True)
for k,bm in B.items():finish('Mountain gorilla family – '+k,bm,M[k],smooth_all=True)
# Understorey ferns and grasses around edges; no tourist figure distracts from the animals.
K.build(role_materials(K));render('volcanoes-np')
