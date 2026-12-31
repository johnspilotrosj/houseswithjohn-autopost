# Autopilot: make the week's posts

John, 12-22 8:20 PM: "make sure you run a search and replenish ig carousels whenever i open claude". So this runs once a day: the first time John opens Claude that day a session-start hook (`~/.claude/hooks/ig-open-run.sh`) has Claude start this task, and the task also checks every 3 hours in case the hook did not fire. Each daily run reads Instagram, then tops the queue back up. Work without asking questions. The publisher posts 2 a day, at 12 pm and 5 pm Boise time (John, 12-30: "only 2 posts on hwj a day from now on"; it was 4 a day from 12-24).

0. Run `git pull --rebase` in this folder first. Publishing happens on GitHub, so `published.json` and `autopost.log` here are only current after a pull.
1. Count the unpublished folders in `queue/`, meaning any folder not listed in `published.json` and without a `HOLD` file. Read `~/.claude/instagram/daily-run-stamp`. If it holds today's date (Boise time) and 14 or more (a week) are waiting, stop without changing anything (no log line, no commit): today's run is done.
1a. Search: unless `~/.claude/instagram/swipe.md` already has an "Instagram carousels, read signed in" section dated today, do the reading pass in "Keep reading Instagram" below before you write anything.
2. Replenish: make enough new carousels to bring the waiting count back to 18 (nine days at 2 a day), which in a normal day is about 2; if 18 or more are waiting, make none. Take topics from the top of `backlog.md`. Remove each topic you use from `backlog.md`. If the backlog has fewer topics than you need, first add enough new evergreen topics in the same one-line style to cover the shortfall plus 20, varied across buyers, sellers and owners and across Treasure Valley towns.
   Date the folders so each day gets 2: fill the latest day that is already in the queue up to 2, then start the next day, and so on (days dated before 12-31 hold more; leave them). Never date a new folder earlier than tomorrow. Name them `queue/<YYYY-MM-DD>-<NN>-<slug>/`, numbering NN 01-02 within each day.
