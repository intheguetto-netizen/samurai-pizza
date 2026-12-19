import numpy as np,json,colorsys
from PIL import Image
import os
OUT=os.environ.get('ARTE_SALIDA','img/')
a=np.load(os.environ.get('ARTE_NPY','bodies.npy')).astype(np.float32)  # RGBA keyed
H,W=a.shape[:2];yy,xx=np.mgrid[0:H,0:W]
r,g,b=a[...,0],a[...,1],a[...,2];mx=np.maximum(np.maximum(r,g),b);mn=np.minimum(np.minimum(r,g),b)
sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1),0);val=mx/255
hue=np.zeros_like(r);d=np.maximum(mx-mn,1e-3)
hue=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
skinc=(hue>=5)&(hue<=32)&(sat>.33)&(sat<.72)&(val>.5)&(val<.98)
beltc=(g>r*1.12)&(g>b*1.12)&(g>55)
from scipy import ndimage as nd
beltc=beltc|(nd.binary_dilation(beltc,iterations=2)&(g>r)&(g>b))
A=a[...,3].copy()
box=lambda x0,y0,x1,y1:(xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)
# borrar armas y cuellos
A[box(0,0,860,515)]=0;A[box(205,505,325,582)]=0
A[box(880,820,1045,1100)]=0;A[box(1040,932,1090,1000)]=0
for x0 in (430,1230,1840):A[box(x0,0,x0+130,568)&skinc]=0
skinbox=box(430,500,560,640)|box(250,620,340,720)|box(560,770,660,870)|box(1230,500,1360,640)|box(1480,420,1590,540)|box(1060,790,1140,870)|box(1840,500,1970,640)|box(1750,730,1840,810)|box(2060,660,2140,740)
skin=skinc&skinbox&(A>0);belt=beltc&(A>0)
Lsk=val[skin];sref=np.percentile(Lsk,85);Lb=val[belt];bref=np.percentile(Lb,90)
print('skin px',skin.sum(),'belt px',belt.sum(),sref,bref)
meta={}
a[...,1]=np.where(beltc,a[...,1],np.minimum(g,np.maximum(r,b)+12))
poses=[('body_counter',0,860,850),('body_front',860,1700,H),('body_oven',1700,W,H)]
for nm,x0,x1,ymax in poses:
    m=(A>20)&box(x0,0,x1,ymax);lab,n=nd.label(m);ar=nd.sum(m,lab,range(1,n+1));keep=[i+1 for i,v in enumerate(ar) if v>2500];m=np.isin(lab,keep)
    ys,xs=np.where(m);ya,yb,xa,xb=ys.min()-4,min(ymax,ys.max()+4),xs.min()-4,xs.max()+4
    sl=(slice(ya,yb),slice(xa,xb))
    base=np.dstack([a[...,:3],A])[sl].copy();base[...,3]*=m[sl]
    def layer(mask,ref):
        L=np.clip(val/ref,0,1.15)*255/1.15
        o=np.zeros(base.shape,np.float32);o[...,0]=o[...,1]=o[...,2]=L[sl];o[...,3]=np.where(mask[sl],base[...,3],0);return o
    sk=layer(skin,sref);bl=layer(belt,bref)
    sc=420/(yb-ya) if nm!='body_counter' else 420/(H-ya)  # misma escala para todos
    sc=0.5
    def sv(arr,n):
        im=Image.fromarray(np.clip(arr,0,255).astype(np.uint8),'RGBA');im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS);im.save(OUT+n+'.webp','WEBP',quality=84,method=6);return im.size
    meta[nm]={'size':sv(base,nm),'skin':sv(sk,nm+'_sk'),'belt':sv(bl,nm+'_bl'),'x0':int(xa),'y0':int(ya),'sc':sc}
    print(nm,meta[nm])
json.dump(meta,open('bodymeta.json','w'))
