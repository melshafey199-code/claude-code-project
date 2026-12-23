import bpy; from scene import *; import scene
for a in 'AB':
    sc=build(a)
    for o in list(bpy.data.objects):
        if o.type!='CAMERA': bpy.data.objects.remove(o)
    sc.render.threads_mode='FIXED'; sc.render.threads=1; sc.render.resolution_x,sc.render.resolution_y=312,470; sc.cycles.samples=24
    for k,ax,sz in (('floor','xy',1.5),('splash_xz','xz',.5 if a=='A' else 1.5),('bw_xz','xz',1.9),('dark','yz',.8 if a=='A' else 1.9),('wood','xz',.6)):
        f=F(); s=sz
        if ax=='xy': p=[f.p(x,y,0) for x,y in((0,0),(9,0),(9,9),(0,9))]; c=(4.4,4.6,3);t=(4.4,4.599,0)
        elif ax=='xz': p=[f.p(x,0,z) for x,z in((0,0),(9,0),(9,9),(0,9))]; c=(4.4,3,4.6);t=(4.4,0,4.6)
        else: p=[f.p(0,y,z) for y,z in((0,0),(9,0),(9,9),(0,9))]; c=(3,4.4,4.6);t=(0,4.4,4.6)
        o=obj('p',p,[(0,1,2,3)],M[k]); cam(sc,c,t,36); sc.camera.data.type='ORTHO'; sc.camera.data.ortho_scale=s
        l=F().light(c[0]+(1.5 if ax!='yz' else 0),c[1]+(1.5 if ax=='yz' else 0),c[2]+1.2,2,360,'#FFF3E2',to=t)
        sc.render.filepath=f'../o/s_{M[k].name}_{a}.png'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o); bpy.data.objects.remove(l)
