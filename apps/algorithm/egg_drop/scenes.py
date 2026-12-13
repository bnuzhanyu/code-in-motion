"""鸡蛋掉落 · 按讲稿逐句驱动的Manim 动画。"""
import inspect
import sys
from pathlib import Path
from functools import lru_cache
import numpy as np
from manim import *

APP = Path(__file__).resolve().parent
sys.path[:0] = [str(APP), str(APP.parents[2])]
import solutions
from script import ASSETS, CHAPTERS, LINES, OUTPUT, TEMPO
from tools.narrated import FONT, NarratedScene, configure_output

BG, PANEL, EDGE = "#0C1625", "#16293F", "#344965"
INK, MUTED = "#F4F7FA", "#A8BED2"
BROKE, SAFE, GOLD, MINT = "#FF946F", "#74C8FF", "#FFD36A", "#62E4BE"
config.background_color = BG
config.no_latex_cleanup = True
configure_output(OUTPUT)


def xy(x, y):
    return np.array([x, y, 0.])


@lru_cache(None)
def label(s, size, color, weight):
    return Text(s, font=FONT, font_size=size, color=color, weight=weight)


def txt(s, x=0, y=0, size=28, c=INK, w=12.5, bold=False):
    a = label(str(s), size, c, BOLD if bold else NORMAL).copy()
    if a.width > w:
        a.scale_to_fit_width(w)
    return a.move_to(xy(x, y))


def panel(x, y, w, h, stroke=EDGE, fill=PANEL, radius=.12):
    return RoundedRectangle(width=w, height=h, corner_radius=min(radius, h/3),
                            stroke_color=stroke, stroke_width=1.5, fill_color=fill,
                            fill_opacity=1).move_to(xy(x, y))


def tag(s, x, y, w, c=GOLD, h=.72, size=27):
    return VGroup(panel(x, y, w, h, c), txt(s, x, y, size, c, w-.22, True))


def focus(obj, c=GOLD, buff=.085):
    return SurroundingRectangle(obj, buff=buff, color=c, corner_radius=.09,
                                stroke_width=3.5).set_z_index(5)


def egg(x, y, h=.58):
    shell = VMobject(stroke_width=1.5, color="#FFE7B7", fill_opacity=1)
    shell.start_new_path(UP)
    shell.add_cubic_bezier_curve_to(xy(.62,1),xy(1.3,-1),DOWN)
    shell.add_cubic_bezier_curve_to(xy(-1.3,-1),xy(-.62,1),UP)
    shine = Ellipse(width=.21, height=.44, fill_opacity=1, color=WHITE,
                    stroke_width=0).rotate(-.36).move_to(xy(-.26,.33))
    return VGroup(shell, shine).scale_to_fit_height(h).move_to(xy(x,y))


def tower(n, x=-4.7, bottom=-2.55, step=None):
    step = step or min(.865, 5.24/n)
    floors = VGroup()
    for i in range(n):
        y = bottom + step * (i+.5)
        slab = panel(x,y,2.72,step-.038,radius=.055)
        win = VGroup(*[Rectangle(width=.28, height=.43*step, stroke_width=0,
                  fill_color=EDGE, fill_opacity=1).move_to(xy(x+.04+j*.45,y)) for j in range(3)])
        floors.add(VGroup(slab, txt(i+1,x-.76,y,29 if n < 10 else 26,INK,.86,True),win))
    return floors


def light(floor, color):
    return AnimationGroup(floor[0].animate.set_fill(interpolate_color(ManimColor(PANEL),
                          ManimColor(color),.21)).set_stroke(color),
                          floor[1:].animate.set_color(color))


def sweep(*anims):
    return LaggedStart(*anims, lag_ratio=.16)


def strip(labels, x, y, step=1., c=INK, h=.68, size=26):
    return VGroup(*[tag(s,x+i*step,y,step-.06,c,h,size) for i,s in enumerate(labels)])


def edge(a, b, color):
    return Line(a.get_bottom(), b.get_top(), color=color, stroke_width=2.6)


class Lesson(NarratedScene):
    speech_tempo = TEMPO

    def setup(self):
        super().setup()
        # Manim 解析字形会创建并删除同名临时 SVG，分章隔离以支持并行渲染。
        config.text_dir = str(Path(config.media_dir) / "texts" / type(self).__name__)
        self.lines = iter(LINES[type(self).__name__])
        self.head = None

    def speaking(self, pause=.22):
        spoken, sub = next(self.lines)
        return self.voice(spoken, sub=sub, gap=pause)

    def cue(self, *anims, rt=.82, pause=.22):
        with self.speaking(pause) as seconds:
            if anims:
                self.play(*anims, run_time=min(rt, seconds))

    def header(self, title=None):
        name = type(self).__name__
        num = list(CHAPTERS).index(name)+1
        title = title or CHAPTERS[name]
        t = txt(title,0,3.37,31,INK,9.7,True)
        t.shift(RIGHT*(-5.5-t.get_left()[0]))
        self.head = VGroup(tag(f"{num:02}",-6.18,3.37,.95,GOLD,.55,22), t,
            Line(xy(-6.58,2.93),xy(6.58,2.93),color=EDGE,stroke_width=2),
            Line(xy(-6.58,2.93),xy(-6.58+13.16*num/len(CHAPTERS),2.93),color=GOLD,stroke_width=3))
        self.add(self.head)

    def wipe(self, *, cut=False):
        # 同表切换立即换掉注释，跨场景则在下一幅画面出现时才淡出前景。
        objs = [m for m in self.mobjects if m is not self.head and m is not self._sub]
        if objs:
            self.remove(*objs)
            if not cut:
                self.outgoing = Group(*objs).copy()

    def play(self, *animations, **kwargs):
        previous = getattr(self, "outgoing", None)
        if previous is not None:
            self.outgoing = None
            self.add(previous)
            animations = (*animations, FadeOut(previous))
        return super().play(*animations, **kwargs)

    def finish(self):
        assert next(self.lines, None) is None, "有旁白未使用"
        self.wait(.36)

    def toss(self, start, bottom, cracked):
        ball = egg(*start)
        self.play(FadeIn(ball,shift=RIGHT*.22),run_time=.33)
        self.play(ball.animate.move_to(xy(start[0],bottom)).rotate(-.18),
                  rate_func=lambda t:t*t,run_time=.55)
        if cracked:
            dust = VGroup(*[Polygon(ORIGIN,xy(.16,.01),xy(.04,.18),stroke_width=0,
                fill_color=GOLD if i%2 else WHITE, fill_opacity=1).rotate(i).move_to(
                xy(start[0]+.13*(i-3),bottom-.12+.10*(i%3))) for i in range(7)])
            self.remove(ball)
            self.play(FadeIn(dust,scale=.3),Flash(ball,color=BROKE,flash_radius=.32),run_time=.28)
            self.play(FadeOut(dust,shift=DOWN*.12),run_time=.35)
        else:
            self.play(ball.animate.shift(UP*.26),rate_func=there_and_back,run_time=.36)
            self.play(FadeOut(ball),run_time=.22)


