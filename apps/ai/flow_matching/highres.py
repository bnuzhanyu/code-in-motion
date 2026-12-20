"""Ch.11. VAE and attention are schematics. CFG, scheduling and ODE plots are computed."""
from design import *
from architecture import draw_cat,link,view,triplet,IDX

RNG=np.random.default_rng(751)
WHITE=RNG.standard_normal((4,8,8))
FEATURES=RNG.standard_normal((4,8,8))
PIX=RNG.standard_normal((8,8))
XGRID=np.linspace(.00001,.99999,721)


def square_cat(g,x,y,w,grid_size=0):
    g.box(x-w/2,y-w/2,w,w,"1E4868",r=8)
    g.box(x-w/2,y+w*.23,w,w*.27,"856145",r=5)
    draw_cat(g,x,y,w)
    if grid_size:
        for k in range(1,grid_size):
            u=w*(k/grid_size-.5)
            g.line([(x+u,y-w/2),(x+u,y+w/2)],INK,1.2,.25)
            g.line([(x-w/2,y+u),(x+w/2,y+u)],INK,1.2,.25)
    g.box(x-w/2,y-w/2,w,w,None,BLUE,7,3)


def dimensions(g,i,p):
    header(g,"E11","高清图像生成的四个实用技巧","分量数    /    像素空间")
    f=0 if i==0 else ease(1.43*p) if i==1 else 1.
    x=interp(960,475,f)
    picture(g,50,17,x,451,413,BLUE,True)
    T(g,x,162,"灰度图    /    1 通道",39,BLUE)
    T(g,x,766,"28 × 28 = 784",52,INK)
    if f>.001:
        x=interp(960,1445,f)
        label=ease((f-.48)*2)
        size=408*f
        for j,c in ((2,RED),(1,JADE)):
            g.box(x-size/2+j*20*f,451-size/2-j*20*f,size,size,PANEL,c,6,3,f)
        square_cat(g,x,451,size,max(2,round(28*f)))
        T(g,x,162,"RGB    /    3 通道",39,JADE,a=label)
        T(g,x,758,"1,024 × 1,024 × 3",46,INK,a=label)
        T(g,x,863,"3,145,728 维",57,GOLD,a=label)
        if f>.72:link(g,(756,438),(1174,438),ease((f-.72)*4),MUTED,6,24)


def latent(g,x,y,w,t,alpha=1):
    f=WHITE*(1-t)+FEATURES*t+2*t*(1-t)*np.cos(FEATURES*3)
    for j in range(3,-1,-1):
        c=(JADE,BLUE,PURPLE,GOLD)[j]
        x0=x-w*.5+(j-1.5)*w*.12
        y0=y-w*.5-(j-1.5)*w*.12
        g.box(x0,y0,w,w,PANEL,c,3,3,alpha)
        for a,b in np.ndindex(8,8):
            g.box(x0+w*a/8+1,y0+w*b/8+1,max(.1,w/8-2),max(.1,w/8-2),c,
                  a=(.08+.82/(1+np.exp(-f[j,b,a]*1.7)))*alpha)


