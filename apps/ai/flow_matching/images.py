"""Pixel planes, conditional examples, the full MNIST grid and the recap."""
from design import *


def triplet(g,k,size=382,y=455,focus=None,labels=None):
    for j,x in enumerate((377,960,1543)):
        picture(g,k,SEVEN[j],x,y,size,COL[j] if focus in (None,j) else None)
        if labels:
            T(g,x,y+size/2+85,labels[j],43,COL[j])


def start(g,i,p):
    titles=["同一个要求，写三个七","三种笔迹","三张不同的噪声图","Flow Matching　流匹配","从噪声出发","哪些像素该变亮？"]
    header(g,"E01",titles[i],"手写数字  /  模型生成")
    if i<2:
        j=min(2,int(max(0,p-.08)*3.27)) if i else None
        triplet(g,50,425,450,j,["横画稍长","拐角较尖","略向一侧倾斜"])
        T(g,960,876,"相同的类别条件  7",42)
    elif i==2:
        triplet(g,round(50*(1-ease(p*1.6))),402,462,None,["噪声 A","噪声 B","噪声 C"])
        T(g,960,879,"变化的是起始噪声",42)
    elif i<5:
        fraction=0 if i==3 else ease(p)
        triplet(g,round(50*fraction),426,458)
        T(g,960,768,"从随机噪声生成新样本" if i==3 else f"第 {round(50*fraction)} 步  /  共 50 步",43,JADE)
        clockbar(g,fraction,858,"进度")
    else:
        k=round(ease(p)*28)
        for j,(x,label,a) in enumerate([(401,"当前像素",DIGITS[k,7]),(965,"每一步的变化",DIGITS[k+1,7]-DIGITS[k,7]),(1526,"目标类别 7",DIGITS[-1,7])]):
            if j!=1:
                image(g,a,x,447,402,True)
            else:
                for r in range(28):
                    for c in range(28):
                        g.box(x-196+c*14,251+r*14,13,13,JADE if a[r,c]>0 else PURPLE,a=clamp(abs(float(a[r,c]))*17))
            T(g,x,743,label,41)
        g.arrow((623,448),(743,448),MUTED,5,19)
        g.arrow((1180,448),(1300,448),MUTED,5,19)
        T(g,776,878,"绿色  调亮",38,JADE)
        T(g,1146,878,"紫色  调暗",38,PURPLE)


def cat(g,x,y,variant):
    """An original diagram of a latent text-to-image example, not a model output."""
    g.box(x-154,y-87,308,174,"1E4868",r=9)
    for u in (-113,38):
        g.line([(x+u,y-85),(x+u,y+60)],"89BFCF",5)
    g.line([(x-154,y-41),(x+154,y-41)],"89BFCF",5)
    g.dot(x+102,y-47,22,"FFE39A")
    g.box(x-154,y+57,308,30,"856145",r=3)
    orange="F7A250" if variant<2 else "DDE8F7"
    g.box(x-72,y-3,155,65,orange,r=31)
    xx=x-61
    yy=y+(1 if variant!=1 else 15)
    for sign in (-1,1):
        g.line([(xx+sign*25,yy-13),(xx+sign*30,yy-39),(xx+sign*7,yy-20)],orange,11)
    g.dot(xx,yy,36,orange)
    for u in (-14,14):
        g.line([(xx+u-5,yy),(xx+u+5,yy-1)],BG,4)
    g.dot(xx,yy+9,4,BG)
    g.box(x-108,y+45,65,15,"FFE6C1",r=7)
    tail=[(x+65,y+39),(x+104,y+41),(x+121,y+31),(x+121,y+8),(x+105,y-4)]
    if variant==1:
        tail=[(x+64,y+47),(x+110,y+45),(x+133,y+54),(x+129,y+77)]
    g.line(tail,orange,17)
    for u in (0,25,50):
        g.line([(x+u,y+4),(x+u-8,y+18)],"AA6035" if variant<2 else MUTED,5)


