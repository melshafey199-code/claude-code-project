import subprocess as sp,sys,numpy as np
BPM=92; B=60/BPM; L=4*B; FPS=30
raw=np.frombuffer(sp.run('ffmpeg -loglevel error -i ../music.mp3 -ac 1 -ar 11025 -f f32le -'.split(),capture_output=True).stdout,np.float32)
h=128; n=len(raw)//h; e=np.log1p(50*np.abs(raw[:n*h]).reshape(n,h).mean(1)); on=np.maximum(np.diff(e,prepend=e[0]),0); T=np.arange(n)*h/11025
def phase(t0,t1):
    m=(T>=t0)&(T<t1); return max(np.arange(0,B,.01),key=lambda p:on[m][((T[m]-p)%B)<.035].sum())
DUR=dict(A0=6,A1=7,A2=5,A3=5,A4=7,A5=5,A6=5,B0=6,B1=7,B2=5,B3=5,B4=7,B5=5,B6=5)
OFF=dict(A4=2.4,B4=2.4)
def src(n,x0,x1,w,out,i): # speed the shot up and pan a crop across it
    use=min(DUR[n],L*1.7); return f"[{i}:v]trim={OFF.get(n,0)}:{OFF.get(n,0)+use},setpts=(PTS-STARTPTS)*{L/use:.4f},fps={FPS},crop={w}:1080:x='{x0}+({x1}-{x0})*min(t/{L:.3f},1)':y=0,scale={out}:flags=lanczos,setsar=1"
R={'r1':[(('A4',60,330),('B4',60,330)),(('A1',330,560),('B1',420,640)),(('A5',300,480),('B5',200,400)),(('A2',300,420),('B3',150,450)),(('A6',0,350),('B2',250,500))],
'r2':[('A4',60,440),('A5',260,480),('A6',0,420),('B4',60,440),('B5',160,420)],
'r3':[('A1',250,760),('A2',250,430),('A3',520,600),('B1',330,860),('B2',200,480),('B3',220,760)]}
r=sys.argv[1]; S=R[r]; inp=[];f='';k=0;vs=''
def add(*a):
    global k; inp.extend(a); k+=1; return k-1
for j,s in enumerate(S):
    if r=='r1':
        a,b=(add('-i',f'../c/{q[0]}.mp4') for q in s)
        f+=src(*s[0],1215,'1080:960',a)+f"[a{j}];"+src(*s[1],1215,'1080:960',b)+f"[b{j}];[a{j}][b{j}]vstack[v{j}];"
    else:
        a=add('-i',f'../c/{s[0]}.mp4'); c=add('-loop','1','-framerate',str(FPS),'-t',f'{L:.3f}','-i',f'../r/{r}_{j+1}.png')
        d='0' # captions slide in quickly
        f+=src(*s,960,'1080:1215',a)+f",pad=1080:1920:0:420[p{j}];[{c}]format=rgba,fade=in:st=0:d=0.2:alpha=1[q{j}];[p{j}][q{j}]overlay=x='max(0,(1-t/0.25))*160':y=0[v{j}];"
    vs+=f'[v{j}]'
hd=add('-i',f'../r/{r}_head.png'); en=add('-loop','1','-framerate',str(FPS),'-i',f'../r/{r}_end.png'); D=L*len(S); E=5*B; tot=D+E
st=20; ph=phase(st,st+tot); mu0=st+((ph-st)%B); m=add('-ss',f'{mu0:.3f}','-i','../music.mp3')
f+=''.join(f'[v{j}]trim=0:{L:.4f},setpts=PTS-STARTPTS[w{j}];' for j in range(len(S)))+''.join(f'[w{j}]' for j in range(len(S)))+f"concat=n={len(S)}:v=1[c];[c][{hd}]overlay=0:0[d];[{en}]trim=0:{E:.4f},setsar=1,fps={FPS},format=yuv420p[e];[d]format=yuv420p,setsar=1[d2];[d2][e]concat=n=2:v=1[v];[{m}:a]atrim=0:{tot:.3f},afade=in:d=0.05,afade=out:st={tot-1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5,aresample=48000[a]"
sp.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',f,'-map','[v]','-map','[a]','-t',f'{tot:.3f}','-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',f'../v_out/{r}.mp4'],check=True)
sp.run(['ffmpeg','-y','-loglevel','error','-i',f'../v_out/{r}.mp4','-vf',rf'select=lt(mod(t-1.1\,{L:.4f})\,1/30)*gte(t\,1.1),scale=300:-1,tile=7x1','-fps_mode','vfr','-frames:v','1',f'../p/{r}.jpg'],check=True); print(r,round(tot,1),'music from',round(mu0,2))
