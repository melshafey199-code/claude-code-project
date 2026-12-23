import bpy, bmesh, math, random
from mathutils import Vector
random.seed(4)
COL=None
def setcol(n):
    global COL
    COL=bpy.data.collections.new(n); bpy.context.scene.collection.children.link(COL); return COL
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree
        s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'); s.o=next(n for n in s.t.nodes if n.type=='OUTPUT_MATERIAL')
    def n(s,t,**k):
        x=s.t.nodes.new('ShaderNode'+t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def math(s,op,a,b=None,clamp=False):
        x=s.n('Math',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.l(v,x.inputs[i])
        return x.outputs[0]
    def mix(s,f,a,b):
        x=s.n('Mix',data_type='RGBA')
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float,tuple)): x.inputs[i].default_value=v
            else: s.l(v,x.inputs[i])
        return x.outputs[2]
    def pos(s): return s.n('NewGeometry').outputs['Position']
    def mapv(s,v,scale):
        x=s.n('Mapping'); s.l(v,x.inputs[0]); x.inputs['Scale'].default_value=scale; return x.outputs[0]
    def noise(s,v,sc,det=4,dist=0,rough=.5):
        x=s.n('TexNoise'); s.l(v,x.inputs['Vector']); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det
        x.inputs['Distortion'].default_value=dist; x.inputs['Roughness'].default_value=rough; return x.outputs[0]
    def rng(s,v,a,b,c=0,d=1):
        x=s.n('MapRange'); s.l(v,x.inputs[0])
        for i,q in enumerate((a,b,c,d)): x.inputs[i+1].default_value=q
        return x.outputs[0]
    def bump(s,h,st=.2,dist=.002):
        x=s.n('Bump'); x.inputs['Strength'].default_value=st; x.inputs['Distance'].default_value=dist; s.l(h,x.inputs['Height']); s.l(x.outputs[0],s.b.inputs['Normal'])
    def set(s,k,v):
        if isinstance(v,(int,float,tuple)): s.b.inputs[k].default_value=v
        else: s.l(v,s.b.inputs[k])
def plain(name,c,rough=.5,metal=0,coat=0,trans=0,emit=0,bump=0):
    q=N(name); q.set('Base Color',srgb(c)); q.set('Roughness',rough); q.set('Metallic',metal); q.set('Coat Weight',coat); q.set('Transmission Weight',trans)
    if emit: q.set('Emission Color',srgb(c)); q.set('Emission Strength',emit)
    if bump: q.bump(q.noise(q.pos(),bump,3),.25,.001); q.m['cheap']=srgb(c)
    return q.m
def veins(q,p,base,vein,amt=.55,sc=1.1,cloud=None):
    n1=q.noise(p,sc,9,1.6,.55); v=q.math('ABSOLUTE',q.math('SUBTRACT',n1,.5))
    a=q.rng(v,0,.022,1,0); m=q.rng(q.noise(q.mapv(p,(1.3,.9,1.1)),sc*1.7,3),.45,.68)
    n2=q.noise(p,sc*2.6,8,1.1,.6); w=q.rng(q.math('ABSOLUTE',q.math('SUBTRACT',n2,.5)),0,.012,.35,0)
    f=q.math('MULTIPLY',q.math('MAXIMUM',q.math('MULTIPLY',a,m),q.math('MULTIPLY',w,m)),amt)
    c=q.mix(q.rng(q.noise(p,sc*.9,5),.3,.75),srgb(base),srgb(cloud or base))
    return q.mix(f,c,srgb(vein))
def marble(name,base,vein,cloud=None,rough=.18,amt=.55,sc=1.4):
    q=N(name); q.set('Base Color',veins(q,q.pos(),base,vein,amt,sc,cloud)); q.set('Roughness',rough); q.m['cheap']=srgb(base); return q.m
def tile(name,axes,w,h,grout,base,vein=None,cloud=None,rough=.25,off=0,gw=.002,amt=.4,sc=1.0,var=0,ox=0,oy=0,wavy=0):
    """real 2D tiles in metres, laid on the plane given by axes"""
    q=N(name); p=q.pos(); s=q.n('SeparateXYZ'); q.l(p,s.inputs[0]); c=q.n('CombineXYZ')
    q.l(q.math('ADD',s.outputs['XYZ'.index(axes[0])],ox+50*w),c.inputs[0]); q.l(q.math('ADD',s.outputs['XYZ'.index(axes[1])],oy+50*h),c.inputs[1])
    b=q.n('TexBrick',offset=off,squash=1); q.l(c.outputs[0],b.inputs['Vector'])
    for k,v in (('Scale',1),('Mortar Size',gw),('Mortar Smooth',.1),('Bias',0),('Brick Width',w),('Row Height',h),('Color1',(0,0,0,1)),('Color2',(1,1,1,1)),('Mortar',(.5,.5,.5,1))): b.inputs[k].default_value=v
    r=b.outputs[0]
    if vein:
        o=q.n('VectorMath',operation='MULTIPLY_ADD'); q.l(r,o.inputs[0]); o.inputs[1].default_value=(7,5,9); q.l(p,o.inputs[2])
        col=veins(q,o.outputs[0],base,vein,amt,sc,cloud)
    else:
        col=q.mix(r,srgb(base),srgb(cloud or base))
        if var: col=q.mix(q.rng(q.noise(p,14,3),.3,.7,0,var),col,srgb(cloud or base))
    q.set('Base Color',q.mix(b.outputs[1],col,srgb(grout)))
    q.set('Roughness',q.rng(b.outputs[1],0,1,rough,.8))
    hgt=q.math('SUBTRACT',1,b.outputs[1])
    if wavy: hgt=q.math('ADD',hgt,q.math('MULTIPLY',q.noise(p,11,2),wavy))
    q.bump(hgt,.6,.0015); q.m['cheap']=srgb(cloud or base); return q.m