class S1Game(Lesson):
    def triple(self, intro):
        # 必剪官方视频 https://www.bilibili.com/video/BV1Sk4y1y7Z9/ 的播放页工具栏。
        # LikeBase、ComboCoin、ComboFav 由 SVGA Web 播放器逐帧导出，每秒 20 帧。
        from PIL import Image
        with Image.open(ASSETS / "bilibili/triple.png") as atlas:
            frames = np.asarray(atlas.convert("RGBA")).reshape(20, 240, 720, 4)

        blue = "#00AEEC"
        title = VGroup(txt("长按点赞，",size=37,bold=True),
                       txt("一键三连",size=37,c=blue,bold=True))
        title.arrange(RIGHT,buff=.04).move_to(xy(0,2.51))
        bar = panel(0,.18,10.94,3.48,"#FFFFFF","#FFFFFF",.35)
        icons = [ImageMobject(frame.copy()).scale_to_fit_width(3.4).move_to(xy(x,.18))
                 for frame,x in zip(np.split(frames[0],3,axis=1),(-3.4,0,3.4))]
        thumb = xy(-3.4,.18)
        pointer = Polygon(*[xy(x,y) for x,y in [(0,0),(.04,-.47),(.15,-.36),
                          (.24,-.54),(.35,-.48),(.25,-.31),(.42,-.30)]],
                          fill_color="#22262A",fill_opacity=1,stroke_width=2,
                          stroke_color=WHITE).shift(thumb+xy(.17,-.1)).set_z_index(2)
        rings = [Arc(radius=.77,start_angle=PI/2,angle=-TAU,arc_center=xy(x,.18),
                     color=blue,stroke_width=5) for x in (0,3.4)]

        def show_frame(mob, alpha):
            frame = frames[min(int(alpha*len(frames)),len(frames)-1)]
            for icon,pixels in zip(mob,np.split(frame,3,axis=1)):
                icon.pixel_array[:] = pixels

        with self.speaking():
            self.play(FadeOut(intro),FadeIn(title),FadeIn(bar),FadeIn(Group(*icons)),run_time=.6)
            self.play(FadeIn(pointer,shift=xy(-.61,.62)),run_time=.4)
            self.play(*[Create(r,rate_func=linear) for r in rings],
                      Rotate(icons[0],angle=.06,about_point=thumb,
                             rate_func=lambda a: np.sin(8*PI*a)*np.sin(PI*a)),
                      run_time=1.2)
            self.remove(*rings)
            self.play(UpdateFromAlphaFunc(Group(*icons),show_frame,rate_func=linear),
                      FadeOut(pointer,shift=xy(.33,-.22),rate_func=squish_rate_func(smooth,0,.3)),
                      run_time=1)
        self.cue(FadeIn(txt("下一期想听哪道题？欢迎在评论区留言",0,-2.38,26,INK)))

    def construct(self):
        house = tower(6,x=-4.53)
        rule = txt("假设临界层在 4 楼",1.49,1.91,38,GOLD,bold=True)
        border = Line(xy(-6.02, .91), xy(-2.77, .91), color=GOLD, stroke_width=4)
        self.add(rule)
        self.cue(sweep(*[FadeIn(f,shift=UP*.18) for f in house]),Create(border),rt=1.42)
        with self.speaking():
            self.play(sweep(*[light(f,SAFE) for f in house[:4]]),
                      FadeIn(tag("4 楼及以下    不会碎",1.49,.77,6.2,SAFE)))
            self.toss((-2.70,house[3].get_y()),-2.25,False)
        with self.speaking():
            self.play(*[light(f,BROKE) for f in house[4:]],
                      FadeIn(tag("5 楼及以上    一定碎",1.49,-.26,6.2,BROKE)))
            self.toss((-2.70,house[4].get_y()),-2.25,True)
        self.cue(Transform(rule,txt("最高安全层   f = 4",1.49,1.91,38,GOLD,bold=True)),
                 FadeIn(txt("如果 1 楼也碎，记作 f = 0",1.49,-1.55,26,MUTED)))
        self.wipe()
        intro = VGroup(txt("Google 经典面试题",0,1.54,28,MINT),
                       txt("鸡蛋掉落",0,.12,74,INK,7.8,True),
                       txt("力扣 887",0,-1.35,27,GOLD))
        self.cue(sweep(*[FadeIn(z,shift=UP*.17) for z in intro]),rt=1.4)
        self.triple(intro)
        self.wipe()
        self.header("三次机会，能找出临界层吗？")
        self.cue(FadeIn(tower(6)),FadeIn(egg(.87,1.58,.94)),FadeIn(egg(1.81,1.58,.94)),
                 FadeIn(txt("6 层楼，2 枚相同的鸡蛋",1.34,.33,32,INK,bold=True)),
                 FadeIn(txt("没碎可以再用，碎了就少一枚",1.34,-.54,24,MUTED)))
        self.cue(FadeIn(tag("最多扔 3 次，能保证找到 f 吗？",1.34,-1.73,8.35)))
        self.wipe()
        low = tower(3,-3.65,bottom=-1.7,step=1.05)
        note = txt("只剩一枚蛋",2.05,1.7,36,GOLD,bold=True)
        self.cue(FadeIn(low),FadeIn(note),FadeIn(focus(low[1])))
        with self.speaking():
            self.toss((-1.89,-.1),-1.62,True)
            self.play(FadeIn(tag("f = 0   还是   f = 1 ？",2.05,.14,5.52,BROKE)))
        self.cue(sweep(*[light(f,SAFE) for f in low]),
                 FadeIn(txt("从最低层开始，逐层尝试",2.05,-1.27,28,MINT)),rt=1.6)
        self.wipe()
        root=tag("3 楼",0,2.22,1.63)
        left,right=tag("1 楼",-3.68,.93,1.43),tag("5 楼",3.08,.93,1.43)
        two,four,six=[tag(f"{i} 楼",x,-.46,1.4) for i,x in [(2,-2.71),(4,1.26),(6,4.9)]]
        ends=[tag(f"f = {i}",x,-2.02,1.34,MINT,.62,22) for i,x in
              enumerate([-5.34,-3.6,-1.85,.34,2.16,4.01,5.79])]
        def fork(node,a,b):
            return sweep(Create(edge(node,a,BROKE)),FadeIn(a),Create(edge(node,b,SAFE)),FadeIn(b))
        self.cue(FadeIn(root),FadeIn(txt("向左  /  碎",-4.97,2.25,23,BROKE)),
                 FadeIn(txt("向右  /  没碎",4.97,2.25,23,SAFE)))
        self.cue(sweep(Create(edge(root,left,BROKE)),FadeIn(left),fork(left,ends[0],two),
                       fork(two,*ends[1:3])),rt=2.32)
        self.cue(Create(edge(root,right,SAFE)),FadeIn(right))
        self.cue(sweep(fork(right,four,six),fork(four,*ends[3:5]),fork(six,*ends[5:])),rt=2)
        with self.speaking():
            pointer=focus(root)
            self.play(Create(pointer),run_time=.4)
            for item in [right,four,ends[4]]:
                self.play(Transform(pointer,focus(item)),run_time=.78)
        self.cue(ReplacementTransform(pointer,focus(VGroup(*ends),MINT)))
        self.wipe()
        self.cue(FadeIn(txt("两枚蛋，六层楼",0,1.24,36,INK,bold=True)),
                 FadeIn(tag("2 次最多区分 4 种结果    <    7 种可能",0,-.66,10.86,SAFE,.85,29)),
                 FadeIn(txt("最少需要 3 次",0,-1.96,37,GOLD,bold=True)))
        self.wipe()
        self.cue(FadeIn(txt("k 枚鸡蛋，n 层楼",0,.74,43,GOLD,bold=True)),
                 FadeIn(txt("无论 f 在哪，最少预留几次能确定它？",0,-.74,31)))
        self.finish()


@lru_cache(None)
def solve(e, h):
    """答案与一个最优相对起点。并列时取最右，方便演示。"""
    if not h:
        return 0, 0
    if e == 1:
        return h, 1
    cost, neg = min((1+max(solve(e-1,x-1)[0],solve(e,h-x)[0]),-x)
                    for x in range(1,h+1))
    return cost, -neg


def grid(data, colors, y=2, step=1., pitch=.85, size=24):
    # 第一列为行标题，其余为等宽数字
    start = 1.14 - (len(data[0])-2)*step/2
    rows = VGroup()
    for i,(row,c) in enumerate(zip(data,colors)):
        yy = y-i*pitch
        rows.add(VGroup(txt(row[0],start-step/2-1.22,yy,size,c,2.2,True),
                        *strip(row[1:],start,yy,step,c,pitch-.105,size)))
    return rows


def branch_rows(n):
    a = list(range(n))
    b = [solve(2,n-x)[0] for x in range(1,n+1)]
    return [a,b,[max(i,j)+1 for i,j in zip(a,b)]]


