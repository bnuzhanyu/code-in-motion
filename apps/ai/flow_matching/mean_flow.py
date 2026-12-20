"""The v5 one-dimensional example. Only the moving clock determines the state."""
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import ndtr
from design import *
from simulation import density, velocity
from theory import axis, shaded, Z, SIDE, ID, JITTER
from arrows import focus, signed, FOCUS, TIME, NET

FIRST_STEP=17
TURN=(3-np.sqrt(5))/2
STARTS=np.array([-.1,0.,.1])
COLORS=(JADE,GOLD,BLUE)
END=.999
# The centre is an exact zero solution. Solve the two off-centre IVPs independently
# of the analytic mixture CDF used by the checks. Never evaluate v at t = 1.
_solver=solve_ivp(lambda t,x:velocity(x,t),(0,END),STARTS,rtol=2e-12,atol=1e-14,
                  dense_output=True,max_step=.003,method="DOP853")
assert _solver.success
track=_solver.sol
REVERSAL=brentq(lambda t:velocity(track(t)[2],t),0,.5)
# A second nonzero initial condition distinguishes the slope at x=0 from
# the actual reversal of individual trajectories. No extra particle is drawn.
_far=solve_ivp(lambda t,x:velocity(x,t),(0,.55),[1.],rtol=2e-12,atol=1e-14,
               dense_output=True,method="DOP853",max_step=.003)
assert _far.success
FAR_TURN=brentq(lambda t:velocity(_far.sol(t)[0],t),0,.55)
MOVING=track(TIME)[2]
V_MOVING=velocity(MOVING,TIME)


def rho(x,t):
    return (density(x,t,1)+density(x,t,-1))/2


def cdf(x,t):
    return (ndtr((x-t)/(1-t))+ndtr((x+t)/(1-t)))/2


def current(x,t):
    return rho(x,t)*velocity(x,t)


def centre(g,i,p):
    t=.5*(1-ease(1.14*p)) if not i else .8*ease(p*1.12) if i==4 else 0.
    header(g,"E07",CHAPTERS["E07"] if i<2 else
           ("原点的速度一直是零" if i<5 else "恰好在原点的概率有多大？"),
           f"一维理论示例     /     t = {t:.2f}")
    xx=np.linspace(-2.44,2.44,565)
    cx,s,y=960,328,495
    if i<5:
        # The coloured halves include the prior. The white line is their sum.
        for sign,c in ((-1,JADE),(1,BLUE)):
            shifted=sign*t
            shown=.5*density(xx,t,sign)
            shaded(g,cx+s*xx,shown,y,302,c,4,.20)
            if t<.015 and sign==1:
                g.line(list(zip(cx+s*xx,y-302*shown)),JADE,4,1,True)
            T(g,cx+sign*613,182,("终点 −1" if sign<0 else "终点 +1")+"    50%",42,c)
            if t>.05:
                g.line([(cx+s*shifted,y),(cx+s*shifted,y-302*shown.max())],c,3,.7,True)
        g.line(list(zip(cx+s*xx,y-302*rho(xx,t))),INK,5.4)
        T(g,960,177,"标准正态噪声与终点独立配对" if i<3 else "白线为总体密度",37,INK,590)
    else:
        shaded(g,cx+s*xx,rho(xx,0),y,770,INK,5,.1)
        d=.8*(1-ease((p-.16)*1.34)) if i==5 else .1*ease(p*1.54) if i==7 else 0.
        if d>1.e-5:
            x=np.linspace(-d,d,80)
            shaded(g,cx+s*x,rho(x,0),y,770,BLUE,5,.41)
            for sign in (-1,1):
                g.line([(cx+s*sign*d,y),(cx+s*sign*d,y-770*rho(d,0))],BLUE,3)
        T(g,365,195,"初始分布",39,MUTED)
        T(g,365,261,"标准正态",47,INK)
        T(g,1555,195,"蓝色区域的概率",39,MUTED)
        T(g,1555,265,f"{cdf(d,0)-cdf(-d,0):.2%}",52,BLUE,face="num")
    axis(g,y,s,2.47)
    g.line([(cx,229 if i<5 else 188),(cx,y)],GOLD,3,.95,True)
    pulse(g,cx,y,12,GOLD)
    if i<5:
        scale=202
        v=1/(1-t)
        fraction=ease(2*p) if i==2 else 1-ease(1.45*p-.17) if i==3 else 0.
        for sign,c in ((-1,JADE),(1,BLUE)):
            if i in (2,3):
                g.arrow((cx,668),(cx+sign*scale*v*fraction,668),c,9,24)
                T(g,cx+sign*491,668,("½ × (−1)" if sign<0 else "½ × (+1)"),48,c)
        if i>=4:
            eq(g,"zero",960,667,638)
        else:
            pulse(g,960,668,15,GOLD)
            if i<2:T(g,960,757,"从 x = 0 出发",43,GOLD)
            if i in (2,3):
                T(g,960,755,"原点左右对称    ·    加权后正好抵消",40,GOLD)
        clockbar(g,t,862)
    else:
        if d>.00001:
            T(g,960,660,f"区间  [−{d:.3f},  +{d:.3f}]",48,BLUE)
        else:
            T(g,960,660,"单点的概率    P(X₀ = 0) = 0",51,GOLD)
        T(g,960,794,("区间越窄，曲线下的面积越小" if i==5 else
                     "原点静止，不改变整群点的分布" if i==6 else "附近的点，也会停在原地吗？"),45,INK)
        if i==7:
            for x,c in ((-d,JADE),(d,BLUE)):
                pulse(g,cx+s*x,y,9,c,ease(2*p))