def vae(g,i,p):
    generation=i==6
    header(g,"E11","01    VAE 把计算移到潜空间","文生图    /    压缩比例示例")
    if not generation:
        f=0 if i==3 else ease(p*1.28) if i==4 else 1.
        T(g,960,169,"训练时，先把像素编码成潜特征",43,INK)
        square_cat(g,353,478,416,21)
        view(g,960,477,324,"VAE 编码器",JADE,41)
        link(g,(582,478),(781,478),clamp(2*f),BLUE)
        link(g,(1136,478),(1366,478),clamp(2*f-1),JADE)
        if f>0:
            u=interp(353,1576,f)
            size=interp(414,206,f)
            for m in (-1,1):
                g.line([(553,478+m*195),(1404,478+m*94)],BLUE,2,.42,True)
            if f<.52:
                square_cat(g,u,478,size,16)
            else:latent(g,u,478,size,1)
            if f<.94:
                g.box(779,421,362,114,PANEL,JADE,15,3)
                T(g,960,477,"VAE 编码器",41,JADE)
        T(g,353,772,"1,024 × 1,024 × 3",43,BLUE)
        T(g,1576,772,"128 × 128 × 4",43,JADE,a=f)
        if i==5:
            T(g,960,870,"3,145,728    ÷    65,536    =    48",49,GOLD)
            T(g,960,934,"本例的分量数缩至原来的 1/48",33,MUTED)
        else:T(g,353,887,"像素空间",42,BLUE);T(g,1576,887,"潜空间",42,JADE)
        return
    q=ease(p*1.82)
    decode=ease((p-.54)*2.9)
    T(g,960,164,"生成时，从同形的潜噪声出发",43,INK)
    def pt(t):return np.array([249+618*t,510-156*sin(pi*t)])
    pts=np.array([pt(a) for a in np.linspace(0,1,101)])
    g.line(pts,AXIS,4,1,True)
    g.line(pts[:1+round(100*q)],JADE,6)
    latent(g,249,510,160,0,.28 if q>.1 else 1)
    if decode<.97:latent(g,*pt(q),166, q,1-decode*.8)
    T(g,249,709,"潜噪声",38,BLUE)
    T(g,867,709,"目标潜特征",38,JADE)
    T(g,554,237,"流匹配",43,JADE)
    link(g,(992,510),(1092,510),decode,JADE)
    view(g,1213,510,222,"解码一次",GOLD)
    if decode>.001:
        square_cat(g,interp(1298,1608,decode),510,387*decode)
    T(g,1613,775,"高清图像",42,BLUE,a=decode)
    T(g,960,883,"速度预测发生在潜空间    /    只在最后还原像素",41,INK)


def drop(g,i,p):
    header(g,"E11","02    无分类器引导    CFG","数字 7    /    引导系数为 3")
    if i<9:
        triplet(g,50 if i==7 else round(50*ease(p*1.36)),350,446)
        T(g,960,754,"同一类别，三份起始噪声",42,INK)
        T(g,960,881,"Classifier-Free Guidance",49,JADE)
        return
    q=ease(p*1.8) if i==9 else 1.
    for j in range(8):
        x=238+206*j
        off=j in (2,6)
        changed=off and q>.46
        view(g,x,224,158,"空条件" if changed else "类别 7",PURPLE if changed else BLUE,33)
        if off:
            T(g,x,interp(165,130,q),"7",32,BLUE,a=4*q*(1-q))
        link(g,(x,271),(960+(x-960)*.35,415),q,PURPLE if changed else BLUE,3,14)
    g.box(560,425,800,128,PANEL,JADE,20,3)
    T(g,960,487,"同一个速度网络",49,JADE)
    for j in range(2):
        x=575+770*j
        f=ease(p*2.6-j*.72) if i==10 else 0
        c=(PURPLE,BLUE)[j]
        link(g,(767+j*386,560),(x,690),f,c)
        view(g,x,753,481,("不指定类别","指定数字 7")[j],c,40,f)
    T(g,960,896,"随机把部分训练样本的条件置空    /    丢弃比例仅作示意",37,INK)


TAIL=np.array([213.,741.])
BASE=np.array([363.,-41.])
COND=np.array([471.,-135.])


def strength(i,p):
    return 0. if i<12 else ease(1.57*p) if i==12 else 1+2*ease(p*1.22) if i==13 else 3+1.25*ease((p-.40)*2.0)


