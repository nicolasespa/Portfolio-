from pathlib import Path
from urllib.parse import quote
import json
root=Path("media")
try: order=json.loads(Path("gallery-order.json").read_text())
except (OSError, ValueError): order={}
def ordered(folder, extensions):
    paths=[p for p in files(folder, extensions) if url(p) not in order.get('_hidden',[])]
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
    for suffix,key in [("-before","before"),("-after","after"),("-antes","before"),("-despues","after"),(" before","before"),(" after","after"),(" antes","before"),(" despues","after")]:
        if stem.endswith(suffix): grades.setdefault(stem[:-len(suffix)],{})[key]=url(p)
data=dict(portrait=url(portraits[0]) if portraits else "",galleries=[[url(p) for p in ordered(d,images)] for d in ["color","blanco-y-negro","retratos"]],films=[url(p) for p in files("motion",{".mp4",".webm",".mov"})],grades=[grades[k] for k in sorted(grades) if len(grades[k])==2])
from PIL import Image, ImageOps
import hashlib
previews={}
for p in [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in images]:
    try:
        with Image.open(p) as source:
            im=ImageOps.exif_transpose(source)
            profile=im.info.get("icc_profile")
            if im.mode not in ("RGB","RGBA"): im=im.convert("RGB")
            key=hashlib.sha256(p.read_bytes()).hexdigest()[:24]
            out={}
            for size,label in [(400,"thumb"),(1200,"preview")]:
                copy=im.copy()
                copy.thumbnail((size,size),Image.Resampling.LANCZOS)
                dest=Path("previews")/f"{key}-{size}.webp"
                dest.parent.mkdir(exist_ok=True)
                copy.save(dest,"WEBP",quality=82,method=4,**({"icc_profile":profile} if profile else {}))
                out[label]=url(dest)
            previews[url(p)]={**out,"width":im.width,"height":im.height}
    except Exception as exc:
        print(f"Preview skipped: {p}: {exc}")
data["hidden"]=[]
for d in ["color","blanco-y-negro","retratos"]:
    archived=[]
    for p in files("papelera/"+d,images):
        canonical=url(root/d/p.name)
        archived.append(canonical)
        if url(p) in previews: previews[canonical]=previews[url(p)]
    data["hidden"].append(sorted(set(archived+[url(p) for p in files(d,images) if url(p) in order.get("_hidden",[])])))
data["previews"]=previews
Path("content.js").write_text("window.portfolioContent = "+json.dumps(data,ensure_ascii=True)+";\n")
