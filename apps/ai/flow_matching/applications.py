"""Closing shot. Compare three generated sevens and the real MNIST sample distribution."""
from design import *
from images import triplet
from PIL import Image

DATA=np.load(ASSETS/"sevens.npz")
REAL=DATA["xy"]
PATHS=DATA["paths"]
PIXELS=DATA["pixels"]
EXAMPLES=(19,26,2,44,4,3)
# Reverse the first PCA axis so the three highlighted samples retain their order.
OFFSET=np.array([969.,502.])
SCALE=np.array([-29.,-29.])
ANCHORS=np.array([[316.,467.],[1470.,252.],[1586.,665.]])


@lru_cache(1)
def scatter():
    g=canvas()
    grid(g,969,502,78,5,4)
    for radius,op in ((4.45,.07),(2.73,.45)):
        g.color("7CBFE6",op)
        for x,y in OFFSET+SCALE*REAL:
            g.c.arc(x,y,radius,0,TAU)
            g.c.fill()
    return g.s


def background(g,alpha=1):
    g.c.save()
    g.c.rectangle(487,145,919,691)
    g.c.clip()
    g.c.set_source_surface(scatter())
    g.c.paint_with_alpha(alpha)
    g.c.restore()


def distribution(g,i,p):
    header(g,"E12","从初始分布到目标分布","MNIST    /    二维投影")
    pull=ease(p*1.85) if i==1 else 1.
    k=round(50*ease(1.22*p)) if i==2 else 50
    background(g,pull)
    for r,color in enumerate(COL):
        current=OFFSET+SCALE*PATHS[k,r]
        x,y=ANCHORS[r]
        if i==2:
            route=OFFSET+SCALE*PATHS[:k+1,r]
            if k:
                g.line(route,BG,10)
                g.line(route,color,5)
        g.line([(x,y),current],color,3,.76*pull,True)
        g.ring(*current,color,pull)
    for r,color in enumerate(COL):
        x,y=ANCHORS[r]
        x=interp(377+583*r,x,pull)
        y=interp(455,y,pull)
        w=interp(398,204,pull)
        picture(g,k,SEVEN[r],x,y,w,color)
        T(g,x,y+w*.5+49,"生成样本 "+"ABC"[r],34,color,a=pull)
    T(g,960,882,"浅蓝点为 6,265 张真实手写 7    ·    彩色圆环为模型采样",39,INK,a=pull)
    T(g,960,941,"把 784 维图像投影到同一个平面，仅作展示",32,MUTED,a=pull)


def training_examples(g,i,p):
    header(g,"E12","怎样准备目标分布的样本？","MNIST    /    真实手写样本")
    background(g)
    for j,idx in enumerate(EXAMPLES):
        point=OFFSET+SCALE*REAL[idx]
        x=304 if j<3 else 1616
        y=259+222*(j%3)
        strength=ease((i-3+p)*4-j*.53)
        if i==6:
            focus=min(5,int(p*6))==j
            if focus:g.box(x-114,y-105,228,210,None,GOLD,13,4)
        g.line([point,(x,y)],JADE,2,.58*strength,True)
        g.ring(*point,JADE,.72*strength)
        image(g,PIXELS[idx].reshape(28,28)/127.5-1,x,y,183,alpha=strength)
        g.box(x-92,y-92,184,184,None,JADE,4,3,strength)
    T(g,960,869,"本例的配对要求噪声与目标样本维度相同",42,INK)
    T(g,960,931,"噪声和图像各有 784 个分量",36,GOLD)


def features(g,p):
    header(g,"E12","样本也可以用语音或视频特征表示","原理示意")
    for j,(x,caption) in enumerate(((377,"图像"),(960,"语音特征"),(1543,"视频特征"))):
        box(g,x-238,211,476,492)
        T(g,x,787,caption,44,COL[j])
        if j==0:
            picture(g,50,SEVEN[0],x,455,301,BLUE)
        elif j==1:
            for k in range(35):
                u=x+(k-17)*10
                amp=9+112*abs(sin(k*.66+3*p)*cos(k*.24+4*p))*sin(pi*k/34)
                g.line([(u,455-amp),(u,455+amp)],JADE,6)
        else:
            for k in range(3):
                yy=455+(k-1)*43
                xx=x+(k-1)*44
                g.box(xx-122,yy-81,244,162,PANEL,RED,11,4)
            g.line([(xx-25,yy-34),(xx+32,yy),(xx-25,yy+34),(xx-25,yy-34)],RED,7)
    T(g,960,912,"选好数据表示，学习对应的速度场",38,MUTED)


@lru_cache(1)
def triple_strip():
    # The project's original Bilibili 20-frame sprite. Keep its native order and 20 fps.
    return cairo.ImageSurface.create_from_png(str(ASSETS/"triple.png"))


def ending(g,i,p):
    is_call=i==9 and (ASSETS/"triple.png").is_file()
    t=p*3.3 if is_call else 0
    u=ease(t/.55)
    T(g,960,135,"感谢观看！",78,INK)
    for j in range(3):
        x=960+(j-1)*interp(568,358,u)
        picture(g,50,SEVEN[j],x,interp(530,343,u),interp(397,203,u),COL[j])
    if not is_call:
        T(g,960,872,"Flow Matching",54,BLUE)
        return
    # The animation starts only after the thanks have been spoken.
    k=max(0,min(19,int((t-2.15)*20)))
    w=1086
    s=w/720
    g.box(368,506,1184,376,"F4F8FF",r=33,a=u)
    g.c.save()
    g.c.translate((W-w)/2,511)
    g.c.scale(s,s)
    g.c.rectangle(0,0,720,240)
    g.c.clip()
    g.c.set_source_surface(triple_strip(),0,-240*k)
    g.c.paint_with_alpha(u)
    g.c.restore()
    if .72<t<2.15:
        for x in (960,1322):
            g.color("00AEEC")
            g.c.arc(x,692,98,-pi/2,TAU*clamp((t-.72)/1.43)-pi/2)
            g.c.set_line_width(7)
            g.c.stroke()
    T(g,960,932,"一键三连",45,"59C9FF",a=u)


def animate(g,name,i,p):
    if i==0:
        header(g,"E12","一个点，一张图","同一个 7    /    模型轨迹回放")
        for j,x in enumerate((377,960,1543)):
            k=50 if j!=1 else round(50*(1-ease(p/.19)) if p<.19 else 50*ease((p-.19)/.74))
            picture(g,k,SEVEN[j],x,455,398,COL[j] if j==1 else None)
        T(g,960,808,"从一份噪声出发，走出一种笔迹",44,JADE)
    elif i<=2:distribution(g,i,p)
    elif i<=6:training_examples(g,i,p)
    elif i==7:features(g,p)
    else:ending(g,i,p)
