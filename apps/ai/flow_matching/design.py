"""The retained model samples, Manim formula atlas and 1080p vector primitives."""
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi
import numpy as np
import cairo
import av
from script import APP, ASSETS, OUT, ROOT, CHAPTERS, FPS
from visual import (W,H,BG,PANEL,INK,MUTED,LINE,BLUE,JADE,RED,
    GOLD,PURPLE,GRID,AXIS,Canvas,grid,position,clamp,ease,CX,CY,UNIT,BLUE_ID,GREEN_ID,PATH,
    X0,X1,V,FIELDS,DIGITS,MARKS,canvas,central,interp,timeline,image,stack,project)
SEVEN=[7,17,27]
COL=[BLUE,JADE,RED]
SWITCH=np.load(ASSETS/"switch.npy")
MAT=FIELDS["field"]
Q=FIELDS["grid"]
TS=FIELDS["t"]
PATH2=FIELDS["path2"]
TAU=2*pi
T=central


def header(g,chapter,title,note=None):
    g.line([(72,46),(72,96)],BLUE,9)
    g.text(98,72,chapter[1:],43,BLUE,"num")
    g.text(188,72,title,53,INK,limit=1140)
    if note:
        g.text(1852,72,note,34,MUTED,anchor="r",limit=498)


def box(g,x,y,w,h):
    g.box(x,y,w,h,PANEL,LINE,20,2)


@lru_cache(32)
def tex(key):
    return cairo.ImageSurface.create_from_png(str(ASSETS/"math"/(key+".png")))


def eq(g,key,x,y,width,opacity=1):
    s=tex(key)
    scale=width/s.get_width()
    g.c.save()
    g.c.translate(x-width/2,y-scale*s.get_height()/2)
    g.c.scale(scale,scale)
    g.c.set_source_surface(s)
    g.c.get_source().set_filter(cairo.FILTER_BEST)
    g.c.paint_with_alpha(opacity)
    g.c.restore()


def picture(g,k,r,x,y,size,edge=None,pixels=False):
    image(g,DIGITS[int(np.clip(k,0,50)),r],x,y,size,pixels)
    g.box(x-size/2-2,y-size/2-2,size+4,size+4,None,edge or LINE,4,4 if edge else 2)


def pulse(g,x,y,r,c,a=1):
    for w,f in [(1.95,.08),(1.35,.2),(1,.95)]:
        g.dot(x,y,w*r,c,a*f)


def clockbar(g,t,y=847,name="时间",a=239,b=1808):
    g.text(75,y,name,36,INK)
    g.line([(a,y),(b,y)],AXIS,5)
    g.line([(a,y),(a+(b-a)*t,y)],RED,6)
    for j,z in enumerate(MARKS):
        x=a+(b-a)*z
        g.dot(x,y,8,RED if t+.0001>=z else MUTED)
        T(g,x,y+48,f"{z:g}",34,INK,face="num")
    pulse(g,a+(b-a)*t,y,13,RED)


def draw_path(g,seq,t,cx,cy,s,col=RED,marker=BLUE,dots=True):
    n=len(seq)-1
    j=min(n-1,int(n*t))
    current=interp(seq[j],seq[j+1],n*t-j)
    def loc(u):
        return (cx+s*u[0],cy-s*u[1])
    route=[loc(q) for q in seq[:j+1]]+[loc(current)]
    g.line(route,BG,12)
    g.line(route,col,6)
    if dots:
        for x,y in route[:-1]:
            g.dot(x,y,6,col)
    g.ring(*loc(current),marker,1.02)
    return current


def cloud(g,t,cx,cy,s,train=False,r=4.6,a=.77):
    g.cloud(position(train,t),cx,cy,s,r,a)


def open_frame(k):
    global _video,_reader,_cursor,_last
    if k==0 or "_cursor" not in globals() or _cursor>k:
        _video=av.open(str(OUT/"media/manim/videos/cover/1080p30/Opening.mp4"))
        _reader=_video.decode(video=0)
        _cursor=-1
    while _cursor<k:
        _last=next(_reader).to_ndarray(format="bgra").copy()
        _cursor+=1
    return cairo.ImageSurface.create_for_data(_last,cairo.FORMAT_RGB24,W,H)


def pair_arrow(g,x,y,dx,dy,col,w=6):
    if dx*dx+dy*dy>2:
        g.arrow((x,y),(x+dx,y+dy),col,w,18)
    g.dot(x,y,7,col)


def split_cards(g,labels):
    for j,x in enumerate((489,1431)):
        box(g,x-419,148,838,625)
        T(g,x,206,labels[j],43,(BLUE,JADE)[j])


def mix_time(i,p,spans):
    a,b=spans[i]
    return interp(a,b,ease(p*1.08))