class PairTable:
    """上半屏是两行 DP，下半屏把同一候选起点的两个结果对齐。"""
    def __init__(self, scene, eggs, prev=None):
        self.scene = scene
        self.eggs = eggs
        self.prev = list(prev) if prev is not None else [solve(eggs-1,j)[0] for j in range(8)]
        self.cur = [0,1]
        self.top = VGroup()
        for r,(name,c) in enumerate([("层数",MUTED),(f"{eggs-1} 枚蛋",BROKE),(f"{eggs} 枚蛋",SAFE)]):
            y = 2.49-.66*r
            self.top.add(VGroup(txt(name,-5.63,y,25,c,1.94,True),
                *[tag(j if r == 0 else self.prev[j] if r == 1 else solve(eggs,j)[0],
                      -3.56+j*1.34,y,1.23,c,.544,25) for j in range(8)]))
        self.empty = VGroup(self.top[2][0],*[cell[0] for cell in self.top[2][1:]])
        self.labels = VGroup(txt(f"A = dp[{eggs-1}][i]    →",-1.71,.44,24,BROKE,4.46,True),
                             txt(f"B = dp[{eggs}][h − 1 − i]    ←",3.46,.44,24,SAFE,5.94,True),
                             Line(xy(-6.53,.055),xy(6.53,.055),color=EDGE,stroke_width=2),
                             Line(xy(2.88,-.12),xy(2.88,-2.62),color=EDGE,stroke_width=2))
        for j,(name,c) in enumerate([("起点 x",INK),("A  碎了",BROKE),("B  没碎",SAFE),("总次数",GOLD)]):
            self.labels.add(txt(name,-5.67,self.y(j),23,c,1.89,True))
        self.cursor = None
        self.note = None

    @staticmethod
    def y(j):
        return -.35-.655*j

    def digit(self,j):
        return self.top[2][j+1][1]

    def setup_height(self,h):
        assert len(self.cur)==h
        self.h=h
        self.a=self.prev[:h]
        self.b=self.cur[::-1]
        self.cost=[1+max(a,b) for a,b in zip(self.a,self.b)]
        assert min(self.cost)==solve(self.eggs,h)[0]
        self.p=next(i+1 for i,(a,b) in enumerate(zip(self.a,self.b)) if a>=b)
        self.columns=VGroup()
        for i,(a,b,d) in enumerate(zip(self.a,self.b,self.cost)):
            x=-3.99+i*1.035
            self.columns.add(VGroup(txt(i+1,x,self.y(0),25,INK,bold=True),
                                    txt(a,x,self.y(1),27,BROKE,bold=True),
                                    txt(b,x,self.y(2),27,SAFE,bold=True),
                                    tag(d,x,self.y(3),.89,GOLD,.54,24)))
        self.hlabel=tag(f"h = {h}",-5.63,.44,2.02,GOLD,.54,24)
        self.dest=focus(self.top[2][h+1][0],GOLD,.03)

    def explain(self,title,main,foot,c=GOLD):
        return VGroup(txt(title,4.76,-.49,24,INK,3.50),
                      txt(main,4.76,-1.34,27,c,3.52,True),
                      tag(foot,4.76,-2.26,3.46,c,.66,24))

    def narrate(self,next_note,*effects,rt=.75):
        self.scene.cue(*effects,FadeOut(self.note),FadeIn(next_note),rt=rt)
        self.note=next_note

    def bracket(self,idx):
        return focus(self.columns[idx][:3],GOLD,.13)

    def update_note(self,new):
        before=self.note
        self.note=new
        return [FadeOut(before),FadeIn(new)]

    def begin(self,h,rt):
        old=VGroup(self.columns,self.hlabel,self.dest,self.winners)
        self.setup_height(h)
        self.scene.play(FadeOut(old),FadeIn(self.hlabel),Create(self.dest),
                        *self.update_note(self.explain(f"{h} 层楼","逐个选起点",f"算 dp[{self.eggs}][{h}]")),run_time=rt)

    def pointers(self,i):
        j=self.h-1-i
        pair=VGroup(focus(self.top[1][i+1],BROKE,.026),
                    focus(self.top[2][j+1],SAFE,.026))
        for frame,c in zip(pair,[BROKE,SAFE]):
            frame.set_fill(c,.23).set_stroke(width=5)
        return pair

    def compare(self,i,rt,*,slow=False,split=False):
        s=self.scene
        a,b=self.a[i],self.b[i]
        j=self.h-1-i
        col=self.columns[i]
        cursor=self.pointers(i)
        move=Create(cursor) if self.cursor is None else ReplacementTransform(self.cursor,cursor)
        self.cursor=cursor
        left=TransformFromCopy(self.top[1][i+1][1],col[1])
        right=TransformFromCopy(self.digit(j),col[2])
        if slow:
            info=self.explain(f"i = {i}    x = {i+1}",f"下方 {i} 层",f"上方 {j} 层",SAFE)
            s.play(move,FadeIn(col[0]),*self.update_note(info),run_time=.64)
            s.play(left,run_time=.77)
            s.play(right,run_time=.77)
            if split:
                return
            self.score(i)
        else:
            info=self.explain(f"i = {i}    x = {i+1}",f"1 + max({a}, {b})",f"共 {self.cost[i]} 次")
            s.play(move,FadeIn(col[0]),FadeIn(col[1]),FadeIn(col[2]),
                   *self.update_note(info),run_time=rt*.53)
            s.play(FadeIn(col[3]),run_time=rt*.47)

    def score(self,i):
        a,b=self.a[i],self.b[i]
        info=self.explain(f"i = {i}    x = {i+1}",f"1 + max({a}, {b})",f"共 {self.cost[i]} 次")
        high=self.columns[i][1 if a>=b else 2]
        self.scene.play(Indicate(high,color=GOLD),*self.update_note(info),run_time=.83)
        self.scene.play(TransformFromCopy(high,self.columns[i][3]),run_time=.56)

    def write_min(self,rt):
        best=min(self.cost)
        picks=[i for i,n in enumerate(self.cost) if n==best]
        self.winners=VGroup(*[focus(self.columns[i][3],MINT,.028) for i in picks])
        result=self.explain("取最小值",f"最少 {best} 次",f"dp[{self.eggs}][{self.h}] = {best}",MINT)
        self.scene.play(FadeOut(self.cursor),Create(self.winners),
                        *self.update_note(result),run_time=.45*rt)
        self.cursor=None
        self.scene.play(TransformFromCopy(self.columns[picks[0]][3][1],self.digit(self.h),path_arc=.33),
                        self.dest.animate.set_color(MINT),run_time=.55*rt)
        self.cur.append(best)

    def direction(self,r):
        s=self.scene
        c=BROKE if r==1 else SAFE
        indices=list(range(self.h))
        if r==2:
            indices.reverse()
        order="正着读" if r==1 else "倒着读"
        values=self.a if r==1 else self.b
        note=self.explain(("上一行" if r==1 else "本行左侧")+f" · {order}",
                          "  ".join(map(str,values)),("A 向右  →" if r==1 else "←  B 向左"),c)
        with s.speaking():
            s.play(*self.update_note(note),run_time=.48)
            for i,j in enumerate(indices):
                src=self.top[r][j+1]
                dst=self.columns[i][r]
                f=focus(src,c,.033)
                s.play(Create(f),Indicate(dst,color=c,scale_factor=1.35),run_time=.59)
                s.play(TransformFromCopy(src[1],dst),
                       FadeOut(f),run_time=.54)

    def demonstrate(self):
        s=self.scene
        s.wipe()
        s.remove(s.head)
        s.header("两行数字，怎样配成一对？")
        self.setup_height(2)
        self.note=self.explain("2 枚蛋","从左往右填","先算 2 层")
        s.cue(FadeIn(self.top[:2]),FadeIn(self.empty),
              FadeIn(txt("D(e, h)    →    dp[e][h]",0,-.27,32,MUTED)),
              FadeIn(txt("两枚蛋这一行，怎么填？",0,-1.56,36,GOLD,bold=True)))
        s.wipe(cut=True)
        s.add(self.top[:2],self.empty)
        s.cue(FadeIn(self.digit(0)),FadeIn(self.digit(1)),FadeIn(self.hlabel),
              Create(self.dest),FadeIn(self.labels),FadeIn(self.note))
        self.narrate(self.explain("下方 i 层","起点 x = i + 1","上方 h − 1 − i 层"))
        with s.speaking():
            self.compare(0,0,slow=True,split=True)
        with s.speaking():
            self.score(0)
        with s.speaking():
            self.compare(1,0,slow=True)
        with s.speaking():
            self.write_min(2.35)
        for i in range(3):
            with s.speaking():
                if not i:
                    self.begin(3,.71)
                self.compare(i,0,slow=True)
        with s.speaking():
            self.write_min(3)
        with s.speaking():
            info=self.explain("起点上移 1 层","下方多 1 层","上方少 1 层",SAFE)
            marker=self.pointers(0)
            s.play(Create(marker),*self.update_note(info))
            for i in (1,2):
                s.play(Transform(marker,self.pointers(i)),Indicate(self.columns[i][0]),run_time=.93)
            s.play(FadeOut(marker),run_time=.4)
        self.direction(1)
        self.direction(2)
        # 先逐格算完两枚蛋，再将真实的回填结果用作下一行的输入。
        for h,step in [(4,.98),(5,.63),(6,.47),(7,.37)]:
            self.fast_column(h,step)
        self.advance_row().three_eggs()

    def fast_column(self,h,step):
        with self.scene.speaking():
            self.begin(h,.35)
            for i in range(h):
                self.compare(i,step)
            self.write_min(1.02)

    def advance_row(self):
        s=self.scene
        nxt=PairTable(s,self.eggs+1,prev=self.cur)
        nxt.setup_height(2)
        nxt.note=nxt.explain("3 枚蛋","从左往右填","先算 2 层")
        with s.speaking():
            s.play(FadeOut(self.columns,self.labels,self.dest,self.winners,self.hlabel,self.note),
                   run_time=.5)
            s.add(self.top)
            title=txt("把两枚蛋这一行移到上方",0,-.82,29,INK,bold=True)
            s.play(Indicate(self.top[2],color=SAFE,scale_factor=1.025),FadeIn(title),run_time=.91)
            s.play(FadeOut(self.top[1],shift=UP*.16),
                   ReplacementTransform(self.top[2],nxt.top[1]),run_time=1.32)
            s.play(FadeIn(nxt.empty,shift=UP*.14),
                   FadeIn(txt("上一行  dp[2]    →    本行  dp[3]",0,-1.83,27,GOLD)),run_time=.76)
        s.wipe(cut=True)
        s.add(nxt.top[:2],nxt.empty)
        return nxt

    def three_eggs(self):
        s=self.scene
        with s.speaking():
            s.play(FadeIn(self.digit(0)),FadeIn(self.digit(1)),FadeIn(self.hlabel),
                   Create(self.dest),FadeIn(self.labels),FadeIn(self.note),run_time=.69)
            for i in range(2):
                self.compare(i,2.28)
            self.write_min(1.44)
        for h,step in [(3,.56),(4,.52),(5,.47),(6,.39)]:
            self.fast_column(h,step)
        with s.speaking():
            self.begin(7,.35)
            for i in range(7):
                self.compare(i,.36)
            self.write_min(1.02)
            compare=self.explain("同样是 7 层楼","2 枚蛋   4 次","3 枚蛋   3 次",MINT)
            s.play(*self.update_note(compare),Create(focus(self.top[1][-1],BROKE,.03)),run_time=.87)
            s.play(Indicate(self.dest,color=MINT),Create(self.bracket(3)),run_time=1.07)
        self.narrate(self.explain("从左往右","A 只升不降","B 只降不升",MINT),
                     sweep(*[Indicate(z[1],color=BROKE) for z in self.columns]),
                     sweep(*[Indicate(z[2],color=SAFE) for z in self.columns]),rt=2.42)
        self.narrate(self.explain("问题一 · 算一格","少比一半？","二分找交界"))
        self.narrate(self.explain("问题二 · 下一格","沿用交界？","接着往右找",SAFE),
                     Indicate(self.dest,color=SAFE))

    def revisit(self):
        s=self.scene
        self.cur.extend(solve(3,j)[0] for j in range(2,6))
        self.setup_height(6)
        self.note=self.explain("上一格   6 层楼","下一格   7 层楼","从头二分？")
        s.add(self.top[:2],self.empty)
        s.cue(FadeIn(self.labels),
              FadeIn(VGroup(*[self.digit(i) for i in range(6)])),FadeIn(self.hlabel),
              FadeIn(self.note),Create(self.dest))
        old=self.p-1
        mark=self.bracket(old)
        self.narrate(self.explain("第一个 A ≥ B","2 = 2","交界 p = 3"),
                     FadeIn(self.columns),Create(mark),TransformFromCopy(self.columns[old][3][1],self.digit(6)),rt=1.3)
        rejected=focus(self.columns[:old],MUTED,.07)
        self.narrate(self.explain("交界左侧","0 < 3，1 < 3","都满足 A < B",SAFE),Create(rejected))
        six,old_h,old_dest=self.columns,self.hlabel,self.dest
        self.cur.append(min(self.cost))
        self.setup_height(7)
        # h 加一，上一行取值保持不动；原来的 B 序列整体向右平移一格。
        with s.speaking():
            speech=self.explain("多了一层","A 不变，B 不减","跳过 1、2 楼",MINT)
            s.play(ReplacementTransform(old_h,self.hlabel),ReplacementTransform(old_dest,self.dest),
                   FadeOut(self.note),FadeIn(speech),FadeOut(*[z[3] for z in six]),run_time=.73)
            self.note=speech
            s.play(*[ReplacementTransform(z[2],self.columns[j+1][2]) for j,z in enumerate(six)],
                   TransformFromCopy(self.digit(6),self.columns[0][2]),
                   FadeIn(self.columns[-1][:2]),run_time=1.28)
            s.remove(rejected)
            rejected=focus(VGroup(*[z[:3] for z in self.columns[:old]]),MUTED,.10)
            s.play(Create(rejected))
        new=self.p-1
        with s.speaking():
            prev=self.explain("从旧 p = 3 开始","2 < 3","继续向右",SAFE)
            s.play(FadeOut(self.note),FadeIn(prev),Indicate(self.columns[old][2],color=SAFE))
            s.wait(1.47)
            self.note=self.explain("看第 4 楼","2 = 2","新交界 p = 4")
            s.play(Transform(mark,self.bracket(new)),FadeOut(prev),FadeIn(self.note),run_time=1.18)
        self.narrate(self.explain("决策单调性","p 从 3 移到 4","新 p ≥ 旧 p",MINT),
                     FadeOut(rejected),Indicate(mark,color=MINT))
        with s.speaking():
            compare=self.explain("比较 p − 1 和 p","4 次和 3 次","最少 3 次",MINT)
            s.play(FadeOut(self.note),FadeIn(compare),FadeIn(self.columns[new-1][3]),
                   FadeIn(self.columns[new][3]),run_time=.88)
            s.wait(1.28)
            s.play(TransformFromCopy(self.columns[new][3][1],self.digit(7)),
                   Indicate(self.dest,color=MINT),run_time=1.17)
        s.wipe()


