import cv2,json,os
S=os.environ['SC']+'/d19/'; B='/home/user/b30-shorts/stick/hamni/bank/'
use={"boss-ask":"hb-aska-7","boss-yes":"hb-yesa-7","boss-shock":"hb-shocka-7","sum":"ha-suma-7","sip":"ha-sipb-11","tea":"ha-teab-11"}
for n,f in use.items(): cv2.imwrite(B+n+'.webp',cv2.imread(S+f'c/{f}.png',-1),[cv2.IMWRITE_WEBP_QUALITY,92])
im=cv2.imread(B+'boss-ask.webp',-1); import numpy as np
w=cv2.morphologyEx(((im[...,:3].min(2)>245)&(im[...,3]>250)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((25,25))); _,l,st,_=cv2.connectedComponentsWithStats(w); k=1+np.argmax(st[1:,4]); X,Y,WW,HH=st[k][:4]; print('paper',X,Y,WW,HH)
t=cv2.imread(S+'paper.png',-1); q=WW*.80/t.shape[1]; t=cv2.resize(t,None,fx=q,fy=q,interpolation=cv2.INTER_AREA); x0=X+(WW-t.shape[1])//2; y0=Y+int(HH*.05); a=t[...,3:]/255.; r=im[y0:y0+t.shape[0],x0:x0+t.shape[1],:3]; r[:]=(r*(1-a)+t[...,:3]*a).astype(np.uint8); cv2.imwrite(B+'boss-ask.webp',im,[cv2.IMWRITE_WEBP_QUALITY,92])
for n,f in {"office":"ho-rooma-7","office2":"ho-roomb-11"}.items(): cv2.imwrite(B+n+'.jpg',cv2.resize(cv2.imread(S+f+'-big.png'),(1296,2304),interpolation=cv2.INTER_AREA),[1,88])
M={
"boss-ask":{"mouth":[298,386,329,377.5,358,384.5],"chin":462,"neck":[328,478],"brows":[[277,229],[377,229]],"open":24,"drop":12,"skin":[329,430],"hands":[[324,760,190,130,0.5,0]]},
"boss-yes":{"mouth":[290,399,331,402.5,373,399],"chin":515,"neck":[330,532],"brows":[[268,236],[392,236]],"open":30,"drop":14,"wide":1.0,"skin":[331,460],"hands":[[168,680,95,95,1,-1]]},
"boss-shock":{"mouth":[300,389,326,386,353,386],"chin":490,"neck":[325,505],"brows":[[255,211],[395,211]],"open":0,"drop":0,"skin":[326,450]},
"sum":{"mouth":[305.5,476,345,467.5,383,472],"chin":530,"neck":[340,553],"eyes":[[247,339,314,333,365],[373,331,437,339,362]],"brows":[[280,302],[402,297]],"open":26,"drop":12,"skin":[340,505],"hands":[[152,545,85,125,1,1]]},
"sip":{"mouth":[318,440,335,440,350,440],"chin":505,"neck":[345,520],"brows":[[250,308],[360,300]],"open":0,"drop":0,"skin":[360,480]},
"tea":{"mouth":[280,445,325,446.5,375,438],"chin":522,"neck":[320,545],"eyes":[[228,341,296,340,365],[353,335,420,334,358]],"brows":[[262,314],[385,305]],"open":24,"drop":12,"wide":0.85,"skin":[325,480],"hands":[[250,800,130,100,0.8,0.5]]}}
for v in M.values(): v['ink']=1
for n in ("sum","sip","tea"):  # bits of wall left between the curls
    im=cv2.imread(B+n+'.webp',-1); q=im[:560].astype(int); b=((q[...,:3].min(2)>95)&(q[...,:3].max(2)-q[...,:3].min(2)<26)&(q[...,3]>0)).astype(np.uint8); b=cv2.dilate(b,np.ones((5,5),np.uint8)); im[:560][b>0]=0; print('hair',n,int(b.sum())); cv2.imwrite(B+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,92])
json.dump(M,open(B+'marks.json','w'),indent=0)
p='/home/user/b30-shorts/stick/hamni/h01.json'; d=json.load(open(p,encoding='utf-8'))
d["stage"]=[
{"at":"ask","bg":"office","blur":2.5,"cam":[540,900,1.0,1.07],"who":[{"p":"boss-ask","x":545,"y":2010,"z":1.72,"act":"proud","talk":1}]},
{"at":"sum","bg":"office2","blur":3,"cam":[540,900,1.0,1.06],"who":[{"p":"sum","x":545,"y":2060,"z":1.92,"act":"think","talk":1}]},
{"at":"yes","bg":"office","blur":3,"cam":[540,820,1.12,1.05],"shake":10,"who":[{"p":"boss-yes","x":540,"y":2080,"z":1.80,"act":"burst","talk":1}]},
{"at":"yes.end+0.18","bg":"office2","blur":3,"cam":[540,900,1.02,1.08],"who":[{"p":"sip","x":530,"y":1990,"z":1.80,"act":"sip"}]},
{"at":"pay","cap":1175,"bg":"office2","blur":3,"cam":[540,880,1.0,1.16],"who":[{"p":"tea","x":545,"y":1945,"z":1.72,"act":"sly","talk":1}]},
{"at":"pay.end+0.12","bg":"office","blur":3,"cam":[540,840,1.0,1.2],"shake":6,"who":[{"p":"boss-shock","x":540,"y":2060,"z":1.80,"act":"shock"}]}]
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