def close_time(i,p):
    if i<=10:return 0.
    if i==11:return .285*ease(p)
    if i==12:return interp(.285,REVERSAL,ease(1.18*p))
    if i==13:return interp(REVERSAL,.5,ease(1.08*p))
    return .5


def space_time(g,t,wide=False):
    """All trails share x coordinates with the live horizontal ruler below."""
    s=795 if wide else 5980
    last=.9 if wide else .5
    mark=1. if wide else .1
    ya,yb=194,534
    def ty(q):return ya+(yb-ya)*q/last
    T(g,155,139,"时间 t",33,MUTED)
    g.arrow((155,ya-7),(155,yb+19),MUTED,3,15)
    for a in (0.,.3,.6,.9) if wide else (0.,.2,.4,.5):
        y=ty(a)
        g.line([(204,y),(1775,y)],AXIS,2,.69)
        T(g,101,y,f"{a:g}",31,MUTED,face="num")
    for x in (-mark,0.,mark):
        u=960+x*s
        g.line([(u,ya-8),(u,yb+5)],MUTED,2,.5,True)
    ts=np.linspace(0,t,max(2,int(330*t)))
    paths=track(ts)
    g.line([(183,ty(t)),(1788,ty(t))],RED,3,.83,True)
    for j,c in enumerate(COLORS):
        x=960+paths[j]*s
        g.line(list(zip(x,ty(ts))),c,7)
        g.dot(x[0],ya,8,c)
        pulse(g,x[-1],ty(t),11,c)
        g.line([(x[-1],ty(t)+12),(x[-1],565 if not wide else 633)],c,2,.58,True)
    if not wide:
        for j in range(3):
            T(g,960+s*STARTS[j],141,("起点  −0.1","起点  0","起点  +0.1")[j],36,COLORS[j])
    else:
        T(g,960,141,"跟踪同样的三颗粒子",36,INK)