def conditions(g,i,p):
    same=i<14
    j=0 if same else 1 if i==14 or p<.38 else 2
    phase=ease((p-.38)*2) if j==2 else ease(p*1.7) if i in (12,14) else 1.
    header(g,"E02","给定条件，结果仍可以不同" if j<2 else "固定噪声，换一个条件","文生图为原理示意")
    for x,label in ((270,"初始噪声"),(940,"生成条件"),(1609,"结果")):
        T(g,x,174,label,38,MUTED)
    for r,y in enumerate((317,561,809)):
        g.line([(470,y+48),(1374,y+48)],AXIS,4)
        g.arrow((470,y+48),(470+904*phase,y+48),COL[r],5,17)
        pulse(g,470+904*phase,y+48,9,COL[r])
    T(g,930,285,"上月牙" if j<2 else "下月牙",42,BLUE if j<2 else JADE)
    T(g,930,529,"类别 7",42,JADE)
    T(g,930,777,"一只趴在窗边的橘猫" if j<2 else "一只趴在窗边的白猫",39,RED)
    grid(g,270,311,36,4,2)
    g.ring(270+36*SWITCH[0,j,0],311-36*SWITCH[0,j,1],BLUE if j<2 else JADE,.87)
    g.cloud(PATH[-1],1614,316,64,2.45,.41*phase)
    draw_path(g,SWITCH[:,j],phase,1614,316,64,marker=BLUE if j<2 else JADE)
    idx=SEVEN[min(j,1)]
    picture(g,0,idx,270,560,168)
    picture(g,round(50*phase),idx,1614,560,168,JADE)
    for row in range(6):
        for col in range(10):
            f=.5+.46*sin(2.14*row+4.3*col+min(j,1))
            g.box(155+col*23,739+row*21,19,17,RED,a=f)
    T(g,270,912,"潜空间噪声",30,MUTED)
    if i>=13 and phase>.77:
        cat(g,1614,808,j)
    else:
        T(g,1614,809,"？",69,RED)
    T(g,945,925,"条件作用示意   ·   生成后解码",31,MUTED)


def pixels(g,i,p):
    if i>=12:
        conditions(g,i,p)
        return
    if i<5:
        header(g,"E02","两个像素可以定位一个点" if i<3 else "展开整张图的亮度值","28 × 28  /  灰度图")
        a=DIGITS[50,7].copy()
        first=.16+.68*(0 if i==0 else ease(p*1.2) if i==1 else 1)
        second=.16+.6*(0 if i<2 else ease(p*1.2))
        selected=[(10,14,first,BLUE),(15,20,second,JADE)]
        if i<3:
            for r,c,v,col in selected:
                a[r,c]=2*v-1
        image(g,a,485,488,616,True)
        for n in range(29):
            g.line([(177+n*22,180),(177+n*22,796)],AXIS,1,.7)
            g.line([(177,180+n*22),(793,180+n*22)],AXIS,1,.7)
        if i<3:
            for r,c,v,col in selected:
                g.box(177+c*22,180+r*22,22,22,None,col,1,5)
            g.arrow((1038,745),(1746,745),BLUE,5,20)
            g.arrow((1038,745),(1038,171),JADE,5,20)
            x,y=1038+652*first,745-522*second
            g.line([(1038,y),(x,y),(x,745)],MUTED,3,.9,True)
            g.ring(x,y,RED,1.25)
            T(g,1398,850,f"像素 A   {first:.2f}",41,BLUE)
            T(g,1358,188,f"像素 B   {second:.2f}",41,JADE)
            T(g,485,877,"选取两个像素  /  亮度示意",37,MUTED)
        else:
            count=round(784*(ease(p) if i==3 else 1))
            for m,v in enumerate(a.flat):
                y,x=divmod(m,49)
                if m<count:
                    g.box(940+x*17,300+y*20,14,17,BLUE,a=.19+.8*clamp((v+1)*.5))
            T(g,1357,220,f"28 × 28 = {count}" if count==784 else f"已展开 {count} 个值",49,BLUE)
            T(g,1357,714,"一个 784 维向量",49,INK)
            T(g,1357,830,"按顺序展开，每格一个坐标",39,MUTED)
        return
    if i<9:
        header(g,"E02","一个样本对应一个点","双月与手写数字")
        box(g,87,164,774,568)
        box(g,1060,164,774,568)
        grid(g,474,441,131,2,2)
        cloud(g,1,474,441,135,a=.8*(ease(p*1.8) if i==5 else 1))
        a=PATH[-1,BLUE_ID]
        pt=(474+a[0]*135,441-a[1]*135)
        g.ring(*pt,BLUE,1.13 if i!=6 else 1.2+.36*sin(pi*p))
        arrow=ease(p*1.5) if i==7 else 1 if i==8 else 0
        g.arrow((pt[0]+23,pt[1]),(interp(pt[0]+23,1168,arrow),pt[1]),GOLD,6,21)
        u=ease(p*1.55) if i==5 else 1
        picture(g,50,7,interp(485,1449,u),interp(488,445,u),interp(616,464,u),BLUE)
        dim=GOLD if i==8 and p>=.5 else BLUE
        cls=GOLD if i==8 and p<.5 else MUTED
        T(g,473,810,"二维点  /  2 个坐标",44,dim,a=u)
        T(g,1449,810,"整张图  /  784 个坐标",44,dim,a=u)
        T(g,473,898,"上下两弯月牙，2 类",37,cls,a=u)
        T(g,1449,898,"数字 0 到 9，10 类",37,cls,a=u)
        return
    header(g,"E02","从一个点，到一整类样本","指定上月牙  /  模型生成")
    t=0 if i==9 else ease(p)
    g.text(88,283,["随机抽取起点","按类别生成一个样本","同时生成 500 个样本"][i-9],52,INK)
    g.text(88,441,"类别　上月牙",45,BLUE)
    g.text(88,563,f"时刻　{t:.2f}",45,RED)
    box(g,814,153,1001,615)
    grid(g,1317,458,88,5,3)
    pts=position(False,t)[:500]
    g.cloud(pts,1317,458,88,5,.76 if i==11 else .19,(BLUE,BLUE))
    draw_path(g,PATH[:,BLUE_ID],t,1317,458,88)
    clockbar(g,t)


