# Procedural "film bokeh" backgrounds as stand-ins until real photos arrive
import random, sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
PAL = {
 "amber": ((40,22,12), [(255,170,70),(255,120,40),(255,210,140),(200,80,30)]),
 "red":   ((35,10,8),  [(230,70,40),(255,140,60),(180,30,20),(255,200,120)]),
 "blue":  ((10,14,30), [(70,110,200),(255,190,110),(40,60,140),(150,180,255)]),
 "gold":  ((30,22,10), [(240,200,110),(255,230,170),(200,140,50),(255,170,80)]),
}
def make(name, pal, seed, w=1080, h=1920):
    random.seed(seed); base, cols = PAL[pal]
    im = Image.new("RGB",(w,h),base); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(140):
        r = random.randint(20,170); x=random.randint(-100,w+100); y=random.randint(-100,h+100)
        c = random.choice(cols); a=random.randint(40,170)
        d.ellipse([x-r,y-r,x+r,y+r], fill=c+(a,))
    im = im.filter(ImageFilter.GaussianBlur(38))
    # motion streak
    arr = np.asarray(im).astype(np.float32)
    k=60; acc=np.zeros_like(arr)
    for i in range(k): acc += np.roll(arr, i*3-k*3//2, axis=1)
    arr = acc/k
    arr += np.random.default_rng(seed).normal(0,9,arr.shape)  # film grain
    # vignette
    yy,xx=np.mgrid[0:h,0:w]; v=1-0.55*(((xx-w/2)/(w/1.2))**2+((yy-h/2)/(h/1.2))**2)
    arr*=v[...,None]
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(f"bg/{name}.jpg", quality=92)
for i,(n,p) in enumerate([("b1","amber"),("b2","red"),("b3","gold"),("b4","blue"),("b5","amber"),("b6","red"),("b7","gold"),("b8","blue")]):
    make(n,p,i+7)
