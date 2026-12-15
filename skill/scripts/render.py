"""Render an ordered Spilotros carousel. Requires Pillow 9.2+."""
import argparse
import json
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1080, 1350
M = 90
PAPER, INK, DARK = "#F8F7F4", "#1E2226", "#212428"
IVORY, GOLD, DEEP, PALE, RULE = "#F2F0EC", "#AE9562", "#81632F", "#E2D3AF", "#CBBC9A"
FONT = Path(__file__).resolve().parents[1] / "assets" / "Italiana-Regular.ttf"
SCENES = Path(__file__).resolve().parents[1] / "assets" / "idaho-covers"
PHOTO_TYPES = {".jpg", ".jpeg", ".png", ".webp"}

def scene_library():
    return sorted(p for p in SCENES.glob("*") if p.suffix.lower() in PHOTO_TYPES) if SCENES.is_dir() else []

def cover_image(s, base, manifest):
    """Every cover uses a scenic Idaho photo: the slide's own image, a named
    library scene, or the library photo picked by the manifest's scene_index."""
    if s.get("image"):
        return base / s["image"]
    library = scene_library()
    if not library:
        raise ValueError("Every cover needs a scenic Idaho photo. Add one to assets/idaho-covers/ or set image on the cover")
    if s.get("scene"):
        match = [p for p in library if p.stem.lower() == s["scene"].lower()]
        if not match:
            raise ValueError("No Idaho scene named " + s["scene"])
        return match[0]
    return library[int(manifest.get("scene_index", 0)) % len(library)]

def font(px):
    return ImageFont.truetype(str(FONT), px)

def wrap(draw, value, face, width):
    lines = []
    for paragraph in value.splitlines():
        line = ""
        for word in paragraph.split():
            candidate = (line + " " + word).strip()
            if draw.textlength(word, font=face) > width:
                raise ValueError("Shorten the unbroken word: " + word)
            if line and draw.textlength(candidate, font=face) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
    return lines

def block(draw, xy, value, px, width, limit, fill, leading, align="left"):
    face = font(px)
    lines = wrap(draw, value.strip(), face, width)
    if len(lines) > limit:
        raise ValueError(f"Text at {px}px needs {len(lines)} lines (limit {limit}): {value}")
    x, y = xy
    for line in lines:
        left = x if align == "left" else (W - draw.textlength(line, font=face)) / 2
        draw.text((left, y), line, font=face, fill=fill, anchor="lt", stroke_width=0)
        y += leading
    return y

def eyebrow(draw, label, x, y, color, center=False):
    face = font(32)
    label = " ".join(label.upper().split())
    track = 4
    width = sum(draw.textlength(c, font=face) for c in label) + track * max(0,len(label)-1)
    if width > W - 2*M:
        raise ValueError("Shorten the section label")
    x = (W-width)/2 if center else x
    for c in label:
        draw.text((x,y),c,fill=color,font=face,anchor="lt")
        x += draw.textlength(c,font=face) + track

def footer(draw, dark):
    color = IVORY if dark else INK
    line = GOLD if dark else RULE
    draw.line((M,1150,W-M,1150),fill=line,width=2)
    x,y=M,1190
    draw.rounded_rectangle((x,y,x+52,y+52),radius=5,outline=color,width=2)
    draw.line([(x+14,y+36),(x+26,y+17),(x+38,y+36)],fill=color,width=2)
    draw.line((x+26,y+21,x+26,y+36),fill=line,width=2)
    draw.text((x+70,y+8),"John Spilotros",font=font(39),fill=color,anchor="lt")
    draw.text((W-M,y+15),"Keller Williams Realty Boise",font=font(30),fill=color,anchor="rt")

def photo(slide, base, size, path=None):
    focus = tuple(slide.get("focus", [0.5,0.5]))
    if len(focus)!=2 or not all(isinstance(n,(int,float)) and 0<=n<=1 for n in focus):
        raise ValueError("focus must contain two numbers between 0 and 1")
    with Image.open(path or base / slide["image"]) as source:
        return ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"),size,
                            method=Image.Resampling.LANCZOS,centering=focus)

def render(s, base, manifest=None):
    manifest=manifest or {}
    kind=s["kind"]
    if kind not in {"cover","detail","guide","close"}:
        raise ValueError("Unknown slide kind: "+kind)
    title=s["title"].strip()
    if not title:
        raise ValueError("A title is required")
    label=s.get("label","").strip()
    body=s.get("body","").strip()
    dark=kind in {"cover","close"}
    im=Image.new("RGB",(W,H), DARK if dark else PAPER)
    if kind=="cover":
        im=photo(s,base,(W,H),cover_image(s,base,manifest))
        # Retain the photo at the top. Darken the text area and footer for light type.
        ramp=Image.new("L",(1,H))
        ramp.putdata([int(255*(0.21+0.54*min(1,max(0,(y-180)/500)))) for y in range(H)])
        im=Image.composite(Image.new("RGB",(W,H),"#16191C"),im,ramp.resize((W,H)))
    d=ImageDraw.Draw(im)
    if kind=="cover":
        d.line((M,545,M+95,545),fill=GOLD,width=3)
        eyebrow(d,label,M,581,PALE)
        y=block(d,(M,668),title,98,W-2*M,3,IVORY,104)
        block(d,(M,y+22),body,43,W-2*M,2,IVORY,54)
        if y+22+len(wrap(d,body,font(43),W-2*M))*54>1130:
            raise ValueError("Shorten cover copy or move the supporting line to slide two")
    elif kind=="detail":
        im.paste(photo(s,base,(W,650)),(0,0))
        d.line((M,701,M+80,701),fill=GOLD,width=3)
        eyebrow(d,label,M,733,DEEP)
        y=block(d,(M,806),title,72,W-2*M,2,INK,78)
        end=block(d,(M,y+20),body,45,W-2*M,4,INK,56)
        if end>1128:raise ValueError("Shorten this detail or split it across two slides")
    elif kind=="guide":
        d.line((M,213,M+95,213),fill=GOLD,width=3)
        eyebrow(d,label,M,253,DEEP)
        y=block(d,(M,358),title,86,W-2*M,3,INK,94)
        d.line((M,y+34,W-M,y+34),fill=RULE,width=2)
        end=block(d,(M,y+83),body,54,W-2*M,7,INK,68)
        if end>1118:raise ValueError("Shorten this guide or split it across two slides")
    else:
        eyebrow(d,label,0,332,PALE,True)
        y=block(d,(M,442),title,90,W-2*M,3,IVORY,98,"center")
        end=block(d,(M,y+38),body,46,W-2*M,3,IVORY,60,"center")
        if end>1080:raise ValueError("Shorten the closing slide")
        d.line((W/2-48,end+34,W/2+48,end+34),fill=GOLD,width=3)
    footer(d,dark)
    return im

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("output",type=Path,help="New directory for numbered PNGs")
    args=parser.parse_args()
    manifest=json.loads(args.manifest.read_text(encoding="utf-8"))
    slides=manifest["slides"]
    if not slides or slides[0].get("kind")!="cover":
        parser.error("Start with a cover")
    if args.output.exists():
        parser.error("Use a new output directory to preserve previous exports")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as staging:
        dest=Path(staging)/"slides"
        dest.mkdir()
        for i,s in enumerate(slides,1):
            try:
                render(s,args.manifest.parent,manifest).save(dest/f"{i:02}.png")
            except (KeyError,TypeError,ValueError,OSError) as err:
                parser.error(f"Slide {i}: {err}")
        dest.rename(args.output)

if __name__=="__main__":
    main()
