"""Chapter 07. One location, then one scale for labels, contributions and prediction."""
from dataclasses import dataclass
from design import *
from simulation import density,velocity
from theory import shaded

# The order is green (towards −1), blue (towards +1).
TIME=.5
FOCUS=.1
ENDS=np.array([-1.,1.])
COLORS=(JADE,BLUE)
HEIGHTS=np.array([density(FOCUS,TIME,y) for y in ENDS])
PROB=HEIGHTS/HEIGHTS.sum()        # Equal priors cancel in the ratio.
LABELS=(ENDS-FOCUS)/(1-TIME)
PARTS=LABELS*PROB
NET=PARTS.sum()
assert abs(NET-velocity(FOCUS,TIME))<1.e-12
ORIGIN=960.
UNIT=337.
RAIL=708
DENSITY_BASE=393


def signed(v,n=3):
    return f"{v:+.{n}f}".replace("-","−")


@dataclass(frozen=True)
class Display:
    # Values are in velocity units. The displayed text never drives the geometry.
    arrows: tuple
    weighting: float
    cancellation: float
    prediction: bool


def state(i,p):
    if i<1:
        return Display((0.,0.),0.,0.,False)
    reveal=ease(1.5*p) if i==1 else 1.
    weighting=0. if i<11 else ease((p-.06)/.67) if i==11 else 1.
    cancellation=0. if i<14 else ease((p-.03)/.385) if i==14 else 1.
    values=LABELS*reveal*(1-weighting)+PARTS*weighting
    # Remove the same magnitude from both directions without moving the common tail.
    values=values+np.array([1.,-1.])*abs(PARTS[0])*cancellation
    return Display(tuple(values),weighting,cancellation,cancellation>=1.)


def scale_ticks(g,alpha=1):
    g.line([(142,RAIL),(1778,RAIL)],AXIS,4,alpha)
    for j in range(-4,5):
        u=ORIGIN+UNIT*j*.5
        g.line([(u,RAIL-12),(u,RAIL+12)],MUTED,3,alpha)
        if j%2==0:T(g,u,RAIL+54,("0" if j==0 else signed(j/2,0)),36,MUTED,face="num",a=alpha)


def vector(g,x,y,speed,col,scale=UNIT,opacity=1):
    if abs(speed*scale)>1:
        g.arrow((x,y),(x+speed*scale,y),col,13,37,opacity)


def cut_plot(g,i,p):
    """Both measured heights are read off the same abscissa and linear ordinate."""
    u=FOCUS
    base=DENSITY_BASE
    cx=ORIGIN-u*357
    xx=np.linspace(u-1.32,u+1.32,485)
    yy=[density(u,TIME,s) for s in ENDS]
    emphasis=0 if i<7 else ease(3*p) if i==7 else 1
    for j,col in enumerate(COLORS):
        shaded(g,cx+357*xx,density(xx,TIME,ENDS[j]),base,278,col,5,.2)
    g.line([(485,base),(1435,base)],MUTED,3)
    for j in (-1,-.5,.5,1):
        x=cx+357*j
        g.line([(x,base),(x,base+8)],MUTED,2.5)
        T(g,x,base+36,signed(j,1) if abs(j)<1 else signed(j,0),34,MUTED,face="num")
    g.line([(ORIGIN,151),(ORIGIN,base+8)],GOLD,4+emphasis*2)
    g.box(ORIGIN-101,115,202,52,BG,r=6)
    T(g,ORIGIN,142,f"x = {signed(u,2)}",36,GOLD)
    for j,col in enumerate(COLORS):
        y=base-278*yy[j]
        x=261 if j==0 else 1659
        edge=481 if not j else 1439
        if emphasis>0:
            g.line([(ORIGIN,y),(interp(ORIGIN,edge,emphasis),y)],col,3,.95,True)
            g.dot(edge,y,5,col,emphasis)
        pulse(g,ORIGIN,y,8,col)
        T(g,x,156,("终点  −1","终点  +1")[j],44,col)
        if i<8:
            T(g,x,270,"先验  50%",40,INK)
            T(g,x,360,"向左" if not j else "向右",36,col)
        else:
            T(g,x,235,f"高度  {HEIGHTS[j]:.4f}",36,INK)
            T(g,x,308,f"÷  总高度  {HEIGHTS.sum():.4f}",34,MUTED,a=1 if i>8 else ease(2.4*p-.55))
            if i>=9:
                active=i==10 and (p<.52)==(j==0)
                if active:g.box(x-188,356,376,82,PANEL,col,13,3)
                T(g,x,397,f"后验  {PROB[j]:.2%}",43,col,a=1 if i>9 else ease(2*p))
    g.dot(ORIGIN,base,7,GOLD)


