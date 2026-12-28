import os,sys,cv2,numpy as np
from PIL import Image
S=os.environ['SC']+'/hr/'
for n in ('teab-11','handb-11','handa-7'):
    im=cv2.resize(np.array(Image.open(S+f'cut-{n}.png').convert('RGBA')),(1152,2048),interpolation=cv2.INTER_AREA); src=cv2.resize(np.array(Image.open(S+f'hr-{n}-big.png').convert('RGB')),(1152,2048),interpolation=cv2.INTER_AREA)
    m=(im[...,3]>120).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(25,25))); k,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    m=cv2.dilate(m,cv2.getStructuringElement(2,(11,11)))&(im[...,3]>90); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(31,31)))
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m=cv2.drawContours(np.zeros_like(m),[max(c,key=cv2.contourArea)],-1,1,-1)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(13,13))); m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),3.5)>.52).astype(np.uint8); m[1990:]=0; a=np.where(cv2.erode(m,np.ones((9,9)))>0,255,im[...,3]*m).astype(np.uint8); a=cv2.GaussianBlur(a,(3,3),0); inside=cv2.erode(m,np.ones((9,9)))>0; rgb=np.where(inside[...,None],src,im[...,:3]); Image.fromarray(np.dstack([rgb,a])).save(S+f'c-{n}.png')
W=Image.new('RGB',(1500,890))
for k,n in enumerate(('teab-11','handa-7','handb-11')):
    i=Image.open(S+f'c-{n}.png'); i.thumbnail((500,890)); b=Image.new('RGBA',i.size,(60,150,230,255)); b.alpha_composite(i); W.paste(b.convert('RGB'),(k*500,0))
W.save(S+'cuts2.jpg',quality=90)
F=Image.new('RGB',(1600,800))
for k,n in enumerate(('teab-11','handb-11')):
    i=Image.open(S+f'hr-{n}-big.png').convert('RGB').resize((640,1138)).crop((200,360,440,640) if 0 else (210,380,450,620)).resize((800,800)); F.paste(i,(k*800,0))
F.save(S+'faces.jpg',quality=92)