def closeup(g,i,p):
    t=close_time(i,p)
    title=("跟住三个起点" if i<10 else "刚出发，左右两点向中间靠近" if i<12 else
           "离原点还有多远？" if i==12 else "两边各自掉头，中心仍然静止" if i==13 else
           "原点附近的速度何时转向？" if i<16 else "为什么会掉头？")
    header(g,"E07",title,f"原点近景    /    t = {t:.4f}")
    space_time(g,t)
    axis(g,650,5980,.135,marks=(-.1,-.05,0,.05,.1))
    values=track(t)
    for j,(x,c) in enumerate(zip(values,COLORS)):
        u=960+5980*x
        v=velocity(x,t)
        reveal=0 if i<10 else ease((p-.3)*1.85) if i==10 else 1.
        if abs(v)*reveal>1e-4:
            g.arrow((u,650),(u+1380*v*reveal,650),c,10,26)
        pulse(g,u,650,13,c)
        T(g,u,598,("x = "+signed(x,4)) if j!=1 else "x = 0",39,c)
    if i<10:
        T(g,960,816,"从 t = 0 开始    /    横向读位置，向下看时间",43,INK)
        T(g,960,894,"三条轨迹分别沿理想平均速度场积分",37,MUTED)
    elif i<=13:
        T(g,960,805,"初始速度    v(x, 0) = −x" if i<=10 else
          "越靠近原点，向内的速度越小" if i==11 else
          f"最近时，离原点仍有 {track(REVERSAL)[2]:.4f}" if i==12 else
          "速度反向，两颗粒子始终在原点两侧",43,INK)
        for j,col in enumerate(COLORS):
            val=velocity(values[j],t)
            T(g,455+505*j,897,"速度  "+(signed(val) if abs(val)>.0005 else "0"),39,col)
    elif i<16:
        # The horizontal guide sits on the history, not on the current position ruler.
        y=194+340*TURN/.5
        edge=interp(208,1775,ease(3*p)) if i==14 else 1775
        g.line([(208,y),(edge,y)],GOLD,3,.80,True)
        for j in (0,2):
            u=960+5980*track(REVERSAL)[j]
            if edge>=u:g.ring(u,194+340*REVERSAL/.5,COLORS[j],.84)
        if i==14:
            eq(g,"slope",479,835,567)
            T(g,1347,775,"原点处的速度斜率由负变正",40,INK)
            T(g,1347,847,f"t ≈ {TURN:.6f}",46,GOLD)
            T(g,1347,920,"斜率为负，附近向内    /    斜率为正，附近向外",35,MUTED)
            # Compare the actual local field on the two sides of the marked instant.
            for k,(tt,label) in enumerate(((.28,"向内"),(.45,"向外"))):
                yy=194+340*tt/.5
                op=ease(4*p-1.18-1.09*k)
                for side in (-1,1):
                    u=960+side*5980*.04
                    g.arrow((u,yy),(u+velocity(side*.04,tt)*3710,yy),GOLD,7,19,op)
                g.box(881,yy-24,158,48,BG,r=8,a=op)
                T(g,960,yy,label,34,GOLD,a=op)
        else:
            T(g,960,767,"原点斜率变号    t ≈ "+f"{TURN:.6f}",38,INK)
            for j,(x0,rt) in enumerate((("±0.1",REVERSAL),("+1",FAR_TURN))):
                u=514+892*j
                alpha=1 if not j else ease(2.3*p-.11)
                g.box(u-391,819,782,96,PANEL,(BLUE,JADE)[j],15,2.5,alpha)
                T(g,u,867,f"初始位置 {x0}     掉头时刻 ≈ {rt:.6f}",39,(BLUE,JADE)[j],740,a=alpha)
    else:
        a=ease(p*1.9)
        xx=960+5980*FOCUS
        g.line([(xx,193),(xx,665)],GOLD,4,a,True)
        if a>0:g.ring(xx,650,GOLD,.94*a)
        T(g,960,802,"固定观察位置    x = +0.1",47,GOLD,a=a)
        T(g,960,892,"从 +0.1 出发的粒子，此刻在 "+signed(MOVING,4),39,BLUE,a=a)


def probe(g,i,p):
    header(g,"E07","固定位置与移动粒子","同一时刻    /    t = 0.5")
    for j,(x,v,c) in enumerate(((FOCUS,NET,GOLD),(MOVING,V_MOVING,BLUE))):
        left=74+j*919
        cx=left+423
        opacity=1 if not j or i>34 else ease(p*1.65) if i==34 else 0.
        box(g,left,153,847,587)
        T(g,cx,228,("固定观察位置","从 +0.1 出发的粒子")[j],43,c)
        scale=4714
        start=left+96
        g.line([(start,446),(start+660,446)],AXIS,4)
        for a in (0,.05,.1):
            px=start+scale*a
            g.line([(px,435),(px,457)],MUTED,3)
            T(g,px,495,f"{a:g}",33,MUTED,face="num")
        g.line([(start+scale*.1,358),(start+scale*.1,445)],GOLD,3,.75,True)
        u=start+scale*x
        if j:
            g.line([(start+scale*.1,405),(u,405)],c,5,opacity)
            T(g,cx,350,"x ≈ "+signed(x,4),45,c,a=opacity)
        else:T(g,cx,350,"x = +0.1",45,c)
        g.arrow((u,446),(u+760*v*opacity,446),c,10,27)
        pulse(g,u,446,13,c,opacity)
        T(g,cx,603,"速度  ≈  "+signed(v),51,c,a=opacity)
        T(g,cx,680,"固定查询" if not j else "沿速度场积分",34,MUTED,a=opacity)
    if i==35:
        r=velocity(MOVING,TIME)
        T(g,960,813,"粒子当前位置的加权贡献",38,MUTED)
        a=.5*density(MOVING,TIME,-1)*(-1-MOVING)/((1-TIME)*rho(MOVING,TIME))
        T(g,960,896,f"({signed(a,5)})   +   ({signed(r-a,5)})    ≈    {signed(r)}",47,INK)
    else:
        T(g,960,855,"同一个时刻，位置不同，速度也会不同",44,INK)


