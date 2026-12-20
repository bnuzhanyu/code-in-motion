"""A two-atom distribution with no class input. Blue and green track hidden endpoints only."""
from design import *
from simulation import density, posterior, velocity
from transport import crossing

TOY=np.load(ASSETS/"toy.npz")
Z,SIDE,ID=TOY["points"],TOY["side"],int(TOY["pick"])
DIRECTIONS=((1,BLUE),(-1,JADE))
JITTER=np.random.default_rng(57).uniform(0,51,len(SIDE))


def shaded(g,x,vals,base,unit,col,w=5,alpha=.2,vis=1):
    pts=list(zip(x,base-unit*vals))
    g.c.move_to(x[0],base)
    for q in pts:g.c.line_to(*q)
    g.c.line_to(x[-1],base)
    g.c.close_path()
    g.color(col,alpha*vis)
    g.c.fill()
    g.line(pts,col,w,vis)


def axis(g,y,s=375,extent=2.12,cx=960,marks=(-2,-1,0,1,2),a=1):
    g.arrow((cx-extent*s,y),(cx+extent*s,y),MUTED,3.2,15,a)
    for z in marks:
        x=cx+z*s
        g.line([(x,y-7),(x,y+7)],INK,3,a)
        T(g,x,y+37,f"{z:g}".replace("-","−"),33,MUTED,face="num",a=a)


def pair_plot(g,t,base,scale,height,extent=2.18,cut=None,neg=1,means=False,
              marks=(-2,-1,0,1,2),tails=False,legend=False):
    xx=np.linspace(-extent,extent,433)
    for sign,col in DIRECTIONS:
        vis=1 if sign==1 else neg
        if vis<=0:continue
        shaded(g,960+xx*scale,density(xx,t,sign),base,height,col,5,.23,vis)
        if means:
            u=960+sign*t*scale
            b=base-height*density(t*sign,t,sign)
            g.line([(u,b),(u,base)],col,3,.85*vis,True)
            g.dot(u,b,8,col,vis)
        if tails and sign>0:
            w=scale*(1-t)
            mid=960+scale*t
            g.line([(mid-w,base-65),(mid+w,base-65)],GOLD,4)
            for e in (-1,1):g.dot(mid+e*w,base-65,9,GOLD)
    axis(g,base,scale,extent,marks=marks)
    if cut is not None:
        u=960+cut*scale
        g.line([(u,base+6),(u,base-height*.733)],RED,4)
        for sign,col in DIRECTIONS:
            y=base-height*density(cut,t,sign)
            g.dot(u+sign*6,y,9,col)
        g.dot(u,base,8,RED)
    if legend:
        T(g,294,187,"配对终点 −1",37,JADE)
        T(g,1626,187,"配对终点 +1",37,BLUE)


