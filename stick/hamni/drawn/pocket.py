"""The friend of Hamni 7 with a whole stadium in his chest pocket (friend-lit.webp): "the match is in the pocket" seen from outside, so that everybody knows the pocket again when the camera goes into it. Drawn by our own code over friend.webp; coordinates in its 1152x2048. python3 pocket.py"""
import cv2, numpy as np, os, subprocess, tempfile
B = "/home/user/b30-shorts/stick/hamni/bank/"
JS = r"""const {createCanvas,loadImage}=require('@napi-rs/canvas'),fs=require('fs');(async()=>{const c=createCanvas(1152,2048),x=c.getContext('2d');x.drawImage(await loadImage(process.argv[1]),0,0);x.lineJoin=x.lineCap='round';
const P=(p,f,w=0,s='#0b0d12')=>{x.beginPath();p.forEach(([a,b],i)=>i?x.lineTo(a,b):x.moveTo(a,b));x.closePath();if(f){x.fillStyle=f;x.fill()}if(w){x.lineWidth=w;x.strokeStyle=s;x.stroke()}},L=(p,w,s='#0b0d12')=>{x.beginPath();p.forEach(([a,b],i)=>i?x.lineTo(a,b):x.moveTo(a,b));x.lineWidth=w;x.strokeStyle=s;x.stroke()};
const J='#2a384d',D='#202b3d';
P([[742,1006],[912,1006],[908,1210],[834,1252],[754,1218]],J);L([[660,1026],[740,1010],[908,1000]],6);          // the closed flap goes away
P([[728,1040],[915,1034],[905,1062],[744,1066]],'#10151f');                                                       // the opening, dark inside
const G=(X,Y,r)=>{const g=x.createRadialGradient(X,Y,4,X,Y,r);g.addColorStop(0,'rgba(255,240,150,.95)');g.addColorStop(.35,'rgba(255,225,110,.42)');g.addColorStop(1,'rgba(255,220,90,0)');x.fillStyle=g;x.fillRect(X-r,Y-r,2*r,2*r)};
x.globalCompositeOperation='source-atop';G(772,868,150);G(884,852,150);G(828,1010,170);x.globalCompositeOperation='source-over';
P([[738,1052],[790,1012],[872,1008],[910,1046],[900,1070],[746,1074]],'#58b83a',5);L([[770,1050],[806,1024],[858,1022],[886,1046]],4,'#eaffdf');L([[830,1022],[828,1056]],4,'#eaffdf');  // the pitch
const T=(X,Y,b,a)=>{L([[X-15,b],[X-6,Y+22]],11);L([[X+15,b],[X+6,Y+22]],11);L([[X-15,b],[X-6,Y+22]],5,'#d8dbe2');L([[X+15,b],[X+6,Y+22]],5,'#d8dbe2');for(const k of [.3,.62]){const w=15-9*k,y=b-(b-Y-22)*k;L([[X-w,y],[X+w,y-9]],4)}x.save();x.translate(X,Y);x.rotate(a);x.fillStyle='#0b0d12';x.fillRect(-37,-29,74,58);x.fillStyle='#e9d48a';x.fillRect(-32,-24,64,48);for(let i=0;i<3;i++)for(let j=0;j<2;j++){x.fillStyle='#fffbd0';x.beginPath();x.arc(-20+i*20,-11+j*22,8.5,0,7);x.fill()}x.restore();x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(X,Y,2,X,Y,70);g.addColorStop(0,'rgba(255,240,160,.12)');g.addColorStop(1,'rgba(255,230,120,0)');x.fillStyle=g;x.fillRect(X-70,Y-70,140,140);x.restore()};
T(772,880,1040,-.12);T(884,866,1036,.12);
x.fillStyle='#fff';x.strokeStyle='#0b0d12';x.lineWidth=5;x.beginPath();x.arc(829,1002,21,0,7);x.fill();x.stroke();P([[829,993],[838,1000],[834,1011],[824,1011],[820,1000]],'#0b0d12');  // the ball
P([[742,1068],[912,1062],[904,1206],[834,1250],[756,1216]],J);P([[880,1064],[912,1062],[904,1206],[872,1226]],D);L([[742,1068],[912,1062],[904,1206],[834,1250],[756,1216],[742,1068]],7);L([[748,1086],[906,1080]],3);L([[758,1090],[770,1206],[834,1236],[892,1200],[896,1086]],2.5);
const z=x.createLinearGradient(0,1060,0,1140);z.addColorStop(0,'rgba(255,225,120,.38)');z.addColorStop(1,'rgba(255,225,120,0)');P([[746,1072],[908,1066],[904,1150],[752,1150]],z);
fs.writeFileSync(process.argv[2],c.toBuffer('image/png'))})()"""
s = cv2.imread(B + "friend.webp", -1); a, b = tempfile.mktemp(suffix=".png"), tempfile.mktemp(suffix=".png"); cv2.imwrite(a, s); subprocess.run(["node", "-e", JS, a, b], check=True); o = cv2.imread(b, -1)
# the fingers that point at the pocket stay in front of it
h = cv2.cvtColor(s[..., :3], cv2.COLOR_BGR2HSV); skin = ((h[..., 0] < 22) & (h[..., 1] > 60) & (h[..., 2] > 170)).astype(np.uint8); z = np.zeros_like(skin); z[1070:1300, 600:775] = 1; skin = cv2.morphologyEx(skin & z, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); skin = cv2.dilate(skin, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) & z; m = cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 1)[..., None]
cv2.imwrite(B + "friend-lit.webp", (o * (1 - m) + s * m).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92]); print("POCKET_OK")
