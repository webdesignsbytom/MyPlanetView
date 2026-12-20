# ProjectWorld HQ landmark • Original editable miniature geometry.
import os, sys, math, random
sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils.noise import noise_vector, noise

def start(scale,top='grass',base=True):
    global S,PL,K
    setup(top,base=base)
    if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
        bpy.context.scene.cycles.use_denoising=False
        bpy.context.scene.render.threads_mode='FIXED'
        bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
    S=scale;PL=Plan(S);K=Kit(PL)

def material2(role,c,v=None,rough=.82,bump=.21,scale=105,metal=0):
    M[role]=material(role,c,rough,vary=v,vary_scale=16,bump=bump,bump_scale=scale,metallic=metal)
    return M[role]

def rmat(role):
    aliases={'stone':'limestone','trim':'whiteStone','shade':'travertineDark','roof':'slate','glass':'window','door':'door','dark':'shadow'}
    return M[role] if role in M else M[aliases[role]]

def build():
    roles=set(K.solids)|{r for r,d in K.openings}|set(K.blobs)
    K.build({r:rmat(r) for r in roles})

def outline(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

def plane(name,mat,poly,z=.025,ground=True):
    return slab(name,mat,[PL.xy(x,y) for x,y in poly],G-.007,G+z*S,margin=.009,ground=ground)

def rectground(name,mat,x0,y0,x1,y1,z=.025,ground=True):
    return plane(name,mat,outline(x0,y0,x1,y1),z,ground)

def groundcolor(mat):
    bpy.data.objects['turf'].data.materials[0]=mat

def mesh_obj(name,verts,faces,mats,indices=None,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    for mat in mats:me.materials.append(mat)
    for i,f in enumerate(me.polygons):
        f.material_index=indices[i] if indices is not None else 0
        f.use_smooth=smooth
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);return ob

def mixcol(a,b,t):
    a=lin(a) if isinstance(a,str) else a;b=lin(b) if isinstance(b,str) else b
    t=min(1,max(0,t));return tuple(a[i]*(1-t)+b[i]*t for i in range(4))

def terrain_tint(ob,mat,fn):
    mt=mat.copy();me=ob.data
    att=me.color_attributes.new(name='Landform tones',type='FLOAT_COLOR',domain='POINT')
    for i,v in enumerate(me.vertices):att.data[i].color=fn(v.co)
    me.materials.clear();me.materials.append(mt)
    for f in me.polygons:f.material_index=0
    n,l=mt.node_tree.nodes,mt.node_tree.links;b=n['Principled BSDF']
    src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
    vc=n.new('ShaderNodeVertexColor');vc.layer_name='Landform tones'
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.24
    l.new(vc.outputs['Color'],mix.inputs[1])
    if src:l.new(src,mix.inputs[2])
    else:mix.inputs[2].default_value=(.85,.85,.85,1)
    l.new(mix.outputs[0],b.inputs['Base Color'])

def surface_z(x,y):
    bpy.context.view_layer.update()
    result=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),PL.p(x,y,1000),Vector((0,0,-1)))
    return (result[1].z-G)/S if result[0] else None

def rocky(name,x,y,z,rx,ry,h,seed=1,role='rock',a=0):
    # Individually faceted weathered rock, broad irregular angular sides and a chipped cap.
    rng=random.Random(seed);N=rng.choice((6,7,8));verts=[];faces=[]
    theta=[math.tau*k/N+rng.uniform(-.10,.10) for k in range(N)]
    ds=[rng.uniform(.79,1.16) for k in range(N)]
    prof=[(.78,-.07),(1,.17),(.92,.64),(.55,.91),(.26,1.0)]
    for j,(rr,t) in enumerate(prof):
        for k,th in enumerate(theta):
            u=rx*rr*ds[k]*math.cos(th);v=ry*rr*ds[k]*math.sin(th)
            verts.append(tuple(PL.p(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),z+h*(t+rng.uniform(-.045,.045)))))
    for j in range(len(prof)-1):
        for k in range(N):m=(k+1)%N;faces.append((j*N+k,j*N+m,(j+1)*N+m,(j+1)*N+k))
    faces.extend([tuple(reversed(range(N))),tuple(range((len(prof)-1)*N,len(prof)*N))])
    return mesh_obj(name,verts,faces,[M[role]])