def guided(g,i,p):
    w=strength(i,p)
    header(g,"E11","02    沿条件带来的变化再走远一点","同一位置、同一时刻    /    示意")
    eq(g,"guidance",953,184,810)
    for j in range(10):
        x=148+j*112
        g.line([(x,282),(x,794)],GRID,2)
    for j in range(6):
        y=282+j*102
        g.line([(148,y),(1156,y)],GRID,2)
    a,b=TAIL+BASE,TAIL+COND
    for j,(v,c) in enumerate(((BASE,PURPLE),(COND,BLUE))):
        f=ease(p*2.8-.86*j) if i==11 else 1.
        g.arrow(TAIL,TAIL+f*v,c,10,27)
    u=a+w*(b-a)
    if i>=12:
        g.arrow(a,u,GOLD,8,24)
        if i>=13:
            g.arrow(TAIL,u,JADE,8,27,ease(p*2) if i==13 else 1)
            for m in range(1,int(w)+1):
                g.dot(*(a+m*(b-a)),6,GOLD)
    pulse(g,*TAIL,11,INK)
    T(g,768,765,"无条件速度",36,PURPLE)
    g.line([(a[0]+4,a[1]+6),(663,745)],PURPLE,2)
    T(g,873,623,"有条件速度",36,BLUE)
    g.line([(b[0]+7,b[1]+5),(753,613)],BLUE,2)
    if i>=12:
        T(g,424,375,"差值  ×  w",39,GOLD)
        T(g,424,452,f"w = {w:.2f}",43,GOLD,face="num")
    if i>=13:T(g,660,293,"引导速度",38,JADE)
    # Schematic appearance, independent of the digit sampler.
    view(g,1512,338,471,"提示词    橘色的猫",RED,40)
    draw_cat(g,1512,561,486,2)
    g.c.push_group()
    draw_cat(g,1512,561,486,0)
    g.c.pop_group_to_source()
    g.c.paint_with_alpha(clamp(w/2.6))
    if w>3:
        g.box(1269,424,486,274,"FF4700",r=10,a=.36*(w-3))
    T(g,1512,780,"效果示意" if w<=3.15 else "过度引导的风险",38,RED)
    T(g,960,901,("同一个网络    /    分别保留提示词和置空提示词",
                  "从紫色箭头尖端出发，指向蓝色箭头尖端",
                  "沿差值方向外推    /    绿色为加回后的结果",
                  "引导过强，可能出现过饱和或失真")[i-11],41,INK)


def time_pdf(x,s):
    """Data-time convention. Shift odds towards small t, so logit mean is -ln(s)."""
    logit=np.log(x/(1-x))
    return np.exp(-.5*(logit+np.log(s))**2)/(np.sqrt(2*pi)*x*(1-x))


