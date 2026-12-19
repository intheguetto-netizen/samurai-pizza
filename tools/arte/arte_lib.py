"""Recorte de sprites sobre fondo magenta #FF00FF (chroma key + limpieza de bordes).
Uso típico: ver ejemplo_recorte.py
"""
import numpy as np, json, sys
from PIL import Image
from scipy import ndimage as nd
import os
# Carpeta con las imágenes originales de Nano Banana y carpeta de salida (img/ del juego)
SRC=os.environ.get('ARTE_ENTRADA','entrada/')
OUT=os.environ.get('ARTE_SALIDA','img/')
info={}
def load(f): return np.asarray(Image.open(SRC+f).convert('RGB')).astype(np.float32)
def key(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    m=np.minimum(r,b)-g  # magentaness
    alpha=np.clip((200-m)/(200-110),0,1)
    # also require r,b high for background
    bgish=(r>150)&(b>150)
    alpha=np.where(bgish,alpha,1.0)
    M=np.array([255,0,255],np.float32)
    A=alpha[...,None]
    F=np.where(A>0.02,(a-(1-A)*M)/np.maximum(A,0.02),0)
    F=np.clip(F,0,255)
    return np.dstack([F,alpha*255]).astype(np.uint8)
def comps(rgba,dil,minarea):
    mask=rgba[...,3]>128
    d=nd.binary_dilation(mask,iterations=dil) if dil else mask
    lab,n=nd.label(d)
    out=[]
    for i,sl in enumerate(nd.find_objects(lab)):
        area=(mask[sl]&(lab[sl]==i+1)).sum()
        if area<minarea: continue
        out.append((sl,i+1))
    return out,lab,mask
def order(cs,rowtol):
    cs=sorted(cs,key=lambda c:(c[0][0].start+c[0][0].stop)/2)
    rows=[];
    for c in cs:
        cy=(c[0][0].start+c[0][0].stop)/2
        if rows and abs(cy-rows[-1][0])<rowtol: rows[-1][1].append(c)
        else: rows.append([cy,[c]])
    res=[]
    for _,r in rows: res+=sorted(r,key=lambda c:c[0][1].start)
    return res
def save(arr,name,maxw=None,maxh=None,q=82):
    im=Image.fromarray(arr)
    w,h=im.size;s=1
    if maxw: s=min(s,maxw/w)
    if maxh: s=min(s,maxh/h)
    if s<1: im=im.resize((max(1,round(w*s)),max(1,round(h*s))),Image.LANCZOS)
    im.save(OUT+name+'.webp','WEBP',quality=q,method=6)
    return im.size
info={}
def sprites(f,names,dil,minarea,rowtol,maxw=None,maxh=None,pad=6):
    a=load(f);rgba=key(a);cs,lab,mask=comps(rgba,dil,minarea);cs=order(cs,rowtol)
    print(f,len(cs),'components; expected',len(names))
    for (sl,i),nm in zip(cs,names):
        y0=max(0,sl[0].start-pad);y1=min(a.shape[0],sl[0].stop+pad);x0=max(0,sl[1].start-pad);x1=min(a.shape[1],sl[1].stop+pad)
        crop=rgba[y0:y1,x0:x1].copy()
        own=(lab[y0:y1,x0:x1]==i)
        crop[...,3]=np.where(own,crop[...,3],0)
        info[nm]=save(crop,nm,maxw,maxh)
def rect(f,names,minarea,rowtol,maxw,inset=6):
    a=load(f);r,g,b=a[...,0],a[...,1],a[...,2]
    mask=~((r>200)&(b>200)&(g<80))
    mask=nd.binary_opening(mask,iterations=3)
    lab,n=nd.label(mask);cs=[]
    for i,sl in enumerate(nd.find_objects(lab)):
        if (sl[0].stop-sl[0].start)*(sl[1].stop-sl[1].start)>minarea: cs.append((sl,i+1))
    cs=order(cs,rowtol);print(f,len(cs),'rects')
    for (sl,i),nm in zip(cs,names):
        crop=a[sl[0].start+inset:sl[0].stop-inset,sl[1].start+inset:sl[1].stop-inset].astype(np.uint8)
        info[nm]=save(crop,nm,maxw,None,80)
def regions(f,spec,maxh,pad=6):
    a=load(f);rgba=key(a);mask=rgba[...,3]>40
    lab,n=nd.label(nd.binary_dilation(mask,iterations=2))
    cents=nd.center_of_mass(mask,lab,range(1,n+1));areas=nd.sum(mask,lab,range(1,n+1))
    for nm,x0,x1 in spec:
        ids=[i+1 for i,(c,ar) in enumerate(zip(cents,areas)) if ar>40 and x0<=c[1]<x1]
        own=np.isin(lab,ids)&mask
        ys,xs=np.where(own)
        y0,y1,xa,xb=max(0,ys.min()-pad),ys.max()+pad,max(0,xs.min()-pad),xs.max()+pad
        crop=rgba[y0:y1,xa:xb].copy();crop[...,3]=np.where(np.isin(lab[y0:y1,xa:xb],ids),crop[...,3],0)
        info[nm]=save(crop,nm,None,maxh)
    print(f,'regions ok')
