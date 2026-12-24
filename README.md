# @houseswithjohn autopost

Instagram carousels that are made a week at a time and go out on their own, 4 a day at 9 am, 12 pm, 3 pm and 5 pm Boise time (since 2026-12-24; one an hour, 9 a day, before that).

## What runs by itself

- **Publishing (4 a day: 9 am, 12 pm, 3 pm, 5 pm), in the cloud.** Since 2026-12-14 this folder is also the private GitHub repo `johnspilotrosj/houseswithjohn-autopost`. Its GitHub Actions workflow (`.github/workflows/publish.yml`) runs `publish_next.py` a few minutes after each hour, so posts go out with the Mac closed or off. The script hosts the next carousel's slides at public image links (litterbox.catbox.moe, with freeimage.host as a backup), posts them through Instagram's official API, and the workflow commits `published.json` and `autopost.log` back to the repo. GitHub sometimes starts a scheduled run late; the script fills each of the four slots (`POST_HOURS`, default `9,12,15,17`) once, with the first run at or after that hour, so a late or skipped run doesn't cost a slot its post. To change how many go out a day, change `POST_HOURS` in `publish_next.py`.
- **New posts (a week at a time), on this Mac.** The Claude scheduled task "@houseswithjohn: make a week of Instagram posts" checks the queue every 3 hours, every day. It pulls the repo first, and whenever fewer than 36 (nine days at 4 a day) are waiting, it tops the queue back up to 36 from `backlog.md` using the skill in `skill/`, then pushes them to GitHub. Since 2026-12-22 every post is built to the `/ig-carousel` shape: a hook cover (6 words or fewer, plus a one-line promise), a stake slide, four ideas, a recap and a one-action close, with the handle and slide count on the inside slides (`skill/scripts/build.py` enforces it). It needs the Mac awake and the Claude app open at some point during the week; because it starts a new week while a full week is still queued, a few missed days don't matter.

Results appear in `autopost.log` (the publisher; run `git pull` to see the latest) and `autopilot-log.md` (the post-maker). Each run's full output is also on the repo's Actions tab.

**Backup trigger on this Mac:** GitHub's own schedule can be late or skip runs (it hadn't started at all on 2026-12-15), so the launchd job `com.houseswithjohn.trigger` (copy in `launchd/`) asks GitHub to run the workflow at 12 past each hour, 9 am-5 pm, whenever the Mac is awake. It only starts the cloud run; the one-post-per-slot rule stops doubles.

The old Mac publisher (launchd job `com.houseswithjohn.autopost`) is turned off so posts can't go out twice. Its file is kept in `launchd/` in case you ever want to go back.

## The Instagram token (done)

The Meta app is "Houses With John Autopost" (app ID 1848487949753251, business portfolio "Houses With John"). It uses Instagram API with "Unified login": a login configuration in step 1 and @houseswithjohn added as an Instagram Tester in step 2. That gives a system-user token (it starts with `EAA`) that **does not expire**. It is in your Mac's Keychain (item `houseswithjohn-instagram`, account `token`) and in the repo's Actions secret `IG_ACCESS_TOKEN`, never in a file. Posts go to Instagram account ID 17841423536374895 (@houseswithjohn) through graph.facebook.com.

- **Post right away** instead of waiting for the next hour:

  ```
  gh workflow run publish.yml -R johnspilotrosj/houseswithjohn-autopost -f mode=force
  ```

- **Test without posting** (checks the token and the image hosting):

  ```
  gh workflow run publish.yml -R johnspilotrosj/houseswithjohn-autopost -f mode=check
  ```

- **Replace the token** (only if Meta revokes it, or you remove the app): on the app's Instagram API, "API setup with Unified login" page, click Generate token next to houseswithjohn and copy it. Then run `/usr/bin/python3 ~/houseswithjohn-autopost/save_token.py` and paste it into the box. It checks the token before saving it. Then copy it to GitHub: `security find-generic-password -s houseswithjohn-instagram -a token -w | gh secret set IG_ACCESS_TOKEN -R johnspilotrosj/houseswithjohn-autopost`
- **Check the token:** `/usr/bin/python3 ~/houseswithjohn-autopost/check_token.py`

## Controls (all optional)

- **Skip a post:** put an empty file named `HOLD` in its folder.
- **Cancel a post:** delete its folder from `queue/`.
- **See what went out:** check `published.json`, which has a link to each post.
- **Stop everything:** run `gh workflow disable publish.yml -R johnspilotrosj/houseswithjohn-autopost` and pause the scheduled task in the Claude app. (`gh workflow enable` starts it again.)

The repo grows by about 50 MB a week of slides. Past a few GB, GitHub asks you to trim it; deleting old published folders and squashing history is the fix.
