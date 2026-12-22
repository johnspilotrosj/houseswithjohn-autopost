"""Render an ordered Spilotros carousel. Requires Pillow 9.2+."""
import argparse
import json
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1350
M = 90
PAPER, INK, DARK = "#F8F7F4", "#1E2226", "#212428"
IVORY, GOLD, DEEP, PALE, RULE = "#F2F0EC", "#AE9562", "#81632F", "#E2D3AF", "#CBBC9A"
# Cormorant Garamond Bold, the spilotrosrealty.com heading font (the site's own self-hosted
# variable file, weight axis 300-700). Every word on every slide uses it.
FONT = Path(__file__).resolve().parents[1] / "assets" / "CormorantGaramond-latin.woff2"
WEIGHT = 700
_FONTS = {}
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
    if px not in _FONTS:
        face = ImageFont.truetype(str(FONT), px)
        face.set_variation_by_axes([WEIGHT])
        _FONTS[px] = face
    return _FONTS[px]

# The site's logo: "JS" monogram under a roofline, with a ground line (40x40 viewBox,
# from the header SVG on spilotrosrealty.com). Strokes as (points, width, gold?).
def _cubic(p0, p1, p2, p3, n=24):
    return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t**2*c + t**3*d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for t in (i/n for i in range(n+1))]

def _logo_strokes():
    import math
    roof = [(6, 17.5), (20, 6), (34, 17.5)]
    j = [(17, 15.5), (17, 27)] + [(12.5 + 4.5*math.cos(a), 27 + 4.5*math.sin(a))
                                  for a in (math.pi*i/24 for i in range(25))]
    s, pt = [], (31, 17.5)
    for c1, c2, end in [((-1, -1.6), (-2.6, -2.4), (-4.4, -2.4)), ((-2.3, 0), (-4, 1.3), (-4, 3.2)),
                        ((0, 4.6), (8.8, 2.8), (8.8, 7.8)), ((0, 2.1), (-1.9, 3.6), (-4.5, 3.6)),
                        ((-2, 0), (-3.8, -0.9), (-4.8, -2.6))]:
        a = lambda d: (pt[0] + d[0], pt[1] + d[1])
        seg = _cubic(pt, a(c1), a(c2), a(end))
        s += seg if not s else seg[1:]
        pt = a(end)
    return [(roof, 1.6, False), (j, 1.9, False), (s, 1.9, True), ([(6, 35), (34, 35)], 1.2, False)]

def logo(im, x, y, size, color, gold):
    """Draw the monogram with its top-left at (x, y), size px square, antialiased."""
    k = 4
    big = size * k / 40
    mask_ink = Image.new("L", (size*k, size*k)); mask_gold = Image.new("L", (size*k, size*k))
    for pts, width, is_gold in _logo_strokes():
        d = ImageDraw.Draw(mask_gold if is_gold else mask_ink)
        xy = [(px*big, py*big) for px, py in pts]
        w = max(1, round(width*big*1.35))  # a touch heavier than the web header so it holds at feed size
        d.line(xy, fill=255, width=w, joint="curve")
        for px, py in (xy[0], xy[-1]):
            d.ellipse((px - w/2, py - w/2, px + w/2, py + w/2), fill=255)
    for mask, fill in ((mask_ink, color), (mask_gold, gold)):
        m = mask.resize((size, size), Image.Resampling.LANCZOS)
        im.paste(Image.new("RGB", (size, size), fill), (int(x), int(y)), m)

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
        draw.text((left, y + face.getmetrics()[0]), line, font=face, fill=fill, anchor="ls", stroke_width=0)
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
        draw.text((x,y+face.getmetrics()[0]),c,fill=color,font=face,anchor="ls")
        x += draw.textlength(c,font=face) + track

# Co-branding since 2026-12-22 (John's request): every footer pairs John's monogram and name
# with Andrew Holt's mark and name, over the brokerage both work under. The Holt Realty Group
# logo files come from the card Andrew emailed John; "dark" has the black parts turned ivory.
COLLAB = Path(__file__).resolve().parents[1] / "assets" / "collab"

def holt(kind, dark, height):
    with Image.open(COLLAB / f"holt-{kind}-{'dark' if dark else 'light'}.png") as im:
        return im.convert("RGBA").resize((round(im.width * height / im.height), height), Image.Resampling.LANCZOS)

def cross(draw, cx, cy, r, color, width=2):
    draw.line((cx - r, cy - r, cx + r, cy + r), fill=color, width=width)
    draw.line((cx - r, cy + r, cx + r, cy - r), fill=color, width=width)

# Footer people: (headshot file stem, name, phone). John's number is the one on spilotrosrealty.com,
# Andrew's the one on his card. Headshots are assets/collab/headshot-<stem>.jpg (square).
PEOPLE = [("john", "John Spilotros", "(215) 859-3267"), ("andrew", "Andrew Holt", "(208) 972-4296")]
FACE, FACE_GAP, MARK, NAME_PX, PHONE_PX = 92, 18, 44, 37, 31

