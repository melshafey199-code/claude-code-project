import bpy,math,random,sys
from lib import *
import lib
APT=None; M={}
H=2.80; T=.12
def mats(a):
    A=a=='A'; M.clear()
    M['paint']=plain('paint','#F1ECE2' if A else '#EADFCF',.75,bump=90)
    M['ceil']=plain('ceil','#F7F5F0',.85)
    M['front']=plain('front','#F0EADF' if A else '#D5C4AC',.38,bump=60)
    M['front2']=wood('front2','#D8C09C','#B99B72') if A else plain('front2','#F0E9DC',.38,bump=60)
    M['wood']=wood('wood','#D8C09C','#B99B72') if A else wood('wood','#80644D','#574232')
    M['woodx']=wood('woodx','#D8C09C','#B99B72','x') if A else wood('woodx','#80644D','#574232','x')
    M['woody']=wood('woody','#D8C09C','#B99B72','y') if A else wood('woody','#80644D','#574232','y')
    M['metal']=plain('metal','#C9A468',.27,1) if A else plain('metal','#1B1B1C',.38,.6)
    M['counter']=marble('counter','#F4F1EB','#9C9184','#E9E3D9') if A else marble('counter','#EFE6D8','#A98C6B','#E2D3BE')
    # kitchen splashback 60x120 / 30x60 porcelain and 60x60 floor
    if A:
        s=dict(w=.15,h=.075,grout='#C9BFAF',base='#F5F0E6',cloud='#EAE2D4',rough=.12,off=.5,wavy=.25,var=.5)
        fl=dict(w=.6,h=.6,grout='#B8AD9C',base='#E9E0D2',vein='#C7B7A0',cloud='#DFD4C3',rough=.28,amt=.35)
        bw=dict(w=.6,h=1.2,grout='#BDB3A4',base='#F3EEE5',vein='#C3B6A3',cloud='#EAE3D7',rough=.16,amt=.4,sc=.9)
        dk=dict(w=.075,h=.30,grout='#5E6F66',base='#1E4238',cloud='#2F5A4B',rough=.1,off=.5,wavy=.35,var=.5)
        bf=dict(w=.6,h=.6,grout='#C9BFB0',base='#E4DACB',vein='#C2B198',cloud='#D9CDBB',rough=.35,amt=.35)
    else:
        s=dict(w=.6,h=.6,grout='#D8C9B5',base='#EFE6D8',vein='#A98C6B',cloud='#E2D3BE',rough=.15,amt=.5,sc=1.4,ox=.0)
        fl=dict(w=.6,h=.6,grout='#BFB09B',base='#DCCDB8',vein='#B9A387',cloud='#D0BEA6',rough=.3,amt=.35)
        bw=dict(w=.6,h=1.2,grout='#CDBFAC',base='#EBE0D0',vein='#B8A184',cloud='#E0D2BE',rough=.18,amt=.45,sc=.9)
        dk=dict(w=.6,h=1.2,grout='#23262B',base='#23272E',vein='#C2A98A',cloud='#30353E',rough=.14,amt=.5,sc=1.0)
        bf=dict(w=.6,h=.6,grout='#B4A58F',base='#D3C3AD',vein='#B09A7E',cloud='#C8B69D',rough=.35,amt=.35)
    M['splash_xz']=tile('sx','XZ',oy=-.90,**s); M['splash_yz']=tile('sy','YZ',oy=-.90,**s)
    M['floor']=tile('fl','XY',**fl); M['bfloor']=tile('bf','XY',**bf)
    M['bw_xz']=tile('bwx','XZ',**bw); M['bw_yz']=tile('bwy','YZ',**bw); M['dark']=tile('dk','YZ',**dk)
    M['white']=plain('white','#F8F7F4',.12,coat=.4); M['appl']=plain('appl','#F2F1EE',.25)
    M['steel']=plain('steel','#C4C5C6',.28,1); M['chrome']=M['metal']; M['black']=plain('black','#101112',.08,coat=.5); M['iron']=plain('iron','#18181a',.55)
    M['dkgrey']=plain('dkgrey','#3A3B3D',.4); M['mirror']=plain('mirror','#F4F6F6',.0,1); M['glass']=glass('glass'); M['frame']=plain('frame','#F5F4F1',.35) if A else plain('frame2','#26262A',.4)
    M['warm']=emis('warm','#FFE6C4',28); M['led']=emis('led','#FFEBD0',5); M['spot']=emis('spot','#FFF0DC',9); M['sky']=emis('sky','#F2F7FF',2.6); M['screen']=emis('scr','#BFE3FF',1.2)
    M['towel']=plain('towel','#F3EEE4',.95,bump=350); M['towel2']=plain('towel2','#7F947F' if A else '#A88E6E',.95,bump=350)
    M['leaf']=plain('leaf','#4C6B3C',.45); M['leaf2']=plain('leaf2','#7C9468',.5); M['soil']=plain('soil','#33271d',.95)
    M['ceram']=plain('ceram','#E7DDCD',.5,bump=40); M['ceram2']=plain('ceram2','#C3AE93' if A else '#3B3A3A',.55,bump=40)
    M['lemon']=plain('lemon','#E9BE3A',.4,bump=200); M['green']=plain('green','#8FA94C',.35); M['amber']=plain('amber','#7A4214',.08,trans=.6)
    M['fabric']=plain('fabric','#EDE4D5',.95,bump=260); M['book']=plain('book','#C98F62',.7); M['paper']=plain('paper','#FBFAF7',.9)
def wall(x0,x1,y0,y1,z0=0,z1=H,m='paint'): F().box(x0,x1,y0,y1,z0,z1,M[m],0)
def skin(axis,at,a0,a1,z0,z1,m,face,holes=()):
    """thin tiled skin 8 mm on a wall; face = direction the skin grows"""
    t=.008*face; segs=[(a0,a1,z0,z1)]
    for h0,h1,hz0,hz1 in holes: segs=[(a0,h0,z0,z1),(h1,a1,z0,z1),(h0,h1,z0,hz0),(h0,h1,hz1,z1)]
    for p,q,r,s in segs:
        if q-p<.001 or s-r<.001: continue
        if axis=='x': F().box(min(at,at+t),max(at,at+t),p,q,r,s,M[m],0)
        else: F().box(p,q,min(at,at+t),max(at,at+t),r,s,M[m],0)