def scatter_rocks(name,locations,role='rock',seed=2):
    # Batched angular rock clusters, with unique per-fragment vertex groups.
    rng=random.Random(seed);vs=[];fs=[];mi=[]
    mats=[M[role]]
    for x,y,z,rx,ry,h in locations:
        N=rng.choice((5,6,7,8));start=len(vs);a=rng.uniform(0,math.tau)
        angles=[a+math.tau*k/N+rng.uniform(-.12,.12) for k in range(N)]
        f=[rng.uniform(.83,1.14) for k in angles]
        for j,(r,t) in enumerate(((.84,-.12),(1,.23),(.88,.65),(.45,1.0))):
            for k,th in enumerate(angles):
                vs.append(tuple(PL.p(x+rx*r*f[k]*math.cos(th),y+ry*r*f[k]*math.sin(th),z+h*(t+rng.uniform(-.065,.065)))))
        for j in range(3):
            for k in range(N):m=(k+1)%N;fs.append((start+j*N+k,start+j*N+m,start+(j+1)*N+m,start+(j+1)*N+k))
        fs.append(tuple(start+3*N+k for k in range(N)))
        fs.append(tuple(start+k for k in reversed(range(N))))
    if vs:return mesh_obj(name,vs,fs,mats)

def leafy_tree(name,x,y,h,r,z=0,seed=1,light='leafLight',dark='leafDark'):
    rng=random.Random(seed)
    tx=x+rng.uniform(-.16,.16)*r;ty=y+rng.uniform(-.15,.15)*r
    tube(name+' branching trunk',M['trunk'],[PL.p(x,y,z-.10),PL.p(tx,ty,z+h*.43),PL.p(tx+.1*r,ty,z+h*.80)],h*.027*S,2)
    clusters=[[],[],[]]
    for i in range(7):
        a=i*math.tau/7+rng.uniform(-.3,.3);d=r*rng.uniform(.40,.78)
        xx=tx+d*math.cos(a);yy=ty+d*math.sin(a);zz=z+h*rng.uniform(.68,.88)
        tube(name+' twig',M['trunk'],[PL.p(tx,ty,z+h*.4),PL.p((tx+xx)*.5,(ty+yy)*.5,zz-.2*h),PL.p(xx,yy,zz)],h*.010*S,1)
        for j in range(6):
            b=rng.uniform(0,math.tau);d2=r*rng.uniform(.06,.30)
            clusters[(i+j)%3].append((PL.p(xx+d2*math.cos(b),yy+d2*math.sin(b),zz+r*rng.uniform(-.1,.16)),r*rng.uniform(.22,.39)*S,rng.uniform(.67,1.05)))
    for j in range(5):
        clusters[j%3].append((PL.p(tx+r*rng.uniform(-.25,.25),ty+r*rng.uniform(-.25,.25),z+h-r*rng.uniform(0,.2)),r*.36*S,.79))
    for j,b in enumerate(clusters):blob_cloud(name+' foliage '+str(j),M.get(('leaf',dark,light)[j],M['leaf']),b,subdivisions=2)

