"""Velocity interfaces and architecture. Only the two named velocity tensors are measured."""
from design import *
from images import cat,triplet

DV=np.load(ASSETS/"digits.npz")["v"]
K=23
IDX=17


def link(g,a,b,q,c=BLUE,w=5,head=18):
    u,v=np.asarray(a),np.asarray(b)
    g.line([u,v],AXIS,2.6)
    if q>0:
        end=u+(v-u)*clamp(q)
        g.arrow(u,end,c,w,head)
        if q<1:pulse(g,*end,7,c)


def view(g,x,y,w,text,col=INK,sz=37,op=1):
    g.box(x-w/2,y-37,w,74,PANEL,col,14,2.5,op)
    T(g,x,y,text,sz,col,w-14,a=op)


def velocity_map(g,x,y,w,idx=IDX,k=K,f=1):
    v=DV[k,idx]
    s=w/28
    g.box(x-w/2,y-w/2,w,w,PANEL,LINE,4)
    for r,c in np.ndindex(28,28):
        val=v[r,c]
        alpha=min(1,.08+abs(float(val))*.35)*clamp(f*1.8-.8*c/27)
        g.box(x-w/2+s*c,y-w/2+s*r,s-.7,s-.7,JADE if val>0 else PURPLE,a=alpha)


def interface(g,i,p):
    header(g,"E10","速度网络的结构随数据而变" if i==0 else "速度与当前位置同形","手写数字    /    已保存的采样")
    if i==0:
        f=ease(1.6*p-.12)
        for j,c in enumerate(COL):
            x=377+583*j
            if j==1:
                picture(g,round(50-(50-K)*f),IDX,x,455,398,JADE)
            elif j==0:
                picture(g,50,7 if f<.5 else IDX,x,455,398,BLUE)
            else:
                if f<.5:picture(g,50,27,x,455,398,RED)
                else:velocity_map(g,x,455,398,f=2*f-1)
            T(g,x,764,("生成结果","当前位置","当前引导速度")[j],44,c,a=ease(3*p-1.1))
        T(g,960,886,"从中间的 7 回到第 23 步",42,INK)
        return
    eq(g,"io",960,204,796)
    picture(g,K,IDX,351,505,378,BLUE,True)
    T(g,351,785,"位置   28 × 28",45,BLUE)
    f=0 if i==1 else ease((p-.21)*2.2)
    g.box(740,428,440,164,PANEL,JADE,20,3)
    T(g,960,484,"速度网络",48,INK)
    T(g,960,549,"条件引导后",32,MUTED)
    view(g,818,345,241,"t = 0.46",GOLD)
    view(g,1102,345,241,"条件  7",RED)
    link(g,(549,505),(730,505),ease(1.3*p) if i==1 else 1.)
    for x,c in ((818,GOLD),(1102,RED)):link(g,(x,383),(x,425),f,c)
    link(g,(1186,505),(1368,505),ease(2*f),JADE)
    velocity_map(g,1569,505,378,f=clamp(2*f-.7))
    T(g,1569,785,"速度   28 × 28",45,JADE)
    T(g,960,683,"每个像素一个速度",40,INK,511,a=f)
    T(g,960,898,"绿色调亮    /    紫色调暗    ·    此处显示第 09 节的引导速度",36,MUTED)


def moon(g,i,p):
    header(g,"E10","MLP    低维坐标直接进全连接层","双月    /    网络结构简图")
    h=0 if i==3 else ease(1.28*p) if i==4 else 1
    q=0 if i<5 else ease(1.24*p)
    x0=PATH[4,98]
    vel=V[4,98]
    for cx in (285,1635):
        grid(g,cx,477,85,2,2)
        dot=np.array([cx,477])+x0*[85,-85]
        if cx>900:
            g.arrow(dot,dot+vel*[85,-85]*ease((q-.6)*2.5),JADE,10,27)
            pulse(g,*dot,11,GOLD)
        else:
            g.cloud(position(False,.4),cx,477,85,2.7,.23)
            # The highlighted point is plotted with the same 85 px/unit as the other samples.
            dot=np.array([cx,477])+x0*[85,-85]
            pulse(g,*dot,12,GOLD)
    T(g,285,202,"当前位置",46,BLUE)
    T(g,1635,202,"预测速度",46,JADE)
    T(g,285,756,f"({x0[0]:+.2f},  {x0[1]:+.2f})",39,INK)
    T(g,1635,756,f"({vel[0]:+.2f},  {vel[1]:+.2f})",39,JADE,a=q)
    view(g,746,192,317,"时间  t = 0.4",GOLD,36)
    view(g,1174,192,317,"类别  上月牙",RED,36)
    T(g,960,192,"+",44,INK)
    for j in range(2):
        link(g,(746+j*428,231),(646,362+j*57),h,(GOLD,RED)[j],4)
    verts=[[(x,525+(m-(n-1)/2)*56) for m in range(n)] for x,n in zip((646,836,1015,1194,1360),(6,7,7,7,2))]
    link(g,(479,550),(617,550),1,BLUE)
    for j,(aa,bb) in enumerate(zip(verts,verts[1:])):
        s=clamp(4*q-j)
        for a in aa:
            for b in bb:
                g.line([a,b],AXIS,1.65,.76)
                if s>0:g.line([a,np.array(a)+(np.array(b)-a)*s],JADE,2,.53)
    for j,col in enumerate(verts):
        for m,(u,v) in enumerate(col):
            color=JADE if j and 4*q>=j else BLUE if j or m>=4 else GOLD if h>0 else MUTED
            g.dot(u,v,13,BG)
            g.dot(u,v,9.7,color)
    T(g,661,780,"2 + 64",35,GOLD)
    T(g,1015,780,"128 × 3 层",35,BLUE)
    T(g,1360,780,"2",35,JADE)
    T(g,960,895,("一维数轴可省去条件    /    低维运动轨迹也可使用 MLP",
                  "时间编码与类别嵌入相加，再与两个坐标拼接","箭头取自双月模型    /    每层只画部分单元")[i-3],38,INK)