def window(x0,x1,z0,z1,y=0):
    f=F((0,y)); fr=M['frame']; d0,d1=-.075,-.03
    for a in ((x0,x1,z0,z0+.045),(x0,x1,z1-.045,z1),(x0,x0+.045,z0,z1),(x1-.045,x1,z0,z1)): f.box(a[0],a[1],d0,d1,a[2],a[3],fr)
    f.box(x0+.045,x1-.045,-.056,-.05,z0+.045,z1-.045,M['glass'],0)
    f.box(x0-.4,x1+.4,-.5,-.49,z0-.4,z1+.4,M['sky'],0).name='EXTSKY'
    f.box(x0-.0,x1+.0,-.03,.02,z0-.02,z0,M['counter'],.003)
    f.tube([((x0+x1)/2+.0,-.03,z0+.02),((x0+x1)/2,-.018,z0+.02),((x0+x1)/2,-.018,z0+.11)],.005,M['metal'],.008)
    f.light((x0+x1)/2,-.02,(z0+z1)/2,x1-x0,34,'#EAF2FF',to=((x0+x1)/2,2,.7),shape='RECTANGLE',sy=z1-z0)
def spots(pts,w=9,z=H,vis=True):
    for x,y in pts:
        f=F(); f.lathe(x,y,[(.045,z-.004),(.045,z-.008),(.032,z-.008),(.03,z-.002)],M['frame']); f.cyl(x,y,.03,z-.004,z-.002,M['spot'])
        l=f.light(x,y,z-.02,.07,w,'#FFF0DE'); l.data.spread=math.radians(120)
# ---------- kitchen pieces ----------
def door(f,u0,u1,z0,z1,m,d=.58,handle='h',th=.02):
    g=.0018; f.box(u0+g,u1-g,d,d+th,z0+g,z1-g,M[m],.0015); D=d+th; k=M['metal']
    if handle=='h': # horizontal bar at top
        L=min(.32,(u1-u0)*.55); c=(u0+u1)/2; z=z1-.05; f.tube([(c-L/2,D+.03,z),(c+L/2,D+.03,z)],.005,k)
        for s in (-1,1): f.tube([(c+s*(L/2-.03),D,z),(c+s*(L/2-.03),D+.03,z)],.004,k)
    elif handle in('l','r'):
        u=u0+.04 if handle=='l' else u1-.04; zc=z1-.17 if z0<.5 else z0+.17
        if z1-z0>1.2: zc=1.15
        L=.2 if z1-z0<1.2 else .5; f.tube([(u,D+.03,zc-L/2),(u,D+.03,zc+L/2)],.005,k)
        for s in (-1,1): f.tube([(u,D,zc+s*(L/2-.03)),(u,D+.03,zc+s*(L/2-.03))],.004,k)
def carcass(f,u0,u1,m='front'):
    f.box(u0,u1,.0,.578,.1,.86,M[m],0); f.box(u0,u1,.03,.53,0,.1,M['dkgrey'],0)
def drawers(f,u0,u1,m='front',n=3):
    carcass(f,u0,u1); zs=[.1,.42,.70,.855] if n==3 else [.1,.48,.855]
    for a,b in zip(zs,zs[1:]): door(f,u0,u1,a,b,m)
def doors(f,u0,u1,m='front'):
    f.box(u0,u1,.0,.578,.1,.66,M[m],0); f.box(u0,u1,.56,.578,.6,.86,M[m],0); f.box(u0,u1,.03,.53,0,.1,M['dkgrey'],0)
    if u1-u0>.5: c=(u0+u1)/2; door(f,u0,c,.1,.855,m,handle='r'); door(f,c,u1,.1,.855,m,handle='l')
    else: door(f,u0,u1,.1,.855,m,handle='r')
def uppers(f,u0,u1,n,z0=1.45,z1=2.45,m='front2',dep=.33,led=True):
    f.box(u0,u1,0,dep,z0,z1,M[m],0); w=(u1-u0)/n
    for i in range(n): f.box(u0+i*w+.0018,u0+(i+1)*w-.0018,dep,dep+.02,z0-.015,z1,M[m],.0015)
    f.box(u0,u1,0,dep,z1,H,M['paint'],0)
    if led:
        f.box(u0+.03,u1-.03,.05,.065,z0-.008,z0-.001,M['led'],0)
        f.light((u0+u1)/2,.12,z0-.02,(u1-u0)*.9,3.2*(u1-u0),'#FFE6C6',shape='RECTANGLE',sy=.05) if f.u[0] else f.light((u0+u1)/2,.12,z0-.02,.05,3.2*(u1-u0),'#FFE6C6',shape='RECTANGLE',sy=(u1-u0)*.9)
def washer(f,u0,u1):
    c=(u0+u1)/2; f.box(u0+.004,u1-.004,.02,.575,.01,.85,M['appl'],.012); D=.575
    f.box(u0+.02,u1-.02,D,D+.003,.72,.835,M['appl'],.001); f.box(c+.02,u1-.05,D+.002,D+.005,.755,.80,M['black'],.001); f.box(c+.05,c+.12,D+.005,D+.0056,.77,.787,M['screen'],0)
    f.lathe(c-.05,D,[(.032,0),(.032,.018),(.028,.022),(0,.022)],M['steel'],'d',.777)
    f.box(u0+.03,c-.12,D+.003,D+.006,.745,.812,M['appl'],.001)
    f.lathe(c,D,[(.215,0),(.215,.02),(.205,.035),(.165,.04),(.155,.03)],M['steel'],'d',.42,56); f.lathe(c,D,[(.156,.03),(.13,.045),(.08,.055),(0,.058)],M['black'],'d',.42,56)
    f.box(c-.21,c-.19,D+.03,D+.05,.38,.46,M['steel'],.004)
def dishwasher(f,u0,u1):
    f.box(u0+.004,u1-.004,.02,.56,.1,.855,M['steel'],0); f.box(u0,u1,.03,.53,0,.1,M['dkgrey'],0)
    f.box(u0+.004,u1-.004,.56,.60,.1,.735,M['steel'],.004); f.box(u0+.004,u1-.004,.56,.60,.739,.855,M['steel'],.004)
    f.box(u1-.2,u1-.06,.60,.602,.78,.815,M['black'],0); f.box(u1-.16,u1-.12,.602,.6025,.79,.805,M['screen'],0)
    f.tube([(u0+.06,.60,.69),(u0+.06,.64,.69),(u1-.06,.64,.69),(u1-.06,.60,.69)],.009,M['steel'],.02)