def foliage_patch(name,spots,seed=5):
    # Batches varied crown shapes; each trunk reaches its crown.
    rng=random.Random(seed);parts={k:[] for k in ('leaf','leafDark','leafLight')}
    for x,y,z,h,r in spots:
        if PL.r(x,y)+r>PL.reach-1:continue
        if h>r*1.1:
            tube(name+' branch',M['trunk'],[PL.p(x,y,z-.1),PL.p(x+r*.12,y,z+h*.50),PL.p(x-r*.08,y+r*.1,z+h*.81)],max(h*.022,.03)*S,1)
        for k in range(8):
            a=math.tau*k/8+rng.uniform(-.3,.3);d=r*rng.uniform(.3,.67);c=rng.choice(list(parts))
            parts[c].append((PL.p(x+math.cos(a)*d,y+math.sin(a)*d,z+h*rng.uniform(.50,.80)),S*r*rng.uniform(.28,.48),rng.uniform(.7,1.12)))
        parts[rng.choice(list(parts))].append((PL.p(x,y,z+h*.87),r*.49*S,.78))
    for k,pts in parts.items():
        if pts:blob_cloud(name+' '+k,M.get(k,M['leaf']),pts,subdivisions=2)

def palm(name,x,y,h,r,seed=1,z=0):
    rng=random.Random(seed)
    def p(t):return PL.p(x+h*.08*t*t,y+h*.035*t,z+h*t)
    tube(name+' trunk',M['trunk'],[p(j/14) for j in range(15)],h*.027*S,2)
    for j in range(2,16):
        cylinder(name+' bark rings',M['trunk'],h*.030*S*(1-j*.015),h*.010*S,p(j/16),segs=12)
    top=p(1);groups=[bmesh.new() for _ in range(3)]
    for j in range(10):
        a=math.tau*j/10+rng.uniform(-.12,.12);ux,uy=math.cos(a),math.sin(a);vx,vy=-uy,ux
        length=r*rng.uniform(.8,1.12)
        def rach(t):return top+Vector((ux*length*t*S,uy*length*t*S,(r*(.40*math.sin(math.pi*t)-.39*t*t))*S))
        tube(name+' frond',M['leafDark'],[rach(i/15) for i in range(16)],r*.013*S,1)
        for k in range(2,15):
            t=k/15;c=rach(t);L=length*.27*math.sin(math.pi*t)**.7
            for sg in (-1,1):
                bm=groups[(j+k)%3];tip=c+Vector(((ux*.24+vx*sg)*L*S,(uy*.24+vy*sg)*L*S,-L*.38*S))
                mid=(c+tip)*.5+Vector((0,0,L*.10*S));wd=L*.12*S
                v=[bm.verts.new(p) for p in (c,mid+Vector((ux*wd,uy*wd,0)),tip,mid-Vector((ux*wd,uy*wd,0)))]
                bm.faces.new(v)
    for j,bm in enumerate(groups):
        ob=finish(name+' leaves',bm,M.get(('leaf','leafDark','leafLight')[j],M['leaf']),smooth_all=True)
        mo=ob.modifiers.new('leaf thickness','SOLIDIFY');mo.thickness=.0008

def terrain_tile(h,pick,mats,radial=58,segs=180):
    R=PLINTH_R-.008
    cylinder('plinth',M['wood'],PLINTH_R,.085,(0,0,G-.17),segs=192,bevel=.008)
    vs=[tuple(PL.p(PL.ox,PL.oy,h(PL.ox,PL.oy)))]
    for i in range(1,radial+1):
        r=R*i/radial
        for k in range(segs):
            a=math.tau*k/segs;x=PL.ox+r*math.cos(a)/S;y=PL.oy+r*math.sin(a)/S
            vs.append(tuple(PL.p(x,y,h(x,y))))
    fs=[];mi=[]
    def face(inds):
        fs.append(inds)
        x=sum(vs[i][0] for i in inds)/len(inds)/S+PL.ox;y=sum(vs[i][1] for i in inds)/len(inds)/S+PL.oy
        mi.append(pick(x,y))
    for k in range(segs):face((0,1+k,1+(k+1)%segs))
    for i in range(radial-1):
        a=1+i*segs;b=a+segs
        for k in range(segs):
            j=(k+1)%segs;face((a+k,b+k,b+j,a+j))
    top=len(fs);edge=1+(radial-1)*segs;low=len(vs)
    for k in range(segs):
        a=math.tau*k/segs;vs.append((PLINTH_R*math.cos(a),PLINTH_R*math.sin(a),G-.085))
    for k in range(segs):
        j=(k+1)%segs;face((edge+j,edge+k,low+k,low+j))
    fs.append(tuple(reversed(range(low,low+segs))));mi.append(0)
    ob=mesh_obj('turf',vs,fs,mats,mi,True)
    for f in ob.data.polygons:
        if f.index>=top:f.use_smooth=False
    return ob

