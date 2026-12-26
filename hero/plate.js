// The name plate on the desk: node hero/plate.js bold.ttf name.png "وزير الكهرباء"
const { createCanvas, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"); GlobalFonts.registerFromPath(process.argv[2], "S");
const cv = createCanvas(1000, 240), x = cv.getContext("2d"); x.fillStyle = "#14101c"; x.fillRect(0, 0, 1000, 240); x.font = "128px S"; x.direction = "rtl"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillStyle = "#ffd36a"; x.fillText(process.argv[4], 500, 122); fs.writeFileSync(process.argv[3], cv.toBuffer("image/png"));
