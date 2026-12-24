import sys,os,time,subprocess,numpy as np,cv2,numba as nb
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
from shots import S
cv2.setNumThreads(1)
K=5;W,H=1920,1080;FPS=24
def cam(n,fr):
    _,_,p0,p1,t0,t1,lens,clip,_=S[n]; L=lambda u,v:np.array([x+(y-x)*fr for x,y in zip(u,v)],float); p=L(p0,p1)*[1,-1,1]; t=L(t0,t1)*[1,-1,1]
    f=t-p; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); return p,np.stack([r,u,f]),lens/36*W,clip
class Sc:
    def __init__(s,f):
        z=np.load(f); s.m=z['m']; s.s=rs.EmbreeScene(); s.g=TriangleMesh(s.s,z['v'].astype(np.float32),z['t'].astype(np.int32)); v=z['v'];t=z['t']; q=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); s.n=q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12)
    def trace(s,o,d):
        r=s.s.run(o.astype(np.float32),d.astype(np.float32),output=1); return r['tfar'],r['primID']
    def view(s,c,ss):
        p,R,f,clip=c; x=(np.arange(W*ss)+.5)/ss-W/2; y=H/2-(np.arange(H*ss)+.5)/ss; X,Y=np.meshgrid(x/f,y/f); l=np.sqrt(X*X+Y*Y+1).ravel(); d=np.ascontiguousarray((np.stack([X.ravel()/l,Y.ravel()/l,1/l],1).astype(np.float32))@R.astype(np.float32))
        o=p+d*(clip*l)[:,None]; t,i=s.trace(o,d); miss=i<0; t=np.where(miss,50,t)+clip*l; mir=np.zeros(len(t),bool); mir[~miss]=s.m[i[~miss]]
        if mir.any():
            k=np.where(mir)[0]; dd=d[k]; nn=s.n[i[k]]; rd=dd-2*(dd*nn).sum(1,keepdims=True)*nn; h=p+dd*t[k,None]+rd*1e-3; t2,i2=s.trace(h,rd); t[k]+=np.where(i2<0,20,t2)
        return d,t.astype(np.float32),mir
@nb.njit(fastmath=True,cache=True)
def cr(t): return (-.5*t+t*t-.5*t*t*t, 1-2.5*t*t+1.5*t*t*t, .5*t+2*t*t-1.5*t*t*t, -.5*t*t+.5*t*t*t)
@nb.njit(fastmath=True,cache=True)
def blend(p,d,t,mir,I,KP,KR,f,KT,KM,wt,order,ss,out):
    n=len(t); WS=W*ss; col=np.zeros(3); s=np.zeros(3)
    for j in range(n):
        X=p[0]+d[j,0]*t[j];Y=p[1]+d[j,1]*t[j];Z=p[2]+d[j,2]*t[j]; ws=0.; col[:]=0; bu=0.;bv=0.;bk=-1; best=1e9
        for r in range(len(order)):
            if r>=2 and ws>0: break
            k=order[r]; a=X-KP[k,0];b=Y-KP[k,1];c=Z-KP[k,2]; z=a*KR[k,2,0]+b*KR[k,2,1]+c*KR[k,2,2]
            if z<1e-3: continue
            u=(a*KR[k,0,0]+b*KR[k,0,1]+c*KR[k,0,2])/z*f+W/2-.5; v=H/2-(a*KR[k,1,0]+b*KR[k,1,1]+c*KR[k,1,2])/z*f-.5
            ui=int(np.floor(u+.5));vi=int(np.floor(v+.5)); vis=False; o=0.
            if 0<=ui<W and 0<=vi<H:
                L=np.sqrt(a*a+b*b+c*c); q=vi*W+ui; e=KT[k,q]-L; vis=abs(e)<.012*L+.012 and KM[k,q]==mir[j]; o=-e if e<0 else .0
            else: o=50+max(-u,u-W,-v,v-H)
            if not vis:
                if o<best and ws==0: best=o;bu=u;bv=v;bk=k
                continue
            w=max(wt[r],1e-3) if r<2 else 1.
            samp(I[k],u,v,s); col+=s*w; ws+=w
        if ws==0 and bk>=0: samp(I[bk],bu,bv,s); col+=s; ws=1.
        y=(j//WS)//ss; x=(j%WS)//ss
        for c3 in range(3): out[y,x,c3]+=col[c3]/max(ws,1e-6)/(ss*ss)
@nb.njit(fastmath=True,cache=True)
def samp(I,u,v,s):
    u=min(max(u,0.),W-1.);v=min(max(v,0.),H-1.); x=int(u);y=int(v); a=cr(u-x);b=cr(v-y); s[:]=0
    for m in range(4):
        yy=min(max(y+m-1,0),H-1)
        for l in range(4):
            xx=min(max(x+l-1,0),W-1); w=a[l]*b[m]
            for c in range(3): s[c]+=I[yy,xx,c]*w
def frame(sc,keys,c,fr,ss):
    c=(c[0],c[1],c[2]*1.09,c[3]); d,t,mir=sc.view(c,ss); pos=fr*(K-1); order=np.argsort([abs(k-pos) for k in range(K)]); wt=np.array([max(1-abs(k-pos),0) for k in order[:2]])
    out=np.zeros((H,W,3),np.float32); blend(c[0],d,t,mir,*keys,wt,order,ss,out); return np.clip(out,0,255)
def load(n,sc): 
    ks=[]
    for i in range(K):
        c=cam(n,i/(K-1)); _,t,m=sc.view(c,1); im=cv2.imread(f'../k/{n}_{i}.png').astype(np.float32); ks.append((im,c,t,m))
    return np.stack([k[0].astype(np.uint8) for k in ks]),np.stack([k[1][0] for k in ks]),np.stack([k[1][1] for k in ks]),ks[0][1][2],np.stack([k[2] for k in ks]),np.stack([k[3] for k in ks])
if __name__=='__main__':
    n=sys.argv[1]; sc=Sc(f"../k/{n[0]}{'d' if S[n][8] else ''}.npz"); ks=load(n,sc); N=int(S[n][1]*FPS)
    a,b=(.25,1) if n=='B1' else (0,1)  # B1: start clear of the wall edge
    if len(sys.argv)>2 and sys.argv[2]!='part':
        for fr in map(float,sys.argv[2].split(',')):
            t=time.time(); o=frame(sc,ks,cam(n,fr),fr,2); print(time.time()-t); cv2.imwrite(f'../p/w_{n}_{fr}.png',o.astype(np.uint8))
        sys.exit()
    os.makedirs('../c',exist_ok=True); tag=n if len(sys.argv)<4 else f'{n}_p{sys.argv[3]}'; part=f'../c/{tag}.part.mp4'
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','12','-pix_fmt','yuv420p',part],stdin=subprocess.PIPE)
    rng=np.random.default_rng(1)
    for j in (range(N) if len(sys.argv)<4 else range(int(sys.argv[3])*N//4,(int(sys.argv[3])+1)*N//4)):
        fr=a+(b-a)*j/(N-1); o=frame(sc,ks,cam(n,fr),fr,2)+rng.random((H,W,1),np.float32)-.5; ff.stdin.write(np.clip(o+.5,0,255).astype(np.uint8).tobytes())
        if j%24==0: print(n,j,N,flush=True)
    ff.stdin.close(); ff.wait(); os.rename(part,f'../c/{tag}.mp4'); print('OK',n)