def gable_tile(name,x0,y0,x1,y1,z,rise,role,along='y',over=.27,rows=13):
    # The roof is an integral watertight solid with raised actual tile seams.
    if along=='y':
        a=x0-over;b=x1+over;c=y0-over;d=y1+over;mid=(a+b)/2
        K.prism_y(role,c,d,[(a,z),(b,z),(mid,z+rise)])
        for j in range(1,rows):
            t=j/rows;zz=z+rise*t+.035
            for xx in (a+(mid-a)*t,b+(mid-b)*t):
                tube(name+' tile course',M[role],[PL.p(xx,c,zz),PL.p(xx,d,zz)],.052*S,1)
            for side,edge in ((-1,a),(1,b)):
                xx=edge+(mid-edge)*t
                for k in range(int((d-c)/.72)):
                    y=c+(k+.52*(j%2))*.72
                    if c+.10<y<d-.1:
                        tube(name+' staggered pan seam',M[role],[PL.p(xx,y,zz),PL.p(xx+(mid-edge)/rows*.70,y,zz+rise/rows*.70)],.025*S,1)
        tube(name+' rounded ridge',M[role],[PL.p(mid,c,z+rise+.055),PL.p(mid,d,z+rise+.055)],.132*S,2)
    else:
        a=x0-over;b=x1+over;c=y0-over;d=y1+over;mid=(c+d)/2
        K.prism_x(role,a,b,[(c,z),(d,z),(mid,z+rise)])
        for j in range(1,rows):
            t=j/rows;zz=z+rise*t+.035
            for yy in (c+(mid-c)*t,d+(mid-d)*t):
                tube(name+' tile course',M[role],[PL.p(a,yy,zz),PL.p(b,yy,zz)],.052*S,1)
                for k in range(int((b-a)/.74)):
                    x=a+(k+.5*(j%2))*.74
                    if a+.1<x<b-.1:
                        tube(name+' pan seam',M[role],[PL.p(x,yy,zz),PL.p(x,yy+(mid-yy)/rows,zz+rise/rows*.68)],.025*S,1)
        tube(name+' ridge',M[role],[PL.p(a,mid,z+rise+.045),PL.p(b,mid,z+rise+.045)],.13*S,2)

def cross(x,y,z,h,role='iron'):
    bar('Finial cross shaft',rmat(role),PL.p(x,y,z),PL.p(x,y,z+h),.10*S)
    bar('Finial cross arm',rmat(role),PL.p(x-h*.29,y,z+h*.65),PL.p(x+h*.29,y,z+h*.65),.10*S)

def stair(x0,x1,y0,y1,z0,z1,n,role='stone'):
    prof=[(y0,z0-.09),(y1,z0-.09),(y1,z1)]
    for i in range(n-1,-1,-1):
        y=y0+(y1-y0)*i/n;prof.extend([(y,z0+(z1-z0)*(i+1)/n),(y,z0+(z1-z0)*i/n)])
    K.prism_x(role,x0,x1,prof)

def people(spots):
    for i,(x,y) in enumerate(spots):
        if PL.r(x,y)<PL.reach-2:
            person('Visitor',*PL.xy(x,y),.7*i,['red','blue','white','green'][i%4] if ['red','blue','white','green'][i%4] in M else 'white',scale=PL.people_scale(1.15))

def leafmaterials():
    material2('leafLight','#8fa866','#a4ba6d',.86,.09)
    material2('leaf','#608743','#7d9c54',.88,.09)
    material2('leafDark','#426735','#648644',.88,.09)

