const { createCanvas, GlobalFonts } = require('@napi-rs/canvas'); const fs = require('fs');
GlobalFonts.registerFromPath(process.env.FONT, 'F'); const c = createCanvas(460, 300), x = c.getContext('2d'); x.textAlign = 'center'; x.textBaseline = 'middle'; x.direction = 'rtl';
x.fillStyle = '#1d1a17'; x.font = '800 62px F'; x.fillText('الراتب', 230, 62); x.fillStyle = '#c8281e'; x.font = '800 104px F'; x.fillText('200 ألف', 230, 176); x.strokeStyle = '#c8281e'; x.lineWidth = 8; x.lineCap = 'round'; x.beginPath(); x.moveTo(60, 246); x.quadraticCurveTo(230, 262, 400, 240); x.stroke();
fs.writeFileSync(process.argv[2], c.toBuffer('image/png'));
