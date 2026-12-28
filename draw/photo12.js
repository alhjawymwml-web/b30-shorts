// The bad traffic-camera photo of f12: the drawing lost his moustache, so it is painted here, one side up and one side down. node photo12.js IN.png OUT.png
const {createCanvas,loadImage}=require('@napi-rs/canvas'),fs=require('fs');(async()=>{const i=await loadImage(process.argv[2]),c=createCanvas(i.width,i.height),x=c.getContext('2d');x.drawImage(i,0,0);x.translate(300,500);x.scale(2,2);
x.beginPath();x.moveTo(299,352);x.bezierCurveTo(330,344,362,356,392,340);x.bezierCurveTo(408,331,416,318,424,300);x.bezierCurveTo(436,330,426,366,392,382);x.bezierCurveTo(358,396,322,388,299,378);x.bezierCurveTo(272,396,244,402,216,414);x.bezierCurveTo(200,422,190,436,184,452);x.bezierCurveTo(170,420,182,386,214,370);x.bezierCurveTo(244,356,270,358,299,352);x.closePath();
const g=x.createLinearGradient(0,340,0,410);g.addColorStop(0,'#9b9c9d');g.addColorStop(1,'#77797b');x.fillStyle=g;x.fill();x.lineWidth=5;x.lineJoin='round';x.strokeStyle='#080808';x.stroke();
// nose again on top
const n=createCanvas(i.width,i.height),y=n.getContext('2d');y.beginPath();y.ellipse(300+299*2,500+320*2,48*2,41*2,0,0,7);y.clip();y.drawImage(i,0,0);x.setTransform(1,0,0,1,0,0);x.drawImage(n,0,0);
fs.writeFileSync(process.argv[3],c.toBuffer('image/png'))})();
