# Autopilot: make the week's posts

This runs every 3 hours, every day of the week. Whenever less than a full week (63) is waiting, it makes the next week (63 more) at once, so the following week is always uploaded ahead of time. Work without asking questions. The publisher posts 9 a day (one an hour, 9 am-5 pm), so a week is 63 carousels.

0. Run `git pull --rebase` in this folder first. Publishing happens on GitHub, so `published.json` and `autopost.log` here are only current after a pull.
1. Count the unpublished folders in `queue/`, meaning any folder not listed in `published.json` and without a `HOLD` file. If 63 or more are waiting (a full week or more), stop without changing anything (no log line, no commit).
2. Make 63 new carousels (the next week), taking topics from the top of `backlog.md`. Remove each topic you use from `backlog.md`. If the backlog has fewer topics than you need, first add enough new evergreen topics in the same one-line style to cover the shortfall plus 20, varied across buyers, sellers and owners and across Treasure Valley towns.
   Date the folders so each day gets 9: fill the latest day that is already in the queue up to 9, then start the next day, and so on. Never date a new folder earlier than tomorrow. Name them `queue/<YYYY-MM-DD>-<NN>-<slug>/`, numbering NN 01-09 within each day.
3. For each topic, write the post to the `/ig-carousel` shape (John's rule since 2026-12-22: every post that goes up through the Meta app uses that skill; read `/Users/johspilo/.claude/skills/ig-carousel/SKILL.md` first and `skill/SKILL.md` for the look). Eight slides, in this order in `post.json`:
   - **Slide 1, the hook cover** (`kind: cover`). `title` is the hook, 12 words or fewer, and it is SPECIFIC: a number, who it is for and what they get ("4 inspection findings that look scary and usually aren't.", "The Idaho form that lowers your property tax."). John, 12-22: the short teaser covers ("Don't panic over these.") were "too ambiguous"; a stranger must know what the post is about from the cover alone. It has to be true: no invented stories, numbers or scares, and any Idaho fact or dollar figure is checked on a state or county source first. `body` is a short teaser in parentheses, the way the Instagram carousels with traction do it ("(Save this for the day your report shows up.)"). `label` is the place or audience. Cover photo from `skill/assets/idaho-covers/` (see the rotation rule there).
   - **Slide 2, the stake** (`kind: guide`, `label: "Why it matters"`). One sentence on why this matters. Instagram can re-show a carousel from slide 2, so it has to make sense with no cover: no "as we said", no setup.
   - **Slides 3-6, one idea each** (`kind: guide`). A headline of 3 to 7 words and at most 25 words under it. If it needs more, it is two slides.
   - **Slide 7, the recap** (`kind: recap`, `items`: the four ideas as short lines, `title` such as "The short version."). This is the screenshot slide: it must read with no context.
   - **Slide 8, the close** (`kind: close`). One action only: the "Message me 'KEYWORD'" line. One word, no spaces.
   The renderer adds "@houseswithjohn" and the slide count (3/8) to slides 2-7 by itself. Don't repeat a hook that is already in `queue/` or `published.json`.
4. Build: `.venv/bin/python skill/scripts/build.py queue/<folder> [more folders]`. It renders `post.json`, writes metadata-free JPEGs (quality 92) to `queue/<folder>/slides/`, and refuses a post that breaks the shape above (hook over 6 words, no promise line, no recap before the close, a body over 25 words) or fails a fit check. Fix the copy, not the font size. Image paths in `post.json` are relative to the post folder, for example `../../skill/assets/idaho-covers/boise-foothills.jpg`.
5. Write `caption.txt` the `/ig-caption` way, Job B (the cover has made its promise, so line 1 of the caption is its own hook, 125 characters or fewer, not a copy of the cover): the hook line, one to three short paragraphs that carry the words people search ("home inspection", the town), the same "Message me" keyword line as the close, then up to 5 hashtags on the last line. **One ask only**: no "Save this for…" line next to the keyword line. No links, no emoji as the first character. Then check it and fix every FAIL:
   - `python3 /Users/johspilo/.claude/skills/ig-caption/caption.py queue/<folder>/caption.txt`
   - `python3 /Users/johspilo/.claude/skills/ig-human/detect.py queue/<folder>/caption.txt` (no em dashes, curly quotes or stock phrases; rewrite a flagged line by hand).
   If those two scripts are missing, follow the same rules by eye and say so in the log.
6. Look at each cover at thumbnail size. Fix clipped text, a hook that runs past two lines when it could be shorter, or a cover whose top half is plain sky (crop a copy of the photo and add it to `credits.csv`).
   **Music:** Meta's API refuses music on photo carousels ("audio_configuration is not a valid parameter for the media type, CAROUSEL_V2", tested 2026-12-22; its Audio API attaches songs to Reels only). Don't bake audio into anything and don't change the post type to get music. Leave it to John.
7. Add a line to `autopilot-log.md` with the date, the folders created and anything skipped. Do not post anything yourself: the hourly GitHub Actions workflow (`publish_next.py`) publishes the queue.
8. Send the work to GitHub, or nothing you made will be posted: `git add -A && git commit -m "Queue: <date range>" && git push`. If the push is refused, `git pull --rebase` and push again. Also commit and push on a day that only adds a log line.

## What is getting traction on Instagram (carousels read signed in, 2026-12-22)

Full notes: `~/.claude/instagram/swipe.md`. Eleven real estate and money carousels on nine accounts, likes compared with each account's own usual carousel. The ones that beat their account (4x to 17x) share a format; the ones titled only "5 mistakes first-time buyers make" sat at 5 to 25 likes.

- Cover: one specific promise with a number, a place or a cost in it, plus a teaser in parentheses. "What it actually costs to buy a $600,000 home in Ontario (Save this before you start looking)" 17x. "How to lose a house in 10 days" 6x. "5 costly mistakes I see first time buyers make (One of these can cost you $10,000 or more)" 5x. "Things no one tells you before buying a home (that can make or break your bank account)" 4x.
- Slide 2 is point 1. No warm-up slide.
- One numbered point per slide: a short bold line, then one to three plain sentences, with one concrete detail.
- Same photo behind every slide (blurred) or plain text slides; light chrome.
- Last slide: a one-line wrap and one ask.

How to build it here: after the cover use `kind: step` slides (`num`, `title`, `body` of 40 words or fewer), then the `recap`, then the `close`. Set a top-level `"style"` in `post.json`; John, 12-22: "do different backgrounds, and different styles for each", so no two posts in a row share a style. The nine styles:

- `blur`: the cover photo blurred and dark behind light type, big gold number.
- `paper`: plain ivory post-style slide with John's face and handle on top.
- `night`: the same on near-black.
- `photo`: a different Idaho photo on every slide, text low on the picture.
- `split`: a different Idaho photo on the top of each slide, the point on ivory below.
- `card`: the cover photo, sharp and dimmed, with the point on an ivory card.
- `bignum`: ivory with one huge pale numeral behind the text.
- `strip`: a tall strip of the cover photo down the left, the point beside it.
- `frame`: charcoal with a thin gold frame, everything centred.

John saw all nine on 12-22 and had them put into the bank to go out on the normal schedule ("dont release all of them. put them in the bank of them and release them witht the schedule"). So new posts are never pushed to the front as a block: they are spread through the waiting posts (folder named after the post they follow, e.g. `2026-12-23-07a-<slug>`), and never next to a post with the same cover photo. New batches use `step` slides and rotate through the styles. Copy formats, never another account's words or pictures.