def depart(g,p):
    t=interp(.5,.9,ease((p-.04)*1.18))
    header(g,"E07","左右分开，原点不动",f"拉远看全程    /    t = {t:.3f}")
    space_time(g,t,True)
    axis(g,650,795,1.09,marks=(-1,-.5,0,.5,1))
    for j,(x,c) in enumerate(zip(track(t),COLORS)):
        pulse(g,960+795*x,650,13,c)
        T(g,399+561*j,798,"x = "+(signed(x,4) if j!=1 else "0"),43,c)
    T(g,960,902,"三个起点始终有序，没有穿过原点，也没有分裂",40,INK)


def compare_time(i,p):
    # The two views always use the *same* simulation instant, on the 1 ms integration grid.
    spans={37:(.9,.9),38:(.9,.9),39:(0,0),40:(0,.17),41:(.17,.17),42:(.17,.68),
           43:(.68,.9),44:(0,.035),45:(.035,.34),46:(.34,.43),47:(.43,.9)}
    return round(mix_time(i,p,spans),3)


def compare(g,i,p):
    t=compare_time(i,p)
    title=("去向变了，分布还对吗？" if i<39 else "同一批起点，两种走法" if i<=40 else
           f"跟住 {ID+1} 号，看看它去了哪边" if i<44 else "隐藏编号，只看分布")
    header(g,"E07",title,f"同步对照     /     t = {t:.3f}")
    tag=i<=38 or 41<=i<=43
    curve=ease(1.68*p) if i==46 else float(i>46)
    mid,s=1081,229
    xx=np.linspace(-3.26,3.26,701)
    for j in range(2):
        base=389+330*j
        x=Z[round(1000*t)] if j else (1-t)*Z[0]+t*SIDE
        y=base-16-JITTER
        tags=np.sign(Z[0]) if j else SIDE
        T(g,198,base-144,("随机配对","平均速度")[j],44,INK)
        T(g,198,base-77,("训练直线","理想场积分")[j],35,MUTED)
        g.line([(mid,base-223),(mid,base)],MUTED,2,.55,True)
        if curve:
            shaded(g,mid+xx*s,rho(xx,t),base,110,INK,5,.10,curve)
        axis(g,base,s,3.28,mid,(-3,-2,-1,0,1,2,3))
        for sign,c in ((-1,JADE),(1,BLUE)):
            g.color(c,.66 if not tag else .5)
            for k in np.flatnonzero(tags==sign):
                g.c.arc(mid+s*x[k],y[k],4.34,0,TAU)
                g.c.fill()
        if curve:g.line(list(zip(mid+s*xx,base-110*rho(xx,t))),INK,5,curve)
        if tag:
            u=mid+s*x[ID]
            # A small history of x against time sits immediately above the sample strip.
            # Its bottom endpoint follows the exact sample, including its jitter.
            a=np.linspace(0,t,101)
            history=np.interp(a*1000,np.arange(len(Z)),Z[:,ID]) if j else (1-a)*Z[0,ID]+a*SIDE[ID]
            yy=y[ID]-110*(t-a)/.9
            g.line(list(zip(mid+s*history,yy)),BG,11)
            g.line(list(zip(mid+s*history,yy)),GOLD,5)
            g.ring(u,y[ID],GOLD,1.08)
            g.line([(u,y[ID]-23),(u,base-190)],GOLD,2.3,.7,True)
            g.box(u-153,base-254,306,65,BG,GOLD,13,2.5)
            T(g,u,base-222,f"#{ID+1}    {signed(x[ID])}",40,GOLD)
            if i in (42,43):
                op=1. if j==i-42 else .35
                g.box(66,base-207,259,183,None,GOLD,17,3,op)
    if i<39:caption=f"同一个 {ID+1} 号点，上排在右边，下排在左边"
    elif i==39:caption="同一组 600 个标准正态分位点"
    elif i==40:caption="颜色按去向区分    /    绿色去 −1，蓝色去 +1"
    elif i<=43:caption=f"共同起点  {signed(Z[0,ID])}      /      上排配到 +1      /      下排趋向 −1"
    elif i<=45:caption="彩点为有限样本    /    每排 600 个"
    else:caption="白线为理论密度    /    两排有限样本不必逐点相同"
    T(g,960,831,caption,41,INK)
    clockbar(g,t,896)