def face(who, size):
    k = 4
    with Image.open(COLLAB / f"headshot-{who}.jpg") as src:
        im = src.convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size*k, size*k), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size*k - 1, size*k - 1), fill=255)
    return im, mask.resize((size, size), Image.Resampling.LANCZOS)

def ring(im, x, y, size, color, width=2):
    k = 4
    layer = Image.new("L", ((size + 8)*k, (size + 8)*k), 0)
    ImageDraw.Draw(layer).ellipse((2*k, 2*k, (size + 6)*k, (size + 6)*k), outline=255, width=width*k)
    layer = layer.resize((size + 8, size + 8), Image.Resampling.LANCZOS)
    im.paste(Image.new("RGB", layer.size, color), (x - 4, y - 4), layer)

def person_width(draw, name, phone, mark_w):
    return FACE + FACE_GAP + max(mark_w + 12 + draw.textlength(name, font=font(NAME_PX)),
                                 draw.textlength(phone, font=font(PHONE_PX)))

def person(im, draw, x, y, who, name, phone, dark):
    """Round headshot, then the person's mark and name over their phone number."""
    color = IVORY if dark else INK
    photo_, mask = face(who, FACE)
    im.paste(photo_, (x, y), mask)
    ring(im, x, y, FACE, GOLD)
    tx = x + FACE + FACE_GAP
    if who == "john":
        logo(im, tx, y + 2, MARK, color, GOLD); mw = MARK
    else:
        mark = holt("mark", dark, MARK - 2); im.paste(mark, (tx, y + 3), mark); mw = mark.width
    draw.text((tx + mw + 12, y + 6), name, font=font(NAME_PX), fill=color, anchor="lt")
    draw.text((tx, y + 56), phone, font=font(PHONE_PX), fill=PALE if dark else DEEP, anchor="lt")

def footer(im, draw, dark):
    draw.line((M,1150,W-M,1150),fill=GOLD if dark else RULE,width=2)
    y = 1172
    (w1, n1, p1), (w2, n2, p2) = PEOPLE
    bw1 = person_width(draw, n1, p1, MARK)
    bw2 = person_width(draw, n2, p2, holt("mark", dark, MARK - 2).width)
    x2 = round(W - M - bw2)
    if M + bw1 + 40 > x2:
        raise ValueError("Footer names or numbers are too long to sit side by side")
    person(im, draw, M, y, w1, n1, p1, dark)
    person(im, draw, x2, y, w2, n2, p2, dark)
    cross(draw, (M + bw1 + x2) / 2, y + FACE / 2, 9, GOLD)
    eyebrow(draw, "Keller Williams Realty Boise", 0, 1282, PALE if dark else DEEP, True)

def close_marks(im, draw):
    """Both logos as a sign-off above the closing question."""
    lock = holt("lockup", True, 150)
    js, gap, top = 120, 46, 118
    x = round((W - (js + gap*2 + lock.width)) / 2)
    logo(im, x, top + 15, js, IVORY, GOLD)
    cross(draw, x + js + gap, top + 75, 11, GOLD)
    im.paste(lock, (x + js + gap*2, top), lock)

def photo(slide, base, size, path=None):
    focus = tuple(slide.get("focus", [0.5,0.5]))
    if len(focus)!=2 or not all(isinstance(n,(int,float)) and 0<=n<=1 for n in focus):
        raise ValueError("focus must contain two numbers between 0 and 1")
    with Image.open(path or base / slide["image"]) as source:
        return ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"),size,
                            method=Image.Resampling.LANCZOS,centering=focus)

HANDLE = "@houseswithjohn"

def corner(draw, index, total, color=None):
    """Handle and slide number, top right of a text slide: screenshots travel without the
    profile, and a visible count ("3/8") shows the reader where the end is."""
    face_ = font(32)
    text = f"{HANDLE}   {index}/{total}" if index and total else HANDLE
    draw.text((W - M, 118 + face_.getmetrics()[0]), text, font=face_, fill=color or DEEP, anchor="rs")

def recap(draw, y, items, num=None, ink=None):
    """Numbered list for the screenshot slide: gold numeral, hanging indent, one item per row."""
    face_, lead, gap, indent = font(50), 60, 22, 70
    if not 2 <= len(items) <= 6:
        raise ValueError("A recap takes 2 to 6 items")
    for n, item in enumerate(items, 1):
        lines = wrap(draw, item.strip(), face_, W - 2*M - indent)
        if len(lines) > 2:
            raise ValueError("Shorten this recap item to two lines: " + item)
        draw.text((M, y + face_.getmetrics()[0]), f"{n}.", font=face_, fill=num or DEEP, anchor="ls")
        for line in lines:
            draw.text((M + indent, y + face_.getmetrics()[0]), line, font=face_, fill=ink or INK, anchor="ls")
            y += lead
        y += gap
    return y - gap