def flatten(g,i,p):
    header(g,"E10","图像拉平后，邻居隔了多远？","按行展开    /    8 × 8 局部示意")
    z=DIGITS[50,7][6:14,10:18]
    r=ease((p-.09)*1.53) if i==6 else 1.
    u=0 if i==6 else ease(p*1.38)
    for k in range(64):
        y,x=divmod(k,8)
        a=interp(960+56*(x-3.5),153+25.6*k,r)
        b=interp(455+56*(y-3.5),408-126*u,r)
        sz=interp(52,22,r)
        col=GOLD if k in (27,35) else BLUE
        op=1 if col==GOLD else .2+.74*clamp((z[y,x]+1)*.5)
        g.box(a-sz/2,b-sz/2,sz,sz,col,r=3,a=op)
    if i==6:
        T(g,960,161,"把上下相邻的两个格子标成黄色",40,GOLD)
        if r>.66:
            f=clamp((r-.66)/.34)
            for k in (27,35):
                x=153+25.6*k
                g.line([(x,427),(x,507)],GOLD,3,f)
            g.line([(844,507),(1049,507)],GOLD,4,f)
            T(g,947,584,"索引相差 8",45,GOLD,a=f)
        T(g,960,781,"全连接层没有显式的二维邻域结构",46,INK)
        T(g,960,880,"宽度是 1,024 时，上下邻居的索引相差 1,024",37,MUTED)
    else:
        T(g,960,162,"一张 1,024 × 1,024 的 RGB 图",42,INK)
        for j in range(15):
            x=316+j*92
            for k in range(0,64,2):
                a=np.array((153+25.6*k,426-126*u))
                b=np.array((x,582))
                g.line([a,a+(b-a)*u],BLUE,1.4,.23)
            g.dot(x,582,11,JADE,u)
        T(g,960,657,"第一层    /    1,024 个输出单元",38,JADE,a=u)
        T(g,960,785,"3,145,728  ×  1,024  ≈  32.2 亿个权重",49,GOLD,a=u)
        T(g,960,886,"仅计算第一层的权重，不含偏置",35,MUTED)


@lru_cache(3)
def pooled(n):
    d=28//n
    data=DIGITS[50,IDX].reshape(n,d,n,d)
    return data.mean(axis=(1,3)).repeat(d,0).repeat(d,1)