def hob(f,u0,u1):
    c=(u0+u1)/2; a,b=c-.37,c+.37; z=.90
    f.box(a,b,.06,.56,z,z+.008,M['black'],.003)
    for du,dd,r in ((-.24,.18,.045),(-.24,.41,.035),(.24,.18,.035),(.24,.41,.045),(0,.27,.06)):
        u,d=c+du,dd; f.lathe(u,d,[(r,z+.008),(r,z+.018),(r*.85,z+.022),(r*.8,z+.03),(0,z+.031)],M['iron'])
        for q in range(4):
            t=q*math.pi/2+math.pi/4; f.tube([(u+math.cos(t)*r*.6,d+math.sin(t)*r*.6,z+.042),(u+math.cos(t)*.1,d+math.sin(t)*.1,z+.042),(u+math.cos(t)*.1,d+math.sin(t)*.1,z+.01)],.0048,M['iron'],.01)
    for i in range(5): f.cyl(c-.16+i*.08,.505,.017,z+.008,z+.03,M['metal'])
    # oven under the hob
    f.box(u0,u1,0,.578,.1,.86,M['front'],0); f.box(u0,u1,.03,.53,0,.1,M['dkgrey'],0)
    for p,q in ((u0,c-.30),(c+.30,u1)): f.box(p+.001,q-.001,.58,.60,.102,.853,M['front'],.001)
    f.box(c-.298,c+.298,.578,.602,.745,.853,M['black'],.002); f.box(c-.298,c+.298,.578,.602,.265,.742,M['black'],.002); door(f,c-.30,c+.30,.1,.262,'front',handle='')
    f.tube([(c-.24,.602,.70),(c-.24,.645,.70),(c+.24,.645,.70),(c+.24,.602,.70)],.008,M['metal'],.02)
    f.box(c-.05,c+.05,.602,.6025,.785,.812,M['screen'],0)
    for s in (-1,1): f.cyl(c+s*.18,.602,.02,0,.022,M['metal'],'d',.80)
def counter(f,u0,u1,hole=None,dep=.62):
    z0,z1=.86,.90; m=M['counter']
    if not hole: f.box(u0,u1,0,dep,z0,z1,m,0); return
    a,b,c,d=hole
    for q in ((u0,a,0,dep),(b,u1,0,dep),(a,b,0,c),(a,b,d,dep)): f.box(*q,z0,z1,m,0)
def ksink(f,u0,u1,dr):
    """bowl u0..u1; dr = drainer range"""
    c=(u0+u1)/2; a=(u1-u0)/2; z=.898; r=[(c,.33,a,.2,z+.003,9),(c,.33,a-.012,.188,z+.003,9),(c,.33,a-.02,.18,z-.01,8),(c,.33,a-.028,.172,z-.19,7),(c,.33,a-.05,.15,z-.2,6),(c,.33,.04,.04,z-.205,2)]
    f.loft(r,M['steel'],(0,1)); f.cyl(c,.33,.036,z-.206,z-.20,M['iron'])
    for i in range(9): 
        u=dr[0]+(dr[1]-dr[0])*i/8; f.box(u-.004,u+.004,.15,.51,.9,.905,M['steel'],.002)
    m=M['metal']; f.lathe(c,.075,[(.027,.90),(.027,.906),(.018,.912),(.017,1.0),(.0,1.0)],m)
    f.tube([(c,.075,.95),(c,.075,1.27),(c,.29,1.27),(c,.29,1.12)],.0115,m,.10); f.cyl(c,.29,.016,1.09,1.15,m); f.tube([(c+.015,.075,.965),(c+.07,.075,.985)],.006,m)
def fridge(f,u0,u1,dep=.68,h=1.86):
    a,b=u0+.005,u1-.005; f.box(a,b,.02,dep-.06,.03,h,M['steel'],.004); f.box(a,b,dep-.055,dep,.05,.66,M['steel'],.01); f.box(a,b,dep-.055,dep,.668,h,M['steel'],.01)
    for z0,z1 in ((.32,.6),(.8,1.4)): f.tube([(b-.05,dep,z0),(b-.05,dep+.04,z0),(b-.05,dep+.04,z1),(b-.05,dep,z1)],.009,M['iron'],.02)
    f.box((a+b)/2-.06,(a+b)/2+.06,dep,dep+.001,1.2,1.32,M['black'],0)
def jar(f,u,d,r,h,m='glassy'):
    f.lathe(u,d,[(r,0),(r,h*.82),(r*.9,h*.86)],M['ceram'] if m=='c' else M['wood'],z=.9); f.cyl(u,d,r*.95,.9+h*.86,.9+h,M['woodx'])
def plant(f,u,d,z,pr=.07,ph=.12,h=.3,m='leaf',n=26,w=.02,pot='ceram'):
    f.lathe(u,d,[(pr*.72,0),(pr,ph*.5),(pr*.95,ph),(pr*.85,ph),(pr*.85,ph*.85)],M[pot],z=z); f.cyl(u,d,pr*.84,ph*.8,ph*.87,M['soil'],z=z); f.leafy(u,d,z+ph*.85,M[m],n,h,w)
def boards(f,u,z=.9):
    b=f.sub(u,.02,z); 
    for k,(w,h,m,dd) in enumerate(((.24,.36,'wood',.0),(.17,.28,'counter',.05))):
        v=[b.p(x,dd+.012+(.06 if y==0 else 0)+t,y) for t in (0,.016) for y in (0,h) for x in (k*.09-w/2,k*.09+w/2)]
        obj('board',v,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],M[m],None,.006,3)
def bowl(f,u,d,z,r=.13):
    f.lathe(u,d,[(r*.45,0),(r*.5,.004),(r*.85,.045),(r,.09),(r*.96,.09),(r*.8,.05),(r*.4,.014),(0,.012)],M['ceram2'],z=z)
    for i,(x,y,h) in enumerate(((-.05,0,.055),(.045,.03,.055),(.01,-.055,.055),(0,.01,.105))): f.lathe(u+x,d+y,[(0,-.04),(.018,-.036),(.036,-.012),(.037,.01),(.02,.034),(.006,.042),(0,.043)],M['lemon' if i%2==0 else 'green'],z=z+h)