# Tiwanaku (BO), UNESCO 567 + official Tiwanaku archaeological site:
# Kalasasaya's upright sandstone pillars, east steps, carved Ponce monolith,
# single-slab Gate of the Sun, adjoining semi-subterranean temple and tenon heads.
start(.037)
# Compressed open temple complex, monuments enlarged for map readability.
groundcolor(material2('altiplano','#b9ad84','#d1c19b',.94,.31,140))
M['sandstone']=cavity(ashlar('Weathered red sandstone blocks','#986e55','#ba9d7b','#bb9071',1.42,.68,S),.045,.62)
material2('andesite','#968e7a','#c0b9a2',.91,.26,165)
material2('redstone','#9e765c','#bd9678',.91,.27,170)
material2('relief','#96816e','#b09e87',.89,.17,145)
material2('paleStone','#baaa91','#d6c7aa',.91,.22,120)
material2('soil','#a99973','#c9b995',.92,.25)
material2('shadow2','#6c6355','#95846e',.91,.17)
rng=random.Random(18)
# Elevated rectangle of Kalasasaya, low broad walls punctuated by high monoliths.
L,R,F,B=-24,20,-2,26
K.box('sandstone',L,F,R,B,-.15,1.75)
K.box('soil',L+.95,F+.95,R-.95,B-.95,1.65,1.88)
for x0,x1 in [(L,-4),(4,R)]:
    K.box('sandstone',x0,F-.25,x1,F+.97,1.73,3.0)
for y0,y1 in [(F,B)]:
    K.box('sandstone',L-.15,y0,L+1.06,y1,1.76,3.08)
    K.box('sandstone',R-1.07,y0,R+.15,y1,1.76,3.08)
K.box('sandstone',L,B-1.22,R,B+.15,1.76,3.1)
for i,x in enumerate([-23,-18,-13,-8,8,13,18]):
    K.box('redstone',x-.75,F-.49,x+.73,F+1.14,1.71,4.46+rng.uniform(-.30,.22))
for side in (-1,1):
    x=L if side<0 else R
    for j in range(1,7):
        y=F+j*(B-F)/7
        K.box('redstone',x-.69,y-.71,x+.72,y+.73,1.71,4.13+rng.uniform(-.18,.30))
for j in range(9):
    x=L+2.2+j*(R-L-4.4)/8;K.box('redstone',x-.68,B-.88,x+.68,B+.62,1.72,4.2+rng.uniform(-.25,.18))
stair(-4.4,4.4,-7.5,F-.17,.02,1.81,7,'paleStone')
# Broad monolithic east entrance. Its lintel and pillars are squared megaliths.
for x in (-3.4,3.4):K.box('redstone',x-.89,F-.42,x+.89,F+1.37,1.81,6.73)
K.box('redstone',-4.29,F-.27,4.29,F+1.45,6.69,8.02)
# Gate of the Sun on the platform, iconic true doorway and relief frieze:
# slight taper, square outer shoulders, dark visible fracture and carved attendants.
gx,gy=-10,9;gw=10.1;z=1.95;H=8.0;dep=1.85
# One continuous U-profile solid monolithic gate.
profile=[(-gw/2,z),(-gw/2,z+H),(gw/2,z+H),(gw/2,z),(2.15,z),(2.15,z+5.2),(-2.15,z+5.2),(-2.15,z)]
K.prism_y('andesite',gy-dep/2,gy+dep/2,[(gx+u,v) for u,v in profile])
face=gy-dep/2
# Two shallow rectangular niches either side of the doorway.
for s in (-1,1):
    for v in (z+.78,z+2.8):
        K.opening('shadow2',gx+s*3.66,face-.015,v,1.12,1.65,0,-1,depth=.075)
        K.relief('relief',gx+s*3.66,face,0,-1,-.03,.10,[(-.76,v-.1),(.76,v-.1),(.76,v+.09),(-.76,v+.09)])
