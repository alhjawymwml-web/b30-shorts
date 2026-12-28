// the contact card on Hamni's phone (film 3): node phone.js OUT.png
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas'); const fs = require('fs');
GlobalFonts.registerFromPath(process.env.FONT, 'F'); const W = 600, H = 1320, c = createCanvas(W, H), x = c.getContext('2d'); x.textAlign = 'center'; x.textBaseline = 'middle'; x.direction = 'rtl';
x.fillStyle = '#f4f6fa'; x.fillRect(0, 0, W, H); x.fillStyle = '#26345c'; x.beginPath(); x.arc(310, 235, 100, 0, 7); x.fill(); x.fillStyle = '#ffffff'; x.beginPath(); x.arc(310, 203, 37, 0, 7); x.fill(); x.beginPath(); x.ellipse(310, 303, 68, 52, 0, Math.PI, 0); x.fill();
x.fillStyle = '#c8281e'; x.font = '800 150px F'; x.fillText('مغلق', 310, 440); x.fillStyle = '#1d1a17'; x.font = '800 84px F'; x.fillText('بعد', 320, 575); x.font = '800 98px F'; x.fillText('الانتخابات', 322, 690);
x.fillStyle = '#2fae5b'; x.beginPath(); x.arc(300, 1120, 86, 0, 7); x.fill(); x.save(); x.translate(300, 1120); x.rotate(-.75); x.strokeStyle = '#fff'; x.lineWidth = 22; x.lineCap = 'round'; x.beginPath(); x.arc(0, -34, 52, .25 * Math.PI, .75 * Math.PI); x.stroke(); x.restore();
fs.writeFileSync(process.argv[2], c.toBuffer('image/png'));
