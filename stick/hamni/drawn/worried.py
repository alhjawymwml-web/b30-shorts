"""The candidate's shocked mouth: his open smile read as joy (a viewer, 31-12). A tall round mouth instead."""
import sys
from PIL import Image, ImageDraw
src, out = sys.argv[1:3]
im = Image.open(src).convert("RGBA"); S = 4; x0, y0, x1, y1 = 460, 614, 714, 860
c = im.crop((x0, y0, x1, y1)).resize(((x1-x0)*S, (y1-y0)*S), Image.LANCZOS); d = ImageDraw.Draw(c)
skin = c.getpixel((500, 580))
d.polygon([(190, 262), (800, 258), (830, 330), (822, 430), (770, 520), (690, 575), (330, 575), (215, 520), (150, 430), (140, 330)], fill=skin)
d.rounded_rectangle((180, 200, 815, 268), 30, fill=(4, 4, 6, 255))
m = Image.new("L", c.size, 0); ImageDraw.Draw(m).ellipse((375, 285, 625, 590), fill=255)
q = Image.new("RGBA", c.size, (70, 14, 20, 255)); e = ImageDraw.Draw(q)
e.ellipse((400, 480, 600, 700), fill=(236, 118, 118, 255)); e.rectangle((370, 280, 630, 338), fill=(255, 255, 255, 255))
c.paste(q, (0, 0), m); d = ImageDraw.Draw(c); d.ellipse((375, 285, 625, 590), outline=(6, 4, 6, 255), width=13)
im.paste(c.resize((x1-x0, y1-y0), Image.LANCZOS), (x0, y0)); im.save(out, quality=95)
