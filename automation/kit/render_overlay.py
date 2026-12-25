#!/usr/bin/env python3
"""Crea 3 PNG trasparenti 1080x1920: testo1.png, testo2.png, logo.png. Uso: render_overlay.py "Testo 1" "Testo 2" outdir"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
t1,t2,out=sys.argv[1],sys.argv[2],sys.argv[3]; os.makedirs(out,exist_ok=True)
here=os.path.dirname(os.path.abspath(__file__))
font=lambda s: ImageFont.truetype(os.path.join(here,'fonts','Poppins-Bold.ttf'),s)
def text(t,name,y):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    size=92
    while d.textlength(t,font=font(size))>980: size-=4
    f=font(size); w=d.textlength(t,font=f); x=(1080-w)/2
    d.text((x+4,y+6),t,font=f,fill=(0,0,0,170),stroke_width=10,stroke_fill=(0,0,0,170))
    d.text((x,y),t,font=f,fill=(255,255,255,255),stroke_width=8,stroke_fill=(13,76,134,255))
    im.save(os.path.join(out,name))
text(t1,'testo1.png',1430); text(t2,'testo2.png',1430)
# pannello blu finale (come i primi reel): sale dal basso, mai sul muso di Leo
def panel(name):
    H=900; W=1080; sc=2
    im=Image.new('RGBA',(W*sc,H*sc),(0,0,0,0))
    top=(29,109,229); bot=(12,75,136)
    g=Image.new('RGBA',(W*sc,H*sc))
    gd=ImageDraw.Draw(g)
    for y in range(H*sc):
        k=y/(H*sc); gd.line([(0,y),(W*sc,y)],fill=tuple(int(top[c]+(bot[c]-top[c])*k) for c in range(3))+(255,))
    mask=Image.new('L',(W*sc,H*sc),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,W*sc,H*sc+200*sc],radius=70*sc,fill=255)
    im.paste(g,(0,0),mask); im=im.resize((W,H),Image.LANCZOS); d=ImageDraw.Draw(im)
    wm=Image.open(os.path.join(here,'wordmark.png')); ww=600; wm=wm.resize((ww,int(ww*wm.height/wm.width)),Image.LANCZOS)
    im.paste(wm,((W-ww)//2,60),wm)
    def center(t,size,y):
        f=font(size); w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=(255,255,255,255))
    center('Riparazioni smartphone, tablet,',44,230); center('PC e console',44,288)
    center('Corso di Porta Nuova 34 \u00b7 Milano',40,380)
    pw,ph=500,125; x0=(W-pw)//2; y0=470
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([x0,y0+10,x0+pw,y0+ph+10],radius=62,fill=(0,0,0,70)); im=Image.alpha_composite(im,sh)
    d=ImageDraw.Draw(im); d.rounded_rectangle([x0,y0,x0+pw,y0+ph],radius=62,fill=(255,122,122,255))
    f=font(56); w=d.textlength('clickfix.store',font=f); d.text(((W-w)/2,y0+(ph-70)/2-2),'clickfix.store',font=f,fill=(255,255,255,255))
    im.save(os.path.join(out,name))
panel('panel.png')
wm=Image.open(os.path.join(here,'wordmark.png')); wm=wm.resize((300,int(300*wm.height/wm.width)))
im=Image.new('RGBA',(1080,1920),(0,0,0,0)); im.paste(wm,(1080-300-50,1920-wm.height-150),wm); im.save(os.path.join(out,'logo.png'))