def backdrop(base, manifest):
    """The post's own cover photo, blurred and darkened, behind a numbered step. Added
    2026-12-22 from Instagram carousel research: the posts beating their accounts' normal
    numbers keep the cover photo behind every slide and put light type straight on it."""
    cover = (manifest.get("slides") or [{}])[0]
    im = photo(cover, base, (W, H), cover_image(cover, base, manifest))
    im = im.filter(ImageFilter.GaussianBlur(26))
    return Image.blend(im, Image.new("RGB", (W, H), "#16191C"), 0.66)

def fit_title(draw, title, sizes, width):
    """Largest (px, leading, lines) option whose line limit the title fits."""
    for px, leading, limit in sizes:
        if len(wrap(draw, title, font(px), width)) <= limit:
            return px, leading, limit
    raise ValueError("Shorten this title: " + title)

def render(s, base, manifest=None, index=None, total=None):
    manifest=manifest or {}
    kind=s["kind"]
    if kind not in {"cover","detail","guide","step","recap","close"}:
        raise ValueError("Unknown slide kind: "+kind)
    title=s["title"].strip()
    if not title:
        raise ValueError("A title is required")
    label=s.get("label","").strip()
    body=s.get("body","").strip()
    photo_set=any(x.get("kind")=="step" for x in manifest.get("slides",[]))
    dark=kind in {"cover","close","step"} or (kind=="recap" and photo_set)
    im=Image.new("RGB",(W,H), DARK if dark else PAPER)
    if kind=="step" or (kind=="recap" and photo_set):
        im=backdrop(base,manifest)
    if kind=="cover":
        im=photo(s,base,(W,H),cover_image(s,base,manifest))
        # Retain the photo at the top. Darken the text area and footer for light type.
        ramp=Image.new("L",(1,H))
        ramp.putdata([int(255*(0.21+0.54*min(1,max(0,(y-180)/500)))) for y in range(H)])
        im=Image.composite(Image.new("RGB",(W,H),"#16191C"),im,ramp.resize((W,H)))
    d=ImageDraw.Draw(im)
    if kind=="cover":
        px,lead,limit=fit_title(d,title,[(98,104,3),(84,90,4),(74,80,4)],W-2*M)
        up=70 if len(wrap(d,title,font(px),W-2*M))>3 else 0
        d.line((M,545-up,M+95,545-up),fill=GOLD,width=3)
        eyebrow(d,label,M,581-up,PALE)
        y=block(d,(M,668-up),title,px,W-2*M,limit,IVORY,lead)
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
        corner(d,index,total)
    elif kind=="step":
        # One numbered point per slide, light type on the blurred cover photo.
        num=str(s.get("num") or "").strip()
        nface=font(150)
        px,lead,limit=fit_title(d,title,[(86,94,3),(76,84,3)],W-2*M)
        # Centre the whole block between the handle line and the footer.
        tall=202+len(wrap(d,title,font(px),W-2*M))*lead+72+len(wrap(d,body,font(54),W-2*M))*68
        top=max(190,round(175+(945-tall)/2))
        d.text((M-4,top+nface.getmetrics()[0]),num,font=nface,fill=GOLD,anchor="ls")
        y=block(d,(M,top+202),title,px,W-2*M,limit,IVORY,lead)
        d.line((M,y+30,M+95,y+30),fill=GOLD,width=3)
        end=block(d,(M,y+72),body,54,W-2*M,7,IVORY,68)
        if end>1118:raise ValueError("Shorten this step or split it across two slides")
        corner(d,index,total,PALE)
    elif kind=="recap":
        d.line((M,213,M+95,213),fill=GOLD,width=3)
        eyebrow(d,label,M,253,PALE if dark else DEEP)
        y=block(d,(M,358),title,86,W-2*M,2,IVORY if dark else INK,94)
        d.line((M,y+34,W-M,y+34),fill=GOLD if dark else RULE,width=2)
        end=recap(d,y+80,s.get("items") or [],GOLD if dark else None,IVORY if dark else None)
        if end>1124:raise ValueError("Shorten the recap: fewer or shorter items")
        corner(d,index,total,PALE if dark else None)
    else:
        eyebrow(d,label,0,332,PALE,True)
        y=block(d,(M,442),title,90,W-2*M,3,IVORY,98,"center")
        end=block(d,(M,y+38),body,46,W-2*M,3,IVORY,60,"center")
        if end>1080:raise ValueError("Shorten the closing slide")
        d.line((W/2-48,end+34,W/2+48,end+34),fill=GOLD,width=3)
        close_marks(im,d)
    footer(im,d,dark)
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
                render(s,args.manifest.parent,manifest,i,len(slides)).save(dest/f"{i:02}.png")
            except (KeyError,TypeError,ValueError,OSError) as err:
                parser.error(f"Slide {i}: {err}")
        dest.rename(args.output)

if __name__=="__main__":
    main()