def digits(g,i,p):
    if i<4:
        header(g,"E09","从 2 个分量，到 784 个分量","手写数字  /  类别条件")
        grid(g,440,455,114,3,2)
        t=(i+p)/4
        cloud(g,t,440,455,87,a=.37)
        draw_path(g,PATH[:,98],t,440,455,87)
        g.arrow((784,449),(1070,449),RED,6,24)
        picture(g,round(50*t),7,1458,444,503,JADE,True)
        T(g,440,772,"平面速度  /  两个方向",42,BLUE)
        T(g,1458,772,"图像速度  /  每个像素一项",42,JADE)
        T(g,960,903,"把类别固定为 7，每一步更新整张图",41,MUTED)
        return
    if i==4:
        header(g,"E09","同一个类别，三份初始噪声","数字 7    /    第 0 步")
        triplet(g,0,380,474,None,["噪声 A","噪声 B","噪声 C"])
        return
    if i==9:
        header(g,"E09","同一个类别，三种笔迹","开头的三个 7    /    模型生成")
        triplet(g,50,398,455,None,["横画稍长","拐角较尖","略向一侧倾斜"])
        return
    k=round(10*ease(p)) if i==5 else round(10+20*ease(p)) if i==6 else round(30+20*ease(p)) if i==7 else 50
    header(g,"E09","同一个类别，三种笔迹",f"类别 7    /    第 {k} 步")
    move=ease((p-.38)*1.7) if i==8 else 0.
    away=ease(move*4)
    for j,num in enumerate(range(0,51,10)):
        xx=345+267*j
        shown=k if num-10<k<num else num
        T(g,xx,195,f"第 {shown} 步",36,RED if shown<=k else MUTED,a=1-away)
        for r,z in enumerate(SEVEN):
            yy=332+215*r
            if not j:T(g,132,yy,"ABC"[r],43,COL[r],a=1-away)
            if num<=k and not (j==5 and move>0):
                image(g,DIGITS[num,z],xx,yy,186,alpha=1-away)
                g.box(xx-95,yy-95,190,190,None,COL[r] if num==k else LINE,4,3,1-away)
            elif num-10<k<num:
                picture(g,k,z,xx,yy,186,COL[r])
            elif k<num:
                g.box(xx-93,yy-93,186,186,PANEL,LINE,7)
    g.line([(345,910),(1680,910)],AXIS,6,1-away)
    g.line([(345,910),(345+26.7*k,910)],RED,6,1-away)
    pulse(g,345+26.7*k,910,11,RED,1-away)
    if move>0:
        for r,z in enumerate(SEVEN):
            xx=interp(1680,377+583*r,ease(move*1.55))
            yy=interp(332+215*r,455,ease((move-.33)/.67))
            picture(g,50,z,xx,yy,186+212*ease((move-.48)/.52),COL[r])
            T(g,377+583*r,739,("横画稍长","拐角较尖","略向一侧倾斜")[r],43,COL[r],a=ease(4*move-3))


def animate(g,name,i,p):
    {"E01":start,"E02":pixels,"E09":digits}[name](g,i,p)