def wood(name,a,b,axis='z',rough=.42,sc=1):
    q=N(name); S={'z':(16,16,.9),'x':(.9,16,16),'y':(16,.9,16)}[axis]
    p=q.mapv(q.pos(),tuple(v*sc for v in S))
    n=q.noise(p,1.2,7,.7,.6); f=q.noise(q.mapv(p,tuple(6 if v>5 else 1.5 for v in S)),2,3)
    m=q.math('ADD',q.math('MULTIPLY',q.rng(n,.3,.7),.75),q.math('MULTIPLY',f,.25))
    q.set('Base Color',q.mix(m,srgb(a),srgb(b))); q.set('Roughness',rough); q.bump(f,.12,.0006); q.m['cheap']=tuple((x+y)/2 for x,y in zip(srgb(a),srgb(b))); return q.m
def glass(name,tint='#f4fbf8',refl=1):
    q=N(name); g=q.n('BsdfGlossy'); g.inputs['Roughness'].default_value=0.0; t=q.n('BsdfTransparent'); t.inputs[0].default_value=srgb(tint)
    lw=q.n('LayerWeight'); ff=q.math('ADD',.04,q.math('MULTIPLY',q.math('POWER',lw.outputs['Facing'],5),.9)); x=q.n('MixShader'); q.l(ff,x.inputs[0]); q.l(t.outputs[0],x.inputs[1]); q.l(g.outputs[0],x.inputs[2]); q.l(x.outputs[0],q.o.inputs[0]); return q.m
def emis(name,c,s):
    q=N(name); e=q.n('Emission'); e.inputs[0].default_value=srgb(c); e.inputs[1].default_value=s; q.l(e.outputs[0],q.o.inputs[0]); return q.m

def obj(name,verts,faces,mat,smooth=None,bevel=0,seg=2):
    bm=bmesh.new(); vs=[bm.verts.new(v) for v in verts]
    for f in faces:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bevel: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    if smooth:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
    o=bpy.data.objects.new(name,me); COL.objects.link(o); return o