def target(g,i,p):
    header(g,"E05","一维生成任务","目标分布   /   两个等概率终点")
    for j,cx in enumerate((476,1444)):
        box(g,cx-400,146,800,500)
        T(g,cx,209,("初始分布   /   标准正态","目标分布   /   两个点")[j],41,INK)
    x=np.linspace(-3.4,3.4,381)
    f=1 if i else ease(p*1.4)
    shaded(g,476+100*x,density(x,0,1),537,588*f,BLUE,6,.19)
    axis(g,537,100,3.52,476,(-3,-2,-1,0,1,2,3))
    axis(g,537,212,1.66,1444,(-1,0,1))
    for s,col in DIRECTIONS:
        u=1444+s*212
        reveal=0 if not i else ease((p-.27)*2.4) if i==1 else 1
        h=183*reveal
        if h>1:
            g.box(u-47,537-h,94,h,col,r=min(9,h/2),a=.87)
            T(g,u,537-h-44,"50%",46,col,a=reveal)
        if i==4:
            for j in range(30):
                if j<30*ease(p*1.55):
                    g.dot(u-29+j%5*14,512-(j//5)*26,4.9,PANEL,.88)
    g.arrow((905,392),(1010,392),GOLD,6,19)
    drop=ease((p-.19)*2.1) if i==3 else 1. if i>3 or i<2 else 0.
    T(g,397+drop*123,748,"模型输入",41,MUTED)
    for j,(name,col) in enumerate([("位置  x",BLUE),("时间  t",GOLD),("类别  c",MUTED)]):
        x=778+j*310+drop*67
        alpha=1-drop if j==2 else 1
        g.box(x-124,703,248,90,PANEL,col,16,3,alpha)
        T(g,x,748,name,43,col,a=alpha)
        if j==2:g.line([(x-97,777),(x+97,719)],RED,6,alpha)
    T(g,960,893,("训练配对的终点对模型不可见" if i==3 else "希望两端各有约一半的样本" if i==4 else
                 "两种终点可以看作两个类别" if i==2 else "从连续的噪声分布出发"),42,INK)


def variance(g,i,p):
    if i<5:
        target(g,i,p)
        return
    i-=4
    if i<=8:
        t=mix_time(i,p,{1:(0,0),2:(0,.18),3:(.18,.42),4:(.42,.5),5:(.5,.5),
                           6:(.5,.5),7:(.5,.8),8:(.8,.5)})
        neg=0 if i<6 else ease(p*2) if i==6 else 1
        header(g,"E05","固定终点，噪声的宽度随时间收缩" if i<7 else "宽度决定两批样本的重叠程度",f"一维理论示例    /    t = {t:.2f}")
        eq(g,"normal",960,199,890)
        # A common ordinate is used across both conditional densities and all times.
        pair_plot(g,t,626,373,175,neg=neg,means=True,tails=i<6)
        if i>=6:
            T(g,375,336,f"中心  −{t:.2f}",40,JADE,a=neg)
        else:
            T(g,394,339,"黄色线段  /  两倍标准差",35,GOLD)
        T(g,1521,336,f"中心  +{t:.2f}",40,BLUE)
        T(g,497,753,f"标准差     1 − t = {1-t:.2f}",43,BLUE)
        T(g,1417,753,f"方差     (1 − t)² = {(1-t)**2:.2f}",43,JADE)
        clockbar(g,t,860)
    else:
        x=.1*ease(1.6*p) if i==13 else .1*(1-ease(2*p)) if i==14 else 0
        header(g,"E05","同一位置，两种可能的终点","先验各半    /    t = 0.50")
        pair_plot(g,.5,563,378,455,cut=x,means=True,legend=True)
        T(g,960,158,f"x = {x:.2f}",42,RED)
        r=posterior(x,.5)
        T(g,526,704,f"去 −1 的概率   {(1-r):.2%}",43,JADE)
        T(g,1394,704,f"去 +1 的概率   {r:.2%}",43,BLUE)
        g.box(292,776,1336,32,BLUE,r=14)
        g.box(292,776,1336*(1-r),32,JADE,r=14)
        g.line([(960,753),(960,828)],INK,5)
        T(g,960,890,"该曲线的高度  ÷  两条曲线的高度之和",39,MUTED)


def coincident(g,i,p):
    header(g,"E06","一个输入，对应两个速度标签","只给位置和时间   /   t = 0.50")
    pair_plot(g,.5,350,340,224,cut=0,legend=True)
    if i<2:
        crossing(g,.5 if i==1 else .5*ease(p*2),False,346,1574,685,144)
        for j,c in enumerate((BLUE,JADE)):
            if j==1 and i<1:continue
            d=(1 if j==0 else -1)
            g.arrow((960,685),(960+150,685-d*35),c,7,21)
            T(g,960+301*d,685,"+2" if not j else "−2",42,c)
    else:
        for j,x in enumerate((491,1429)):
            box(g,x-366,478,732,358)
            T(g,x,540,"输入只有   x = 0，t = 0.5",37,INK)
            T(g,x,653,"起点  ？          终点  ？",39,MUTED)
            T(g,x,761,"速度标签    +2" if not j else "速度标签    −2",45,COL[j])
        T(g,960,912,"网络只能对相同的输入给出同一个预测",39,RED)


def error(g,i,p):
    a=2 if i==4 else 2*(1-ease(p*1.5)) if i==5 else (-2.27*sin(2*pi*p)*sin(pi*p))
    header(g,"E06","预测哪个速度，平均平方误差最小？","固定在交叉点   /   各占一半")
    eq(g,"quadratic",960,228,1170)
    axis(g,486,305,2.68)
    for s,col in DIRECTIONS:
        u=960+s*610
        T(g,u,368,f"标签  {s*2:+d}",41,col)
        g.dot(u,486,12,col)
        diff=abs(a-2*s)
        T(g,u,677,f"相差  {diff:.2f}",40,col)
        T(g,u,765,f"平方误差  {diff**2:.2f}",37,MUTED)
    g.arrow((960,463),(960+305*a,463),RED,8,20)
    pulse(g,960+305*a,463,11,RED)
    T(g,960,650,"预测   a = "+f"{a:.2f}".replace("-0.00","0.00"),47,RED)
    T(g,960,766,f"均方误差   {a*a+4:.2f}",45,GOLD)
    T(g,960,896,"当 a = 0 时，最小均方误差为 4",44,INK)


def weighted(g,i,p):
    # The concrete worked example comes next. Here it is only the weighting rule.
    x=.20*(ease(p*1.5) if i==7 else 1-ease(1.8*p-1))
    r=posterior(x,.5)
    header(g,"E06","位置变了，两个终点的可能性也会变",f"t = 0.5    /    x = {x:.2f}")
    pair_plot(g,.5,475,360,361,cut=x,legend=True)
    for s,col in DIRECTIONS:
        pr=r if s>0 else 1-r
        u=960+s*444
        T(g,u,619,f"去 {s:+d} 的概率  {pr:.1%}".replace("-","−"),44,col)
    g.box(280,706,1360,30,BLUE,r=14)
    g.box(280,706,1360*(1-r),30,JADE,r=14)
    g.line([(960,687),(960,756)],INK,4)
    T(g,960,861,"每个标签乘以它出现的概率，再把两项相加",45,GOLD,a=.48 if i==7 else 1)


def expected(g,i,p):
    header(g,"E06","平均速度与配对速度","模型输入只有位置 x 和时间 t")
    for j,(tag,key,x,w) in enumerate([("平均速度","fm_scalar",1088,1128),("配对速度","cfm_scalar",1080,1220)]):
        y=219+158*j
        if j==i-9:
            g.box(76,y-69,1768,138,PANEL,COL[j],15,3)
        g.text(120,y,tag,41,COL[j])
        eq(g,key,x,y,w)
    eq(g,"average",960,557,822)
    if i>=11:
        eq(g,"gap",960,722,883)
        T(g,960,888,"差值与模型参数无关，梯度与理想最优解相同",41,RED)
    else:
        T(g,960,770,"给定位置和时刻，对配对标签求条件期望",40,RED)


def crossing_loss(g,i,p):
    if i<4:coincident(g,i,p)
    elif i<7:error(g,i,p)
    elif i<9:weighted(g,i,p)
    elif i<13:expected(g,i,p)
    else:
        header(g,"E06","中心速度为零，还能分开吗？","一维理论示例   /   t = 0.50")
        pair_plot(g,.5,500,366,380,cut=0,legend=True)
        v=1-ease(p*1.65)
        for s,col in DIRECTIONS:
            g.arrow((960,715),(960+s*413*v,715),col,8,21)
        pulse(g,960,715,14,GOLD)
        T(g,960,866,"原点处的平均速度为 0",43,GOLD)


def flow(g,i,p):
    from mean_flow import draw
    draw(g,i,p)


def animate(g,name,i,p):
    {"E05":variance,"E06":crossing_loss,"E07":flow}[name](g,i,p)
