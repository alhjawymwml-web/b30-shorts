import cv2,json,os,numpy as np
S=os.environ['SC']+'/'; B='/home/user/b30-shorts/stick/hamni/bank/'
for k,v in {"eye":"eye","hammer":"hammer","friend":"proud","friend-shock":"shockb","seller-shock":"sb"}.items(): cv2.imwrite(B+k+'.webp',cv2.imread(S+'d31fl/'+v+'.png',-1),[cv2.IMWRITE_WEBP_QUALITY,92])
for n,f in {"nails":"d31big/hx-nailc-23-big","pocket":"d31big/hx-pocketa-7-big","thieves":"d31big/hx-thievesb-11-big","bare":"d31big/hs-bareb-11-big",**{f"form{i}":f"form/form{i}" for i in range(5)}}.items(): cv2.imwrite(B+n+'.jpg',cv2.resize(cv2.imread(S+f+'.png'),(1512,2688),interpolation=cv2.INTER_AREA),[1,88])
K=json.load(open(B+'marks.json')); K.update({
"eye":{"mouth":[305,441.7,333,438.7,360,440.7],"chin":509,"neck":[333,527],"eyes":[[240,322,297,317,334],[359,319,420,316,336]],"brows":[[268,293],[390,287]],"open":24,"drop":12,"skin":[333,467],"hands":[]},
"hammer":{"mouth":[289.3,397.7,320,395.7,348,396.3],"chin":462,"neck":[321,482],"eyes":[[233,295,291,290.5,311.7],[345.5,290.5,403,291.5,312]],"brows":[[265,270],[370,267]],"open":24,"drop":12,"skin":[320,420],"hands":[[260,560,130,190,.7,-.5]]},
"friend":{"mouth":[276.7,291.7,315,295.7,351.7,290],"chin":387,"neck":[315,402],"eyes":[[257,213,295.5,217,220.5,12],[336.5,217.5,373,215,221.5,12.5]],"lid":[315,166],"brows":[[277,183],[357,183]],"open":22,"drop":10,"wide":.95,"skin":[315,302],"hands":[[320,600,120,100,.8,.4]]},
"friend-shock":{"mouth":[290,384,311.7,378,334,382.7],"chin":448,"neck":[316,462],"brows":[[243,250],[343,237]],"open":0,"drop":0,"skin":[312,390]},
"seller-shock":{"mouth":[289,465,321,466,353,465],"chin":541,"neck":[320,556],"brows":[[270,287],[372,287]],"open":0,"drop":0,"skin":[320,500]}})
for n in ("eye","hammer","friend","friend-shock","seller-shock"): K[n]["ink"]=1
json.dump(K,open(B+'marks.json','w'),indent=0)
C=lambda *a:list(a); W=lambda p,x,y,z,act,talk=0:{"p":p,"x":x,"y":y,"z":z,"act":act,**({"talk":1} if talk else {})}
Q=lambda at,bg,blur,cam,*who,**k:{"at":at,"bg":bg,"blur":blur,"cam":cam,"who":list(who),**k}
T={"h06":[Q("fix","form0",0,C(540,930,1.3,1.22)),Q("fix+0.55","office2",3,C(540,900,1.0,1.05),W("clerk-tea",545,1960,1.73,"calm",1)),Q("here","office",3,C(540,820,1.05,1.12),W("hammer",545,1960,1.73,"calm",1),cap=1650),Q("yes","office2",3,C(540,820,1.1,1.16),W("clerk",545,1960,1.73,"calm",1)),
 Q("yes.end+0.05","form0",0,C(540,900,1.0,1.02)),Q("yes.end+0.17","form1",0,C(540,640,1.06,1.03),shake=16),Q("yes.end+0.52","form2",0,C(540,640,1.07,1.04),shake=18),Q("yes.end+0.87","form3",0,C(540,660,1.1,1.06),shake=24),
 Q("what","nails",0,C(560,700,1.0,1.1),shake=8),Q("firm","office",3,C(540,820,1.1,1.18),W("hammer",545,1960,1.73,"proud",1),cap=1650),Q("firm.end+0.12","form4",0,C(540,900,1.0,1.06),ask=1)],
"h07":[Q("sure","pocket",0,C(540,735,2.3,2.15)),Q("sure+0.75","street",3,C(540,860,1.0,1.06),W("friend",545,1970,1.75,"proud",1)),Q("which","street",4,C(540,760,1.12,1.17),W("tea",560,2040,1.8,"calm",1),cap=1175),Q("this","street",3,C(560,900,1.12,1.25),W("friend",545,1970,1.75,"burst",1)),
 Q("this.end+0.12","pocket",0,C(540,800,1.5,1.35),cap=1600),Q("hole-0.12","pocket",0,C(545,1440,1.75,2.0),cap=1600),Q("hole.end+0.2","street",3,C(540,820,1.0,1.1),W("friend-shock",545,1970,1.75,"shock"),shake=6),Q("hole.end+0.95","street",3,C(540,820,1.12,1.3),W("friend-shock",545,1970,1.75,"shock"),ask=1)],
"h08":[Q("eye","eye0",0,C(560,1000,1.12,1.16)),Q("eye+0.45","eye1",0,C(560,1000,1.16,1.2)),Q("eye+0.95","shop",2,C(540,860,1.0,1.06),W("seller",560,2010,1.75,"proud",1)),Q("ok","shop",3,C(540,820,1.05,1.1),W("eye",545,1960,1.73,"calm",1),cap=1650),Q("ok.end+0.3","thieves",0,C(330,900,1.75,1.62),cap=1600),Q("ok.end+1.15","thieves",0,C(600,900,1.0,1.12),cap=1600),
 Q("where-0.12","bare",2,C(540,860,1.0,1.1),W("seller-shock",545,1990,1.75,"shock"),shake=12),Q("saw","bare",3,C(540,800,1.08,1.2),W("eye",545,1960,1.73,"proud",1),cap=1650),Q("saw.end+0.2","bare",2,C(540,820,1.05,1.22),W("seller-shock",545,1990,1.75,"shock"),shake=6,ask=1)]}
A={"h06":{"what":(.3,None),"firm":(1.4,None)},"h07":{"sure":(.3,[["cheer",0.0,.5]]),"which":(.25,None),"this":(1.0,[["thud","w1",.6],["cheer","e+0.1",.6]]),"hole":(2.5,[["pop","e+0.05",.6],["boing","e+0.25",.6],["wah","e+0.9",.5]])},"h08":{"eye":(.4,[["pop",0.0,.5],["pop",.45,.4]]),"ok":(2.6,[["thud","e+1.2",.5],["thud","e+1.6",.5],["thud","e+2.0",.5]]),"where":(.25,None),"saw":(1.9,[["wah","e+0.3",.5]])}}
H='/home/user/b30-shorts/stick/hamni/'
for k,s in T.items():
    d=json.load(open(H+k+'.json',encoding='utf-8')); d["stage"]=s
    for l in d["lines"]:
        if l["scene"] in A[k]: l["after"],f=A[k][l["scene"]]; l.update({"fx":f} if f else {})
    if k=="h06": d["title"]="بدّلت اسم القناة رسمياً 😂 #حمني #العراق #تحشيش #معاملة #ضحك #shorts"
    json.dump(d,open(H+k+'.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