def kettle(f,u,d,z=.9):
    m=M['ceram'] if APT=='A' else M['iron']; f.lathe(u,d,[(.075,0),(.08,.01),(.068,.12),(.055,.19),(.05,.2),(.0,.205)],m,z=z); f.lathe(u,d,[(.012,.205),(.014,.225),(0,.23)],M['metal'],z=z)
    f.tube([(u,d+.055,z+.18),(u,d+.12,z+.19),(u,d+.125,z+.05),(u,d+.075,z+.04)],.009,M['wood'],.03); f.tube([(u,d-.06,z+.07),(u,d-.10,z+.11),(u,d-.13,z+.19)],.009,m,.03)
def socket(f,u,z,d=.0):
    f.box(u-.043,u+.043,d,d+.008,z-.043,z+.043,M['frame'],.003); f.cyl(u,d+.008,.02,0,.0015,M['dkgrey'],'d',z)
# ---------- bathroom ----------
def bath(ox,L,door_open=89):
    """1.80 m wide; tub+basin on x=0 (dark wall), WC under window, door in the bottom wall"""
    W=1.80; wx0,wx1,wz0,wz1=ox+.88,ox+1.49,1.42,2.12
    wall(ox-T,ox,-T,L+T); wall(ox-0,wx0,-T,0); wall(wx1,ox+W+T,-T,0); wall(wx0,wx1,-T,0,0,wz0); wall(wx0,wx1,-T,0,wz1,H)
    wall(ox,ox+.88,L,L+T); wall(ox+1.73,ox+W,L,L+T); wall(ox+.88,ox+1.73,L,L+T,2.1,H)
    F().box(ox,ox+W,0,L+.06,-.05,0,M['bfloor'],0); F().box(ox,ox+W,0,L,H,H+.05,M['ceil'],0).name='CEIL'
    skin('x',ox,0,L,0,H,'dark',1); skin('x',ox+W,0,L,0,H,'bw_yz',-1); skin('y',0,ox,ox+W,0,H,'bw_xz',1,[(wx0,wx1,wz0,wz1)]); skin('y',L,ox,ox+W,0,H,'bw_xz',-1,[(ox+.88,ox+1.73,-.01,2.1)])
    window(wx0,wx1,wz0,wz1)
    w=F((ox+.008,0),(0,1),(1,0)); n=F((ox,.008)); mt=M['metal']; wh=M['white']
    # bathtub 0.73 x 1.66
    c,a,b,z=.83,.822,.355,.56
    def tub():
        cu,cd=.832,.361; R=[(cu,cd,.822,.355,.0,40),(cu,cd,.822,.355,z,40),(cu,cd,.815,.348,z+.008,40),(cu,cd,.765,.298,z+.008,7),(cu,cd,.752,.285,z-.006,6),(cu,cd,.72,.26,z-.2,5),(cu,cd,.67,.225,z-.38,4.5),(cu,cd,.6,.17,z-.42,4),(cu,cd,.05,.05,z-.425,2)]
        w.loft(R,wh,(0,1),n=128)
    tub(); w.cyl(.25,.36,.028,.133,.14,mt)
    # shower column on the north wall
    s=n.sub(.36,0); s.tube([(0,.055,1.05),(0,.055,2.12),(0,.38,2.12),(0,.38,2.07)],.0105,mt,.06); s.lathe(0,.38,[(.02,2.075),(.115,2.066),(.115,2.056),(0,2.056)],mt,n=48)
    s.box(-.14,.14,.03,.075,1.03,1.075,mt,.006); 
    for k in (-1,1): s.cyl(k*.165,.052,.024,-.028,.028,mt,'u',1.052); s.cyl(k*.1,.0,.025,0,.03,mt,'d',1.052)
    s.cyl(0,0,.018,0,.05,mt,'d',1.95); s.tube([(.03,.07,1.55),(.03,.12,1.64)],.011,mt); s.lathe(.03,.13,[(.045,1.635),(.045,1.65),(.02,1.665)],mt)
    s.tube([(.03,.07,1.55),(.09,.09,1.2),(.09,.1,.82),(.03,.08,.84),(0,.055,1.03)],.006,mt,.12); s.tube([(0,.07,1.03),(0,.15,1.02),(0,.15,.98)],.013,mt,.03)
    # glass screen
    w.box(.0,.82,.665,.673,.572,2.05,M['glass'],0); w.box(0,.015,.655,.683,.572,2.05,mt,.001); w.tube([(0,.669,2.05),(.82,.669,2.05)],.006,mt); w.tube([(.82,.669,.572),(.82,.669,2.05)],.0035,mt); w.tube([(.72,.669,2.05),(.72,0,2.05)],.006,mt)
    # shelf + bottles above tub
    w.box(.95,1.5,0,.11,1.08,1.10,M['wood' if APT=='B' else 'woody'],.002)
    for i,(u,r,h,m) in enumerate(((1.02,.026,.15,'amber'),(1.1,.026,.13,'ceram'),(1.18,.022,.1,'ceram2'))):
        w.lathe(u,.055,[(r,0),(r,h*.8),(r*.4,h*.9),(r*.4,h),(0,h)],M[m],z=1.1)
    plant(w,1.4,.055,1.1,.038,.06,.17,'leaf2',18,.012)
    # towel over tub edge
    w.cloth(1.2,1.5,.735,.2,.575,M['towel2'],.004,2); w.box(1.2,1.5,.655,.738,.568,.578,M['towel2'],.004)
    # vanity 0.80
    u0,u1=1.76,2.56; dv=.46; vc=(u0+u1)/2
    w.box(u0,u1,0,dv-.02,.42,.80,M['wood'],.001); 
    for q in ((.42,.608),(.612,.80)): w.box(u0+.002,u1-.002,dv-.02,dv,q[0],q[1],M['woody'],.0015)
    w.box(u0+.02,u1-.02,dv,dv+.012,.785,.797,mt,.002); w.box(u0+.02,u1-.02,dv,dv+.012,.594,.606,mt,.002)
    w.box(u0-.005,u1+.005,0,dv+.01,.80,.83,M['counter'],.002)
    w.loft([(vc,.25,.20,.14,.83,3),(vc,.25,.235,.165,.865,3),(vc,.25,.245,.172,.94,3),(vc,.25,.24,.167,.945,3),(vc,.25,.232,.16,.94,3),(vc,.25,.21,.14,.88,3),(vc,.25,.1,.07,.862,2.2),(vc,.25,.02,.02,.858,2)],wh,(1,1),80)
    w.cyl(vc,.25,.02,.858,.866,mt)
    w.cyl(vc,0,.028,0,.012,mt,'d',1.06); w.tube([(vc,0,1.06),(vc,.2,1.06),(vc,.2,1.035)],.0115,mt,.02); w.cyl(vc+.1,0,.026,0,.035,mt,'d',1.06); w.tube([(vc+.1,.03,1.06),(vc+.1,.075,1.075)],.006,mt)
    # LED mirror
    mz=1.62
    if APT=='A': 
        w.lathe(vc,0,[(.36,.02),(.36,.028)],M['warm'],'d',mz,72); w.lathe(vc,0,[(.375,.03),(.38,.034),(.38,.05),(.375,.054),(.366,.054),(.366,.05)],mt,'d',mz,72); w.cyl(vc,0,.366,.05,.0565,M['mirror'],'d',mz,96)
    else:
        w.box(vc-.33,vc+.33,.015,.028,1.22,2.08,M['warm'],0); w.box(vc-.35,vc+.35,.03,.05,1.2,2.1,mt,.004); w.box(vc-.342,vc+.342,.05,.0515,1.208,2.092,M['mirror'],0)
    w.light(vc,.06,mz,.5,4.5,'#FFE8CC',to=(vc,1,mz-.1))
    # vanity props
    w.lathe(u0+.09,.12,[(.03,0),(.03,.11),(.012,.125),(.012,.14),(0,.14)],M['amber'],z=.83); w.tube([(u0+.09,.12,.965),(u0+.09,.12,.99),(u0+.09,.165,.99)],.004,mt,.005)
    w.lathe(u1-.09,.13,[(.03,0),(.034,.09),(.03,.09),(.027,.01),(0,.01)],M['ceram2'],z=.83)
    for k in (-1,1): w.tube([(u1-.09,.13,.85),(u1-.09+k*.03,.13+.01*k,1.01)],.0035,M['wood']); 
    for i in range(3): w.box(u0+.12,u0+.5,.06,.36,.21+i*.055,.26+i*.055,M['towel' if i%2==0 else 'towel2'],.02)
    w.box(u0+.08,u1-.08,.04,.40,.19,.21,M['woody'],.002)
    # WC, back to the window wall
    q=n.sub(1.19,0); q.box(-.19,.19,.005,.17,.39,.80,wh,.022); q.box(-.198,.198,.003,.178,.80,.83,wh,.01); q.cyl(0,.09,.022,.83,.836,mt)
    q.loft([(0,.36,.115,.24,0,3.2,.0),(0,.36,.12,.25,.12,3,.03),(0,.375,.16,.27,.28,2.7,.06),(0,.385,.182,.285,.375,2.5,.08),(0,.385,.182,.285,.40,2.5,.08)],wh,(1,1),72)
    q.loft([(0,.40,.184,.268,.402,2.5,.08),(0,.40,.187,.271,.41,2.5,.08),(0,.40,.187,.271,.425,2.5,.08),(0,.40,.178,.262,.432,2.5,.08)],wh,(1,1),72)
    q.box(-.17,.17,.0,.17,0,.39,wh,.02)
    # flush-side: paper holder, spray, brush on right wall
    e=F((ox+W-.008,0),(0,1),(-1,0)); e.box(.52,.66,0,.10,.80,.81,mt,.002); e.cyl(.59,.055,.052,-.05,.05,M['paper'],'u',.74); e.tube([(.53,.055,.74),(.65,.055,.74)],.006,mt)
    e.cyl(.28,0,.022,0,.02,mt,'d',.62); e.tube([(.28,.02,.62),(.28,.04,.70)],.009,mt); e.tube([(.28,.03,.62),(.24,.06,.4),(.2,.03,.28)],.005,mt,.08)
    e.lathe(.2,.10,[(.045,0),(.048,.01),(.045,.26),(.012,.27),(.011,.4),(0,.4)],mt)
    # heated towel ladder
    if L>2.5:
        r=e.sub(.95,0); 
        for u in (0,.45): r.tube([(u,.06,.95),(u,.06,1.95)],.011,mt)
        for i in range(8): r.tube([(0,.06,1.0+i*.13),(.45,.06,1.0+i*.13)],.007,mt)
        for u in (0,.45):
            for z in (1.03,1.87): r.tube([(u,0,z),(u,.06,z)],.008,mt)
        r.cloth(.05,.4,.085,1.12,1.655,M['towel'],.005,2)
    # niche plants on cistern, bath mat
    plant(q,.11,.09,.83,.035,.06,.14,'leaf',16,.012,'ceram2')
    F().box(ox+.80,ox+1.25,1.0,1.62,0,.014,M['towel'],.006)
    # door leaf (hinged right, opens inward as drawn)
    hf=F((ox+1.725,L-.0)); a=hf.sub(0,-.0,0,90+(90-door_open)); leaf=M['front'] if APT=='A' else M['wood']
    a=F((ox+1.70,L-.02),(-math.cos(math.radians(door_open)),-math.sin(math.radians(door_open))),(-math.sin(math.radians(door_open)),math.cos(math.radians(door_open))))
    a.box(0,.80,-.02,.02,.008,2.06,leaf,.002)
    for s in (-1,1): a.tube([(.73,s*.02,1.02),(.73,s*.065,1.02),(.60,s*.065,1.02)],.008,mt,.012); a.cyl(.73,s*.02,.024,0,s*.006,mt,'d',1.02)
    for x0,x1 in ((.86,.905),(1.705,1.75)): F().box(ox+x0,ox+x1,L-.02,L+T+.012,0,2.125,leaf,.002)
    F().box(ox+.86,ox+1.75,L-.02,L+T+.012,2.08,2.125,leaf,.002)
    spots([(ox+.40,.55),(ox+1.25,.7),(ox+.45,2.15),(ox+1.3,2.0)],7)
    f=F(); f.light(ox+1.05,L*.5,H-.03,1.2,20,'#FFF6EC')
