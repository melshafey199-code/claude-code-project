import subprocess as sp,os,sys
from shots import S
from concurrent.futures import ThreadPoolExecutor
os.makedirs('../g',exist_ok=True); segs=[('intro',4.5)]+[(n,S[n][1]) for n in S if n[0]=='A']+[('boardA',6)]+[(n,S[n][1]) for n in S if n[0]=='B']+[('boardB',6)]
enc=['-c:v','libx264','-preset','fast','-crf','13','-pix_fmt','yuv420p','-r','24']
def mk(x):
    n,d=x; o=f'../g/{n}.mp4'
    if os.path.exists(o): return
    if n in S:
        f=f"[1]format=rgba,fade=in:st=0.6:d=0.5:alpha=1,fade=out:st={d-1.2}:d=0.5:alpha=1[l];[0][l]overlay=0:0,format=yuv420p"
        sp.run(['ffmpeg','-y','-loglevel','error','-i',f'../c/{n}.mp4','-loop','1','-framerate','24','-t',str(d),'-i',f'../o/L_{n}.png','-filter_complex',f,'-t',str(d),*enc,o],check=True)
    else: sp.run(['ffmpeg','-y','-loglevel','error','-loop','1','-framerate','24','-i',f'../o/{n}.png','-t',str(d),'-vf','format=yuv420p',*enc,o],check=True)
with ThreadPoolExecutor(4) as e: list(e.map(mk,segs))
inp=[];f='';t=segs[0][1];last='[0]'
for i,(n,d) in enumerate(segs):
    inp+=['-i',f'../g/{n}.mp4']
    if i: f+=f"{last}[{i}]xfade=transition=fade:duration=0.5:offset={t-.5:.3f}[x{i}];"; last=f'[x{i}]'; t+=d-.5
LOGO='../o/logo.png'; has=os.path.exists(LOGO)
if has: f+=f"[{len(segs)+1}]scale=190:-1[lg];{last}[lg]overlay=44:34[wm];"; last="[wm]"
f+=f"{last}fade=in:0:12,fade=out:st={t-.8:.3f}:d=0.8,format=yuv420p[v];[{len(segs)}:a]atrim=0:{t:.3f},afade=in:d=0.5,afade=out:st={t-3:.3f}:d=3,loudnorm=I=-16:TP=-1.5,aresample=48000[a]"
sp.run(['ffmpeg','-y','-loglevel','error',*inp,'-i','../music.mp3',*(['-i',LOGO] if has else []),'-filter_complex',f,'-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]],check=True); print(t)
