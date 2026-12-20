"""Motion on the measured two-moons field, paired supervision, Euler comparison."""
from design import *
from script import SOURCE
CODE=[s[6:] for s in SOURCE.read_text().splitlines() if s.startswith('>     ')]
assert len(CODE)==3
ORIGIN=int(np.argmin((Q**2).sum(axis=1)))
MARK_INDEX=np.array([np.abs(TS-u).argmin() for u in MARKS])


def heading(j):
    return ("上月牙","下月牙")[j]


def arrow_field(g,j,k,x,y,s,grow=1,highlight=False):
    # Both panels use the same linear map for positions and velocities.
    c=COL[j]
    grid(g,x,y,s*.5,5,4)
    t=TS[k]
    pts=position(False,t)[j*500:j*500+500]
    g.cloud(pts,x,y,s,3.15,.35,(c,c))
    for n,((u,v),(a,b)) in enumerate(zip(Q,MAT[k,j])):
        if n==ORIGIN and highlight:
            continue
        start=(x+s*u,y-s*v)
        r=clamp(1.8*grow-.8*(abs(u)+abs(v))/4.5)*s*.182
        g.arrow(start,(start[0]+r*a,start[1]-r*b),c,3.3,10,.53 if highlight else .95)
    if highlight:
        a,b=MAT[k,j,ORIGIN]
        g.dot(x,y,12,GOLD)
        g.arrow((x,y),(x+s*.182*a,y-s*.182*b),GOLD,7,18)
    else:
        idx=(BLUE_ID,GREEN_ID)[j]
        draw_path(g,PATH[:,idx],t,x,y,s,RED if not j else PURPLE,c)
        if t<1-1e-6:
            step=min(int(round(t,6)*10),9)
            u,v=position(False,t)[idx]
            a,b=V[step,idx]
            g.arrow((x+s*u,y-s*v),(x+s*(u+a*.182),y-s*(v+b*.182)),GOLD,5,15)


def plane(angle,t):
    yaw=angle*1.04
    return np.array([[19.7*cos(yaw)/cos(yaw*.7),-6.8*angle],[0,-19.7/cos(yaw*.87)]]),np.array([118+1684*t,729+(t-.5)*32*angle])


def face(g,angle,t,hue,pts,opacity,highlight=False):
    m,base=plane(angle,t)
    def proj(x,y):
        return base+np.array([x,y])@m
    frame=[proj(x*3.51,y*3.51) for x,y in ((1,1),(1,-1),(-1,-1),(-1,1),(1,1))]
    g.c.move_to(*frame[0])
    for u in frame[1:]:g.c.line_to(*u)
    g.color(PANEL,.98 if highlight else .76)
    g.c.fill()
    g.line(frame,hue,4 if highlight else 2,.95)
    for i in (-2,0,2):
        g.line([proj(-3.5,i),proj(3.5,i)],AXIS,1.7,.62)
        g.line([proj(i,-3.5),proj(i,3.5)],AXIS,1.7,.62)
    loc=pts@m+base
    for j in range(2):
        g.color(COL[j],opacity)
        for x,y in loc[j*500:(j+1)*500]:
            g.c.arc(x,y,1.78,0,TAU)
            g.c.fill()


@lru_cache(8)
def all_layers(angle,phase):
    g=Canvas()
    g.box(0,0,W,H,BG)
    for n,u in enumerate(MARKS):
        face(g,angle,u,"496786",PATH[n],.79 if n<=phase else .54)
        m,base=plane(angle,u)
        if n<phase:
            for j,idx in enumerate((BLUE_ID,GREEN_ID)):
                pt=base+PATH[n,idx]@m
                g.arrow(pt,pt+.29*V[n,idx]@m,COL[j],3.3,10,.9)
    return g.s