def pendant(x,y,z=1.72):
    f=F(); f.tube([(x,y,z+.18),(x,y,H)],.0025,M['iron']); f.lathe(x,y,[(.02,.2),(.025,.18),(.06,.16),(.15,.05),(.17,0),(.165,0),(.145,.05),(.055,.152),(0,.155)],M['ceram2' if APT=='B' else 'metal'],z=z,n=48); f.lathe(x,y,[(0,.03),(.03,.045),(.035,.075),(.02,.11),(0,.12)],M['warm'],z=z); f.light(x,y,z+.02,.12,7,'#FFD9A8')
def chair(x,y,rot):
    f=F((x,y)).sub(0,0,0,rot); wd=M['wood']; fb=M['fabric']
    f.loft([(0,0,.2,.2,.44,4),(0,0,.215,.215,.455,4),(0,0,.215,.215,.48,4),(0,0,.195,.195,.50,4)],fb)
    v=[];fa=[];n=28   # curved shell back at d=-0.2
    for j in range(9):
        for i in range(n+1):
            t=math.radians(200+140*i/n); z=.52+j*.034; e=1-abs(2*i/n-1)**4*.0; rr=.225+j*.002; z2=.50+(z-.50)*(1-.45*abs(2*i/n-1)**2.2); v.append(f.p(rr*math.cos(t),rr*math.sin(t),z2))
    for j in range(8):
        for i in range(n): k=j*(n+1)+i; fa.append((k,k+1,k+n+2,k+n+1))
    o=obj('back',v,fa,fb,70); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.028; m.offset=0; b=o.modifiers.new('b','BEVEL'); b.width=.01; b.segments=3
    for a in (-1,1):
        for b in (-1,1): f.tube([(a*.15,b*.15,.45),(a*.2,b*.2,0)],.0125,wd)