def unet(g,i,p):
    title=["U-Net    保留二维空间结构","下采样    小网格，感受野更大","上采样    恢复网格分辨率",
           "跳跃连接    直接传递同一位置的细节","时间与类别    逐通道调节特征"][i-8]
    header(g,"E10",title,"手写数字    /    中间特征示意")
    cells=[(257,355,280,28),(617,531,206,14),(960,677,154,7),(1303,531,206,14),(1663,355,280,28)]
    stage=0 if i==8 else 2*ease(1.14*p) if i==9 else 2+2*ease(p*1.13) if i==10 else 4
    if i==12:
        eq(g,"film",960,182,723)
        T(g,960,268,"FiLM   /   缩放与偏移",36,GOLD)
        q=ease(1.4*p)
        for j,(x,y,w,n) in enumerate(cells):
            a=np.array((960.,304.)); b=np.array((x,y-w/2-10))
            if j in (0,4):a=np.array((960+(j-2)*188,209))
            g.line([a,b],GOLD,2.5,.6,True)
            pulse(g,*(a+(b-a)*q),8,GOLD)
    for j in range(4):
        x,y,w,_=cells[j]
        u,v,h,_=cells[j+1]
        link(g,(x+w/2+12,y),(u-h/2-12,v),clamp(stage-j),BLUE if j<2 else JADE,6,21)
    for j,(x,y,w,n) in enumerate(cells):
        visible=1 if not j else clamp(stage-j+1)
        col=BLUE if j<2 else JADE if j>2 else GOLD
        for k in (2,1):
            g.box(x-w/2+12*k,y-w/2-12*k,w,w,PANEL,col,4,2,.14+visible*.38)
        g.box(x-w/2,y-w/2,w,w,BG,AXIS,5)
        image(g,pooled(n),x,y,w,True,.08+.92*visible)
        for k in range(1,n):
            for d in (0,1):
                a=(k/n-.5)*w
                line=[(x+a,y-w/2),(x+a,y+w/2)] if d else [(x-w/2,y+a),(x+w/2,y+a)]
                g.line(line,GRID,1.1,.55)
        g.box(x-w/2,y-w/2,w,w,None,col,4,3,.3+.7*visible)
        T(g,x,y+w/2+51,f"{n} × {n}",39,col)
        if i==9 and j<=2 and visible>.45:
            size=(1,2,4)[j]*10
            g.box(257+25-size/2,355-52-size/2,size,size,None,GOLD,2,3)
    if i==11:
        for j in range(2):
            x,y,w,_=cells[j]
            xx=1920-x
            yy=y-w/2-48
            reveal=ease((p-.23*j)*2.3)
            g.line([(x,yy+15),(x,yy),(xx,yy),(xx,yy+15)],GOLD,3,.45,True)
            link(g,(x,yy),(xx,yy),reveal,GOLD,6,22)
            if reveal>.01:
                u=interp(x,xx,reveal)
                pulse(g,u,yy,11,GOLD)
                for a in (x,xx):g.box(a+10,y-72,45,45,None,GOLD,4,4,reveal if a==xx else 1)
        T(g,960,240,"Skip Connection",43,GOLD)
    elif i!=12:
        T(g,960,206,("手写 7    /    28 × 28","每个格子对应更大的输入区域","低分辨率特征传回高分辨率")[i-8],42,INK,879)
        T(g,960,291,"空间尺寸    28 → 14 → 7 → 14 → 28",37,MUTED)
    T(g,960,905,("中间层用手写 7 的缩略图示意    /    网络最终预测的是速度",
                  "下采样时，空间尺寸缩小，感受野扩大","先恢复尺寸，再融合浅层细节",
                  "相同分辨率的特征沿通道拼接","数字示例采用偏移    /    AdaGN 还可对归一化特征做缩放")[i-8],38,INK)


def draw_cat(g,x,y,w,variant=0):
    g.c.save()
    g.c.translate(x,y)
    g.c.scale(w/308,w/308)
    cat(g,0,0,variant)
    g.c.restore()


def patch(g,k,x,y,w,mode=0,frame=0):
    # Four columns by three rows. The same index always denotes the same spatial block.
    row,col=divmod(k,4)
    h=w*58/77
    g.c.save()
    g.c.rectangle(x-w/2,y-h/2,w,h)
    g.c.clip()
    if mode:
        g.box(x-w/2,y-h/2,w,h,PANEL)
        for m in range(4):
            for n in range(3):
                f=sin(1.3*k+m*3+n*4)
                g.box(x-w/2+m*w/4,y-h/2+n*h/3,w/4-1,h/3-1,JADE if f>0 else PURPLE,a=.28+.63*abs(f))
    else:
        draw_cat(g,x+(1.5-col)*w,y+(1-row)*h,4*w,0 if frame<0 else frame)
        if frame<0:
            g.c.push_group()
            draw_cat(g,x+(1.5-col)*w,y+(1-row)*h,4*w,2)
            g.c.pop_group_to_source()
            g.c.paint_with_alpha(-frame)
    g.c.restore()
    g.box(x-w/2,y-h/2,w,h,None,JADE if mode else BLUE,0,2)