def layers(g,angle,k,trace=True):
    t=TS[k]
    phase=int(round(t,6)*10)
    g.c.save()
    g.c.rectangle(0,574,W,393)
    g.c.clip()
    g.c.set_source_surface(all_layers(angle,phase))
    g.c.paint()
    g.c.restore()
    m,base=plane(angle,t)
    face(g,angle,t,RED,position(False,t),.77,True)
    for j in range(2):
        for q,v in zip(Q[j*2::6],MAT[k,j,j*2::6]):
            start=q@m+base
            g.arrow(start,start+.23*v@m,COL[j],2.1,7,.8)
    if trace:
        for j,idx in enumerate((BLUE_ID,GREEN_ID)):
            hist=[]
            for n,u in enumerate(MARKS):
                if u>t+1e-7:break
                a,b=plane(angle,u)
                hist.append(PATH[n,idx]@a+b)
            now=position(False,t)[idx]@m+base
            g.line(hist+[now],BG,9)
            g.line(hist+[now],(RED,PURPLE)[j],4.5)
            for pt in hist:
                g.dot(*pt,6,COL[j])
            g.ring(*now,COL[j],.63)
    g.arrow((55,885),(1870,885),MUTED,3,19)
    g.line([(118,885),(base[0],885)],RED,5)
    for n,u in enumerate(MARKS):
        x=118+1684*u
        g.dot(x,885,7,RED if n<=phase else MUTED)
        T(g,x,933,f"{u:g}",37,INK,face="num")
    pulse(g,base[0],885,10,RED)


def fields(g,i,p):
    if i<2 or i>=14:
        train=i>=14
        header(g,"E03","训练集能提供什么？" if train else "从噪声到月牙的速度场","上月牙与下月牙   /   各 500 点")
        grid(g,541,474,99,4,3)
        t=ease(p) if i==0 else 0
        if not train:
            cloud(g,t,541,474,94)
            draw_path(g,PATH[:,98],t,541,474,94)
            eq(g,"velocity",1413,386,689)
            T(g,1413,250,"网络输入和输出",45,BLUE)
            T(g,1413,539,"位置、时刻、类别",42,MUTED)
            T(g,1413,654,"输出一个速度向量",43,RED)
            clockbar(g,t)
        else:
            g.cloud(X1,541,474,146,5.4,.9)
            T(g,1425,290,"位置  +  类别",54,BLUE)
            T(g,1425,461,"监督速度从哪里来？",45,RED,a=1 if i==15 else .24)
            T(g,1425,635,"已有数据中没有速度标签",38,MUTED)
            T(g,543,846,"双月训练样本",43)
        return
    t=mix_time(i,p,{2:(0,0),3:(0,.18),4:(.18,.4),5:(.4,.4),6:(.4,.4),
                       7:(0,0),8:(0,.1),9:(.1,.15),10:(.15,.25),11:(.25,.5),
                       12:(.5,.7),13:(.7,1)})
    k=int(np.argmin(abs(TS-t)))
    t=TS[k]
    focus=5<=i<=6
    header(g,"E03","同一点，换个类别" if focus else "速度随位置、时刻和类别改变" if i<7 else "轨迹连起各时刻的分布",
           f"模型速度场    /    t = {t:.2f}")
    for j,x in enumerate((490,1430)):
        h=568 if i<7 else 435
        y=420 if i<7 else 342
        box(g,x-423,128,846,h)
        g.c.save()
        g.c.rectangle(x-416,138,832,h-20)
        g.c.clip()
        arrow_field(g,j,k,x-48,y,114 if i<7 else 91,ease(2*p-.2) if i==2 else 1,focus)
        g.c.restore()
        g.text(x+268,190,heading(j),39,COL[j])
        if focus:
            a,b=MAT[k,j,ORIGIN]
            g.text(x+254,286,"原点放大",33,MUTED)
            g.dot(x+320,429,86,BG)
            g.line([(x+255,429),(x+385,429)],AXIS,3)
            g.line([(x+320,365),(x+320,493)],AXIS,3)
            g.arrow((x+320,429),(x+320+60*a,429-60*b),GOLD,8,22)
            g.dot(x+320,429,9,GOLD)
            T(g,x+320,580,"左上" if not j else "右下",43,GOLD)
            if i==j+5:
                g.box(x-423,128,846,h,None,COL[j],20,4)
        elif i>=7:
            g.text(x+269,359,"跟踪点",34,INK)
            g.ring(x+329,431,COL[j],.95)
    if i<7:
        if focus:
            T(g,960,829,"同一位置  (0, 0)      ·      同一时刻  0.4      ·      两个类别",46,INK)
        else:
            T(g,960,750,"同一网格，同一速度尺度",38,INK)
            clockbar(g,t,841)
    else:
        layers(g,ease(p) if i==7 else 1,k)