class S2State(Lesson):
    def construct(self):
        self.header("十层楼，为什么不从中间扔？")
        t=tower(10)
        cursor=focus(t[4])
        first=tag("从 5 楼开始",1.43,2,4.6)
        self.add(t)
        self.cue(Create(cursor),FadeIn(first))
        risk=txt("碎了    1 枚蛋，逐层尝试 1～4 楼",1.43,.66,30,BROKE)
        self.cue(FadeIn(risk),sweep(*[light(f,BROKE) for f in t[:4]]),rt=1.45)
        worst=txt("1 + 4 = 5 次",1.43,-.86,42,BROKE,bold=True)
        self.cue(FadeIn(worst,shift=UP*.25))
        self.cue(Transform(cursor,focus(t[3])),Transform(first,tag("从 4 楼开始",1.43,2,4.6)),
                 FadeOut(risk,worst),light(t[3],GOLD))
        self.cue(FadeIn(tag("碎了      1 枚蛋  ×  3 层      还要 3 次",1.43,.92,8,BROKE)),
                 Indicate(t[:3],color=BROKE))
        self.cue(sweep(*[light(f,SAFE) for f in t[4:]]),
                 FadeIn(tag("没碎      2 枚蛋  ×  6 层      还要 3 次",1.43,-.04,8,SAFE)),rt=1.3)
        marks=VGroup(*[txt(i,-2.93,t[3+i].get_y(),25,SAFE) for i in range(1,7)])
        self.cue(sweep(*[FadeIn(m) for m in marks]),Create(Line(xy(-6.22,-.454),xy(-2.58,-.454),color=GOLD)),rt=1.4)
        self.cue(Create(focus(VGroup(t[6],marks[2]),MINT)),
                 FadeIn(txt("新地面 4   +   相对层 3   =   实际 7 楼",1.43,-1.1,26,MINT)))
        self.cue(FadeIn(txt("1 + max(3, 3) = 4 次",1.43,-2.08,33,GOLD,bold=True)))
        self.wipe()
        # 同一组相对楼层，先平移再归并到同一个 DP 表项。
        a = strip(range(5,11),-3.63,1.79,1.46,SAFE,.75,30)
        b = strip(range(1,7),-3.63,.31,1.46,INK,.75,30)
        self.cue(FadeIn(a),FadeIn(b),FadeIn(txt("实际",-5.57,1.79,24,SAFE)),
                 FadeIn(txt("相对",-5.57,.31,24,MUTED)))
        same=tag("2 枚蛋，6 层未知   →   3 次",0,-1.74,7.92,MINT,.87,29)
        self.cue(sweep(*[GrowArrow(Arrow(u.get_bottom(),v.get_top(),buff=.05,
                 color=GOLD,stroke_width=2.8)) for u,v in zip(a,b)]),FadeIn(same),rt=1.62)
        self.wipe(cut=True)
        self.add(same)
        self.play(Transform(self.head[1],txt("动态规划 · 每一格表示什么？",0,3.37,31,INK,9.7,True)
                            .align_to(self.head[1],LEFT)),run_time=.39)
        title=txt("每个小问题，只算一次",0,2.34,29,GOLD,bold=True)
        self.cue(FadeIn(title))
        heights=range(8)
        vals=[["楼层数",*heights]]+[[f"{e} 枚蛋",*[solve(e,h)[0] for h in heights]]
                                     for e in (1,2,3)]
        g=grid(vals,[MUTED,INK,BROKE,SAFE],y=1.48,step=1.34,pitch=.73,size=25)
        def cell(e,h):
            return g[e][h+1]
        self.cue(sweep(*[FadeIn(row[0]) for row in g]),sweep(*[FadeIn(m) for m in g[0][1:]]),
                 FadeIn(VGroup(*[cell[0] for row in g[1:] for cell in row[1:]])),rt=1.62)
        known=focus(cell(2,6),MINT,.025)
        self.cue(Create(known),Indicate(g[2][0],color=MINT),Indicate(cell(0,6),color=MINT),
                 TransformFromCopy(same[1],cell(2,6)[1]),rt=1.5)
        self.cue(Transform(title,txt("D(e, h)    e 枚蛋，h 层未知，最少预留几次？",0,2.33,29,GOLD,bold=True)),
                 Transform(same,tag("D(2, 6) = 3",0,-1.67,4.26,MINT)))
        self.cue(FadeOut(known,same),sweep(*[FadeIn(row[1][1]) for row in g[1:]]),
                 sweep(*[FadeIn(m[1]) for m in g[1][2:]]),rt=1.86)
        self.wipe()
        side=strip(["1","2","…","x","…","h−1","h"],-4.5,1.47,1.5,MUTED)
        self.cue(FadeIn(txt("e 枚蛋，h 层楼    ·    先尝试第 x 层",0,2.38,27,INK)),
                 FadeIn(side),Create(focus(side[3],GOLD,.035)))
        self.cue(Create(focus(side[:3],BROKE,.035)),
                 FadeIn(txt("碎了    剩 e − 1 枚蛋，x − 1 层",-3.36,.55,24,BROKE,6.45)),
                 FadeIn(txt("A = D(e − 1, x − 1)",-3.36,-.18,31,BROKE,bold=True)))
        self.cue(Create(focus(side[4:],SAFE,.035)),
                 FadeIn(txt("没碎    仍有 e 枚蛋，h − x 层",3.36,.55,24,SAFE,6.45)),
                 FadeIn(txt("B = D(e, h − x)",3.36,-.18,31,SAFE,bold=True)))
        with self.speaking() as seconds:
            self.play(FadeIn(txt("固定起点    取 max(A, B)",-3.36,-1.14,25,INK)))
            self.wait(max(0,seconds*.51-1))
            self.play(FadeIn(txt("→",0,-1.14,29,GOLD)),
                      FadeIn(txt("从 1 到 h 选起点    取最小值",3.36,-1.14,25,INK)))
        self.cue(FadeIn(txt("D(e, h) = 1 + min  max(A, B)",0,-2.13,38,GOLD,bold=True)))
        self.cue(Indicate(side[3],color=GOLD))
        PairTable(self,2,prev=range(8)).demonstrate()
        self.finish()