class F:
    """local frame: u along the wall, d out of the wall, z up. plan coordinates have y downwards"""
    def __init__(s,o=(0,0),u=(1,0),d=(0,1),z=0): s.o,s.u,s.d,s.z=o,u,d,z
    def p(s,u,d,z): 
        x=s.o[0]+s.u[0]*u+s.d[0]*d; y=s.o[1]+s.u[1]*u+s.d[1]*d; return Vector((x,-y,z+s.z))
    def sub(s,u,d,z=0,rot=0):
        a=math.radians(rot); c,k=math.cos(a),math.sin(a); o=(s.o[0]+s.u[0]*u+s.d[0]*d, s.o[1]+s.u[1]*u+s.d[1]*d)
        U=(s.u[0]*c+s.d[0]*k, s.u[1]*c+s.d[1]*k); D=(-s.u[0]*k+s.d[0]*c,-s.u[1]*k+s.d[1]*c); return F(o,U,D,s.z+z)
    K=0
    def box(s,u0,u1,d0,d1,z0,z1,mat,bevel=.002,seg=2):
        F.K=(F.K+1)%23; e=F.K*2e-5; u0-=e;d0-=e;z0-=e;u1+=e;d1+=e;z1+=e
        v=[s.p(u,d,z) for z in (z0,z1) for d in (d0,d1) for u in (u0,u1)]
        return obj('box',v,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],mat,60 if bevel>.008 else None,bevel,4 if bevel>.008 else seg)
    def lathe(s,u,d,prof,mat,axis='z',z=0,n=40,smooth=35):
        """prof [(r,h)] about z, or about the d axis (axis='d') at height z"""
        v=[];f=[]
        for r,h in prof:
            for i in range(n):
                a=2*math.pi*i/n; c,k=r*math.cos(a),r*math.sin(a)
                v.append(s.p(u+c,d+k,z+h) if axis=='z' else s.p(u+c,d+h,z+k) if axis=='d' else s.p(u+h,d+c,z+k))
        for j in range(len(prof)-1):
            for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        if prof[0][0]>1e-4: f.append(tuple(range(n)))
        if prof[-1][0]>1e-4: f.append(tuple((len(prof)-1)*n+i for i in range(n)))
        o=obj('lathe',v,f,mat); 
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(smooth)); return o
    def cyl(s,u,d,r,z0,z1,mat,axis='z',z=0,n=32):
        b=min(.003,r*.2,abs(z1-z0)*.3); return s.lathe(u,d,[(r-b,z0),(r,z0+b),(r,z1-b),(r-b,z1)],mat,axis,z,n)
    def loft(s,rings,mat,caps=(1,1),n=64,smooth=40):
        """rings (cu,cd,a,b,z,exp[,egg])"""
        v=[];f=[]
        for R in rings:
            cu,cd,a,b,z,e=R[:6]; egg=R[6] if len(R)>6 else 0
            for i in range(n):
                t=2*math.pi*i/n; c,k=math.cos(t),math.sin(t)
                x=math.copysign(abs(c)**(2/e),c); y=math.copysign(abs(k)**(2/e),k); v.append(s.p(cu+a*x*(1-egg*y),cd+b*y,z))
        m=len(rings)
        for j in range(m-1):
            for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        if caps[0]: f.append(tuple(range(n)))
        if caps[1]: f.append(tuple((m-1)*n+i for i in range(n)))
        return obj('loft',v,f,mat,smooth)
    def tube(s,pts,r,mat,fil=0,cyc=False):
        P=[s.p(*q) for q in pts]
        if fil:
            Q=[] if cyc else [P[0]]
            L=len(P)
            for i in (range(L) if cyc else range(1,L-1)):
                a,b,c=P[i-1],P[i],P[(i+1)%L]; f1=min(fil,(a-b).length*.49); f2=min(fil,(c-b).length*.49); A=b+(a-b).normalized()*f1; C=b+(c-b).normalized()*f2
                for k in range(9): t=k/8; Q.append(A*(1-t)**2+b*2*t*(1-t)+C*t*t)
            if not cyc: Q.append(P[-1])
            P=Q
        cu=bpy.data.curves.new('tube','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=5; cu.use_fill_caps=True
        sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.use_cyclic_u=cyc
        for a,b in zip(sp.points,P): a.co=(*b,1)
        sp.use_smooth=True; cu.materials.append(mat); o=bpy.data.objects.new('tube',cu); COL.objects.link(o); return o
    def cloth(s,u0,u1,d,z0,z1,mat,amp=.006,waves=3,th=.007):
        nu,nz=60,30; v=[];f=[]; ph=random.random()*6
        for j in range(nz+1):
            for i in range(nu+1):
                a=i/nu;b=j/nz; v.append(s.p(u0+(u1-u0)*(a+(.5-a)*.06*(1-abs(2*b-1))),d+amp*math.sin(a*waves*6.28+ph+b*.8)*(.35+b),z1+(z0-z1)*b))
        for j in range(nz):
            for i in range(nu): k=j*(nu+1)+i; f.append((k,k+1,k+nu+2,k+nu+1))
        o=obj('cloth',v,f,mat,60); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=th; return o
    def light(s,u,d,z,size,w,col,down=True,to=None,shape='DISK',sy=None):
        l=bpy.data.lights.new('a','AREA'); l.energy=w; l.color=srgb(col)[:3]; l.shape=shape; l.size=size
        if sy: l.size_y=sy
        o=bpy.data.objects.new('a',l); COL.objects.link(o); o.location=s.p(u,d,z); o.visible_camera=False; o.visible_glossy=False
        if to: o.rotation_euler=(s.p(*to)-o.location).to_track_quat('-Z','Y').to_euler()
        return o
    def leafy(s,u,d,z,mat,n=22,h=.35,w=.03,spread=.7,droop=.5):
        v=[];f=[]
        for k in range(n):
            a=random.random()*6.28; L=h*random.uniform(.6,1.1); sp=spread*random.uniform(.2,1); W=w*random.uniform(.7,1.1)
            for j in range(9):
                t=j/8; r=L*sp*t+.01; hh=L*(t*(1-sp*.4)-droop*sp*t*t); ww=W*math.sin(math.pi*min(1,t*.93+.05))**.8
                ca,sa=math.cos(a),math.sin(a)
                for g,q in ((-1,0),(0,-.25),(1,0)): v.append(s.p(u+ca*r-sa*ww*g,d+sa*r+ca*ww*g,z+hh+q*ww))
            b=len(v)-27
            for j in range(8):
                for g in (0,1): f.append((b+j*3+g,b+j*3+g+1,b+j*3+g+4,b+j*3+g+3))
        return obj('leaf',v,f,mat,80)

def cheapen():
    """bounce rays see a flat average colour instead of evaluating the full procedural texture"""
    for m in bpy.data.materials:
        t=m.node_tree
        tex=[n for n in t.nodes if n.type.startswith('TEX')]
        if not tex or 'cheap' not in m: continue
        o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); b=o.inputs[0].links[0].from_socket
        lp=t.nodes.new('ShaderNodeLightPath'); d=t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=tuple(m['cheap']); x=t.nodes.new('ShaderNodeMixShader')
        t.links.new(lp.outputs['Is Diffuse Ray'],x.inputs[0]); t.links.new(b,x.inputs[1]); t.links.new(d.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0])