# Three rows of winged figures as carefully modelled geometric bas-reliefs.
fr=z+5.60
for row in range(3):
    for j in range(10):
        x=gx-4.46+j*.99
        if abs(x-gx)<1.1:continue
        zz=fr+row*.54
        # Small angular face, torso, wings, staff.
        K.relief('relief',x,face,0,-1,-.016,.095,[(-.34,zz),(.20,zz),(.20,zz+.18),(.38,zz+.18),(.20,zz+.39),(-.21,zz+.39),(-.21,zz+.20),(-.34,zz+.20)])
        K.relief('paleStone',x+.01,face-.001,0,-1,.07,.14,[(-.12,zz+.22),(.12,zz+.22),(.12,zz+.37),(-.12,zz+.37)])
# Central staff deity with stepped base and characteristic radiant head.
zz=fr+.08
K.relief('relief',gx,face,0,-1,-.05,.18,[(-.73,zz),(.73,zz),(.73,zz+.19),(.46,zz+.19),(.46,zz+.90),(.28,zz+1.13),(-.28,zz+1.13),(-.46,zz+.90),(-.46,zz+.19),(-.73,zz+.19)])
K.relief('paleStone',gx,face,0,-1,.14,.24,[(-.43,zz+.88),(.43,zz+.88),(.43,zz+1.43),(-.43,zz+1.43)])
for k in range(11):
    aa=math.pi*k/10
    x=gx+.52*math.cos(aa);h=zz+1.21+.48*math.sin(aa)
    tube('Staff-deity rays',M['relief'],[PL.p(x,face-.19,h),PL.p(gx+.77*math.cos(aa),face-.18,zz+1.21+.69*math.sin(aa))],.075*S,1)
for sign in (-1,1):
    K.relief('relief',gx+sign*.66,face,0,-1,.03,.17,[(-.065,zz+.22),(.065,zz+.22),(.065,zz+1.08),(-.065,zz+1.08)])
# Weathered crack along top edge of Gate of Sun.
tube('Ancient stone fracture',M['shadow2'],[PL.p(gx+1.8,face-.12,z+H),PL.p(gx+1.62,face-.12,z+H-.45),PL.p(gx+1.83,face-.12,z+H-.88),PL.p(gx+1.6,face-.12,z+H-1.22)],.034*S,1)
# Ponce monolith, elongated stone figure: carved eyes, nose, headband, crossed hands, tunic.
def monolith(x,y,b,h):
    w=h*.23;d=w*.60
    K.box('paleStone',x-w*.68,y-d*.86,x+w*.68,y+d*.86,b-.03,b+.34)
    K.box('andesite',x-w*.44,y-d*.48,x+w*.44,y+d*.48,b+.26,b+h*.74)
    K.box('andesite',x-w*.53,y-d*.53,x+w*.53,y+d*.53,b+h*.73,b+h)
    fy=y-d*.53
    K.relief('relief',x,fy,0,-1,-.035,.12,[(-w*.46,b+h*.84),(w*.46,b+h*.84),(w*.46,b+h*.91),(-w*.46,b+h*.91)])
    for s in (-1,1):
        K.opening('shadow2',x+s*w*.235,fy-.02,b+h*.80,w*.21,h*.054,0,-1,depth=.075)
    K.relief('relief',x,fy,0,-1,-.02,.15,[(-w*.075,b+h*.76),(w*.075,b+h*.76),(w*.10,b+h*.85),(-w*.10,b+h*.85)])
    K.opening('shadow2',x,fy-.035,b+h*.751,w*.31,h*.025,0,-1,depth=.085)
    for s in (-1,1):
        K.relief('relief',x+s*w*.30,y-d*.48,0,-1,-.03,.13,[(-w*.12,b+h*.40),(w*.12,b+h*.40),(w*.12,b+h*.72),(-w*.12,b+h*.72)])
        K.relief('paleStone',x+s*w*.21,y-d*.50,0,-1,-.04,.18,[(-w*.18,b+h*.48),(w*.12,b+h*.48),(w*.12,b+h*.56),(-w*.18,b+h*.56)])
    for j in range(5):K.opening('relief',x,y-d*.48-.006,b+h*.14+j*h*.049,w*.72,h*.015,0,-1,depth=.06)
