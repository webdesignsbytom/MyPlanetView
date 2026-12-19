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

def jeep(pl,K,x,y,z,a=0,body='jeep',length=4.4):
    """Tiny generic four-wheel-drive with open back and windows."""
    def p(u,v):return (x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a))
    scale=length/4.4
    def bx(role,u,v,w,d,z0,z1):
        xx,yy=p(u*scale,v*scale);K.turned_box(role,xx,yy,w*scale,d*scale,z+z0*scale,z+z1*scale,a)
    bx(body,0,0,4.4,1.8,.46,1.08);bx(body,-.05,0,4.1,1.65,1.06,1.22);bx('glass',.72,0,1.27,1.52,1.15,1.83);bx(body,.72,0,1.46,1.65,1.78,1.9)
    for u in [-1.48,1.39]:
        for v in [-.95,.95]:
            xx,yy=p(u*scale,v*scale);mat=Matrix.Translation(pl.p(xx,yy,z+.51*scale))@Matrix.Rotation(a+math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')
            cylinder('Tyre',M['rubber'],.49*scale*pl.S,.27*scale*pl.S,(0,0,-.135*scale*pl.S),segs=16,matrix=mat)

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

# Wadi Rum: warm red desert, stratified sandstone inselbergs and natural rock bridge,
# with a small Bedouin tent and desert 4x4 for scale.
def ellipsoid(name,mat,pl,x,y,z,rx,ry,rz,angle=0,subdivisions=2):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=subdivisions,radius=1,matrix=Matrix.Translation(pl.p(x,y,z))@Matrix.Rotation(angle,4,'Z')@Matrix.Diagonal((rx*pl.S,ry*pl.S,rz*pl.S,1)))
    return finish(name,bm,mat,smooth_all=True)

setup('sand',base=False)
if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
    bpy.context.scene.cycles.use_denoising=False
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 48)
    bpy.context.scene.render.threads_mode='FIXED'
    bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
S=.0135;PL=Plan(S);K=Kit(PL)
M['sand2']=material('Rust-orange Wadi Rum sand','#c98d5d',.91,vary='#e2a978',vary_scale=7,bump=.27,bump_scale=130)
M['rock2']=material('Stratified red sandstone','#b9805c',.90,vary='#ce9873',vary_scale=12,bump=.5,bump_scale=115)
M['rock2'].node_tree.nodes.get('Bump').inputs['Distance'].default_value=.012
M['arch2']=material('Weathered orange sandstone arch','#bd825d',.91,vary='#d9a379',vary_scale=13,bump=.4,bump_scale=130)
M['ash2']=material('Weathered sandstone boulders','#ad7656',.88,vary='#cb9168',vary_scale=15,bump=.24,bump_scale=105)
M['tentDark']=material('Dark goat-hair woven tent','#473b32',.90,vary='#756050',vary_scale=14,bump=.15,bump_scale=140)
M['tentStripe']=material('Light tent canvas bands','#a48c6a',.91,vary='#c5ae89',vary_scale=20,bump=.12)
M['rubber']=material('Charcoal rubber tyre','#333837',.83)
M['jeep2']=material('Cream off-road vehicle','#e1d6b4',.52,vary='#eee3c8',coat=.24)
M['scrub']=material('Drought tolerant desert scrub','#7b8851',.9,vary='#a5a76a',vary_scale=8)
def h(x,y):
    # Subtle rolling sand dunes, not hard geometric terrain terraces.
    return .45+.16*math.sin(y*2.5+x*.22)+4.2*math.exp(-((y+48+8*math.sin(x*.044))/17)**2)+2.8*math.exp(-((y-5-8*math.sin(x*.054))/20)**2)