def focus(g,i,p):
    d=state(i,p)
    phase=0 if i<7 else 1 if i<14 else 2
    titles=["两种可能的训练标签","按后验概率加权","抵消后，只预测一个速度"]
    header(g,"E07",f"第 {phase+1} 步    {titles[phase]}","t = 0.5    /    只输入位置和时间")
    cut_plot(g,i,p)
    box(g,74,477,1772,471)
    # Ruler position and scale are identical from the first label to the yellow result.
    scale_ticks(g)
    if not d.prediction:
        pair=i>=11
        T(g,960,527,"加权贡献" if pair else "两种训练标签，模型只预测一个速度",39,GOLD)
        for j,col in enumerate(COLORS):
            x=(507,1413)[j]
            active=(i==4+j) or (i==12 and (p<.49)==(not j))
            if active:g.box(x-390,565,780,84,"162D40",col,14,3)
            if i<3:
                line=("配到 −1   ·   向左","配到 +1   ·   向右")[j]
            elif i==3:
                line=("向左   ·   剩余时间 0.5","向右   ·   剩余时间 0.5")[j]
            elif not pair:
                line=f"({signed(ENDS[j],0)} − 0.1) ÷ 0.5 = {signed(LABELS[j],1)}"
            else:
                line=f"{PROB[j]:.2%} × ({signed(LABELS[j],1)}) ≈ {signed(PARTS[j])}"
            if pair and d.weighting<1:
                line=line.split(" ≈")[0]
            T(g,x,605,line,48,col,758)
            vector(g,ORIGIN,RAIL,d.arrows[j],col)
        g.dot(ORIGIN,RAIL,10,INK)
        notes=["固定时刻和位置，考察可能的配对终点",
               "两种配对，各有一个速度标签","每次配对只有一个标签，模型只输出一个速度",
               "剩余时间     1 − 0.5 = 0.5","向左走 1.1   /   速度为负","向右走 0.9   /   速度为正",
               "绿色的原始速度绝对值更大","两个终点的先验概率相同",
               "后验概率 = 该曲线的高度 ÷ 两条曲线的高度之和",
               "同一个位置，蓝色曲线更高","在这个位置，去 +1 的可能性更大",
               "箭头按各自的概率原地缩短，比例尺不变",
               "两项贡献都按未舍入的概率计算","加权后，向右的蓝色箭头更长",
               "两个方向各抵消约 0.883"]
        if i in (6,13):
            # On either side mark only the shorter length, so the excess is visible.
            shorter=min(abs(value) for value in d.arrows)
            for sign in ENDS:
                x=ORIGIN+sign*UNIT*shorter
                g.line([(x,RAIL-31),(x,RAIL+26)],INK,3,.7,True)
        T(g,960,851,notes[i],42,INK,1610)
    else:
        T(g,960,530,"模型应预测的唯一速度",43,INK)
        T(g,960,608,f"({signed(PARTS[0])}) + ({signed(PARTS[1])}) ≈ {signed(NET)}",50,GOLD)
        vector(g,ORIGIN,RAIL,NET,GOLD)
        pulse(g,ORIGIN,RAIL,8,GOLD)
        T(g,960,848,"理论条件均值    "+signed(NET)+"    向右",51,GOLD)
    T(g,960,915,"三步共用同一把速度尺",33,MUTED)
