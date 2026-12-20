"""The selected markdown is the sole source for narration and subtitles."""
import os
import re
from pathlib import Path
import hashlib

APP=Path(__file__).resolve().parent
ROOT=APP.parents[2]
SOURCE=APP/"narration.txt"
OUT=ROOT/"output/flow_matching_examples"
# 本地制作目录单独保留成片和分镜，公开示例不依赖它们。
if not os.getenv("FM_EXAMPLES") and (APP/"FlowMatching-E.md").is_file():
    SOURCE=APP/"FlowMatching-E.md"
    OUT=ROOT/"output/flow_matching_v6"
ASSETS=OUT/"assets"
BUILD=OUT/"build"
SUBS=BUILD/"subs"
FPS=30
TITLE="Flow Matching 极简入门"
SOURCE_HASH=hashlib.sha256(SOURCE.read_bytes()).hexdigest()


def segments(paragraph):
    units=re.findall(r'[^，。？！；：]+[，。？！；：]?',paragraph)
    n=len(units)
    best=[(0.,[]) for _ in range(n+1)]
    for a in range(n-1,-1,-1):
        options=[]
        for b in range(a+1,n+1):
            s="".join(units[a:b])
            if len(s)>34 and b>a+1:
                break
            length=len(re.sub(r"[a-zA-Z -]+","英文字",s))
            cost=.016*(length-20)**2+(2.1 if s[-1] not in "。？！；" else 0)
            cost+=sum(2.1 for token in units[a:b-1] if token[-1] in "。？！")
            options.append((cost+best[b][0],[s]+best[b][1]))
        best[a]=min(options,key=lambda x:x[0])
    assert "".join(best[0][1])==paragraph
    return best[0][1]


def speak(s):
    return (s.replace("去负一，还要向左走一点一","去负一还要向左走一点一")
            .replace("MLP","M L P")
            .replace("U-Net","U net")
            .replace("MMDiT","M M D I T")
            .replace("DiT","D I T")
            .replace("VAE","V A E")
            .replace("adaLN","Ada L N")
            .replace("CLIP、T5","Clip、T five")
            .replace("Heun 法","霍因法")
            .replace("CFG","C F G")
            .replace("Logit-Normal","Logit Normal")
            .replace("CFM","C F M")
            .replace(" FM"," F M"))


CHAPTERS,PARAS,LINES={},{},{}
for ln in SOURCE.read_text().splitlines():
    if ln.startswith("## "):
        number,title=ln[3:].split(maxsplit=1)
        name="E"+number
        CHAPTERS[name]=title
        PARAS[name]=[]
        LINES[name]=[]
    elif ln.strip() and not ln.startswith(("#",">")):
        PARAS[name].append(ln)
        LINES[name].extend((s,speak(s)) for s in ([ln] if name in ("E10","E11") and len(ln)<=30 else segments(ln)))
assert len(CHAPTERS)==12
if __name__=="__main__":
    for name,rows in LINES.items():
        print(name,"　".join(f"{j} {s}" for j,(s,_) in enumerate(rows)))