class DropPlot:
    """横轴为离散起点。相同横坐标的点保持顺序，换楼高时只改变纵坐标。"""
    def __init__(self, count, ymax, ymin=0, title="还要扔几次", xlabel="第一扔的楼层  x"):
        self.count = count
        self.dx = 7.32/(count-1)
        self.dy = 3.64/(ymax-ymin)
        self.ymin = ymin
        self.ymax = ymax
        self.axis = VGroup()
        for y in range(ymin,ymax+1):
            self.axis.add(Line(xy(-5.97,self.y(y)),xy(1.95,self.y(y)),color=EDGE,stroke_width=1.15),
                          txt(y,-6.27,self.y(y),19,MUTED))
        for x in range(1,count+1):
            self.axis.add(Line(self.pt(x,ymin),self.pt(x,ymax),color=EDGE,stroke_width=.9),
                          txt(x,self.x(x),-2.12,20,INK))
        self.axis.add(Arrow(xy(-5.97,-1.81),xy(-5.97,2.22),color=MUTED,buff=0,
                            stroke_width=2.4,tip_length=.125),
                      Arrow(xy(-5.97,-1.81),xy(2.16,-1.81),color=MUTED,buff=0,
                            stroke_width=2.4,tip_length=.125),
                      txt(title,-5.64,2.5,21,MUTED,2.44),
                      txt(xlabel,-1.91,-2.58,21,MUTED))
        self.axis.set_z_index(-4)

    def x(self, k):
        return -5.55+(k-1)*self.dx

    def y(self, value):
        return -1.81+(value-self.ymin)*self.dy

    def pt(self, k, value):
        return xy(self.x(k),self.y(value))

    def curve(self, values, color, start=1, width=4, opacity=1):
        pts=[self.pt(i,v) for i,v in enumerate(values,start) if i<=self.count]
        path=VMobject(color=color,stroke_width=width).set_points_as_corners(pts)
        if color == BROKE:
            dots=VGroup(*[Circle(radius=.101,stroke_color=color,stroke_width=3.5,
                                 fill_opacity=1,fill_color=BG).move_to(p) for p in pts])
        else:
            dots=VGroup(*[Dot(p,radius=.071 if color == SAFE else .085,color=color) for p in pts])
        path.set_stroke(opacity=opacity)
        dots.set_opacity(opacity)
        return VGroup(path.set_z_index(1),dots.set_z_index(3 if color==SAFE else 2))

    def pointer(self, x, name=None, color=GOLD):
        label = name or f"p = {x}"
        return VGroup(DashedLine(xy(self.x(x),-1.83),xy(self.x(x),2.13),
                    color=color,dash_length=.09,stroke_width=3).set_z_index(0),
                    tag(label,self.x(x),2.47,1.6,color,.54,21).set_z_index(4))

    def circle(self, x, y, color=GOLD, radius=.19):
        return Circle(radius=radius,color=color,stroke_width=3.1).move_to(self.pt(x,y)).set_z_index(5)

    def region(self, lo, hi, color=MINT):
        l,r=self.x(lo)-.28,self.x(hi)+.28
        return Rectangle(width=r-l,height=3.99,fill_color=color,fill_opacity=.094,
                         stroke_color=color,stroke_width=1.3,stroke_opacity=.58
                         ).move_to(xy((l+r)/2,.015)).set_z_index(-2)


def legend(height):
    return VGroup(txt(f"2 枚蛋    ·    {height} 层楼",4.61,2.32,26,INK,4.17,True),
                  txt("A    碎了，剩 1 枚",4.61,1.49,24,BROKE,4.1),
                  txt("B    没碎，仍有 2 枚",4.61,.86,24,SAFE,4.1),
                  Line(xy(2.58,.39),xy(6.63,.39),color=EDGE,stroke_width=2))


def explain(lead, middle, bottom, color=GOLD):
    return VGroup(txt(lead,4.61,-.12,25,INK,4.18,True),
                  txt(middle,4.61,-.92,25,color,4.17),
                  tag(bottom,4.61,-1.95,4.07,color,.78,23))


def reveal(curve):
    return AnimationGroup(Create(curve[0]),sweep(*[FadeIn(d) for d in curve[1]]))


def crossing(n):
    a,b,_=branch_rows(n)
    return next(i for i,(u,v) in enumerate(zip(a,b),1) if u>=v)


def code_lines(fn):
    """使用可运行的示例源码，省略函数头、文档字符串与空行。"""
    body = inspect.getsource(fn).splitlines()[2:]
    return [s[4:] for s in body if s.strip()]


class Walkthrough:
    """左侧定位当前执行的语句，右侧同步显示一次实际计算。"""
    def __init__(self, scene, fn, title):
        self.scene = scene
        rows = code_lines(fn)
        self.pitch = min(.59, 4.64 / len(rows))
        self.top = .02 + (len(rows)-1)*self.pitch/2
        self.base = VGroup(panel(-2.25,.04,8.82,5.24),
                           txt(title,4.49,2.16,28,INK,4.22,True),
                           Line(xy(2.55,1.68),xy(6.47,1.68),color=EDGE,stroke_width=2))
        self.lines = VGroup()
        char = min(.21, 7.80/max(map(len,rows)))
        for i, row in enumerate(rows):
            y = self.top-i*self.pitch
            indent = len(row)-len(row.lstrip())
            code = Text(row.lstrip(),font="Menlo",font_size=27,disable_ligatures=True,color=INK)
            code.scale_to_fit_width(char*(len(row)-indent-.25))
            code.move_to(xy(-5.90+indent*char+code.width/2,y))
            number = txt(i+1,-6.30,y,18,MUTED)
            self.lines.add(VGroup(number,code).set_z_index(2))
        self.bar = self.notes = None

    def show(self, first, last, lead, value, detail, result, color=GOLD):
        y = self.top - (first+last-2)*self.pitch/2
        bar = RoundedRectangle(width=8.59,height=self.pitch*(last-first+.98),
                corner_radius=.07,fill_opacity=.11,fill_color=color,stroke_width=1.6,
                stroke_color=color).move_to(xy(-2.25,y)).set_z_index(1)
        notes = VGroup(txt(lead,4.49,1.07,24,MUTED,4.18),
                       txt(value,4.49,.28,31,color,4.22,True),
                       txt(detail,4.49,-.59,24,INK,4.23),
                       tag(result,4.49,-1.78,4.22,color,.84,25))
        if self.bar is None:
            anims = [FadeIn(self.base),FadeIn(self.lines),FadeIn(bar),FadeIn(notes)]
        else:
            anims = [ReplacementTransform(self.bar,bar),FadeOut(self.notes),FadeIn(notes)]
        self.bar, self.notes = bar, notes
        self.scene.cue(*anims,rt=.62)


