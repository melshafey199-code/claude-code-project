import sys,time,bpy
from scene import *; import scene
from shots import S
a=sys.argv[1]; W=int(sys.argv[2]); spp=int(sys.argv[3]); names=sys.argv[4].split(','); fr=float(sys.argv[5]) if len(sys.argv)>5 else 1
sc=build(a); sc.render.threads_mode='FIXED'; sc.render.threads=int(sys.argv[6]) if len(sys.argv)>6 else 4; sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.cycles.samples=spp
for n in names:
    _,sec,p0,p1,t0,t1,lens,clip,dh=S[n]; L=lambda u,v:tuple(x+(y-x)*fr for x,y in zip(u,v)); doll(bool(dh)); cam(sc,L(p0,p1),L(t0,t1),lens,clip)
    sc.render.filepath=f'../p/{n}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('T',n,round(time.time()-t,1),flush=True)