def interval(g,i,p):
    # The central interval first gains, then loses mass. Move to a second interval
    # for the general argument. Arrow lengths measure flux, not particle speed.
    center=0 if i<56 else .29*ease(1.2*p) if i==56 else .29
    a,b=center-.1,center+.1
    t=0. if i==48 else .5*ease(1.08*p) if i==49 else .5 if i==56 else .67*ease(p*1.1)
    delta=current(a,t)-current(b,t)
    mass=cdf(b,t)-cdf(a,t)
    header(g,"E07","小区间里的概率怎样变化？" if i<56 else "任意区间，概率变化都相同",
           f"两种走法同步     /     t = {t:.3f}")
    mid=1132
    s=478
    xx=np.linspace(-1.42,1.42,531)
    T(g,960,157,f"区间  [ {signed(a,2)},  {signed(b,2)} ]       /       区间概率   {mass:.2%}",41,INK)
    for j in (0,1):
        base=423+277*j
        T(g,233,base-145,("随机配对","平均速度")[j],43,INK)
        T(g,233,base-72,"净流入" if delta>1e-6 else "净流出" if delta< -1e-6 else "收支平衡",39,GOLD)
        shaded(g,mid+xx*s,rho(xx,t),base,303,INK,4,.08)
        part=np.linspace(a,b,85)
        shaded(g,mid+part*s,rho(part,t),base,303,BLUE,4,.42)
        axis(g,base,s,1.46,mid,(-1,0,1))
        for k,edge in enumerate((a,b)):
            at=mid+s*edge
            g.line([(at,base-195),(at,base+3)],GOLD,3,.96)
            v=current(edge,t) if j else sum(
                .5*density(edge,t,y)*(y-edge)/(1-t) for y in (-1,1))
            # Separate lanes keep inward-pointing tips from meeting.
            y=base-170+49*k
            if i!=48 or p>.25:
                g.arrow((at,y),(at+v*930,y),GOLD,8,21,
                        ease((p-.25)*2) if i==48 else 1.)
                g.dot(at,y,6,GOLD)
    if i<56:
        T(g,960,819,"区间内的概率变化率   =   左边界净流量   −   右边界净流量",43,INK)
    else:eq(g,"mass",960,834,748)
    T(g,960,929,"黄色箭头为净流量    /    向右为正，向左为负" if i<56 else "a、b 是左右边界    /    J 表示净流量，向右为正",35,GOLD)


def flux(g,i,p):
    x,t=.1,.5
    signs=np.array([1.,-1.])
    weight=.5*np.array([density(x,t,q) for q in signs])
    vel=(signs-x)/(1-t)
    flows=weight*vel
    v=velocity(x,t)
    total=weight.sum()*v
    assert abs(total-sum(flows))<1e-12
    header(g,"E07","右边界上，两种算法得到同一个净流量","x = +0.1    /    t = 0.5")
    T(g,641,158,"向左为负            向右为正",35,MUTED)
    T(g,1215,158,"密度  ×  速度",36,MUTED)
    T(g,1687,158,"两项求和" if i<53 else "对照结果",34,GOLD)
    for j,title in enumerate(("随机配对","平均速度")):
        y=342+284*j
        box(g,76,y-129,1768,258)
        g.text(126,y,title,42,INK)
        g.line([(641,y-95),(641,y+95)],GOLD,4)
        if j==0:
            for h,c in enumerate((BLUE,JADE)):
                yy=y-53+h*106
                grow=ease(2*p-.5*h) if i==50 else 1
                g.arrow((641,yy),(641+489*flows[h]*grow,yy),c,9,25)
                if i>=51:
                    text=f"{weight[h]:.4f}  ×  ({signed(vel[h],1)})  ≈  {signed(flows[h],4)}"
                else:text=("向右流出","向左流入")[h]
                T(g,1215,yy,text,41,c,651)
            if i>=52:
                g.arrow((641,y),(641+489*sum(flows),y),GOLD,8,20,ease(p*2.6) if i==52 else 1)
        elif i>=53:
            g.arrow((641,y),(641+489*total*(ease(p*2.) if i==53 else 1.),y),GOLD,8,20)
            T(g,1215,y,f"{weight.sum():.4f}   ×   {v:.4f}",44,INK)
        else:
            T(g,1215,y,"总密度   ×   平均速度",41,MUTED)
        if i>=52+j:
            T(g,1687,y-38,"净流量",34,MUTED)
            T(g,1687,y+34,signed(total if j else sum(flows),4),44,GOLD)
            if i>=55:g.box(1566,y-87,244,174,None,GOLD,15,3,ease(p*2))
    if i==54:
        eq(g,"ratio",960,855,522)
    elif i>=55:
        eq(g,"flux",960,855,979)
    else:
        T(g,960,829,"密度贡献已包含各自 50% 的先验概率",38,INK)
        T(g,960,906,"按完整精度计算，画面数值取近似",35,MUTED)


