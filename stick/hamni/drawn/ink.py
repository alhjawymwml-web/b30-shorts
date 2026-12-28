# cut a drawing on plain ground out along its ink line: ink.py OUTDIR IN.png[:x,y;x,y seeds in 640 px] ...
import cv2,numpy as np,sys,os
cv2.setNumThreads(2)
def cut(a,seeds):
    h,w=a.shape[:2]; k=w/640; m=np.zeros((h+2,w+2),np.uint8); g=a.copy(); wall=np.median(a[:250,:250].reshape(-1,3),0)
    for s in [(2,2),(w-3,2),(2,h//5),(w-3,h//5),(2,h//3),(w//2,2)]+[(int(x*k),int(y*k)) for x,y in seeds]:
        if m[s[1]+1,s[0]+1]==0 and np.abs(a[s[1],s[0]].astype(int)-wall).sum()<110: cv2.floodFill(g,m,s,0,(3,3,3),(3,3,3),4|cv2.FLOODFILL_MASK_ONLY|(255<<8))
    bg=cv2.morphologyEx(m[1:-1,1:-1],cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); f=a.astype(int); d=np.abs(f-wall).sum(2); sat=f.max(2)-f.min(2)
    top=int(h*.26); n,l,st,_=cv2.connectedComponentsWithStats(((d<75)&(sat<22)&(bg==0)).astype(np.uint8)[:top])  # bits of wall between the curls
    for i in range(1,n):
        x,y,ww,hh,ar=st[i]
        if ar>80 and ar<w*h*.006:
            q=cv2.dilate((l==i).astype(np.uint8),np.ones((13,13))); ring=(q>0)&(l!=i)
            if (f[:top].sum(2)[ring]<200).mean()>.35: bg[:top][cv2.dilate((l==i).astype(np.uint8),np.ones((5,5)))>0]=255
    n,l,st,_=cv2.connectedComponentsWithStats(255-bg); keep=np.isin(l,[i for i in range(1,n) if st[i,4]>w*h*.02]).astype(np.uint8)*255
    al=cv2.GaussianBlur(cv2.erode(keep,np.ones((3,3),np.uint8)),(0,0),1.1); return cv2.resize(np.dstack([a,al]),(1152,2048),interpolation=cv2.INTER_AREA)
for q in sys.argv[2:]:
    f,_,s=q.partition(':'); o=cut(cv2.imread(f),[tuple(map(float,p.split(','))) for p in s.split(';') if p]); n=os.path.basename(f).replace('-big.png',''); cv2.imwrite(f'{sys.argv[1]}/{n}.png',o); print(n,round((o[...,3]>128).mean(),2),flush=True)
