"""Check that the Instagram token in Keychain works. Prints the account it belongs to, never the token."""
import subprocess
import urllib.error
import urllib.parse
import urllib.request

res = subprocess.run(
    ["/usr/bin/security", "find-generic-password", "-s", "houseswithjohn-instagram", "-a", "token", "-w"],
    capture_output=True, text=True,
)
token = res.stdout.strip()
if res.returncode or not token:
    raise SystemExit("No token found in Keychain (" + res.stderr.strip() + ")")
print("Token found:", len(token), "characters")

if token.startswith("IG"):
    url = "https://graph.instagram.com/me?" + urllib.parse.urlencode(
        {"fields": "user_id,username,account_type", "access_token": token})
else:
    url = "https://graph.facebook.com/v21.0/17841423536374895?" + urllib.parse.urlencode(
        {"fields": "username,media_count", "access_token": token})
try:
    with urllib.request.urlopen(url, timeout=30) as r:
        print("Instagram says:", r.read().decode())
        print("TOKEN OK")
except urllib.error.HTTPError as e:
    print("Instagram error", e.code, e.read().decode()[:400])
