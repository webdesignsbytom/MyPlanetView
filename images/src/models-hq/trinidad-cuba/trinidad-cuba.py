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

# Trinidad (CU): iconic Convento de San Francisco de Asís campanile, historic
# colonial church and a small fragment of the adjacent terracotta-roof architecture.
# UNESCO 460; Cuba.travel guide, photographs of bell tower and plaza.
start(.035)
leafmaterials()
material2('yellow','#d8b15a','#edcf80',.82,.15)
material2('yellowDark','#b6984c','#d6b767',.82,.11)
material2('cream','#e8dcc0','#f2e6cd',.80,.10)
material2('greenish','#a3b690','#c4cca7',.83,.12)
material2('coral','#cc9386','#e7b8a5',.84,.13)
material2('blue','#9bb9be','#b8ced1',.82,.10)
material2('redTile','#9d5d46','#be8563',.88,.23)
material2('redDome','#ab6149','#d08e65',.88,.16)
material2('oldWood','#58483a','#846b52',.76,.19)
material2('windowDark','#3e4138','#60604d',.79,.12)
material2('garden','#8da45d','#b2be83',.90,.18)
groundcolor(material2('stonePaving','#b7a88f','#cfc2a7',.93,.23))
M['cobble']=masonry('Colonial cobbled street','#9c9083','#766f62',scale=37,rough=.94,vary='#c2b29c')
# Cobblestone street in front and a small landscaped plaza.
rectground('Trinidad cobbled street',M['cobble'],-33,-12,32,-4,.035)
# Franciscan convent nave with warm yellow cream and sage facade.
L,R,F,B=-20,10,1,25;H=12.1
K.box('greenish',L,F,R,B,-.12,H)
K.plinth('cream',outline(L,F,R,B),h=.94,out=.24)
K.cornice('cream',outline(L,F,R,B),H+.13,.42,.80)
gable_tile('Convent terracotta roof',L,F+.15,R,B,H+.06,4.80,'redTile',along='y',over=.33,rows=19)
# Front elevation includes the neoclassical central arch, tall tall windows, balconies.
xc=-6.5
K.prism_y('greenish',F-.07,F+.60,[(L+.10,H-.02),(R-.10,H-.02),((L+R)*.5,H+4.54)])
K.portal(xc,F-.04,.70,4.10,7.15,0,-1,orders=3,shape='round',frame='cream',inner='yellow',door='oldWood',step=.34)
K.relief('cream',xc,F-.08,0,-1,-.02,.23,[(-3.05,8.32),(3.05,8.32),(3.05,8.79),(-3.05,8.79)])
for x in (-16.4,-11.9,-.9,4.6):
    K.window(x,F-.05,3.18,2.0,4.16,0,-1,'round',frame='cream',glass='windowDark',depth=.36,bars=False)
    # Authentic heavy vertical wooden grilles.
    for j in range(5):K.opening('oldWood',x-.76+j*.38,F-.27,3.32,.10,3.15,0,-1,depth=.16)
for x in (L+.45,xc-3.6,xc+3.6,R-.45):
    K.relief('cream',x,F-.04,0,-1,-.08,.19,[(-.25,1.03),(.25,1.03),(.25,H-.45),(-.25,H-.45)])
for y in (6.0,11.6,17.2,22.3):
    K.window(L,y,3.3,2.45,5.55,-1,0,'round',frame='cream',glass='windowDark',bars=False,depth=.30)
    K.window(R,y,3.3,2.45,5.55,1,0,'round',frame='cream',glass='windowDark',bars=False,depth=.30)
# Iconic asymmetrical yellow campanile beside the front of church.
x=12.0;y=4.5
# Base square tower rises from lower convent wall.
def tower_stage(w,z0,z1,role):
    a=x-w/2;b=x+w/2;c=y-w/2;d=y+w/2
    K.box(role,a,c,b,d,z0,z1)
    K.cornice('cream',outline(a,c,b,d),z1+.10,.43,.69)
    # White pilaster lines along corners. Each face strip slightly offset.
    for nx,ny,xx,yy in [(0,-1,x,c),(0,1,x,d),(-1,0,a,y),(1,0,b,y)]:
        for sg in (-1,1):
            u=sg*(w/2-.40)
            K.relief('cream',xx,yy,nx,ny,-.04,.19,[(u-.18,z0+.28),(u+.18,z0+.28),(u+.18,z1-.68),(u-.18,z1-.68)])
    return a,b,c,d
tower_stage(8.6,-.08,13.5,'yellow')
for nx,ny,xx,yy in [(0,-1,x,y-4.29),(-1,0,x-4.29,y),(1,0,x+4.29,y),(0,1,x,y+4.29)]:
    K.window(xx,yy,4.36,2.2,4.15,nx,ny,'round',frame='cream',glass='windowDark',bars=False,depth=.33)
