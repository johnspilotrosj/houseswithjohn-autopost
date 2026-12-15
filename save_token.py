"""Ask for the Instagram token in a pop-up box, save it to Keychain and check it.

The token is never printed. Run: /usr/bin/python3 ~/houseswithjohn-autopost/save_token.py
"""
import subprocess
import urllib.error
import urllib.parse
import urllib.request

SERVICE, ACCOUNT = "houseswithjohn-instagram", "token"


def dialog(message, hidden=False, buttons=("OK",)):
    btns = "{" + ", ".join('"%s"' % b for b in buttons) + "}"
    script = 'display dialog "%s" with title "@houseswithjohn autopost" buttons %s default button "%s"' % (
        message, btns, buttons[-1])
    if hidden:
        script += ' default answer "" with hidden answer'
    out = subprocess.run(["/usr/bin/osascript", "-e", script, "-e",
                          "text returned of result" if hidden else "button returned of result"],
                         capture_output=True, text=True)
    if out.returncode:
        raise SystemExit("Cancelled.")
    return out.stdout.strip()


token = dialog("Paste your Instagram access token from the Meta page, then click Save.",
               hidden=True, buttons=("Cancel", "Save"))
token = "".join(token.split())
if len(token) < 50:
    dialog("That doesn't look like a full token (only %d characters). Copy it again from Meta and re-run." % len(token))
    raise SystemExit("Token too short: %d characters" % len(token))

if token.startswith("IG"):
    url = "https://graph.instagram.com/me?" + urllib.parse.urlencode(
        {"fields": "user_id,username,account_type", "access_token": token})
else:
    url = "https://graph.facebook.com/v21.0/17841423536374895?" + urllib.parse.urlencode(
        {"fields": "username,media_count", "access_token": token})
try:
    with urllib.request.urlopen(url, timeout=30) as r:
        info = r.read().decode()
except urllib.error.HTTPError as e:
    msg = e.read().decode()[:300]
    dialog("Instagram rejected that token, so it was NOT saved. Generate a new one on the Meta page and try again.")
    raise SystemExit("Instagram error %s: %s" % (e.code, msg))

subprocess.run(["/usr/bin/security", "add-generic-password", "-U", "-s", SERVICE, "-a", ACCOUNT,
                "-T", "/usr/bin/security", "-w", token], check=True)
check = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", SERVICE, "-a", ACCOUNT, "-w"],
                       capture_output=True, text=True)
if check.stdout.strip() != token:
    raise SystemExit("Saving to Keychain failed.")
print("Instagram account:", info)
print("TOKEN SAVED AND WORKING")
dialog("Token saved and working for this Instagram account:\\n" + info.replace('"', "'"))
