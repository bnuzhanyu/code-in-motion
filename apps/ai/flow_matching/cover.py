"""Manim opening sequence and typeset mathematical overlays."""
from manim import *
from pathlib import Path
from PIL import Image
import numpy as np
from script import ASSETS, BUILD, OUT

config.background_color="#080F1D"
config.media_dir=str(OUT/"media/manim")
import os
FONT=os.getenv("FM_FONT_NAME","PingFang SC")
C=["#66BDFF","#4BF3B0","#FFB86B"]


class Opening(Scene):
    def construct(self):
        digits=np.load(ASSETS/"digits.npz")["x"][:,[7,17,27]]
        def pix(j,r):
            value=np.clip((digits[j,r]+1)*.5,0,1)
            return np.stack([12+219*value,23+227*value,40+215*value],axis=2).astype(np.uint8)
        def square(j,r,x,y):
            return ImageMobject(pix(j,r)).set_height(1.42).move_to([x,y,0])
        def label(words,h,color):
            return Text(words,font=FONT,weight=BOLD,color=color).set_height(h)
        head=VGroup(label("Flow Matching",.66,C[0]),label("是怎么生成图像的？",.68,"#F5FAFF"))
        head.arrange(RIGHT,buff=.22).set_y(3.23)
        sub=label("从两弯月牙到手写数字",.34,"#BBD4E9").set_y(2.47)
        self.add(head,sub)
        clock=ValueTracker(0)
        for r,col in enumerate(C):
            y=1.25-1.79*r
            for x,k in [(-5.22,0),(5.22,50)]:
                self.add(RoundedRectangle(width=1.52,height=1.52,corner_radius=.08,color=col,
                                          stroke_width=2.6).move_to([x,y,0]),square(k,r,x,y))
            def curve(p,r=r,y=y):
                return np.array([-4.36+p*8.72,y+.115*np.sin(2*np.pi*p+r*1.6)*np.sin(np.pi*p),0])
            for h in [-1,0,1]:
                self.add(ParametricFunction(lambda u,h=h:curve(u)+UP*(.22*h*np.sin(u*np.pi)),
                          t_range=[0,1,.01],color=col,stroke_width=2.8 if not h else 1.5,
                          stroke_opacity=.83 if not h else .39))
            for j in range(12):
                d=Dot(radius=.022+.007*(j%3),color=col,fill_opacity=.72)
                d.add_updater(lambda m,j=j,curve=curve:m.move_to(curve((j/12+clock.get_value()*.74)%1)))
                self.add(d)
            movable=square(0,r,0,y)
            def update(m,r=r,curve=curve):
                k=round(50*clock.get_value())
                m.pixel_array[:,:,:3]=pix(k,r)
                m.move_to(curve(.12+.76*clock.get_value()))
            movable.add_updater(update)
            frame=RoundedRectangle(width=1.52,height=1.52,corner_radius=.075,color=col,stroke_width=4)
            frame.add_updater(lambda m,curve=curve:m.move_to(curve(.12+.76*clock.get_value())))
            self.add(movable,frame)
        self.play(clock.animate.set_value(1),run_time=4.,rate_func=smooth)


EQUATIONS={
 "io":r"(x_t,\,t,\,c)\quad\longmapsto\quad v_\theta(x_t,t,c)",
 "guidance":r"v_{\rm cfg}=v_{\varnothing}+w\,(v_c-v_{\varnothing})",
 "adaln":r"{\rm adaLN}(h,t)=\gamma(t)\odot{\rm LN}(h)+\beta(t)",
 "heun":r"x_{\rm next}=x+\Delta t\,\frac{v_1+v_2}{2}",
 "film":r"h'=\gamma(t,c)\odot h+\beta(t,c)",
 "logit":r"t={\rm sigmoid}(z),\qquad z\sim\mathcal N(0,1)",
 "shift":r"t'=\frac{t}{t+s\,(1-t)}\,,\qquad s>1",

 "fm":r"L_{\mathrm{FM}}=\mathbb E\,\left\|v_{\theta}(X_t,t,c)-v^{*}(X_t,t,c)\right\|^2",
 "cfm":r"L_{\mathrm{CFM}}=\mathbb E\,\left\|v_{\theta}(X_t,t,c)-(X_1-X_0)\right\|^2",
 "sampling":r"X_0\sim\mathcal N(0,I),\quad (X_1,c)\sim p_{\rm data},\quad t\sim U[0,1]",
 "xt":r"X_t=(1-t)X_0+tX_1",
 "derivative":r"U=\frac{dX_t}{dt}=X_1-X_0",
 "normal":r"X_t\mid X_1=y\ \sim\ \mathcal N\!\left(ty,(1-t)^2\right)",
 "quadratic":r"\tfrac12(a-2)^2+\tfrac12(a+2)^2=a^2+4",
 "average":r"v^{*}(X_t,t)=\mathbb E[U\mid X_t,t]",
 "fm_scalar":r"L_{\mathrm{FM}}=\mathbb E\,\left(v_{\theta}(X_t,t)-v^{*}(X_t,t)\right)^2",
 "cfm_scalar":r"L_{\mathrm{CFM}}=\mathbb E\,\left(v_{\theta}(X_t,t)-(X_1-X_0)\right)^2",
 "gap":r"L_{\mathrm{CFM}}=L_{\mathrm{FM}}+\mathbb E\,\left\|U-v^{*}\right\|^2",
 "flux":r"\rho_{+}u_{+}+\rho_{-}u_{-}=(\rho_{+}+\rho_{-})\,v",
 "ideal":r"v(x,t)=\frac{\tanh\!\left(tx/(1-t)^2\right)-x}{1-t}",
 "slope":r"\partial_x v(0,t)=\frac{t-(1-t)^2}{(1-t)^3}",
 "mass":r"\frac{d}{dt}P(a<X_t<b)=J(a,t)-J(b,t)",
 "zero":r"v(0,t)=0,\quad 0\leq t<1",
 "ratio":r"v=\frac{\rho_+u_+ + \rho_-u_-}{\rho_+ + \rho_-}",
 "update":r"x_{k+1}=x_k+\Delta t\,v_\theta(x_k,t_k,c)",
 "velocity":r"(x,t,c)\quad\longmapsto\quad v_\theta(x,t,c)",
}


def formulas():
    directory=ASSETS/"math"
    directory.mkdir(exist_ok=True,parents=True)
    with tempconfig({"background_opacity":0,"pixel_width":2880,"pixel_height":1000,
                     "frame_width":15.84,"frame_height":5.5,"verbosity":"ERROR"}):
        cam=Camera()
        for name,tex in EQUATIONS.items():
            obj=MathTex(tex,color="#F1F6FF").scale_to_fit_width(14.7)
            if obj.height>4.7:
                obj.scale_to_fit_height(4.7)
            if name in ("fm","cfm"):
                for glyph in obj[0][-(12 if name=="fm" else 9):-2]:
                    glyph.set_color("#FFBC6D" if name=="fm" else "#4BF3B0")
            if name in ("fm_scalar","cfm_scalar"):
                for glyph in obj[0][-(10 if name=="fm_scalar" else 9):-2]:
                    glyph.set_color("#FFBC6D" if name=="fm_scalar" else "#4BF3B0")
            cam.reset()
            cam.capture_mobjects([obj])
            im=cam.get_image()
            box=im.getbbox()
            assert box and box[0]>0 and box[1]>0
            im.crop(box).save(directory/(name+".png"))
            print(name,box,flush=True)


if __name__=="__main__":
    formulas()