# Main square belfry, properly open to the sky and visible black bells.
def cage(w,z,h,op,role):
    a=x-w/2;b=x+w/2;c=y-w/2;d=y+w/2
    pier=(w-op)/2
    for sx in (-1,1):
      for sy in (-1,1):
        xx=x+sx*(w/2-pier*.49);yy=y+sy*(w/2-pier*.49)
        K.box(role,xx-pier*.50,yy-pier*.50,xx+pier*.50,yy+pier*.50,z,z+h)
        K.box('cream',xx-pier*.55,yy-pier*.55,xx+pier*.55,yy+pier*.55,z,z+.38)
    for nx,ny,xx,yy in [(0,-1,x,c),(0,1,x,d),(-1,0,a,y),(1,0,b,y)]:
        K.relief(role,xx,yy,nx,ny,-.52,.015,[(u,z+.15+v) for u,v in Kit.arch_band(op+1.05,h-.33,op,h-1.02,'round')])
        K.relief('cream',xx,yy,nx,ny,-.025,.22,[(u,z+.12+v) for u,v in Kit.arch_band(op+.49,h-.77,op,h-1.02,'round')])
        # Ornamental diamond corner panels.
        for sg in (-1,1):
            u=sg*(w*.37);zz=z+h*.56
            K.relief('cream',xx,yy,nx,ny,-.02,.24,[(u,zz-.46),(u+.24,zz),(u,zz+.46),(u-.24,zz)])
    K.box('yellowDark',a-.14,c-.14,b+.14,d+.14,z+h-.10,z+h+.16)
    K.cornice('cream',outline(a-.08,c-.08,b+.08,d+.08),z+h+.29,.35,.54)
    # Bell cast with flared skirt, hung from a wood crossbar.
    lathe('Cast bronze bell',M['bronze'],[(1.0*S,0),(.95*S,.19*S),(.57*S,.83*S),(.40*S,1.68*S),(.27*S,1.93*S)],PL.p(x,y,z+.98),segs=32,smooth=True)
    bar('Bell support',M['wood'],PL.p(a+.4,y,z+h-.65),PL.p(b-.4,y,z+h-.65),.27*S)
cage(7.35,13.66,7.55,4.10,'yellow')
# Upper smaller octagonal-looking stage: four open arches topped by the recognizable red cupola.
cage(5.65,21.53,5.45,2.80,'yellow')
zz=27.22
lathe('Red terracotta cupola',M['redDome'],[(2.58*S,0),(2.52*S,.36*S),(2.20*S,1.34*S),(1.52*S,2.25*S),(.47*S,2.77*S)],PL.p(x,y,zz),segs=48,smooth=True)
for k in range(12):
    a=math.tau*k/12
    tube('Cupola curved ribs',M['redDome'],[PL.p(x+rr*math.cos(a),y+rr*math.sin(a),zz+z) for rr,z in [(2.57,.04),(2.50,.42),(2.18,1.36),(1.50,2.25),(.45,2.77)]],.065*S,1)
cylinder('Cupola finial',M['cream'],.34*S,.49*S,PL.p(x,y,zz+2.79),segs=16)
cross(x,y,zz+3.25,1.25,'iron')
# Small two-storey Palacio-style side wing; white cornices, iron balconies,
# heavy timber windows and clay tiles rather than a whole town.
def townhouse(a,b,c,d,h,wall):
    K.box(wall,a,c,b,d,.02,h)
    K.plinth('cream',outline(a,c,b,d),h=.65,out=.19)
    K.string_course('cream',outline(a,c,b,d),h*.49,out=.2,h=.30)
    K.cornice('cream',outline(a,c,b,d),h+.03,.27,.49)
    for xx in (a+(b-a)*.27,a+(b-a)*.74):
        K.portal(xx,c,.66,2.2,3.65,0,-1,orders=1,shape='round',frame='cream',inner='cream',door='oldWood',step=.20)
        K.window(xx,c,h*.54,2.05,3.10,0,-1,'rect',frame='cream',glass='oldWood',bars=True,depth=.28)
        K.balcony(xx,c,h*.54-.14,2.62,0,-1,depth=.71,slab='cream',rail='iron')
    gable_tile('Red barrel tile roof',a,c,b,d,h+.08,2.4,'redTile',along='x',over=.25,rows=12)
townhouse(19.0,31.1,9.8,23.8,10.5,'coral')
townhouse(-33.6,-22.1,7.1,18.9,8.1,'blue')
# Small landscaped plaza with four individually edged rectangular beds and white low railing.
for i,(cx,cy) in enumerate([(-10,-19),(4,-19),(-10,-30),(4,-30)]):
    if PL.r(cx,cy)+4.5>=PL.reach-1:continue
    rectground('Plaza Mayor garden',M['garden'],cx-4.15,cy-3.15,cx+4.15,cy+3.15,.17,False)
    # Pale curb / rail with slender vertical rods.
    for y0 in (cy-3.2,cy+3.2):
        K.box('cream',cx-4.26,y0-.13,cx+4.26,y0+.13,.06,.27)
        bar('White garden rail',M['cream'],PL.p(cx-4.1,y0,.94),PL.p(cx+4.1,y0,.94),.064*S)
        for j in range(12):
            xx=cx-4.05+j*8.1/11;bar('White iron picket',M['cream'],PL.p(xx,y0,.27),PL.p(xx,y0,.96),.052*S)
    for xx in (cx-4.2,cx+4.2):
        K.box('cream',xx-.12,cy-3.19,xx+.12,cy+3.19,.06,.27)
        bar('White garden rail',M['cream'],PL.p(xx,cy-3.08,.94),PL.p(xx,cy+3.08,.94),.062*S)
        for j in range(9):bar('White iron picket',M['cream'],PL.p(xx,cy-3.0+j*.75,.27),PL.p(xx,cy-3.0+j*.75,.94),.052*S)
    if i<2:palm('Plaza royal palm',cx,cy,8.6,3.2,seed=44+i)
    else:leafy_tree('Garden tree',cx,cy,3.7,2.0,seed=44+i)
# Small central stone pedestal, not a substitute landmark.
K.box('cream',-4.0,-26.2,-2.1,-24.3,.03,1.5)
K.box('cream',-4.18,-26.38,-1.92,-24.12,1.45,1.74)
people([(-6,-7),(3,-8),(-19,-8),(14,-17),(22,-3)])
build()
render('trinidad-cuba')