monolith(6.7,9.0,1.9,9.0)
# Sunken rectangular temple, actual lower floor surrounded by coarse red stone
# walls with relief tenon-heads and its own entry stairs. Negative excavated
# floor is represented raised relative to tile, bounded by a broad retaining rim.
x0,x1=-17,17;y0,y1=-31,-12
K.box('soil',x0,y0,x1,y1,-.11,.32)
W=2
for a,b,c,d in [(x0,y0,x0+W,y1),(x1-W,y0,x1,y1),(x0+W,y1-W,x1-W,y1),(x0+W,y0,-3.3,y0+W),(3.3,y0,x1-W,y0+W)]:
    K.box('sandstone',a,b,c,d,.29,3.28)
for x in [-13,-9,-5,0,5,9,13]:
    K.box('redstone',x-.52,y1-W-.27,x+.52,y1-W+.33,.32,3.42)
for sg in (-1,1):
    xx=x0+W if sg<0 else x1-W
    for i in range(5):
        yy=y0+2.7+i*3.10;K.box('redstone',xx-.33,yy-.49,xx+.33,yy+.49,.31,3.45)
# Projecting tenon portrait heads on visible back and side walls. Brow, nose and eyes as relief geometry.
def head(x,y,z,nx,ny,seed):
    rr=random.Random(seed);w=rr.uniform(.72,.94);h=rr.uniform(.77,1.05)
    K.opening('paleStone',x,y,z,w,h,nx,ny,'round',depth=.43)
    for s in (-1,1):
        K.relief('shadow2',x,y,nx,ny,.22,.28,[(s*w*.23-.08,z+h*.61),(s*w*.23+.08,z+h*.61),(s*w*.23+.08,z+h*.70),(s*w*.23-.08,z+h*.70)])
    K.relief('relief',x,y,nx,ny,.21,.39,[(-.09,z+h*.32),(.09,z+h*.32),(.10,z+h*.73),(-.10,z+h*.73)])
    K.relief('shadow2',x,y,nx,ny,.21,.27,[(-w*.21,z+h*.16),(w*.21,z+h*.16),(w*.21,z+h*.22),(-w*.21,z+h*.22)])
for j in range(11):head(-13.5+j*2.7,y1-W-.025,1.25,0,-1,10+j)
for sg in (-1,1):
 for j in range(5):head((x0+W+.025) if sg<0 else (x1-W-.025),y0+3.0+j*3.07,1.2,1 if sg<0 else -1,0,40+sg*j)
# Low stairs into sunken court from the foreground opening.
stair(-3.25,3.25,y0-2.7,y0+.15,0,3.14,6,'paleStone')
stair(-3.23,3.23,y0+3.6,y0+.25,.33,3.02,6,'paleStone')
monolith(-3.7,-21.0,.33,6.0)
monolith(3.1,-20.2,.33,4.3)
# Scattered fallen ancient masonry, not a rebuilt imaginary pyramid.
stones=[]
for i in range(66):
    x=rng.uniform(-35,34);y=rng.uniform(-28,25)
    if PL.r(x,y)>PL.reach-2 or (-25<x<21 and -32<y<27):continue
    rr=rng.uniform(.23,1.2);stones.append((x,y,0,rr,rr*.7,rr*.46))
scatter_rocks('Loose archaeological blocks',stones,'paleStone',7)
for i,(x,y) in enumerate([(-26,-8),(9,-8),(20,-15),(-18,7)]):
    if PL.r(x,y)<PL.reach-2:person('Visitor',*PL.xy(x,y),1.3,'white',scale=PL.people_scale(1.1),z=G+(1.9*S if -24<x<20 and -2<y<26 else 0))
build()
render('tiwanaku')