class S3Binary(Lesson):
    def construct(self):
        self.header()
        p=DropPlot(10,9)
        a,b,_=branch_rows(10)
        orange=p.curve(a,BROKE)
        blue=p.curve(b,SAFE)
        ab=legend(10)
        self.add(ab[0])
        self.cue(FadeIn(txt("哪一层最省？",-2,.1,40,GOLD,bold=True)))
        self.wipe()
        self.cue(FadeIn(p.axis),FadeIn(ab[0]),FadeIn(ab[3]))
        self.cue(reveal(orange),FadeIn(ab[1]),rt=2)
        self.cue(reveal(blue),FadeIn(ab[2]),rt=2)
        # 最大值折线恰好由左右两段拼成，交界处共享一个点。
        left=p.curve(b[:4],SAFE,width=7)
        right=p.curve(a[3:],BROKE,start=4,width=7)
        info=explain("同一楼层","取较高的点","max(A, B)",MINT)
        self.cue(Transform(orange,p.curve(a,BROKE,opacity=.34)),
                 Transform(blue,p.curve(b,SAFE,opacity=.34)),
                 FadeIn(right),FadeIn(left),FadeIn(info))
        low=p.region(1,3,SAFE)
        self.cue(FadeIn(low),Transform(info,explain("左边   A < B","由蓝线决定","向右不增",SAFE)),
                 Indicate(left[1][:3],color=SAFE,scale_factor=1.04))
        high=p.region(4,10,BROKE)
        self.cue(ReplacementTransform(low,high),
                 Transform(info,explain("右边   A ≥ B","由橙线决定","向右不减",BROKE)))
        mark=p.pointer(4)
        at4=p.circle(4,3)
        self.cue(FadeOut(high),FadeIn(mark),Create(at4),
                 Transform(info,explain("交界 p","第一个 A ≥ B","p = 4")))
        self.cue(Create(p.circle(3,4)),Transform(info,explain("比较 p−1 和 p","3 楼与 4 楼","取较小的代价")))
        self.wipe(cut=True)

        # 淡化整条曲线，仅揭开二分实际访问的三个起点。
        base=VGroup(p.curve(a,BROKE,opacity=.21),p.curve(b,SAFE,opacity=.21))
        self.add(p.axis,ab)
        band=p.region(1,10)
        note=explain("二分条件","左侧 A < B","右侧 A ≥ B",MINT)
        self.add(base)
        self.cue(FadeIn(band),FadeIn(note))
        test=None
        lo,hi=1,10
        for _ in range(3):
            x=(lo+hi)//2
            u,v=a[x-1],b[x-1]
            ge=u>=v
            if ge:
                hi=x
            else:
                lo=x+1
            trial=p.pointer(x,f"x = {x}")
            pair=VGroup(orange[1][x-1].copy().set_opacity(1),blue[1][x-1].copy().set_opacity(1))
            relation="≥" if ge else "<"
            with self.speaking():
                self.play(FadeIn(trial) if test is None else ReplacementTransform(test,trial),
                          FadeIn(pair),Transform(note,explain(f"尝试 x = {x}",f"A = {u}   B = {v}",
                          f"{u} {relation} {v}")),run_time=.88)
                self.wait(.57)
                dest=f"保留 {lo} ～ {hi} 楼" if lo<hi else f"交界 p = {lo}"
                self.play(Transform(band,p.region(lo,hi)),
                          Transform(note,explain(f"尝试 x = {x}",f"A = {u}   B = {v}",dest,MINT)),
                          run_time=.84)
            test=trial
        self.cue(ReplacementTransform(test,p.pointer(lo)),Create(p.circle(4,3)),Create(p.circle(3,4)),
                 Transform(note,explain("算上第一扔","3 楼    1 + 4 = 5","4 楼    1 + 3 = 4")))
        self.cue(Transform(note,explain("二分只在计算时用","两枚蛋都还在","第一扔去 4 楼",MINT)))
        self.wipe()

        self.cue(FadeIn(txt("k 枚鸡蛋     ·     n 层楼",0,2.08,33,INK,bold=True)),
                 FadeIn(tag("k × n 个位置",-3.28,.89,4.9,SAFE)),
                 FadeIn(txt("×",0,.89,35,MUTED)),
                 FadeIn(tag("每格二分 O(log n)",3.28,.89,4.9,GOLD)),
                 FadeIn(txt("时间    O(kn²)   →   O(kn log n)",0,-.54,39,MINT,bold=True)),
                 FadeIn(txt("存整张表 O(kn)    ·    只保留两行 O(n)",0,-1.96,26,MUTED)))

        self.finish()


class S4Pointer(Lesson):
    def construct(self):
        self.header()
        PairTable(self,3).revisit()
        # 固定坐标范围，给新楼层留位置，旧点始终沿原来的刻度移动。
        p=DropPlot(12,11)
        a,b,_=branch_rows(10)
        orange=p.curve(a,BROKE)
        blue=p.curve(b,SAFE)
        pin=p.pointer(4)
        key=legend(10)
        note=explain("第一个 A ≥ B","10 层楼","p = 4")
        self.cue(FadeIn(p.axis),FadeIn(orange),FadeIn(blue),FadeIn(pin),FadeIn(key),FadeIn(note))

        def extend(n):
            # 只补最后一段，原有橙点不参与变换。
            return VGroup(Line(p.pt(n-1,n-2),p.pt(n,n-1),color=BROKE,stroke_width=4),
                          Circle(radius=.101,stroke_color=BROKE,stroke_width=3.5,
                                 fill_opacity=1,fill_color=BG).move_to(p.pt(n,n-1))).set_z_index(2)

        def slide_b(n,marker,seconds):
            nonlocal blue
            previous=branch_rows(n-1)[1]
            values=branch_rows(n)[1]
            assert previous==values[1:]
            old=p.curve(previous,SAFE,opacity=.27).set_z_index(-1)
            self.add(old)
            self.play(blue.animate.shift(RIGHT*p.dx),marker.animate.shift(RIGHT*p.dx),
                      run_time=seconds,rate_func=smooth)
            first=VGroup(Line(p.pt(1,values[0]),p.pt(2,values[1]),color=SAFE,stroke_width=4),
                         Dot(p.pt(1,values[0]),radius=.071,color=SAFE)).set_z_index(3)
            self.play(FadeOut(old),FadeIn(first),run_time=.49)
            self.remove(blue,first)
            blue=p.curve(values,SAFE)
            self.add(blue)

        self.cue(Create(extend(11)),Transform(key[0],legend(11)[0]),
                 Transform(note,explain("10 层 → 11 层","原有的 A 不变","右端加 1 个橙点",BROKE)),
                 Transform(pin,p.pointer(4,"旧 p = 4",MUTED)),rt=1.24)
        spot=p.circle(3,b[2],SAFE,.162)
        move=Arrow(p.pt(3,4)+UP*.39,p.pt(4,4)+UP*.39,buff=0,stroke_width=3,
                   tip_length=.13,color=SAFE).set_z_index(5)
        self.cue(Create(spot),GrowArrow(move),
                 Transform(note,explain("上方同样剩 7 层","10 − 3 = 11 − 4","3 楼 → 4 楼",SAFE)))
        with self.speaking():
            self.play(Transform(note,explain("B 整体右移一格","新 B(x+1) = 旧 B(x)","左端补上 B(1)",SAFE)),run_time=.58)
            slide_b(11,spot,2.05)
            self.play(FadeOut(move),Indicate(blue[1][0],color=MINT,scale_factor=2.2),run_time=.87)
        low=p.circle(4,3,BROKE,.16)
        self.cue(Create(low),Transform(note,explain("原来的 4 楼","A = 3    B = 4","继续向右")))
        with self.speaking():
            self.play(FadeOut(spot,low),Transform(pin,p.pointer(5)),
                      Transform(note,explain("5 楼    A ≥ B","4 ≥ 3","交界 p    4 → 5")),run_time=1.47)
        with self.speaking():
            spot=p.circle(4,4,SAFE,.162)
            self.play(Create(extend(12)),Create(spot),Transform(key[0],legend(12)[0]),
                      Transform(note,explain("11 层 → 12 层","B 再向右移一格","原有的 A 不变",SAFE)),run_time=.81)
            slide_b(12,spot,1.57)
            self.play(Transform(spot,p.circle(5,4)),Transform(note,explain("5 楼    A = B","4 = 4","交界 p 仍为 5")))
        self.wipe()


        # 画最坏总次数而非后续次数，区分最左最优起点与交界。
        costs=DropPlot(7,7,2,"总次数")
        c6,c7=branch_rows(6)[2],branch_rows(7)[2]
        best6,best7=c6.index(min(c6))+1,c7.index(min(c7))+1
        p6,p7=crossing(6),crossing(7)
        pa=costs.pointer(p6)
        six=costs.curve(c6,INK)
        left=costs.circle(best6,min(c6),MINT)
        heading=txt("2 枚蛋   ·   6 层楼",4.61,2.3,26,INK,bold=True)
        self.cue(FadeIn(costs.axis),FadeIn(heading),
                 FadeIn(txt("竖线    交界 p",4.61,1.44,25,GOLD)),
                 FadeIn(txt("绿圈    最左最优起点",4.61,.83,23,MINT)))
        choice=explain("只有一个最低点","先从 3 楼扔","最少预留 3 次",MINT)
        self.cue(reveal(six),Create(left),FadeIn(pa),FadeIn(choice),rt=1.51)
        with self.speaking():
            self.play(Transform(heading,txt("2 枚蛋   ·   7 层楼",4.61,2.3,26,INK,bold=True)),
                      Transform(six,costs.curve(c7[:6],INK)),Transform(pa,costs.pointer(p7)),
                      Transform(left,costs.circle(best7,min(c7),MINT)),
                      Transform(choice,explain("1～4 楼并列最优","都需要 4 次","最左起点   3 → 1",MINT)),
                      run_time=1.64)
            self.play(reveal(costs.curve(c7[5:],INK,start=6)),FadeIn(costs.region(1,4)),run_time=.84)
        self.cue(Transform(choice,explain("两个位置分开记","最左起点   3 → 1","交界 p   3 → 4")))
        self.wipe()
        self.pointer_code()
        self.two_rows()
        self.finish()

    def pointer_code(self):

        board=Walkthrough(self,solutions.monotone,"固定蛋数，逐层计算")
        board.show(1,4,"最初只有 1 枚蛋","prev[h] = h","每增加一枚蛋","重新设 p = 1")
        board.show(5,5,"同一行 · 2 枚蛋","h 从 6 变到 7","沿用 6 层楼的交界","从 p = 3 开始",SAFE)
        board.show(6,7,"7 层楼 · 2 枚蛋","p = 3    2 < 3","p = 4    3 = 3","停在 p = 4",GOLD)
        board.show(8,8,"best 比较两处","p 与 p − 1","4 楼和 3 楼","都需要 4 次")
        board.show(8,8,"返回（次数，起点）","best → (4, 4)","并列时选交界","cur[7] = 4",MINT)
        self.wipe()

    def two_rows(self):
        def row(e):
            return [f"{e} 枚蛋",*[solve(e,h)[0] for h in range(8)]]
        table=grid([["层数 h",*range(8)],row(2),row(3),row(4)],[MUTED,BROKE,SAFE,MINT],
                   y=1.43,step=1.13,pitch=.8)
        self.cue(FadeIn(txt("上一行    prev[h] = D(e − 1, h)",0,2.38,31,BROKE,bold=True)),
                 FadeIn(table[:3]),Create(focus(table[1],BROKE,.025)),
                 FadeIn(txt("碎了    A = prev[x − 1]    →    正着读",0,-1.19,27,BROKE)),
                 FadeIn(txt("没碎    B = cur[h − x]    ←    倒着读",0,-2.04,27,SAFE)))
        self.wipe()
        old=txt("上一行    2 枚蛋",0,2.41,27,BROKE)
        now=txt("本行    3 枚蛋",0,-.05,27,SAFE)
        prev=table[1].copy().set_y(1.41)
        cur=table[2].copy().set_y(-1.05)
        with self.speaking():
            self.play(FadeIn(prev,cur,old,now))
            self.wait(.79)
            self.play(FadeOut(prev,old,now),cur.animate.shift(UP*2.46),
                      FadeIn(txt("新的上一行    3 枚蛋    ·    prev = cur",0,2.41,27,SAFE)),run_time=1.2)
            self.play(FadeIn(txt("接下来算    4 枚蛋",0,-.05,27,MINT)),
                      FadeIn(table[3][0].copy().set_y(-1.05)),
                      FadeIn(table[3][1].copy().set_y(-1.05)),
                      *[FadeIn(cell[0].copy().set_y(-1.05)) for cell in table[3][2:]],
                      FadeIn(txt("只保留相邻两行",0,-2.16,26,MUTED)))
        self.wipe()
        self.cue(FadeIn(txt("k 枚鸡蛋     ·     n 层楼",0,2.1,32,INK,bold=True)),
                 FadeIn(tag("每行填 n 格",-3.13,.92,5.6,SAFE)),
                 FadeIn(tag("p 最多右移 n − 1 步",3.13,.92,5.6,GOLD)),
                 FadeIn(txt("每行    O(n)",0,-.16,31)))
        self.cue(FadeIn(txt("k 行总时间    O(kn)",0,-1.17,33,MINT,bold=True)),
                 FadeIn(txt("两行数组占用空间    O(n)",0,-2.15,28,MUTED)))



