#!/usr/bin/env python3
"""Publish the next queued carousel to Instagram through the official API.

Run it every hour (GitHub Actions does, see .github/workflows/publish.yml).
It posts 2 carousels a day (John, 2026-12-30: "only 2 posts on hwj a day from now
on"; it was 4 a day from 2026-12-24):
one for each hour in POST_HOURS local time (default 12 pm and 5 pm,
America/Boise), oldest queue folder first. A slot is filled by the first run at
or after its hour, so a run GitHub starts late (or an hour it skips) still gets
that slot's post out, and a slot never posts twice. Nothing posts outside
POST_START_HOUR to POST_END_HOUR (9 am to 5 pm).

Queue layout:  queue/<YYYY-MM-DD>-<slug>/slides/01.jpg ... + caption.txt
  * A folder dated in the future waits until that day.
  * A folder containing a file named HOLD is skipped.
  * published.json records what has gone out, so nothing posts twice.

Environment:
  IG_ACCESS_TOKEN  Meta token with instagram_content_publish. Never commit it.
                   A system-user token from the app's Unified login setup
                   (starts with EAA, never expires) is used on
                   graph.facebook.com; an Instagram Login token (starts with
                   IG) on graph.instagram.com. On a Mac it is read from the
                   Keychain item "houseswithjohn-instagram" (account "token").
  IG_USER_ID       Instagram account ID. Defaults to @houseswithjohn's.
  POST_HOURS       Comma-separated local hours that each get one post. The
                   number of hours is the number of posts a day. Default
                   12,17.
  COLLABORATORS    Comma-separated Instagram usernames invited as collaborators on
                   every post (max 3). Defaults to theholtrealtygroup (Andrew
                   Holt). Set it to an empty string to turn collaboration off.
  IMAGE_BASE_URL   Optional public URL of this folder. Without it (the repo is
                   private) slides are hosted on litterbox.catbox.moe
                   (freeimage.host as backup) right before publishing.
Options: --dry-run (no API calls), --force (ignore the time window),
         --check (test the token and image hosting; posts nothing).
"""
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
QUEUE = ROOT / "queue"
STATE = ROOT / "published.json"
TZ = ZoneInfo(os.environ.get("POST_TIMEZONE", "America/Boise"))
START = int(os.environ.get("POST_START_HOUR", "9"))
END = int(os.environ.get("POST_END_HOUR", "17"))
HOURS = sorted({int(h) for h in os.environ.get("POST_HOURS", "12,17").split(",") if h.strip()})
VERSION = os.environ.get("GRAPH_VERSION", "v21.0").strip("/")
HOUSESWITHJOHN_IG_ID = "17841423536374895"
MIN_GAP = dt.timedelta(minutes=10)  # stops two runs that start close together from both posting
KEYCHAIN_SERVICE = "houseswithjohn-instagram"
COLLABORATORS = [u.strip().lstrip("@") for u in
                 os.environ.get("COLLABORATORS", "theholtrealtygroup").split(",") if u.strip()][:3]


def log(msg):
    print(msg, flush=True)


def call(method, path, **params):
    tok = os.environ["IG_ACCESS_TOKEN"]
    params["access_token"] = tok
    data = urllib.parse.urlencode(params).encode()
    host = "https://graph.instagram.com/" if tok.startswith("IG") else "https://graph.facebook.com/"
    url = host + VERSION + "/" + path
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise SystemExit(f"Instagram API error {e.code} on {path}: {body}") from None


def wait_ready(container):
    for _ in range(30):
        status = call("GET", container, fields="status_code").get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Container {container} failed with status {status}")
        time.sleep(5)
    raise SystemExit(f"Container {container} was not ready after 150 seconds")


def token():
    if os.environ.get("IG_ACCESS_TOKEN"):
        return os.environ["IG_ACCESS_TOKEN"]
    try:  # macOS Keychain item made with: security add-generic-password -s houseswithjohn-instagram -a token -w
        out = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", KEYCHAIN_SERVICE,
                              "-a", "token", "-w"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        out = None
    if out and out.returncode == 0 and out.stdout.strip():
        os.environ["IG_ACCESS_TOKEN"] = out.stdout.strip()
        return os.environ["IG_ACCESS_TOKEN"]
    raise SystemExit("No Instagram token. Add it to the Keychain (see README) or set IG_ACCESS_TOKEN.")