def kitchen_common(f):pass
def aptA():
    KW=2.80
    # shell -------------------------------------------------------------
    wall(-T,0,-T,4+T); x0,x1,z0,z1=1.53,2.14,1.22,2.12
    wall(0,x0,-T,0); wall(x1,KW,-T,0); wall(x0,x1,-T,0,0,z0); wall(x0,x1,-T,0,z1,H)
    wall(2.43,KW,2.65,2.65+T); wall(1.28,1.40,2.65,4+T); wall(-T,1.40,4,4+T); wall(1.40,2.43,2.65,2.65+T,2.35,H)
    F().box(0,KW,0,2.65,-.05,0,M['floor'],0); F().box(0,1.28,2.65,4,-.05,0,M['floor'],0); o=F().box(1.28,6,2.65,5.2,-.05,-.0005,M['floor'],0); o.name='EXT'
    F().box(0,KW,0,2.7,H,H+.05,M['ceil'],0).name='CEIL'; F().box(0,1.3,2.7,4,H,H+.05,M['ceil'],0).name='CEIL'
    F().box(1.4,6,2.77,5.2,H,H+.05,M['ceil'],0).name='EXTCEIL'; F().box(1.4,6,5.2,5.3,0,H,M['paint'],0).name='EXTW'
    window(x0,x1,z0,z1)
    n=F((0,0)); e=F((KW,0),(0,1),(-1,0)); s=F((0,4),(1,0),(0,-1))
    skin('y',0,0,KW,.9,1.45,'splash_xz',1,[(x0,x1,z0,1.45)]); skin('x',KW,0,2.32,.9,1.45,'splash_yz',-1)
    skin('y',0,1.42,2.2,1.45,H,'splash_xz',1,[(x0,x1,1.45,z1)])
    # north run: filler, washer .12-.70, cabinet .80-1.42, hob 1.42-2.20, corner
    n.box(0,.12,0,.6,.1,.86,M['front'],0); n.box(0,.12,.03,.53,0,.1,M['dkgrey'],0); washer(n,.12,.72); n.box(.72,.80,0,.6,.1,.86,M['front'],0); n.box(.72,.8,.03,.53,0,.1,M['dkgrey'],0)
    drawers(n,.80,1.42); hob(n,1.42,2.20); n.box(2.20,2.8,0,.6,.1,.86,M['front'],0)
    counter(n,0,2.8)
    # east run: sink .60-1.60, dishwasher 1.67-2.25
    doors(e,.62,1.62); dishwasher(e,1.66,2.26); e.box(1.62,1.66,0,.6,.1,.86,M['front'],0); e.box(2.26,2.30,0,.60,0,.86,M['front'],0)
    counter(e,.62,2.32,(1.02,1.56,.13,.53)); ksink(e,1.02,1.56,(.68,.96))
    # uppers either side of the window
    uppers(n,0,1.40,3); uppers(e,0,2.32,4)
    n.box(2.33,2.45,0,.33,1.45,2.45,M['front2'],0)
    # props
    kettle(n,.30,.30); jar(n,.52,.16,.045,.17,'c'); jar(n,.63,.16,.045,.13,'c'); boards(n,1.12); bowl(n,2.48,.36,.9); plant(e,1.86,.2,.9,.06,.11,.24,'leaf',26,.018)
    e.lathe(1.72,.45,[(.0,0),(.045,.0),(.05,.10),(.047,.1),(.042,.008),(0,.008)],M['ceram2'],z=.9); e.lathe(.98,.08,[(.024,0),(.024,.11),(.01,.13),(.01,.15),(0,.15)],M['amber'],z=.9)
    n.lathe(1.66,.27,[(.0,0),(.09,0),(.1,.01),(.1,.11),(.104,.112),(.098,.112)],M['ceram2'],z=.945); n.lathe(1.66,.27,[(.1,.112),(.09,.125),(.02,.135),(.012,.15),(.018,.165),(0,.167)],M['ceram2'],z=.945); n.tube([(1.76,.27,1.03),(1.90,.27,1.05)],.008,M['wood'])
    socket(n,.95,1.17,.008); socket(e,2.1,1.17,.008)
    # alcove: fridge .12-.82, tall pantry in the 46 cm left, overhead store
    fridge(s,.10,.82); s.box(0,.10,0,.6,0,2.45,M['front2'],0); s.box(.82,.84,0,.62,0,2.45,M['front2'],0)
    s.box(.84,1.28,0,.58,.1,2.45,M['front2'],0); s.box(.84,1.28,.03,.53,0,.1,M['dkgrey'],0); door(s,.84,1.28,.1,1.30,'front2',handle='l'); door(s,.84,1.28,1.303,2.45,'front2',handle='')
    s.box(.10,.82,0,.58,1.90,2.45,M['front2'],0); door(s,.10,.46,1.9,2.45,'front2',handle=''); door(s,.46,.82,1.9,2.45,'front2',handle=''); s.box(0,1.28,0,.6,2.45,H,M['paint'],0)
    # skirting, runner, clock, switch
    w=F((0,0),(0,1),(1,0)); w.box(.64,3.38,0,.012,0,.08,M['frame'],.002); r=F(); r.box(.55,1.95,1.05,1.75,0,.008,M['fabric'],.003)
    for k in range(3): w.box(1.35+k*.52,1.75+k*.52,0,.022,1.35,1.90,M['metal'],.002); w.box(1.362+k*.52,1.738+k*.52,.022,.0225,1.362,1.888,M['paper'],0); w.lathe(1.55+k*.52,.0226,[(.07+.02*k,0),(.07+.02*k,.0008),(0,.0009)],M[('book','leaf2','ceram2')[k]],'d',1.62)
    spots([(.75,.95),(1.7,.95),(.75,2.0),(1.7,2.0),(.64,3.05)],8); F().light(1.3,1.45,H-.03,1.5,30,'#FFF6EC'); F().light(.64,3.0,H-.03,.8,8,'#FFF6EC'); F().light(2.6,4,H-.05,1.2,25,'#FFF6EC')
    bath(KW+T,2.65)