def coverage(t, e):
    if not t or not e:
        return 0
    return coverage(t-1,e-1)+1+coverage(t-1,e)


class S6Reverse(Lesson):
    def construct(self):
        self.header()
        q=txt("给定 10 层楼    →    最少预留 4 次",0,.94,38,INK,bold=True)
        self.add(q)
        self.cue()
        self.cue(q.animate.set_color(MUTED).scale(.75).shift(UP*.32),
                 FadeIn(txt("给定 4 次    →    最多能覆盖几层楼？",0,-.56,40,GOLD,bold=True)),
                 FadeIn(egg(-.39,-1.93,.84)),FadeIn(egg(.39,-1.93,.84)))
        self.wipe()
        t=tower(10)
        band=tag("？",-4.7,t[3].get_y(),2.72,GOLD,.48,22)
        self.cue(FadeIn(band),FadeIn(txt("第一扔用掉 1 次，剩 3 次",1.49,-.79,29,GOLD)))
        lower=t[:3]
        self.cue(sweep(*[FadeIn(f,shift=DOWN*.13) for f in lower[::-1]]),
                 FadeIn(tag("碎了    1 枚蛋，3 次    →    3 层",1.49,-1.96,7.8,BROKE)),rt=1.22)
        self.cue(sweep(*[FadeIn(f,shift=UP*.15) for f in t[4:]]),
                 FadeIn(tag("没碎    2 枚蛋，3 次    →    6 层",1.49,.62,7.8,SAFE)),rt=1.36)
        self.cue(Transform(band,tag("4 楼",-4.7,t[3].get_y(),2.72,GOLD,.48,21)),
                 FadeIn(txt("3 + 1 + 6 = 10 层",1.49,1.94,39,MINT,bold=True)),
                 *[light(f,BROKE) for f in lower],*[light(f,SAFE) for f in t[4:]])
        self.cue(sweep(Create(focus(lower, BROKE, .04)),Create(focus(t[4:],SAFE,.04))),
                 FadeIn(txt("两边都已达到上限",1.49,1.33,20,MUTED)),rt=1.52)
        self.wipe()
        self.cue(FadeIn(txt("算次数    只走一条路",0,2.15,27,MUTED)),
                 FadeIn(txt("1 次  +  max(3 次, 3 次)  =  4 次",0,1.14,36,GOLD,bold=True)))
        pieces=VGroup(tag("下方   3 层",-4.23,-1.35,3.34,BROKE),
                      txt("+",-2.13,-1.35),tag("当前   1 层",0,-1.35,3.34,GOLD),
                      txt("+",2.13,-1.35),tag("上方   6 层",4.23,-1.35,3.34,SAFE))
        self.cue(FadeIn(txt("算楼层    三段拼成整栋楼",0,-.37,27,MUTED)),
                 sweep(*[FadeIn(z) for z in pieces]),rt=1.46)
        self.wipe()
        formula=VGroup(txt("F(t, e) =",-4.98,2.17,31,MINT,2.4,True),
                       txt("F(t−1, e−1)",-1.92,2.17,31,BROKE,3.1,True),
                       txt("+  1  +",.89,2.17,30,GOLD),
                       txt("F(t−1, e)",3.67,2.17,31,SAFE,3.2,True))
        g=grid([["次数 / 蛋数",0,1,2,3]]+[[f"{t} 次",*[coverage(t,e) for e in range(4)]]
               for t in range(5)],[MUTED]+[INK]*5,y=1.2,step=1.36,pitch=.65,size=22).shift(LEFT*2.75)
        self.cue(FadeIn(formula),FadeIn(g[0]),*[FadeIn(r[0]) for r in g[1:]],
                 FadeIn(txt("t 次，e 枚蛋，最多几层？",3.78,1.06,23,MINT)))
        self.cue(FadeIn(g[1][1:]),*[FadeIn(r[1]) for r in g[2:]],
                 FadeIn(txt("次数或蛋数为 0，就填 0",3.63,.27,22,MUTED)))
        self.wipe(cut=True)
        self.add(formula,g[0],g[1],g[2][0:2],g[3][0:2],g[4][0:2],g[5][0:2])
        frame=focus(g[4][3],MINT,.025)
        target=txt("求 F(3, 2)",3.79,1.23,29,MINT,bold=True)
        self.cue(sweep(*[FadeIn(row[2:]) for row in g[2:4]]),
                 FadeIn(g[4][2]),Create(frame),FadeIn(target),rt=1.4)
        lower=focus(g[3][2],BROKE,.027)
        upper=focus(g[3][3],SAFE,.027)
        lnote=txt("碎了     左上角    F(2, 1) = 2",3.78,.46,23,BROKE,5.48)
        unote=txt("没碎     正上方    F(2, 2) = 3",3.78,-.21,23,SAFE,5.48)
        with self.speaking():
            cursor=focus(g[4][3],BROKE,.027)
            self.play(Transform(cursor,focus(g[3][3],BROKE,.027)),run_time=.9)
            self.play(ReplacementTransform(cursor,lower),run_time=.7)
        self.cue(Indicate(formula[1],color=BROKE),TransformFromCopy(g[3][2],lnote),rt=1.35)
        self.cue(ReplacementTransform(focus(g[4][3],SAFE,.027),upper),rt=1.15)
        self.cue(Indicate(formula[3],color=SAFE),TransformFromCopy(g[3][3],unote),rt=1.3)

        def sum_into(t):
            # 从上一行复制两个加数，按实际层数拼接色条，再把和填回目标格。
            r = t+1
            a, b = coverage(t-1,1), coverage(t-1,2)
            source = [g[r-1][2][1], formula[2], g[r-1][3][1]]
            eq = VGroup(*[txt(s,0,0,34,c,bold=True) for s,c in
                          [(a,BROKE),("+",INK),(1,GOLD),("+",INK),(b,SAFE),("=",INK),(a+1+b,MINT)]])
            eq.arrange(RIGHT,buff=.22).move_to(xy(3.72,-1.11))
            bars=VGroup(*[panel(0,0,.45,.41,c,c,.04) for c in [BROKE]*a+[GOLD]+[SAFE]*b])
            bars.arrange(RIGHT,buff=.052).move_to(xy(3.72,-1.96))
            for i,blocks in enumerate((bars[:a],bars[a:a+1],bars[a+1:])):
                self.play(TransformFromCopy(source[i],eq[2*i],path_arc=-.42),
                          FadeIn(blocks,shift=UP*.12),
                          *([FadeIn(eq[2*i-1])] if i else []),run_time=.67)
            self.play(FadeIn(eq[5:]),run_time=.42)
            self.play(TransformFromCopy(eq[-1],g[r][3],path_arc=-.38),run_time=.92)
            self.play(Indicate(g[r][3],color=MINT),run_time=.55)
            return VGroup(eq,bars)

        with self.speaking():
            old_sum=sum_into(3)
        with self.speaking():
            self.play(FadeOut(old_sum,lnote,unote),FadeIn(g[4][4]),FadeIn(g[5][2]),
                      Transform(target,txt("求 F(4, 2)",3.79,1.23,29,MINT,bold=True)),
                      Transform(frame,focus(g[5][3],MINT,.025)),
                      Transform(lower,focus(g[4][2],BROKE,.027)),
                      Transform(upper,focus(g[4][3],SAFE,.027)),run_time=.84)
            self.play(TransformFromCopy(g[4][2],txt("左上角    F(3, 1) = 3",3.78,.46,24,BROKE)),
                      TransformFromCopy(g[4][3],txt("正上方    F(3, 2) = 6",3.78,-.21,24,SAFE)))
        with self.speaking():
            sum_into(4)
            self.play(FadeIn(g[5][4]),run_time=.38)
        self.wipe(cut=True)
        self.add(g,formula)
        br=focus(g[4][3],SAFE,.04)
        self.cue(Create(br),FadeIn(txt("目标   8 层",3.63,.97,32,GOLD,bold=True)),
                 FadeIn(txt("3 次，最多覆盖 6 层",3.63,-.04,26,SAFE)))
        self.cue(Transform(br,focus(g[5][3],MINT,.04)),
                 FadeIn(txt("4 次，最多覆盖 10 层",3.63,-1,26,MINT)),
                 FadeIn(tag("第一次 ≥ 8，答案是 4",3.86,-2,4.86,MINT,.71,23)))
        self.wipe()
        board=Walkthrough(self,solutions.reverse,"用次数反推楼高")
        board.show(1,2,"下标 e    0、1、2 枚蛋","[0, 0, 0]","可尝试次数为 0","t = 0")
        board.show(3,4,"目标 n = 10 层","cover[2] < 10","还没覆盖整栋楼","t 增加 1",SAFE)
        row=strip([0,3,6],3.13,.28,1.36,INK,.84,28)
        labels=VGroup(*[txt(f"{e} 枚",cell.get_x(),1.03,22,MUTED) for e,cell in enumerate(row)])
        phase=txt("第 3 轮  →  第 4 轮",4.49,-.64,23,INK)
        formula=tag("6 + 1 + 3",4.49,-1.78,4.2,GOLD,.84,25)
        mark=focus(row[2],GOLD,.03)
        region=focus(board.lines[4:6],GOLD,.10)
        with self.speaking():
            self.play(FadeOut(board.notes),ReplacementTransform(board.bar,region),
                      FadeIn(labels,row,phase),run_time=.78)
            self.play(Create(mark),Indicate(row[1],color=BROKE),FadeIn(formula),run_time=1.2)
        with self.speaking():
            self.play(Transform(row[2],tag(10,row[2].get_x(),.28,1.30,MINT,.84,28)),
                      Transform(formula,tag("6 + 1 + 3 = 10",4.49,-1.78,4.2,MINT,.84,25)))
            self.wait(1.03)
            self.play(Transform(mark,focus(row[1],GOLD,.03)),
                      Transform(formula,tag("3 + 1 + 0 = 4",4.49,-1.78,4.2,SAFE,.84,25)))
            self.play(Transform(row[1],tag(4,row[1].get_x(),.28,1.30,SAFE,.84,28)))
        with self.speaking():
            self.play(FadeOut(mark),Transform(phase,txt("如果先把 3 改为 4",4.49,-.64,23,BROKE)),
                      Transform(formula,tag("误算   6 + 1 + 4 = 11",4.49,-1.78,4.2,BROKE,.84,23)),
                      Indicate(row[1],color=BROKE))
        board.bar=region
        board.notes=VGroup(labels,row,phase,formula)
        board.show(7,7,"两枚蛋，目标 10 层","10 ≥ 10","第一次够用","返回 4 次",MINT)
        self.wipe()
        self.cue(FadeIn(txt("k 枚蛋，n 层楼    ·    最少要预留 T 次",0,2.11,32,INK,bold=True)),
                 FadeIn(tag("共更新 T 轮",-3.1,.94,5.45,GOLD)),
                 FadeIn(tag("每轮算 k 个数",3.1,.94,5.45,SAFE)),
                 FadeIn(txt("时间    O(kT)",0,-.35,39,MINT,bold=True)),
                 FadeIn(txt("一个长度为 k + 1 的数组    ·    空间 O(k)",0,-1.71,27,MUTED)))
        self.finish()