def crossing(g,p,hidden=False,x0=178,x1=1742,y=526,h=226):
    for x,t in ((x0,"0"),((x0+x1)/2,"0.5"),(x1,"1")):
        g.line([(x,y-h-28),(x,y+h+29)],AXIS,3,.8,True)
        T(g,x,y+h+73,"t = "+t,35,MUTED)
    g.line([(x0,y),(x1,y)],AXIS,3)
    for j,c in enumerate((BLUE,JADE)):
        a=(-1)**j*h
        start=(x0,y+a)
        end=(x1,y-a)
        g.line([start,end],c,6,.8)
        if not hidden:
            T(g,x0-58,y+a,"−1" if not j else "+1",34,c)
            T(g,x1+58,y-a,"+1" if not j else "−1",34,c)
        q=(interp(x0,x1,p),y+(1-2*p)*a)
        g.ring(*q,c,.9)
    if hidden:
        for x in (x0,x1):
            g.box(x-25,y-h-19,50,2*h+38,BG,AXIS,6)
            T(g,x,y,"?",37,MUTED)


def training(g,i,p):
    if i<=3:
        header(g,"E04","理想速度是监督目标","Flow Matching")
        eq(g,"fm",960,361,1435)
        for j,(x,tag,col) in enumerate([(780,"模型预测",BLUE),(1363,"理想速度",RED)]):
            g.arrow((x,618),(x,467),col,5,18,ease((i+p-.8*j)*2))
            T(g,x,690,tag,46,col)
        if i==3:
            T(g,960,871,"理想速度未知",46,RED,a=ease(p*3))
        else:
            T(g,960,864,"按样本取平均，比较两个速度向量的平方误差",39,MUTED)
    elif i<=11:
        header(g,"E04","给一对点连一条匀速直线","训练插值   /   上月牙示例")
        cx,cy,s=531,492,202
        x0=np.array([cx-s,cy+s])
        x1=np.array([cx+s,cy-s])
        grid(g,cx,cy,s,2,1)
        show0=1 if i>5 or i==4 else ease((p-.43)*3)
        g.line([x0,x1],AXIS,5,show0,True)
        g.dot(*x0,13,RED,show0)
        g.dot(*x1,13,BLUE)
        T(g,x0[0],x0[1]+73,"起点 (−2, −1)",37,RED,a=show0)
        T(g,x1[0],x1[1]-69,"终点 (0, 1)",37,BLUE)
        t={4:0,5:0,6:ease(p),7:0,8:.5*ease(1.3*p),9:.5,10:.5,11:.37*ease(p*1.7)}[i]
        if i>=6:
            now=x0+(x1-x0)*t
            g.arrow(x0,now,RED,7,22)
            g.ring(*now,BLUE,1.1)
            T(g,cx-179,cy-55,"(−1, 0)" if i in (8,9,10) else f"t = {t:.2f}",36,INK)
        if i>=9:
            q=1 if i>9 else ease(2*p)
            r=1 if i>9 else ease(2*p-1)
            g.arrow(x0,(x0[0]+2*s*q,x0[1]),JADE,5,19)
            g.arrow((x1[0],x0[1]),(x1[0],x0[1]-2*s*r),JADE,5,19)
            T(g,cx,cy+153,"+2",38,JADE)
            T(g,cx+s+67,cy,"+2",38,JADE)
        eq(g,"sampling",1410,256,868)
        eq(g,"xt",1410,430,641,1 if i>=6 else .29)
        eq(g,"derivative",1410,640,575,1 if i>=9 else .29)
        T(g,1410,828,"U = (2, 2)" if 9<=i<=10 else "位置随 t 变化，速度恒定" if i<11 else "一次随机抽样示意   t = 0.37",40,JADE)
    elif i<=17:
        header(g,"E04","只替换监督目标","相同输入  (xt, t, c)")
        g.text(100,226,"理想速度",42,RED)
        g.text(100,377,"配对速度",42,JADE)
        eq(g,"fm",1094,222,1194)
        eq(g,"cfm",1072,374,1238)
        box(g,74,478,1770,305)
        active=0 if i==12 else 1 if i==13 and p<.55 else 2 if i<=15 else 1
        for j,line in enumerate(CODE):
            if j==active:g.box(103,500+91*j,1710,77,"1E394F",r=9)
            g.text(136,538+91*j,line,46,JADE if j==active else INK,"mono",limit=1652)
        T(g,960,877,("根据当前位置、时刻和类别预测速度" if i<14 else "Conditional Flow Matching   /   CFM" if i<16 else
                     "选定终点构造标签，类别 c 是另一项条件" if i==16 else "没有类别时，仍可使用相同的配对标签"),42,RED)
    else:
        header(g,"E04","两条训练直线在同一时刻相交","转到一维示例")
        crossing(g,.5*(ease(p) if i==18 else 1))
        T(g,960,183,"同一位置，同一时刻，两个速度",42,RED)
        if i>=19:
            for j,col in enumerate((BLUE,JADE)):
                g.arrow((960,526),(1112,526+(-1 if not j else 1)*44),col,7,22)


