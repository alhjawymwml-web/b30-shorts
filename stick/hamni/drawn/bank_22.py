# pictures of draw-22 into the bank, after bank_h345.py: SC=... python3 bank_22.py   (needs words.js first)
import cv2,json,os,numpy as np
S=os.environ['SC']+'/d22/'; B='/home/user/b30-shorts/stick/hamni/bank/'
def words(i,f,x,y,w,ang,page=0):  # printed ON the paper: multiplied, so stain and shade stay
    u=i.shape[1]/640; t=cv2.imread(S+f+'.png',-1).astype(np.float32); H,W=t.shape[:2]; M=cv2.getRotationMatrix2D((W/2,H/2),ang,w*u/W); M[:,2]+=[x*u-W/2,y*u-H/2]
    t[...,:3]*=t[...,3:]/255; t=cv2.warpAffine(t,M,(i.shape[1],i.shape[0]),flags=cv2.INTER_AREA); a=t[...,3:]/255; ink=t[...,:3]/np.maximum(a,1e-3); b=i[...,:3].astype(np.float32)
    bright=(b[...,2:3]>-1) if not page else ~((b[...,2:3]>222)&(b[...,:1]<205)&(b[...,1:2]<228)); z=np.zeros(b.shape[:2],np.uint8)
    if page: cv2.fillPoly(z,[(np.array([[322,700],[462,813],[321,990],[202,803]])*u).astype(int)],1); bright=bright&(z[...,None]>0)
    a=a*cv2.GaussianBlur(bright.astype(np.float32),(0,0),1.2)[...,None]; i[...,:3]=(b*(1-a)+b*ink/255*a).clip(0,255).astype(np.uint8); return i
P={"pot":"ha-pota-7","samoon":"ha-samoonc-23","cand-card":"hp-carda-7"}
for k,f in P.items():
    i=cv2.imread(S+'c/'+f+'.png',-1)
    if k=='cand-card': words(i,'w-card',333,767,146,0)
    if k=='samoon': words(i,'w-page',322,846,190,45,1)
    cv2.imwrite(B+k+'.webp',i,[cv2.IMWRITE_WEBP_QUALITY,92])
for n,f in {"carry":"hz-carryc-23","book":"hm-bookb-11"}.items(): cv2.imwrite(B+n+'.jpg',cv2.resize(cv2.imread(S+f+'-big.png'),(1512,2688),interpolation=cv2.INTER_AREA),[1,88])
K=json.load(open(B+'marks.json')); K.update({
"pot":{"mouth":[299.5,439,327,437,356.5,438],"chin":504,"neck":[322,524],"eyes":[[238.5,325,297,324,340],[352.5,325,412,324.5,339.5]],"brows":[[266,291],[381,290]],"open":24,"drop":12,"wide":1.25,"skin":[325,475],"hands":[],"ink":1},
"samoon":{"mouth":[279.5,461,326,456,360.5,458],"chin":539,"neck":[322,560],"eyes":[[228,340.5,287,337.5,352],[350,336,411,337,349]],"brows":[[255,303],[382,299]],"open":24,"drop":12,"skin":[325,500],"hands":[],"ink":1},
"cand-card":{"mouth":[277.5,426,329,449.3,384,426],"chin":548,"neck":[329,572],"eyes":[[242.5,317.5,297,318.5,322,19],[357,317.5,416.5,311,319.5,18]],"lid":[327,285],"brows":[[262,275],[386,273]],"open":22,"drop":10,"wide":.95,"skin":[300,460],"hands":[],"ink":1,"teeth":0}})
json.dump(K,open(B+'marks.json','w'),indent=0)
