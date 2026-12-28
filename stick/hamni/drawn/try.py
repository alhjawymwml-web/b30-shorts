import os,sys,cv2,numpy as np,json,subprocess
sys.path.insert(0,'/home/user/b30-shorts/stick/hamni'); from felt import *; from multiprocessing import Pool
S=os.environ['SC']; T=json.load(open(S+'/h1p/t.json')); P=None
MA={"mouth":[294,554,321,551,349.5,555.5],"chin":612.5,"neck":[318,634],"eyes":[[243.6,450.2,300,449.6,466.4],[346.5,450.2,404.4,453.2,467]],"brows":[[270,416],[373.5,414.5]],"open":24,"drop":12,"skin":[318,590]}
MB={"mouth":[294,560,319.5,556.4,345,561.5],"chin":615.5,"neck":[318,636],"eyes":[[241.5,455,295.5,454.4,473.6],[345,455,402,455.6,473.6]],"brows":[[270,420.5],[372,419]],"open":24,"drop":12,"skin":[318,598]}
def frame(i):
    global P
    if P is None: P=(Puppet(S+'/hr/c-teab-11.png',MA,1.8),Puppet(S+'/hr/c-handb-11.png',MB,2.1),stage(S+'/hr/hr-room-7-big.png',blur=1.5,x=.35,zoom=1.08),stage(S+'/hr/hr-room-7-big.png',blur=3,x=.7,zoom=1.35))
    t=i/24+2.58; q=int(t*12)/12; m=T['mouth'][min(len(T['mouth'])-1,int(t*24))]; e=np.mean(T['mouth'][max(0,int(q*24)-5):int(q*24)+1]); v=q-2.58
    b=1.0 if 1.3<v<1.42 or 3.0<v<3.12 else .5 if 1.42<=v<1.5 or 3.12<=v<3.2 else 0; k=dict(talk=min(.9,m),tilt=.05*np.sin(q*2.1)+.03*(e-.3),nod=4*e,sway=.010*np.sin(q*1.7),squash=.005*np.sin(q*3.1),brow=-5*(e>.45),blink=b,shadow=.22)
    if i<58: z=1.80+.0012*i; return P[0].put(P[2].copy(),540,1990,z,base=(318,1095),hands=[[230,850,120,95,0,4*np.sin(q*2.4),.03*np.sin(q*2.4)]],**k)
    z=2.12+.0012*(i-58); w=abs(np.sin(q*4)); return P[1].put(P[3].copy(),540,2130,z,base=(318,1085),hands=[[205,860,75,85,0,-9*w,.05*w],[560,880,95,95,0,-9*w,-.05*w]],**k)
def one(i): cv2.imwrite(f'{S}/hr/f/{i:05d}.jpg',frame(i).clip(0,255).astype(np.uint8),[1,94])
if __name__=='__main__':
    os.makedirs(S+'/hr/f',exist_ok=True); L=[int(a) for a in sys.argv[1].split(',')] if len(sys.argv)>1 else range(110)
    Pool(4).map(one,L,2)
    if len(sys.argv)<2: subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',S+'/hr/f/%05d.jpg','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',S+'/hr/two.mp4'])
