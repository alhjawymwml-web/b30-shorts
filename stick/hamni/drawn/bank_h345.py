import cv2,json,os,numpy as np
S=os.environ['SC']+'/'; B='/home/user/b30-shorts/stick/hamni/bank/'; C=lambda f:cv2.imread(S+f,-1)
def put(n,i): cv2.imwrite(B+n+'.webp',i,[cv2.IMWRITE_WEBP_QUALITY,92])
use={"clerk-shock":"d21/c/hc-shocka-7","clerk-tea":"d21/c/hc-teaa-7","falafel":"d21/c/ha-falafela-7","seller":"d21/c/hs-offera-7","sister":"d21/c/hy-prouda-7","sister-shock":"d21/c/hy-shocka-7","type":"d20/c/ha-typea-7","show":"d21/c/ha-showa-7","cand":"d20/c/hp-aska-7","cand-shock":"d20/c/hp-shocka-7"}
P={k:C(v+'.png') for k,v in use.items()}
i=P['show']; u=i.shape[1]/640; w=((i[...,:3].min(2)>243)&(i[...,3]>250)).astype(np.uint8); w[:, int(260*u):]=0; w=cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((9,9))); _,l,st,_=cv2.connectedComponentsWithStats(w); m=(l==1+np.argmax(st[1:,4])).astype(np.uint8); hull=cv2.convexHull(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0][0]); q=cv2.approxPolyDP(hull,60,True).reshape(-1,2); print('screen',(q/u).round(0).tolist())
r=cv2.boxPoints(cv2.minAreaRect(hull)); r=r[np.argsort(r[:,1])]; t=r[:2][np.argsort(r[:2,0])]; b=r[2:][np.argsort(r[2:,0])]; card=cv2.imread(S+'d21/phone.png'); H,W=card.shape[:2]; M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),np.float32([t[0],t[1],b[1],b[0]])); z=cv2.warpPerspective(card,M,(i.shape[1],i.shape[0]),flags=cv2.INTER_AREA); a=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype(np.float32),(0,0),.8)[...,None]; i[...,:3]=(i[...,:3]*(1-a)+z*a).astype(np.uint8)
for k,v in P.items(): put(k,v)
for n,f in {"sick":"d21/hx-sicka-7","fridge":"d21/hz-fridgea-7","shop":"d21/hs-shopa-7","home":"d21/hy-rooma-7","street":"d20/hs-streeta-7"}.items():
    g=cv2.resize(C(f+'-big.png')[...,:3],(1512,2688),interpolation=cv2.INTER_AREA)
    if n=="shop":  # a scribble in the corner that nobody asked for
        k=np.zeros(g.shape[:2],np.uint8); k[2540:2680,1380:1505]=255; d=((g.max(2)<150)&(k>0)).astype(np.uint8)*255; g=cv2.inpaint(g,cv2.dilate(d,np.ones((15,15))),9,cv2.INPAINT_TELEA)
    cv2.imwrite(B+n+'.jpg',g,[1,88])
K=json.load(open(B+'marks.json')); K.update({
"falafel":{"mouth":[290,460.5,327.5,455.5,358.7,455.5],"chin":525,"neck":[325,545],"eyes":[[232,341,294,334,353],[353,334.5,415.5,335.5,350]],"brows":[[262,302],[382,302]],"open":24,"drop":12,"skin":[325,492],"hands":[[325,780,190,150,.6,0]]},
"type":{"mouth":[294.5,484.7,327.5,482,365,479],"chin":544,"neck":[322,565],"eyes":[[239,373,290,371.5,386],[350,367.5,407,364.5,380.5]],"brows":[[260,345],[380,336]],"open":24,"drop":12,"skin":[325,515],"hands":[[320,860,120,90,.8,.5]]},
"show":{"mouth":[300,509,340,506,380,507.7],"chin":587,"neck":[332,610],"eyes":[[240,379,306,373,393],[369,372,436,379.5,392]],"brows":[[265,345],[410,345]],"open":26,"drop":12,"skin":[340,545],"hands":[[150,560,120,200,.6,.6]]},
"clerk-tea":{"mouth":[294.5,492.5,335,484.5,378,489.5],"chin":573,"neck":[330,595],"eyes":[[234,327,297,327,339.5,20],[366,324.5,434,325.5,336.5,20]],"lid":[265,352],"brows":[[270,285],[400,283]],"open":26,"drop":12,"wide":1.1,"skin":[335,528],"hands":[[280,820,110,130,1,-1]]},
"clerk-shock":{"mouth":[299,449,330,449,360,449],"chin":507,"neck":[328,522],"brows":[[258,245],[398,240]],"open":0,"drop":0,"skin":[328,480]},
"seller":{"mouth":[270,385,310,396.5,350,382.5],"chin":467,"neck":[305,480],"eyes":[[231,292,278,292,302.5,14],[334.5,290,381,291,299,18]],"lid":[255,268],"brows":[[255,250],[350,247]],"open":24,"drop":12,"skin":[310,425],"hands":[[575,500,60,130,1,-1]]},
"sister":{"mouth":[301,513,335,507,370,514.5],"chin":587,"neck":[335,605],"eyes":[[221,372,295.5,379,396,30],[372.5,372,448,370,394.5,28]],"lid":[262,415],"brows":[[262,305],[400,300]],"open":24,"drop":12,"skin":[335,552],"hands":[]},
"sister-shock":{"mouth":[302,522,327,520,352,522],"chin":593,"neck":[325,612],"brows":[[270,338],[385,335]],"open":0,"drop":0,"skin":[327,565]},
"cand":{"mouth":[272.5,404,325,425.5,375,404],"chin":517,"neck":[325,540],"eyes":[[241,305,296,307,310.5,18],[354.5,306,409,302.5,310,17]],"lid":[325,275],"brows":[[260,258],[372,255]],"open":22,"drop":10,"wide":.95,"skin":[300,436],"hands":[[360,880,130,110,1,-1]]},
"cand-shock":{"mouth":[272,380,322,385,372,380],"chin":487,"neck":[325,500],"brows":[[260,225],[380,215]],"open":0,"drop":0,"skin":[325,350]}})
for v in K.values(): v['ink']=1
for n in ('seller','sister','cand'): K[n]['teeth']=0  # their teeth are drawn
json.dump(K,open(B+'marks.json','w'),indent=0)