class S7Hundred(Lesson):
    def construct(self):
        self.header("两枚蛋，挑战一百层")
        self.add(txt("100 层",0,1.45,60,GOLD,bold=True))
        self.cue(
                 FadeIn(egg(-.53,-.18,1.12)),FadeIn(egg(.53,-.18,1.12)),
                 FadeIn(txt("最少预留几次？",0,-1.8,31)))
        self.wipe()
        g=grid([["次数 t",1,2,3,4,5,6],["1 枚蛋",1,2,3,4,5,6],
                ["2 枚蛋",1,3,6,10,15,21]],[MUTED,SAFE,GOLD],y=2.04,step=1.46)
        self.cue(FadeIn(g[0]),FadeIn(g[1]))
        self.cue(FadeIn(g[2][0]),sweep(*[FadeIn(v) for v in g[2][1:]]),
                 FadeIn(txt("F(t, 2) = 1 + 2 + … + t = t(t + 1) / 2",0,-.81,33,GOLD)),rt=1.62)
        self.cue(FadeIn(tag("13 次    91 层",-3.15,-1.75,4.9,BROKE)),
                 FadeIn(tag("14 次    105 层",3.15,-1.75,4.9,MINT)))
        self.cue(Indicate(g[2],color=GOLD),
                 FadeIn(txt("91 < 100 ≤ 105    →    最少 14 次",0,-2.55,25,MINT,bold=True)))
        self.wipe()
        self.cue(FadeIn(txt("最少要预留几次？",0,2,33,GOLD,bold=True)),
                 FadeIn(txt("固定起点取较大值，再选最省的起点",0,1.08,29)),
                 FadeIn(txt("二分找交界     /     沿用上一格的交界",0,.37,22,MUTED)))
        self.cue(FadeIn(txt("最多能覆盖多少层？",0,-.81,33,MINT,bold=True)),
                 FadeIn(txt("下方层数   +   当前一层   +   上方层数",0,-1.86,29)))
        self.wipe()
        self.cue(FadeIn(txt("思考题    ·    两枚蛋，十层楼",0,2,31,MUTED)),
                 FadeIn(txt("四次够用，具体怎么扔？",0,.76,41,GOLD,bold=True)))
        self.cue(FadeIn(tag("填表时，把每一格的最优起点也记下来",0,-.69,10.34,SAFE,.9,28)),
                 FadeIn(txt("扔完之后，下一次看哪一格？",0,-1.88,29,INK)),pause=1.2)
        self.wipe()
        self.cue(FadeIn(egg(-.48,1.15,.93)),FadeIn(egg(.48,1.15,.93)),
                 FadeIn(txt("感谢大家观看",0,-.24,49,GOLD,bold=True)),
                 FadeIn(txt("我们下期见",0,-1.54,30,INK)),pause=1.45)
        self.finish()