def _upload(endpoint, fields, path):
    boundary = "----autopost" + os.urandom(8).hex()
    body = b"".join(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
                    for k, v in fields.items())
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"fileToUpload\"; filename=\"{path.name}\"\r\n"
             f"Content-Type: image/jpeg\r\n\r\n").encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(endpoint, data=body, method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                                          "User-Agent": "autopost/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode().strip()


def _freeimage(path):
    boundary = "----autopost" + os.urandom(8).hex()
    fields = {"key": "6d207e02198a847aa98d0a2a901485a5", "action": "upload", "format": "json"}
    body = b"".join(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
                    for k, v in fields.items())
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"source\"; filename=\"{path.name}\"\r\n"
             f"Content-Type: image/jpeg\r\n\r\n").encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request("https://freeimage.host/api/1/upload", data=body, method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                                          "User-Agent": "autopost/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["image"]["url"]


def _tmpfiles(path):
    """tmpfiles.org keeps a file 60 minutes. Its /dl/ URL serves the raw image."""
    boundary = "----autopost" + os.urandom(8).hex()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
            f"Content-Type: image/jpeg\r\n\r\n").encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request("https://tmpfiles.org/api/v1/upload", data=body, method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                                          "User-Agent": "autopost/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        url = json.load(r)["data"]["url"]
    return url.replace("http://", "https://", 1).replace("tmpfiles.org/", "tmpfiles.org/dl/", 1)


def upload_catbox(path):
    """Host one slide publicly so Instagram can fetch it. Returns its URL.

    litterbox.catbox.moe keeps files 72 hours, long enough for Instagram to copy
    the image at publish time. freeimage.host is the backup. (Instagram's
    servers fail to fetch from files.catbox.moe, so it is not used.)
    """
    # GitHub's servers are refused by catbox ("Invalid uploader", HTTP 412) since 2026-12-19, so
    # tmpfiles.org goes first; the others stay as backups (and for runs from a Mac).
    attempts = [lambda: _tmpfiles(path)] * 2 + [lambda: _upload("https://litterbox.catbox.moe/resources/internals/api.php",
                                {"reqtype": "fileupload", "time": "72h"}, path)] * 2 + [lambda: _freeimage(path)]
    last = ""
    for i, attempt in enumerate(attempts):
        log(f"Hosting {path.name} (try {i + 1}/{len(attempts)})")
        try:
            url = attempt()
            if url.startswith("https://"):
                return url
            last = url[:200]
        except (urllib.error.URLError, OSError, KeyError, ValueError) as e:
            last = str(e)[:200]
        log(f"  failed: {last}")
        time.sleep(3 + 2 * i)
    raise SystemExit(f"Image host refused {path.name}: {last or 'empty reply'}")


def host_one(slide):
    base = os.environ.get("IMAGE_BASE_URL")
    if base:
        return f"{base.rstrip('/')}/{slide.relative_to(ROOT).as_posix()}"
    return upload_catbox(slide)


def slide_urls(folder, slides):
    """Public URLs for the slides, in order. Saved in urls.txt so each slide is hosted once."""
    saved = folder / "urls.txt"  # a record only: hosted copies expire, so each run uploads fresh
    base = os.environ.get("IMAGE_BASE_URL")
    if base:
        return [f"{base.rstrip('/')}/{s.relative_to(ROOT).as_posix()}" for s in slides]
    urls = [upload_catbox(s) for s in slides]
    saved.write_text("\n".join(urls) + "\n")
    return urls


def user_id():
    if os.environ.get("IG_USER_ID"):
        return os.environ["IG_USER_ID"]
    if not os.environ["IG_ACCESS_TOKEN"].startswith("IG"):
        return HOUSESWITHJOHN_IG_ID
    me = call("GET", "me", fields="user_id,username")
    return str(me.get("user_id") or me["id"])


def make_container(user, urls_or_children, caption, collaborators=None):
    """Create the post container (single image or carousel) and wait for it.

    Collaborators are invited with the post. If Instagram rejects the invite (a
    private account, a typo, a blocked account), the post goes out without it
    rather than missing its hour.
    """
    collaborators = COLLABORATORS if collaborators is None else collaborators
    kind, items = urls_or_children
    for collab in ([collaborators, []] if collaborators else [[]]):
        extra = {"collaborators": json.dumps(collab)} if collab else {}
        try:
            if kind == "single":
                container = call("POST", f"{user}/media", image_url=items[0], caption=caption, **extra)["id"]
            else:
                container = call("POST", f"{user}/media", media_type="CAROUSEL",
                                 children=",".join(items), caption=caption, **extra)["id"]
            wait_ready(container)
            if collab:
                log(f"Collaboration invite sent to {', '.join('@' + c for c in collab)}")
            return container
        except SystemExit as e:
            if not collab:
                raise
            log(f"Collaborator invite failed ({str(e)[:300]}). Posting without it.")


def next_post(state, today):
    for folder in sorted(p for p in QUEUE.iterdir() if p.is_dir()):
        if folder.name in state or (folder / "HOLD").exists():
            continue
        try:
            if dt.date.fromisoformat(folder.name[:10]) > today:
                continue
        except ValueError:
            pass
        slides = sorted((folder / "slides").glob("*.jpg"))
        caption = folder / "caption.txt"
        if not slides or not caption.exists():
            log(f"Skipping {folder.name}: needs slides/*.jpg and caption.txt")
            continue
        return folder, slides, caption.read_text(encoding="utf-8").strip()
    return None


def slot_due(now, last):
    """Return the start of the slot this run should fill, or None if nothing is due.

    The slot is the latest POST_HOURS hour that has started today. It is due when no
    post has gone out since it started, so each slot posts once and a missed slot is
    made up by the next run inside the window (never two posts for one slot).
    """
    if not (START <= now.hour <= END):
        return None
    started = [h for h in HOURS if h <= now.hour]
    if not started:
        return None
    slot = now.replace(hour=started[-1], minute=0, second=0, microsecond=0)
    if last and (last >= slot or now - last < MIN_GAP):
        return None
    return slot


def check():
    """Test the token and the image hosting without posting anything.

    Hosts one slide and has Instagram fetch it into an unpublished carousel item
    (unpublished items expire on their own after 24 hours).
    """
    token()
    user = user_id()
    name = call("GET", user, fields="username").get("username")
    log(f"Token OK for @{name}")
    found = next_post({} if not STATE.exists() else json.loads(STATE.read_text()), dt.date.max)
    if not found:
        log("Queue is empty, so there is no slide to test hosting with.")
        return
    folder, slides, _ = found
    url = host_one(slides[0])
    log(f"Hosted {folder.name}/{slides[0].name}")
    child = call("POST", f"{user}/media", image_url=url, is_carousel_item="true")["id"]
    wait_ready(child)
    log("Instagram fetched the hosted slide.")
    if COLLABORATORS and len(slides) > 1:  # an unpublished carousel container expires on its own in 24 hours
        url2 = host_one(slides[1])
        child2 = call("POST", f"{user}/media", image_url=url2, is_carousel_item="true")["id"]
        wait_ready(child2)
        call("POST", f"{user}/media", media_type="CAROUSEL", children=f"{child},{child2}",
             caption="collab check (never published)",
             collaborators=json.dumps(COLLABORATORS))
        log(f"Instagram accepted collaborators {COLLABORATORS} on a test carousel.")
    log("CHECK OK (nothing was posted)")


def main():
    if "--check" in sys.argv:
        return check()
    dry, force = "--dry-run" in sys.argv, "--force" in sys.argv
    now = dt.datetime.now(TZ)
    if not force and not (START <= now.hour <= END):
        log(f"{now:%Y-%m-%d %H:%M %Z} is outside the {START}:00-{END}:00 window. Nothing to do.")
        return
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    times = [dt.datetime.fromisoformat(v["published_at"]).astimezone(TZ) for v in state.values()]
    last = max(times) if times else None
    if not force and not slot_due(now, last):
        nxt = next((h for h in HOURS if h > now.hour), None)
        when = f"{nxt}:00" if nxt is not None else "tomorrow"
        did = f"Last post went out at {last:%H:%M}. " if last and last.date() == now.date() else ""
        log(f"{now:%Y-%m-%d %H:%M} {did}Next slot: {when} ({len(HOURS)} posts a day).")
        return
    found = next_post(state, now.date())
    if not found:
        log("Queue is empty. Nothing to post.")
        return
    folder, slides, caption = found
    if len(slides) > 10:
        raise SystemExit(f"{folder.name} has {len(slides)} slides; the API allows 10")
    log(f"{now:%Y-%m-%d %H:%M} Next: {folder.name} ({len(slides)} slides)")
    if dry:
        log("Dry run: nothing hosted or posted.")
        return
    token()
    urls = slide_urls(folder, slides)
    user = user_id()
    if len(urls) == 1:
        container = make_container(user, ("single", urls), caption)
    else:
        children = []
        for u in urls:
            child = call("POST", f"{user}/media", image_url=u, is_carousel_item="true")["id"]
            wait_ready(child)
            children.append(child)
        container = make_container(user, ("carousel", children), caption)
    media = call("POST", f"{user}/media_publish", creation_id=container)["id"]
    link = call("GET", media, fields="permalink").get("permalink", "")
    state[folder.name] = {"media_id": media, "permalink": link,
                          "published_at": dt.datetime.now(TZ).isoformat(timespec="seconds")}
    STATE.write_text(json.dumps(state, indent=2) + "\n")
    log(f"Published {folder.name}: {link}")


if __name__ == "__main__":
    main()