@lru_cache(1)
def ensemble():
    # Extend all 600 ordered particles from .9 to .999. This is an ODE solution,
    # not a crossfade to the atoms. Use the original RK4 grid until .9.
    sol=solve_ivp(lambda t,x:velocity(x,t),(.9,END),Z[-1],method="DOP853",
                  dense_output=True,rtol=1e-12,atol=1e-14,max_step=.002)
    assert sol.success
    return sol.sol


def population(t):
    if t>.9:return ensemble()(t)
    k=min(899,int(t*1000))
    return Z[k]+(Z[k+1]-Z[k])*(t*1000-k)


def limit(g,i,p):
    t=mix_time(i,p,{58:(0,0),59:(0,.16),60:(.16,.72),61:(.72,END),62:(END,END),63:(END,END)})
    header(g,"E07","生成时，每个位置只用一个速度" if i<61 else
           "当时间趋近于 1" if i==61 else "有限步采样只能近似理想轨迹",
           f"理想场积分     /     t = {t:.3f}")
    cx,s,y=960,270,644
    if i<61:
        eq(g,"ideal",960,218,887)
        T(g,960,343,"一维例子    /    模型输入只有位置 x、时间 t",37,MUTED)
    else:
        T(g,960,180,"极限分布",42,MUTED)
        for sign,col in ((-1,JADE),(1,BLUE)):
            pos=cx+s*sign
            T(g,pos,281,("−1" if sign<0 else "+1")+"    50%",47,col)
            g.line([(pos,346),(pos,y)],col,3,.71,True)
    # The vertical coordinate is just display jitter to distinguish individual samples.
    ts=np.linspace(max(0,t-.16),t,48)
    mask=ts>.9
    if np.any(mask):tail=ensemble()(ts[mask])
    for j in (0,1):
        for q in (7,41,78,108,143,177,209,245,279,295):
            idx=q if not j else len(SIDE)-q-1
            xs=np.interp(1000*np.minimum(ts,.9),np.arange(901),Z[:,idx])
            if t>.9:
                xs[mask]=tail[idx]
            g.line(list(zip(cx+s*xs,y-42-JITTER[idx]*2-(t-ts)*560)),(JADE,BLUE)[j],3,.55)
    pts=population(t)
    for k,x in enumerate(pts):
        g.dot(cx+s*x,y-42-JITTER[k]*2,4.5,JADE if x<0 else BLUE,.74)
    axis(g,y,s,3.24,marks=(-3,-2,-1,0,1,2,3))
    if i<61:
        T(g,960,777,"六百个样本    /    只保留平均速度，不需要记住原配对",41,INK)
    elif i==61:
        T(g,960,777,"时间趋近于 1，左右各一半    /    只在 t < 1 计算速度",40,INK)
    else:
        T(g,960,777,"下一步    /    在双月上比较两步与十步",45,GOLD)
    clockbar(g,t,875)


def draw(g,i,p):
    if i<8:centre(g,i,p)
    elif i<FIRST_STEP:closeup(g,i,p)
    elif i<33:focus(g,i-FIRST_STEP,p)
    elif i<36:probe(g,i,p)
    elif i==36:depart(g,p)
    elif i<48:compare(g,i,p)
    elif i<50 or 56<=i<=57:interval(g,i,p)
    elif i<56:flux(g,i,p)
    else:limit(g,i,p)
