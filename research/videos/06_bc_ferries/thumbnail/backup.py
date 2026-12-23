"""Backup thumbnail from a photo with strong provenance (Ryan Sharpe, 30 Dec 2018, CC BY-SA 4.0). Crop, colour and text only."""
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; B='/usr/share/fonts/opentype/inter/Inter-Black.otf'
def text(im,xy,s,size,fill,anchor='la',stroke=9):
    f=ImageFont.truetype(F,size); sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((xy[0]+4,xy[1]+7),s,font=f,fill=(0,0,0,170),anchor=anchor,stroke_width=stroke,stroke_fill=(0,0,0,170)); sh=sh.filter(ImageFilter.GaussianBlur(7)); im.paste(sh,(0,0),sh); ImageDraw.Draw(im).text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill='black')
def tag(im,xy,s,size):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(B,size); x0,y0,x1,y1=d.textbbox(xy,s,font=f); d.rounded_rectangle((x0-16,y0-11,x1+16,y1+11),8,fill=(200,16,28)); d.text(xy,s,font=f,fill='white')
E=lambda im,c=1.15,k=1.12: ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(c)).enhance(k)
def fit(im,box,w,h): return im.crop(box).resize((w,h),Image.LANCZOS)
now=Image.open('source_qnw_2018_1280px.jpg').convert('RGB')
# single ship
b=E(now.crop((0,32,1280,752))); text(b,(640,40),'BUILT IN 1964',150,(255,214,0),'ma'); b.save('backup_built_in_1964.jpg',quality=93)