def euler(g,i,p):
    if i<6:
        t=mix_time(i,p,{0:(0,0),1:(0,0),2:(0,0),3:(0,.1),4:(.1,.1),5:(.1,1)})
        k=int(np.argmin(abs(TS-t)))
        t=TS[k]
        n=min(9,int(round(t,6)*10))
        header(g,"E08","每一步都要重新读速度",f"欧拉法   /   t = {t:.2f}")
        box(g,74,132,830,424)
        grid(g,494,342,61,6,3)
        cloud(g,t,494,342,61,a=.74,r=3.5)
        pt=draw_path(g,PATH[:,BLUE_ID],t,494,342,61)
        if t<1:
            start=PATH[n,BLUE_ID]
            v=V[n,BLUE_ID]
            g.arrow((494+61*start[0],342-61*start[1]),(494+61*(start[0]+.38*v[0]),342-61*(start[1]+.38*v[1])),GOLD,6,17)
        eq(g,"update",1384,216,801)
        def fmt(a):return f"({a[0]:.2f}, {a[1]:.2f})"
        for j,(tag,text,col) in enumerate([("位置",fmt(pt),BLUE),("速度",fmt(v) if t<1 else "停止更新",JADE),("步长","0.10",RED)]):
            g.text(1021,329+j*88,tag,39,MUTED)
            g.text(1241,329+j*88,text,42,col)
        layers(g,1,k)
    elif i<10:
        t=mix_time(i,p*(1.95 if i==9 else 1),{6:(0,.24),7:(.24,.53),8:(.53,.81),9:(.81,1)})
        header(g,"E08","从同一批噪声出发",f"模型生成    /    t = {t:.2f}")
        split_cards(g,["走 2 步  /  步长 0.5","走 10 步  /  步长 0.1"])
        for seq,x in [(PATH2,489),(PATH,1431)]:
            n=len(seq)-1
            step=min(n-1,int(n*t))
            z=interp(seq[step],seq[step+1],n*t-step)
            grid(g,x,490,75,5,3)
            g.cloud(z,x,490,75,4.05,.76 if i==9 else .38)
            draw_path(g,seq[:,98],t,x,490,75)
            if t<1:
                a,b=seq[step:step+2,98]
                g.arrow((x+75*a[0],490-75*a[1]),(x+75*b[0],490-75*b[1]),GOLD,5,15)
            for j in range(n):
                g.dot(x+(j-(n-1)/2)*53,729,8,GOLD if t>=j/n else AXIS)
            if i in (7,8):
                g.box(x+137,264,259,429,BG,LINE,14)
                T(g,x+264,312,"轨迹放大",35,MUTED)
                draw_path(g,seq[:,98],t,x+254,388,139)
                left,right=seq[step:step+2,98]
                g.arrow((x+254+139*left[0],388-139*left[1]),
                        (x+254+139*right[0],388-139*right[1]),GOLD,5,14)
        clockbar(g,t,847)
    else:
        header(g,"E08","配对直线与模型轨迹","二维示例")
        split_cards(g,["训练  /  一对点的匀速直线","生成  /  随位置和时刻更新"])
        for n,(x,seq) in enumerate(((489,np.stack((X0[0],X1[0]))),(1431,PATH[:,98]))):
            grid(g,x,468,117,3,2)
            t=1 if i>10 and not n else ease(p) if n==i-10 else 0
            g.line([(x+117*a,468-117*b) for a,b in seq],AXIS,5,.9,True)
            draw_path(g,seq,t,x,468,117,RED if not n else JADE)
        T(g,960,875,"只在训练时提前知道配对终点",45,RED)


def animate(g,name,i,p):
    {"E03":fields,"E04":training,"E08":euler}[name](g,i,p)