def aptB():
    K=1.92; R=K+2.80
    x0,x1,z0,z1=K+1.14,K+1.75,1.22,2.12
    wall(K,x0,-T,0); wall(x1,R+T,-T,0); wall(x0,x1,-T,0,0,z0); wall(x0,x1,-T,0,z1,H); wall(1.80,K,-T,3.12); wall(R,R+T,-T,3.62)
    wall(1.80,K+.002,3.0,3.12); wall(K+1.68,K+1.80,3.0,3.62); wall(K+1.68,R+T,3.5,3.62); wall(K,K+1.68,3.0,3.12,2.35,H)
    # corridor
    wall(-T,0,3.12,4.34); wall(-T,K,4.22,4.34); wall(1.80,K,4.22,4.84); wall(1.80,6.4,4.72,4.84); o=F().box(R+T,6.4,3.5,3.62,0,H,M['paint'],0); o.name='EXTW'; F().box(6.4,6.5,3.5,4.84,0,H,M['paint'],0).name='EXTW'
    F().box(0,R+T,2.9,4.72,-.05,-.0004,M['floor'],0); F().box(R+T,6.4,3.62,4.72,-.05,-.0004,M['floor'],0).name='EXT'; F().box(K,R,0,3.5,-.05,0,M['floor'],0)
    F().box(K,R,0,3.5,H,H+.05,M['ceil'],0).name='CEIL'; F().box(0,6.4,3.1,4.84,H+.001,H+.05,M['ceil'],0).name='CEIL'
    window(x0,x1,z0,z1)
    n=F((K,0)); w=F((K,0),(0,1),(1,0)); s=F((K,3.5),(1,0),(0,-1)); e=F((R,0),(0,1),(-1,0))
    skin('y',0,K,R,.9,1.45,'splash_xz',1,[(x0,x1,z0,1.45)]); skin('y',0,K+1.07,K+1.85,1.45,H,'splash_xz',1,[(x0,x1,1.45,z1)]); skin('x',K,0,3.0,.9,1.45,'splash_yz',1)
    n.box(0,.62,0,.6,.1,.86,M['front'],0); drawers(n,.62,1.07); hob(n,1.07,1.85); drawers(n,1.85,2.80,n=2); counter(n,0,2.8)
    doors(w,.62,1.62); dishwasher(w,1.66,2.26); washer(w,2.30,2.92); w.box(1.62,1.66,0,.6,.1,.86,M['front'],0); w.box(2.26,2.30,0,.6,.1,.86,M['front'],0); w.box(2.92,3.12,0,.62,0,.86,M['front'],0)
    counter(w,.62,3.12,(1.02,1.56,.13,.53)); ksink(w,1.02,1.56,(.68,.96))
    uppers(n,0,1.05,2); uppers(n,1.87,2.80,2); uppers(w,.35,3.0,5)
    kettle(n,.42,.30); boards(n,.85); bowl(n,2.2,.33,.9); jar(n,2.45,.15,.045,.19,'c'); jar(n,2.57,.15,.045,.15,'c'); jar(n,2.68,.15,.045,.12,'c')
    plant(w,2.75,.22,.9,.065,.12,.26,'leaf',26,.018,'ceram2'); w.lathe(.98,.08,[(.024,0),(.024,.11),(.01,.13),(.01,.15),(0,.15)],M['amber'],z=.9); w.box(1.95,2.27,.1,.33,.9,1.1,M['iron'],.02); w.box(1.99,2.23,.14,.2,1.095,1.102,M['black'],0); w.box(1.99,2.23,.23,.29,1.095,1.102,M['black'],0)
    n.lathe(1.31,.27,[(.0,0),(.09,0),(.1,.01),(.1,.11),(.104,.112),(.098,.112)],M['ceram'],z=.945); n.lathe(1.31,.27,[(.1,.112),(.09,.125),(.02,.135),(.012,.15),(.018,.165),(0,.167)],M['ceram'],z=.945); n.tube([(1.21,.27,1.03),(1.07,.27,1.05)],.008,M['wood'])
    socket(n,.72,1.17,.008); socket(w,1.85,1.17,.008)
    # dining 0.95 x 0.57 against the east wall, 4 chairs
    f=F(); tx0,tx1,ty0,ty1=K+1.80,R-.035,1.38,1.95
    f.box(tx0,tx1,ty0,ty1,.725,.75,M['woodx'],.004); f.box(tx0+.1,tx1-.1,ty0+.1,ty1-.1,.68,.725,M['wood'],.002)
    for a in (tx0+.08,tx1-.08):
        for b in (ty0+.07,ty1-.07): f.tube([(a,b,.72),(a,b,0)],.018,M['iron'])
    for cx in (tx0+.235,tx0+.70): chair(cx,1.20,0); chair(cx,2.13,180)
    c=(tx0+tx1)/2; f.lathe(c,1.665,[(.03,0),(.045,.03),(.04,.1),(.018,.15),(.022,.18),(.018,.18),(.014,.15)],M['ceram'],z=.75); f.leafy(c,1.665,.92,M['leaf2'],16,.24,.012,.6)
    for dx in (-.27,.27):
        for dy in (-.17,.17): f.lathe(c+dx,1.665+dy,[(.06,0),(.09,.006),(.10,.014),(.095,.014),(.06,.006),(0,.006)],M['ceram'],z=.75)
    # fluted walnut panel behind the table
    e.box(.85,2.45,0,.012,0,H,M['wood'],0)
    for i in range(40): e.box(.852+i*.04,.852+i*.04+.028,.012,.026,0,H,M['wood'],.003)
    pendant(c,1.665)
    fridge(s,2.06,2.76); s.box(1.80,2.06,0,.03,0,.1,M['front2'],0); s.box(1.80,2.8,0,.48,1.92,2.45,M['front2'],0); door(s,1.80,2.3,1.92,2.45,'front2',d=.48,handle=''); door(s,2.3,2.8,1.92,2.45,'front2',d=.48,handle=''); s.box(1.8,2.8,0,.48,2.45,H,M['paint'],0)
    s.box(1.80,2.04,0,.46,0,1.90,M['front2'],0); door(s,1.80,2.04,.1,1.9,'front2',d=.46,handle='r')
    F().box(K+.95,K+1.65,1.2,2.6,0,.008,M['fabric'],.003)
    spots([(K+1.0,.95),(K+1.9,.95),(K+1.0,2.1),(K+2.2,2.55)],8); F().light(K+1.45,1.5,H-.03,1.6,34,'#FFF6EC')
    # corridor double basin
    q=F((0,3.12),(0,1),(1,0)); skin('x',0,3.12,4.22,0,H,'dark',1); q=F((.008,3.12),(0,1),(1,0)); mt=M['metal']
    q.box(.03,1.07,0,.50,.42,.80,M['wood'],.001)
    for k in (0,1): q.box(.032+k*.52,.548+k*.52,.50,.52,.42,.80,M['woody'],.0015); q.box(.06+k*.52,.52+k*.52,.52,.532,.785,.797,mt,.002)
    q.box(0,1.10,0,.54,.80,.83,M['counter'],.002)
    for c in (.29,.81):
        q.loft([(c,.29,.17,.13,.83,3),(c,.29,.20,.15,.87,3),(c,.29,.205,.155,.94,3),(c,.29,.20,.15,.945,3),(c,.29,.193,.143,.94,3),(c,.29,.17,.12,.88,3),(c,.29,.02,.02,.858,2)],M['white'],(1,1),72)
        q.cyl(c,0,.026,0,.012,mt,'d',1.06); q.tube([(c,0,1.06),(c,.22,1.06),(c,.22,1.035)],.0115,mt,.02); q.cyl(c+.09,0,.022,0,.035,mt,'d',1.06); q.cyl(c,.29,.02,.858,.866,mt)
    q.box(.08,1.02,.015,.028,1.24,2.03,M['warm'],0); q.box(.06,1.04,.03,.05,1.22,2.05,mt,.004); q.box(.068,1.032,.05,.0515,1.228,2.042,M['mirror'],0); q.light(.55,.06,1.62,.6,6,'#FFE8CC',to=(.55,1,1.5))
    q.lathe(.55,.12,[(.03,0),(.03,.11),(.012,.125),(.012,.14),(0,.14)],M['amber'],z=.83); q.box(.1,.5,.06,.4,.0,.0001,M['front'],0)
    spots([(.6,3.67),(1.6,3.67),(2.9,3.95),(4.2,4.15)],7); F().light(1.2,3.67,H-.03,.8,12,'#FFF6EC'); F().light(3.4,4.0,H-.03,1.2,16,'#FFF6EC')
    bath(0,3.0)
