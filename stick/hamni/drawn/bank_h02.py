import cv2,json,os
S=os.environ['SC']+'/d19/'; B='/home/user/b30-shorts/stick/hamni/bank/'
use={"clerk":"hc-deska-7","tray":"ha-traya-7"}
for n,f in use.items(): cv2.imwrite(B+n+'.webp',cv2.imread(S+f'c/{f}.png',-1),[cv2.IMWRITE_WEBP_QUALITY,92])
cv2.imwrite(B+'files.jpg',cv2.resize(cv2.imread(S+'hd-room-7-big.png'),(1296,2304),interpolation=cv2.INTER_AREA),[1,88])
M=json.load(open(B+'marks.json')); M.update({
"clerk":{"mouth":[282,383.5,302,382.5,322,383],"chin":431,"neck":[300,447],"eyes":[[223,263,272,262,270,13],[315,254,366,252,262,11]],"lid":[250,284],"brows":[[248,228],[340,217]],"open":22,"drop":11,"wide":1.7,"skin":[300,405],"hands":[]},
"tray":{"mouth":[294,433,325,427.5,350,432],"chin":497,"neck":[322,517],"eyes":[[236,321,298,320,339],[349,320,412,321,338]],"brows":[[270,288],[380,288]],"open":24,"drop":12,"wide":1.25,"skin":[325,465],"hands":[]}})
for v in M.values(): v['ink']=1
json.dump(M,open(B+'marks.json','w'),indent=0)
