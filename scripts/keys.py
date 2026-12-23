import sys,time,os,bpy,numpy as np
from scene import *
from shots import S
K=5; out='../k'; os.makedirs(out,exist_ok=True)
def dump(name):
    dg=bpy.context.evaluated_depsgraph_get(); V=[];T=[];Mi=[];n=0
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVE') or o.hide_render: continue
        e=o.evaluated_get(dg); me=e.to_mesh(); 
        if not me or not len(me.polygons): continue
        mn=o.data.materials[0].name
        if mn=='glass': continue
        me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t)
        V.append(v.reshape(-1,3)); T.append(t.reshape(-1,3)+n); Mi.append(np.full(len(t)//3,mn=='mirror')); n+=len(v)//3; e.to_mesh_clear()
    np.savez(f'{out}/{name}.npz',v=np.concatenate(V),t=np.concatenate(T),m=np.concatenate(Mi))
def setup(a,dh):
    sc=build(a); doll(dh); sc.render.resolution_x,sc.render.resolution_y=1920,1080; sc.cycles.samples=16; sc.cycles.adaptive_min_samples=8; dump(a+('d' if dh else '')); return sc
def shot(sc,n,i):
    p=f'{out}/{n}_{i}.png'
    if os.path.exists(p): return
    _,_,p0,p1,t0,t1,lens,clip,_=S[n]; fr=i/(K-1); L=lambda u,v:tuple(x+(y-x)*fr for x,y in zip(u,v)); cam(sc,L(p0,p1),L(t0,t1),lens,clip)
    sc.render.filepath=p; t=time.time(); bpy.ops.render.render(write_still=True); print('T',n,i,round(time.time()-t,1),flush=True)
for a in 'AB':
    for dh in (0,1):
        ns=[n for n in S if n[0]==a and S[n][8]==dh]
        if all(os.path.exists(f'{out}/{n}_{i}.png') for n in ns for i in range(K)): continue
        sc=setup(a,dh)
        for i in (2,1,3,0,4):
            for n in ns: shot(sc,n,i)
print('DONE')
