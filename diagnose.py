"""Show the latest posts on @houseswithjohn as the API sees them. Never prints the token."""
import json
import subprocess
import urllib.parse
import urllib.request

tok = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", "houseswithjohn-instagram", "-a", "token",
                      "-w"], capture_output=True, text=True).stdout.strip()
q = urllib.parse.urlencode({"fields": "media_type,timestamp,permalink,caption,children{id}", "limit": 2,
                            "access_token": tok})
with urllib.request.urlopen("https://graph.facebook.com/v21.0/17841423536374895/media?" + q, timeout=60) as r:
    for m in json.load(r)["data"]:
        print(m["timestamp"], m["media_type"], m["permalink"], "slides:", len(m.get("children", {}).get("data", [])))
        print("   caption:", (m.get("caption") or "")[:90].replace("\n", " "))
