"""Build a queued post: render post.json, export metadata-free JPEGs to slides/.

    .venv/bin/python skill/scripts/build.py queue/<folder> [queue/<folder> ...]

Replaces the folder's slides/ with a fresh set (01.jpg onward, quality 92, no EXIF/XMP).
Fails without touching slides/ if any slide fails a fit check or the post breaks the
carousel shape in AUTOPILOT.md (hook cover, stake, numbered ideas, recap, one-action close).
"""
import json, shutil, sys, tempfile
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import render as R

def check(slides):
    kinds = [s["kind"] for s in slides]
    errs = []
    if kinds[0] != "cover": errs.append("slide 1 must be the cover")
    if kinds[-1] != "close": errs.append("the last slide must be the close")
    if "recap" not in kinds[-2:-1]: errs.append("the slide before the close must be the recap")
    if not 6 <= len(slides) <= 10: errs.append(f"{len(slides)} slides; use 6 to 10")
    words = len(slides[0]["title"].split())
    if words > 12: errs.append(f"cover hook is {words} words; the limit is 12")
    if not slides[0].get("body", "").strip(): errs.append("the cover needs its one-line promise (body)")
    for i, s in enumerate(slides[1:-1], 2):
        limit = {"guide": 25, "step": 40}.get(s["kind"])
        if limit and len(s.get("body", "").split()) > limit:
            errs.append(f"slide {i} body is over {limit} words; split it")
    return errs

def build(folder):
    folder = Path(folder)
    manifest = json.loads((folder / "post.json").read_text(encoding="utf-8"))
    slides = manifest["slides"]
    errs = check(slides)
    if errs:
        raise ValueError("; ".join(errs))
    images = [R.render(s, folder, manifest, i, len(slides)) for i, s in enumerate(slides, 1)]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        for i, im in enumerate(images, 1):
            im.convert("RGB").save(Path(tmp) / f"{i:02}.jpg", "JPEG", quality=92, optimize=True)
        out = folder / "slides"
        if out.exists():
            shutil.rmtree(out)
        shutil.move(tmp, out)
        Path(tmp).mkdir()  # so the context manager has something to remove
    return len(images)

if __name__ == "__main__":
    failed = 0
    for f in sys.argv[1:]:
        try:
            print(f"{f}: {build(f)} slides")
        except (KeyError, TypeError, ValueError, OSError) as e:
            failed += 1
            print(f"{f}: FAILED: {e}")
    sys.exit(1 if failed else 0)