def schedule(g,i,p):
    h=0. if i<17 else ease(1.35*p) if i==17 else 1.
    s=1. if i<20 else 1+ease(p*1.22) if i==20 else 2.
    header(g,"E11","03    把训练机会留给更难的时刻" if i<20 else "03    分辨率越高，采样可向噪声端偏移",
           "训练采样密度    /    示例")
    l,r,y=169,1762,698
    center=l+(r-l)/2
    scale=176
    def xy(x,z):return (l+(r-l)*x,y-scale*z)
    val=1-h+h*time_pdf(XGRID,s)
    shape=[xy(u,v) for u,v in zip(XGRID,val)]
    g.line([(l,y-scale),(r,y-scale)],MUTED,3,.6,True)
    g.c.move_to(l,y)
    for x,z in shape:g.c.line_to(x,z)
    g.c.line_to(r,y)
    g.c.close_path()
    g.color(BLUE,.17);g.c.fill()
    g.line([(l,y),*shape,(r,y)],BLUE,6)
    for u in (.25,.5,.75):
        g.line([xy(u,0),xy(u,np.interp(u,XGRID,val))],MUTED,2,.44,True)
    g.arrow((l,y),(r+47,y),MUTED,3,14)
    for j in range(11):
        x=l+(r-l)*j/10
        g.line([(x,y),(x,y+13)],MUTED,3)
        T(g,x,y+49,f"{j/10:g}",34,INK,face="num")
    T(g,l,833,"纯噪声",39,PURPLE)
    T(g,r,833,"数据",39,JADE)
    if i<17:
        for j,k in enumerate((0,23,50)):
            x=(297,965,1633)[j]
            picture(g,k,IDX,x,269,184,BLUE if j!=1 else GOLD)
            T(g,x,425,("纯噪声","构图尚未确定","轮廓已定")[j],37,GOLD if j==1 else INK)
        if i==16:
            u=.3+.4*ease(p)
            g.box(l+.3*(r-l),y-scale,.4*(r-l),scale,GOLD,r=1,a=.16)
            pulse(g,*xy(u,1),10,GOLD)
        T(g,960,869,"均匀抽取时间    /    各段训练机会相同",38,INK)
    elif i<19:
        T(g,960,179,"均匀分布    →    Logit-Normal",45,INK)
        eq(g,"logit",960,277,726)
        pulse(g,*xy(.5,val.max()),10,GOLD)
        T(g,960,877,"中间的面积增大    /    更常抽到中间时刻",41,GOLD)
    elif i==19:
        scale2=1 if p<.33 else 2 if p<.66 else 4
        x0,y0=251,137
        blocks=PIX.reshape(8//scale2,scale2,8//scale2,scale2).mean(axis=(1,3))
        n=len(blocks)
        for a,b in np.ndindex(n,n):
            x=x0+220*a/n; yy=y0+220*b/n
            g.box(x,yy,220/n-2,220/n-2,BLUE if blocks[a,b]>0 else PURPLE,a=.07+.92*clamp(abs(blocks[a,b])/1.6))
        T(g,1124,210,"局部平均    /    假设噪声彼此独立",43,INK)
        T(g,1124,311,f"{scale2} × {scale2} 个像素    →    噪声标准差  {1/scale2:.2f}",42,GOLD)
        T(g,960,868,"同一片区域内，更多独立噪声可以相互抵消",38,INK)
    else:
        if i==21:eq(g,"shift",960,223,684)
        else:
            T(g,960,163,f"图像边长示例    /    {round(512*s):,} 像素",42,INK)
            g.line([(658,246),(1262,246)],AXIS,5)
            g.line([(658,246),(658+604*(s-1),246)],GOLD,5)
            pulse(g,658+604*(s-1),246,11,GOLD)
            T(g,559,246,"512",36,MUTED)
            T(g,1371,246,"1,024",36,MUTED)
        T(g,960,345,f"偏移系数   s = {s:.2f}",39,GOLD)
        g.line([xy(u,v) for u,v in zip(XGRID,time_pdf(XGRID,1.))],MUTED,3,.64,True)
        j=np.argmax(val)
        x,z=shape[j]
        pulse(g,x,z,11,GOLD)
        if x<center-20:g.arrow((center,584),(x,584),GOLD,6,21)
        T(g,960,865,"Time Shift    /    本片用 t = 0 表示纯噪声",40,GOLD)


def curve(t):
    return np.array([232+1456*t,711-4*384*t*(1-t)])


def vel(t):
    return np.array([1456.,-4*384*(1-2*t)])


def heun(g,i,p):
    header(g,"E11","04    多算一次速度，修正欧拉落点","可解析的二维轨迹    /    示例")
    linkcurve=[curve(t) for t in np.linspace(0,1,121)]
    g.line(linkcurve,MUTED,4,.72,True)
    T(g,1595,363,"参考轨迹",39,MUTED)
    a=curve(0)
    h=.25
    b=a+h*vel(0)
    d=b+h*vel(h)
    c=a+h*(vel(0)+vel(h))*.5
    if i==22:
        f=ease(1.29*p)
        g.line([curve(t) for t in np.linspace(0,f,96)],BLUE,7)
        pulse(g,*curve(f),12,BLUE)
        T(g,960,864,"大步沿切线走，容易错过转弯",43,INK)
    else:
        eq(g,"heun",1441,195,610)
        k=1 if i==23 else ease(p*3.6)
        second=0 if i<24 else ease(3.8*p-1.)
        third=0 if i<24 else ease(3.3*p-2.05)
        g.arrow(a,a+(b-a)*k,RED,9,25)
        T(g,315,511,"v₁",42,RED,a=k)
        pulse(g,*b,10,RED,k)
        T(g,391,276,"欧拉试探点",38,RED,a=k)
        if second:
            g.arrow(b,b+(d-b)*second,BLUE,9,25)
            T(g,713,174,"v₂",42,BLUE,a=second)
            g.line([b,c],GOLD,3,third,True)
            g.arrow(a,a+(c-a)*third,JADE,10,28)
            pulse(g,*c,11,JADE,third)
            T(g,796,540,"修正落点",38,JADE,a=third)
        T(g,960,815,"Heun 法    /    第一次沿起点速度试走" if not second else
          "蓝色为试探点处的第二次估计" if not third else "取两次速度的平均，从起点重新走",42,INK)
        T(g,960,913,"步长 0.25    /    本例速度随时间线性变化",35,MUTED)
    pulse(g,*a,11,GOLD)


def fewer(g,i,p):
    header(g,"E11","04    重新配对，让路径更直" if i<28 else "04    少步蒸馏，模仿多步结果",
           "方法示意    /    步数因模型而异")
    if i==29 and p>.53:
        f=ease((p-.53)*5)
        triplet(g,50,size=398,y=455)
        T(g,960,840,"回到原来的三个 7    /    这里仍是 50 步生成结果",40,INK,a=f)
        return
    ts=np.linspace(0,1,41)
    pts=[curve(t) for t in ts]
    g.line(pts,BLUE,5,.8)
    for k,v in enumerate(pts):g.dot(*v,5,BLUE)
    T(g,960,216,"原模型    /    多步弯曲路径" if i<28 else "老师    /    40 步示意",42,BLUE)
    q=0 if i==25 else ease(p*1.32) if i==26 else 1.
    a,b=curve(0),curve(1)
    for j,v in enumerate((a,b)):
        pulse(g,*v,14,GOLD)
        T(g,v[0],802,("起点","模型终点")[j],40,GOLD)
    if i in (25,26):
        u=curve(ease((p+.23)*1.6)) if i==25 else curve(1)
        pulse(g,*u,13,JADE)
        g.line([a,a+(b-a)*q],GOLD,4,1,True)
        T(g,960,898,"Reflow    /    把同一条轨迹的两端重新配对",42,INK)
        return
    n=4 if i<29 else 1
    progress=ease(p*1.29) if i!=29 else ease(p*2.03)
    g.line([a,b],GOLD,4,.65,True)
    for j in range(n):
        x=a+(b-a)*j/n
        z=a+(b-a)*(j+1)/n
        part=clamp(n*progress-j)
        if part>0:g.arrow(x,x+(z-x)*part,JADE,6,19)
        if part>=1:pulse(g,*z,9,JADE)
    pulse(g,*(a+(b-a)*progress),10,JADE)
    T(g,960,583,("按新配对直线再训练    /    理想化四步" if i==27 else
                 "学生    /    可训练为 4 至 8 步" if i==28 else "学生    /    一步示例"),43,JADE)
    T(g,960,893,"轨迹可变直，实际效果依模型而定" if i==27 else "蒸馏另需训练    /    步数和保真度需权衡",37,INK)


def scene(g,i,p):
    if i<3:dimensions(g,i,p)
    elif i<7:vae(g,i,p)
    elif i<11:drop(g,i,p)
    elif i<15:guided(g,i,p)
    elif i<22:schedule(g,i,p)
    elif i<25:heun(g,i,p)
    else:fewer(g,i,p)
