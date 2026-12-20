"""Dispatch animation cues using the unmodified E-script and the measured audio clock."""
from bisect import bisect_right
from script import FPS
from design import W,H,canvas,T,INK,clamp,open_frame


def draw(name,k,cues):
    if name=="E01" and k<4*FPS:
        return open_frame(k)
    sec=k/FPS
    i=max(0,bisect_right([round(x["start"]*FPS) for x in cues],k)-1)
    cue=cues[i]
    p=clamp((sec-cue["start"])/(cue["end"]-cue["start"]))
    g=canvas()
    if name in ("E01","E02","E09"):
        from images import animate
    elif name in ("E03","E04","E08"):
        from transport import animate
    elif name in ("E05","E06","E07"):
        from theory import animate
    elif name in ("E10","E11"):
        from architecture import animate
    elif name=="E12":
        from applications import animate
    else:
        raise ValueError(name)
    animate(g,name,i,p)
    if round(cue["start"]*FPS)<=k<round(cue["end"]*FPS):
        T(g,960,1026,cue["text"],48,INK,1760,"med")
    return g.s