3. For each topic, write the post to the `/ig-carousel` shape (John's rule since 2026-12-22: every post that goes up through the Meta app uses that skill; read `/Users/johspilo/.claude/skills/ig-carousel/SKILL.md` first and `skill/SKILL.md` for the look). Seven slides, in this order in `post.json`:
   - **Slide 1, the hook cover** (`kind: cover`). `title` is the hook, 12 words or fewer, and it is SPECIFIC: a number, who it is for and what they get ("4 inspection findings that look scary and usually aren't.", "The Idaho form that lowers your property tax."). John, 12-22: the short teaser covers ("Don't panic over these.") were "too ambiguous"; a stranger must know what the post is about from the cover alone. It has to be true: no invented stories, numbers or scares, and any Idaho fact or dollar figure is checked on a state or county source first. `body` is a short teaser in parentheses, the way the Instagram carousels with traction do it ("(Save this for the day your report shows up.)"). `label` is the place or audience. Cover photo from `skill/assets/idaho-covers/` (see the rotation rule there).
   - **Slides 2-5, one numbered point each** (`kind: step`, `num` "1" to "4"; use "+" for a "do this instead" point). A headline of 3 to 7 words and at most 40 words under it, with one concrete detail. Slide 2 is point 1: no warm-up slide. Instagram can re-show a carousel from slide 2, so every point has to make sense with no cover.
   - **Slide 6, the recap** (`kind: recap`, `items`: the four points as short lines, `title` such as "The short version."). This is the screenshot slide: it must read with no context.
   - **Slide 7, the close** (`kind: close`). One action only: the "Message me 'KEYWORD'" line. One word, no spaces.
   - **The look** (top-level `"style"` in `post.json`): one of the nine styles listed below. Never the same style as the post before or after it in the queue, and lean toward the layouts the latest Instagram notes show winning. `photo` and `split` put a different Idaho photo on every slide.
   The renderer adds "@houseswithjohn" and the slide count (3/7) by itself. Don't repeat a hook that is already in `queue/` or `published.json`.
4. Build: `.venv/bin/python skill/scripts/build.py queue/<folder> [more folders]`. It renders `post.json`, writes metadata-free JPEGs (quality 92) to `queue/<folder>/slides/`, and refuses a post that breaks the shape above (hook over 12 words, no promise line, no recap before the close, a point over 40 words) or fails a fit check. Fix the copy, not the font size. Image paths in `post.json` are relative to the post folder, for example `../../skill/assets/idaho-covers/boise-foothills.jpg`.
5. Write `caption.txt` the `/ig-caption` way, Job B (the cover has made its promise, so line 1 of the caption is its own hook, 125 characters or fewer, not a copy of the cover): the hook line, one to three short paragraphs that carry the words people search ("home inspection", the town), the same "Message me" keyword line as the close, then up to 5 hashtags on the last line. **One ask only**: no "Save this for…" line next to the keyword line. No links, no emoji as the first character. Then check it and fix every FAIL:
   - `python3 /Users/johspilo/.claude/skills/ig-caption/caption.py queue/<folder>/caption.txt`
   - `python3 /Users/johspilo/.claude/skills/ig-human/detect.py queue/<folder>/caption.txt` (no em dashes, curly quotes or stock phrases; rewrite a flagged line by hand).
   If those two scripts are missing, follow the same rules by eye and say so in the log.
6. Look at each cover at thumbnail size. Fix clipped text, a hook that runs past two lines when it could be shorter, or a cover whose top half is plain sky (crop a copy of the photo and add it to `credits.csv`).
   **Music:** Meta's API refuses music on photo carousels ("audio_configuration is not a valid parameter for the media type, CAROUSEL_V2", tested 2026-12-22; its Audio API attaches songs to Reels only). Don't bake audio into anything and don't change the post type to get music. Leave it to John.
7. Add a line to `autopilot-log.md` with the date, the folders created and anything skipped. Do not post anything yourself: the GitHub Actions workflow (`publish_next.py`) publishes the queue, 2 a day.
8. Send the work to GitHub, or nothing you made will be posted: `git add -A && git commit -m "Queue: <date range>" && git push`. If the push is refused, `git pull --rebase` and push again. Also commit and push on a day that only adds a log line.
9. Write today's date (Boise time, `YYYY-MM-DD`) into `~/.claude/instagram/daily-run-stamp`, so the next check today stops at step 1.

## What is getting traction on Instagram (carousels read signed in, 2026-12-22)

Full notes: `~/.claude/instagram/swipe.md`. Eleven real estate and money carousels on nine accounts, likes compared with each account's own usual carousel. The ones that beat their account (4x to 17x) share a format; the ones titled only "5 mistakes first-time buyers make" sat at 5 to 25 likes.

- Cover: one specific promise with a number, a place or a cost in it, plus a teaser in parentheses. "What it actually costs to buy a $600,000 home in Ontario (Save this before you start looking)" 17x. "How to lose a house in 10 days" 6x. "5 costly mistakes I see first time buyers make (One of these can cost you $10,000 or more)" 5x. "Things no one tells you before buying a home (that can make or break your bank account)" 4x.
- Slide 2 is point 1. No warm-up slide.
- One numbered point per slide: a short bold line, then one to three plain sentences, with one concrete detail.
- Same photo behind every slide (blurred) or plain text slides; light chrome.
- Last slide: a one-line wrap and one ask.
- 12-24 reading (9 carousels, 8 accounts, seller searches): nothing reached 3x, so the points above stand. Seller covers that did best sort the list for the reader ("what to tackle this winter (and what to skip)", "things I'd actually spend money on"); plain "5 myths" covers were lowest again. Buyer "what to ask" posts put the question itself as the headline over a different photo per slide (`photo`).
- 12-25 reading (8 carousels, 6 accounts): the one clear signal was a lookup chart, 7x its account (169K): a plain cover with the money question and a two-word parenthesis, then a two-column table on slide 2 (home price beside the figure, seven rows), then one or two sentences a slide. The same account's plain "7 things" list got 0.8x that week. An owner post did the same with a five-row "item -> years" list on a post-style slide. The renderer has no table slide yet; when the queue next needs posts, add one as a new slide kind, check every figure, and show John first (two posts on HOLD and a sheet).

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

John saw all nine on 12-22 and had them put into the bank to go out on the normal schedule ("dont release all of them. put them in the bank of them and release them witht the schedule"). So posts made by hand outside the weekly batch are never pushed to the front as a block: they are spread through the waiting posts (folder named after the post they follow, e.g. `2026-12-23-07a-<slug>`), and never next to a post with the same cover photo. New batches use `step` slides and rotate through the styles. Copy formats, never another account's words or pictures.

## Keep reading Instagram (John's standing order, 2026-12-22)

John, 12-22 8 PM: "we'll continue to monitor Instagram for trending and viral carousels. Make sure to copy the format of them and change up the photos and the elements of the text and the text placement in the carousels to emulate those carousels that are viral in the best way possible. I need you to be flexible and dynamic and proactive when making these. If anything is unclear, consult me."

One reading pass a day at most, before the day's posts are written:

1. **Where.** John's own Chrome through the Claude in Chrome tools, where he is already signed in as @houseswithjohn. Never log in, never type a password, no other browser profile, no scraping service or script. If Chrome is not connected or Instagram shows a login page, skip the pass, write one line under "Needs John" at the top of `autopilot-log.md`, and build from the last notes.
2. **How much.** Up to 8 accounts and 15 carousels, at reading speed. Reading only: no likes, follows, comments, saves or messages.
3. **What to read.** Keyword search (`https://www.instagram.com/explore/search/keyword/?q=...`) for real estate, first-time buyer, home selling, mortgage and home-owner topics, plus the accounts already in `swipe.md`. Prefer accounts within about 10x of John's size. For each carousel note the account, its followers, what its usual carousel gets (the middle of about 8 recent ones), this one's likes and comments, the cover words, the slide count, and the layout: what is behind the text (photo, blurred photo, plain colour, card), where the text sits (top, middle, low, centred), how points are numbered, how much text a slide carries, and how the last slide asks.
4. **Rank** by how many times the carousel beat that account's own usual. Three times or more is a signal; a big raw number on a big account is not.
5. **Write it down.** Add a dated section to `~/.claude/instagram/swipe.md` and update the bullets in "What is getting traction on Instagram" above when the findings change.
6. **Use it.** Write covers in the shapes that won. Pick styles for the batch that match the layouts that won, and change the photo, the text elements and where the text sits from post to post. If a winning layout is not one of the nine styles, add it to `skill/scripts/render.py` as a new style: same font, colours and footer with John and Andrew, Idaho photos from the library only. A style John has not seen does not post yet: build two posts in it, put a `HOLD` file in those two folders, save a sheet of them to `/Users/johspilo/Documents/Codex/2026-12-14/re/outputs/instagram-hook-covers/` and write "New style <name> is waiting for John's look" under "Needs John".
7. **Copy the format only.** Never another account's words, photos or facts. Every claim still has to be true and checked.
8. **If it is unclear, don't guess.** Hold the post and write the question under "Needs John".