def build(a):
    global APT
    APT=a; bpy.ops.wm.read_factory_settings(use_empty=True); setcol('main'); mats(a); (aptA if a=='A' else aptB)(); cheapen()
    sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.9,.88,.84,1); b.inputs[1].default_value=.5
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=6; c.transparent_max_bounces=8; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.5
    sc.render.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-.18; sc.view_settings.use_white_balance=True; sc.view_settings.white_balance_temperature=6000; sc.view_settings.white_balance_tint=10
    cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.sensor_width=36; return sc
CUT=1.42
def doll(on):
    """plan cut at 1.42 m: drop everything above the cut, flatten the rest to it"""
    if not on: return
    for o in list(bpy.data.objects):
        if o.name.startswith(('CEIL','EXT')): bpy.data.objects.remove(o); continue
        if o.type=='MESH': P=[v.co for v in o.data.vertices]
        elif o.type=='CURVE': P=[p.co for s in o.data.splines for p in s.points]
        else: continue
        if min(p[2] for p in P)>=CUT-.03: bpy.data.objects.remove(o); continue
        for p in P: p[2]=min(p[2],CUT); p[0]=min(p[0],4.84)
        if o.type=='MESH': o.data.update()
    cap=plain('cap','#4A4642',.8); g=plain('gr','#E6E0D5',.9)
    for m in [m for m in bpy.data.materials if m.name in('paint','sx','sy','bwx','bwy','dk')]:
        t=m.node_tree; o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); b=o.inputs[0].links[0].from_socket; q=N.__new__(N); q.m=m;q.t=t
        x=q.n('SeparateXYZ'); q.l(q.pos(),x.inputs[0]); f=q.math('GREATER_THAN',x.outputs[2],CUT-.0008); d=q.n('BsdfDiffuse'); d.inputs[0].default_value=srgb('#4A4642'); mx=q.n('MixShader'); q.l(f,mx.inputs[0]); q.l(b,mx.inputs[1]); q.l(d.outputs[0],mx.inputs[2]); q.l(mx.outputs[0],o.inputs[0])
    F().box(-30,35,-30,35,-.12,-.06,g,0)
    F().light(-3,8,9,4,900,'#FFF3E4',to=(2.4,2,0))
def cam(sc,p,t,lens,clip=.02):
    c=sc.camera; c.location=(p[0],-p[1],p[2]); d=Vector((t[0],-t[1],t[2]))-c.location; c.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; c.data.clip_start=clip
