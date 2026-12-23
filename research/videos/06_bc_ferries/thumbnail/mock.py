"""Thumbnail mock-ups from the real 1980 photo (Jimpilch, CC BY-SA 4.0). Crop, colour correction and text only; nothing in the scene is added or removed."""
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
import numpy as np
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; B='/usr/share/fonts/opentype/inter/Inter-Black.otf'
def base(top=52):
    im=Image.open('source_queen_of_coquitlam_1980_1280px.jpg').convert('RGB').crop((0,top,1270,top+714)).resize((1280,720),Image.LANCZOS)
    a=np.asarray(im).astype(float); a[...,0]*=1.20; a[...,1]*=0.985; a[...,2]*=0.955                       # take most of the blue-green film cast off
    a=np.clip(a,0,255)/255; a=np.clip((a-0.045)/0.90,0,1); a=a**1.06
    im=Image.fromarray((a*255).astype('uint8')); im=ImageEnhance.Color(im).enhance(1.22); return ImageEnhance.Contrast(im).enhance(1.10)
def text(im,xy,s,size,fill,anchor='la',font=F,stroke=9):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(font,size)
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((xy[0]+4,xy[1]+7),s,font=f,fill=(0,0,0,170),anchor=anchor,stroke_width=stroke,stroke_fill=(0,0,0,170)); sh=sh.filter(ImageFilter.GaussianBlur(7))
    im.paste(sh,(0,0),sh); ImageDraw.Draw(im).text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill='black')
def tag(im,xy,s,size=40):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(B,size); x0,y0,x1,y1=d.textbbox(xy,s,font=f,anchor='la'); d.rounded_rectangle((x0-16,y0-11,x1+16,y1+11),8,fill=(200,16,28)); d.text(xy,s,font=f,fill='white',anchor='la')
a=base(); text(a,(196,12),'STILL',150,'white'); text(a,(1266,12),'SAILING',150,(255,214,0),'ra'); a=a.convert('RGB'); tag(a,(224,200),'1980',54); a.save('mock_A_still_sailing.jpg',quality=93)
