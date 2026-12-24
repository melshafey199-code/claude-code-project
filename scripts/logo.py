"""cut the logo out of its dark background and give it a soft navy halo so the silver reads on light walls"""
import sys,numpy as np,cv2
I=cv2.imread(sys.argv[1]).astype(np.float32); bg=cv2.GaussianBlur(np.minimum(I,70),(0,0),25)
m=I.max(2); a=np.clip((m-85)/75,0,1); a=a*a*(3-2*a)
core=(a>.97).astype(np.float32); w=cv2.GaussianBlur(core,(0,0),3)[...,None]; fill=cv2.GaussianBlur(I*core[...,None],(0,0),3)/np.maximum(w,1e-4)
C=np.where(core[...,None]>0,I,np.where(w>1e-3,fill,I))
S=190; p=30; big=S-2*p
def pad(x): return cv2.copyMakeBorder(x,p,p,p,p,cv2.BORDER_CONSTANT)
crop=slice(70,722)
A=pad(cv2.resize(a[crop,crop],(big*2,big*2),interpolation=cv2.INTER_AREA)); P=pad(cv2.resize((C*a[...,None])[crop,crop],(big*2,big*2),interpolation=cv2.INTER_AREA))
op=float(sys.argv[3]) if len(sys.argv)>3 else .9
h=np.clip(cv2.GaussianBlur(A,(0,0),2.2)*1.5,0,1)*.75+cv2.GaussianBlur(A,(0,0),9)*.35; h=np.clip(h,0,.85)
navy=np.array([52,36,24],np.float32); oa=A+h*(1-A); col=(P+navy*(h*(1-A))[...,None])/np.maximum(oa,1e-4)[...,None]
cv2.imwrite(sys.argv[2],np.dstack([np.clip(col,0,255),oa*255*op]).astype(np.uint8))