terrain_tile(PL,h,lambda *args:0,[M['sand2']],radial=86,segs=220)
# Irregular sandstone towers with stepped upper ledges, long eroded clefts and
# gentle horizontal stratigraphy. All profiles are continuous closed mesh surfaces.
def rock_mass(name,x,y,rx,ry,height,seed):
    rng=random.Random(seed);N=128
    prof=[(0,1.02),(.035,1.05),(.10,.96),(.17,.92),(.20,.94),(.24,.91),(.32,.84),(.38,.85),(.45,.79),(.49,.82),(.53,.76),(.61,.73),(.68,.735),(.73,.67),(.80,.65),(.87,.61),(.91,.54),(.96,.45),(.99,.30),(1,.12)]
    dense=[]
    for (t,r),(tt,rr) in zip(prof,prof[1:]):
        for j in range(4):
            u=j/4;dense.append((t+(tt-t)*u,r+(rr-r)*u))
    dense.append(prof[-1]);vs=[];fs=[];ph=[rng.uniform(0,math.tau) for i in range(6)]
    joints=[(rng.randrange(N),rng.uniform(.10,.23),rng.uniform(1.2,2.8)) for _ in range(9)]
    for t,r in dense:
        for k in range(N):
            a=k*math.tau/N
            # Deep irregular vertical fractures: coherent grooves, broken along bedding.
            joint=sum(dep*math.exp(-(min(abs(k-j),N-abs(k-j))/w)**2)*(.83+.17*math.sin(t*8+j)) for j,dep,w in joints)
            r2=r*(1+.07*math.sin(a*3+ph[0]+.62*t)+.07*math.sin(a*7+ph[1]+.5*t)+.035*math.sin(a*19+ph[2]+1.2*t)-joint)
            zz=height*t+1.4*math.sin(6*a+ph[4]+2*t)*r+1.1*math.sin(13*a+ph[5]+t)*r
            vs.append(tuple(PL.p(x+rx*r2*math.cos(a)+2.3*t,y+ry*r2*math.sin(a)-2*t,zz-.35)))
    for j in range(len(dense)-1):
        for k in range(N):m=(k+1)%N;fs.append((j*N+k,j*N+m,(j+1)*N+m,(j+1)*N+k))
    fs.extend([tuple(reversed(range(N))),tuple(range((len(dense)-1)*N,len(dense)*N))])
    ob=mesh_obj(name,vs,fs,[M['rock2']],smooth=False)
    def tint(v):
        z=(v.z-G)/S;a=math.atan2(v.y/S-y,v.x/S-x)
        tone=.55+.13*math.sin(z*.55+math.sin(a*4)*.58)+.09*math.sin(z*.20+1.4*a)-.38*max(0,math.cos(a*11+seed))**8
        rockcol=blendcol('#6c3a30','#e5a882',tone)
        return blendcol('#756d63',rockcol,max(0,min(1,(z/height-.08)*8)))
    color_terrain(ob,M['rock2'],tint)
rock_mass('Large Jebel sandstone massif',-35,44,46,39,77,16)
rock_mass('Back plateau sandstone buttress',7,57,34,33,68,22)
rock_mass('Cleft right-hand inselberg',49,38,33,32,51,37)
rock_mass('Narrow fluted sandstone tower',-69,14,20,24,58,55)
# Um Fruth-style natural rock bridge, rough flattened sandstone span with stepped
# underside and two broad buttresses, not a smooth rounded torus.
sections=[(-42,5,-.6,12),(-37,15,-.4,11),(-31,26,3,9),(-24,32,12,7),(-15,35,20,6.4),(-6,36,24.7,5.8),(4,35.6,24.0,5.9),(14,33.3,20.0,6.7),(22,27,10,8.8),(28,15,1,10.5),(33,4,-.5,12)]
rr=random.Random(51);vv=[];ff=[]
# Eight asymmetric cross-section vertices, forming natural near-horizontal bedding faces.
for i,(x,top,bot,w) in enumerate(sections):
    cy=-17+.10*i+1.3*math.sin(i*.83)
    for k,(yy,zz) in enumerate([(-.85,.05),(-1,.32),(-.95,.76),(-.67,1),(.61,1),(.92,.71),(1,.30),(.70,0)]):
        vx=x+rr.uniform(-.65,.65);vy=cy+yy*w;vz=bot+(top-bot)*zz+rr.uniform(-.40,.40)
        vv.append(tuple(PL.p(vx,vy,max(-.45,vz))))
for j in range(len(sections)-1):
    for k in range(8):m=(k+1)%8;ff.append((j*8+k,j*8+m,(j+1)*8+m,(j+1)*8+k))
ff.extend([tuple(reversed(range(8))),tuple(range((len(sections)-1)*8,len(sections)*8))])
ob=mesh_obj('Weathered irregular sandstone rock bridge slab',vv,ff,[M['arch2']],smooth=False)
mod=ob.modifiers.new('Weathered ledge corners','BEVEL');mod.width=.006;mod.segments=2;mod.limit_method='ANGLE'
def tint_arch(v):
    z=(v.z-G)/S;return blendcol('#a05f42','#dba27c',.56+.26*math.sin(z*.65+v.x*2))
color_terrain(ob,M['arch2'],tint_arch)
# Scattered occasional weathered rock fragments and sparse low vegetation.
rng=random.Random(16)
for i in range(81):
    x=rng.uniform(-101,101);y=rng.uniform(-57,20);r=rng.uniform(1.3,4.1)
    if PL.r(x,y)+r>107 or abs(x)<28 and -30<y<0 or -11<x<22 and -80<y<-43:continue
    landform(PL,'Sandstone debris',x,y,r,r*.75,[(1,0),(1,.5),(.83,r*.40),(.58,r*.66),(.16,r*.72)],[M['ash2']],lambda *a:0,seed=i+75,segs=28,rough=.23,base=h(x,y)-.32,smooth=False)
for i in range(20):
    x=rng.uniform(-92,92);y=rng.uniform(-77,14)
    if PL.r(x,y)>104 or abs(x)<24:continue
    r=rng.uniform(.7,1.5)
    blob_cloud('Low sparse desert vegetation',M['scrub'],[(PL.p(x+r*.6*math.cos(j*2.4),y+r*.6*math.sin(j*2.4),h(x,y)+r*.32),r*.42*S,.67) for j in range(7)],subdivisions=3)