def transformer(g,i,p):
    header(g,"E10","DiT    把网格切成图像块" if i<=14 else "视频    同时沿空间和时间切块" if i==15 else
           "MMDiT    图像与文字一起做注意力" if i<18 else "把每块的速度放回原位",
           "文生图与视频    /    原理示意")
    if i==15:
        for j in range(3):
            x=411+j*539
            draw_cat(g,x,450,453,j%2)
            g.box(x,407,113,85,None,GOLD,2,5)
            T(g,x,665,f"第 {j+1} 帧",38,INK)
            if j<2:link(g,(x+229,450),(x+306,450),ease(3*p-j),GOLD,4)
            if p>.18:
                q=ease((p-.18)*1.77)
                u=interp(x+57,960+18*j,q)
                v=interp(450,798-16*j,q)
                patch(g,6,u,v,113,frame=j%2)
        T(g,960,189,"同一空间位置，收集相邻的几帧",44,INK)
        T(g,960,905,"时空块    →    视频 Token    /    以 Sora 的分块方式为例",41,GOLD)
        return
    if i<16:
        q=0 if i==13 else clamp(1.33*p)
        gap=10*ease(1.5*p) if i==13 else 10
        T(g,960,187,"图像块保留位置信息    /    以 12 块为例",40,INK)
        for k in range(12):
            r,c=divmod(k,4)
            x=interp(960+(c-1.5)*(204+gap),168+k*144,ease((q-.2)/.48))
            y=interp(511+(r-1)*(204*58/77+gap),485,ease((q-.68)/.32))
            patch(g,k,x,y,interp(204,124,ease(q/.23)))
            if q>.87:T(g,x,598,str(k+1),33,MUTED,a=clamp((q-.87)*8))
        T(g,960,853,"SD3、FLUX.1 等采用 Transformer 骨干" if i==13 else "Patch    图像块    →    Token    带有位置的向量",41,BLUE)
        return
    q=ease((p-.02)*2.05) if i==17 else int(i>17)
    r=clamp((p-.37)*2.14) if i==18 else 0.
    if i<18:
        T(g,960,175,"预训练文本编码器    /    CLIP 与 T5",40,INK)
        for j,word in enumerate(("一只","趴在","窗边","的","橘色","猫")):
            x=325+254*j
            view(g,x,290,211,word,RED if j>3 else MUTED)
            for k in range(12):
                u=168+k*144
                strong=(j>=4 and k in (4,5,6,7,9,10)) or (j==2 and k in (0,1,2,3))
                if q>0:
                    end=np.array((x,331))+np.array((u-x,245))*q
                    g.line([(x,331),end],GOLD if strong else BLUE,4 if strong else 1.8,.90 if strong else .22)
                    if strong and q<1:pulse(g,*end,6,GOLD)
        T(g,960,795,"文字与图像分别投影    /    联合注意力",40,GOLD)
        T(g,960,893,"以 SD3 为例    ·    连线与分词均为示意",35,MUTED)
    else:
        eq(g,"adaln",960,184,951)
        T(g,960,271,"时间 t 控制缩放和偏移",39,GOLD)
        T(g,960,900,"速度图与当前潜特征同形",42,JADE)
    for k in range(12):
        a,b=divmod(k,4)
        x=interp(168+k*144,960+(b-1.5)*194,ease((r-.35)/.42))
        y=interp(645,568+(a-1)*146,ease(r/.35))
        patch(g,k,x,y,interp(124,193.5,ease((r-.78)/.22)),int(i==18 and p>.15+k*.023),-1. if i==16 else -(1-ease((p-.41)*2.2)) if i==17 else 0)
        if i==17 and k in (4,5,6,7,9,10):g.box(x-65,y-50,130,100,None,GOLD,2,5,q)


def summary(g,i,p):
    header(g,"E10","数据结构决定骨干网络","输出始终与位置同形")
    for j,(title,name,col) in enumerate((("语音","一维 U-Net 或 Transformer",BLUE),("分子与三维点云","等变图网络",JADE))):
        x=510+900*j
        T(g,x,211,title,48,col)
        if j==0:
            for k in range(56):
                yy=12+130*sin(k*.21)**2*(.65+.35*sin(k*2.3-4*(i+p)))
                a=x+(k-27.5)*12
                g.line([(a,470-yy),(a,470+yy)],BLUE,7,.86)
        else:
            coords=[(-208,28),(-101,-64),(0,0),(99,-110),(188,-17),(152,97),(42,129)]
            angle=(i+p-19)*.43
            rot=np.array([[cos(angle),sin(angle)],[-sin(angle),cos(angle)]])
            pts=np.array(coords)@rot+[x,456]
            for a,b in [(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,2)]:
                g.line([pts[a],pts[b]],AXIS,8)
            for k,u in enumerate(pts):
                pulse(g,*u,15,JADE)
                g.arrow(u,u+np.array([20,45*(-1)**k])@rot,GOLD,5,15)
        T(g,x,712,name,43,INK)
    eq(g,"io",960,865,702)


def animate(g,name,i,p):
    if name=="E11":
        from highres import scene
        scene(g,i,p)
    elif i<=2:interface(g,i,p)
    elif i<=5:moon(g,i,p)
    elif i<8:flatten(g,i,p)
    elif i<13:unet(g,i,p)
    elif i<19:transformer(g,i,p)
    else:summary(g,i,p)
