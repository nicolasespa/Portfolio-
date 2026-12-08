from pathlib import Path
from urllib.parse import quote
import json
root=Path("media")
try: order=json.loads(Path("gallery-order.json").read_text())
except (OSError, ValueError): order={}
def ordered(folder, extensions):
    paths=files(folder, extensions)
    ranks={name:i for i,name in enumerate(order.get(folder,[]))}
    return sorted(paths,key=lambda p:ranks.get(url(p),len(ranks)))
def files(folder, extensions):
    return sorted((p for p in (root/folder).glob("*") if p.is_file() and p.suffix.lower() in extensions),key=lambda p:p.name.casefold())
def url(p): return quote(p.as_posix(),safe="/")
images={".jpg",".jpeg",".png",".webp",".avif",".gif"}
portraits=files("autorretrato",images)
grades={}
for p in files("color-grading",images):
    stem=p.stem.lower()
    for suffix,key in [("-before","before"),("-after","after"),("-antes","before"),("-despues","after")]:
        if stem.endswith(suffix): grades.setdefault(stem[:-len(suffix)],{})[key]=url(p)
data=dict(portrait=url(portraits[0]) if portraits else "",galleries=[[url(p) for p in ordered(d,images)] for d in ["color","blanco-y-negro","retratos"]],films=[url(p) for p in files("motion",{".mp4",".webm",".mov"})],grades=[grades[k] for k in sorted(grades) if len(grades[k])==2])
Path("content.js").write_text("window.portfolioContent = "+json.dumps(data,ensure_ascii=True)+";\n")