# Small Bedouin goat-hair shelter, traditional longitudinal light woven stripes, roof support poles.
tx,ty=49,-53;Z=h(tx,ty);w=24;d=14
K.prism_y('tentDark',ty-d/2,ty+d/2,[(tx-w/2,Z+3.5),(tx,Z+5.6),(tx+w/2,Z+3.6),(tx+w/2,Z+3.38),(tx,Z+5.37),(tx-w/2,Z+3.30)])
K.box('tentDark',tx-w/2,ty+d/2-.3,tx+w/2,ty+d/2,Z+.04,Z+3.5)
for sg in (-1,1):
    xx=tx+sg*w/2
    K.box('tentDark',xx-.12,ty-d/2+2,xx+.12,ty+d/2,Z+.04,Z+3.45)
# Projecting open striped awning.
K.prism_x('tentDark',tx-w/2,tx+w/2,[(ty-d/2,Z+3.5),(ty-d/2-4.6,Z+2.8),(ty-d/2-4.6,Z+2.62),(ty-d/2,Z+3.32)])
for j in range(11):
    xx=tx-w/2+j*w/10
    tube('Striped goat-hair awning fabric',M['tentStripe'],[PL.p(xx,ty-d/2,Z+3.55),PL.p(xx,ty-d/2-4.6,Z+2.85)],.16*S,1)
    if j in (0,5,10):bar('Awning support poles',M['wood'],PL.p(xx,ty-d/2-4.5,Z),PL.p(xx,ty-d/2-4.5,Z+2.80),.12*S)
# Open-front shade, strips sit on two pitched slopes.
for j in range(7):
    yy=ty-d/2+(j+.5)*d/7
    for sg in (-1,1):
        p0=PL.p(tx+sg*w/2,yy,Z+3.62);p1=PL.p(tx,yy,Z+5.63)
        tube('Woven striped canopy',M['tentStripe'],[p0,p1],.13*S,1)
for xx in (tx-w/2,tx,tx+w/2):
    bar('Tent upright pole',M['wood'],PL.p(xx,ty-d/2-.12,Z),PL.p(xx,ty-d/2-.12,Z+(5.55 if xx==tx else 3.5)),.16*S)
# A few poles and guy lines at corners.
for sg in (-1,1):
    xx=tx+sg*w/2
    for yy in (ty-d/2,ty+d/2):tube('Tent guy line',M['rope'] if 'rope' in M else M['wood'],[PL.p(xx,yy,Z+3.45),PL.p(xx+sg*3,yy+1,h(xx+sg*3,yy+1)+.10)],.045*S,1)
M['camel']=material('Warm dromedary hide','#b78a55',.85,vary='#d3ad79',bump=.19)
M['camelDark']=material('Camel dark nose and hoof','#644c36',.88)
def camel(x,y,f,angle):
    z=h(x,y);c=math.cos(angle);ss=math.sin(angle)
    def P(u,v,w):return (x+f*(u*c-v*ss),y+f*(u*ss+v*c),z+w*f)
    def e(name,k,u,v,w,rx,ry,rz):ellipsoid(name,M[k],PL,*P(u,v,w),rx*f,ry*f,rz*f,angle,subdivisions=3)
    def t(name,k,l,r):tube(name,M[k],[PL.p(*P(*p)) for p in l],r*f*S,2)
    e('Camel long body','camel',0,.1,4.0,1.0,2.1,.92)
    e('Dromedary single hump','camel',0,.18,5.04,.85,1.05,1.10)
    t('Long curved camel neck','camel',[(0,-1.5,4.0),(0,-2.05,4.9),(0,-2.75,5.76),(0,-3.0,6.6)],.43)
    e('Camel head','camel',0,-3.34,6.65,.43,.68,.40)
    e('Camel muzzle','camelDark',0,-3.76,6.61,.32,.38,.22)
    for sg in (-1,1):
        t('Camel ears','camel',[(sg*.24,-3.16,6.84),(sg*.34,-3.02,7.18)],.09)
        for v in (-1.15,1.3):
            t('Slender jointed camel legs','camel',[(sg*.60,v,3.8),(sg*.68,v+.19,2.05),(sg*.63,v-.12,.30)],.19)
            e('Camel hoof','camelDark',sg*.63,v-.14,.21,.25,.35,.19)
    t('Camel tail','camel',[(0,1.98,4.25),(0,2.42,3.63),(0,2.52,2.94)],.12)
camel(18,-57,1.78,-.4);camel(28,-71,1.60,-.22)
jeep(PL,K,-24,-72,h(-24,-72),a=.38,body='jeep2',length=10.2)
K.people([(-15,-67,h(-15,-67)),(-6,-55,h(-6,-55)),(32,-57,h(32,-57))],PL.people_scale(2.5))
K.build(role_materials(K,{'tentDark':M['tentDark'],'jeep2':M['jeep2']}));render('wadi-rum')
