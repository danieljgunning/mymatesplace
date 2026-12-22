"""Site photos, cropped from the Instagram originals so the whole subject shows, with the same gentle grade as before."""
import sys,numpy as np
from PIL import Image,ImageEnhance
D='.'   # run from the project folder: python reference/make-photos.py
def bal(im,r=1,g=1,b=1,sat=1):
    a=np.asarray(im).astype(float)*np.array([r,g,b]);return ImageEnhance.Color(Image.fromarray(a.clip(0,255).astype('uint8'))).enhance(sat)
def grade(im,moves):
    a=np.array(im.convert('HSV')).astype(float);h=a[...,0]*360/255;s=a[...,1].copy();hh=h.copy()
    for lo,hi,shift,mul in moves:
        c=(lo+hi)/2;w=(hi-lo)/2;d=np.abs((h-c+180)%360-180);m=np.clip((w+12-d)/12,0,1);hh+=shift*m;s*=1-(1-mul)*m
    a[...,0]=(hh%360)*255/360;a[...,1]=np.clip(s,0,255);return Image.fromarray(a.round().astype('uint8'),'HSV').convert('RGB')
def go(f,box,name,w,b={},moves=[]):
    a=bal(Image.open('reference/photos-original/'+f).convert('RGB').crop(box),**b)
    if a.width>w:a=a.resize((w,round(a.height*w/a.width)),Image.LANCZOS)
    if moves:a=grade(a,moves)
    a.save(f'{D}/assets/img/{name}.jpg',quality=86,optimize=True,progressive=True);print(name,a.size);return a
P=[go('store.jpg',(1000,20,2480,1500),'store',1100,dict(sat=.92),[(300,350,8,.5),(170,190,12,.7)]),
 go('luke-kombi.jpg',(0,615,2298,1908),'luke-kombi',1400,dict(r=1.07,g=.965,b=.955,sat=.82),[(80,166,0,.55),(178,190,8,.92)]),
 go('luke-counter.jpg',(150,250,3995,4095),'luke-counter',1100,dict(sat=.95),[(44,80,-8,.62)]),
 go('foamie.jpg',(0,325,640,965),'foamie',640),
 go('toastie.jpg',(0,0,1440,1440),'toastie',800),
 go('flat-white.jpg',(140,140,1440,1440),'flat-white',800,dict(sat=.9))]
# Old phone number on the van door (0432 510 553): blended into the paint, since the site gives the current one
def hide(p,x0,x1,ty,by,slope):
    a=np.array(Image.open(p).convert('RGB')).astype(float);src=a.copy();xs=range(x0,x1)
    T=[round(ty+slope*(x-x0)) for x in xs];B=[round(by+slope*(x-x0)) for x in xs]
    sm=lambda v:np.stack([np.median(np.lib.stride_tricks.sliding_window_view(np.pad(v[:,c],10,'edge'),21),axis=1) for c in range(3)],1)
    t=sm(np.array([src[y,x] for x,y in zip(xs,T)]));b=sm(np.array([src[y:y+2,x].mean(0) for x,y in zip(xs,B)]));r=np.random.default_rng(1)
    for i,x in enumerate(xs):
        n=B[i]-T[i]
        for k in range(1,n):a[T[i]+k,x]=t[i]*(1-k/n)+b[i]*k/n+r.normal(0,1.2)
    Image.fromarray(a.clip(0,255).astype('uint8')).save(p,quality=88,optimize=True,progressive=True)
hide(D+'/assets/img/luke-kombi.jpg',787,897,543,562,-.058)
