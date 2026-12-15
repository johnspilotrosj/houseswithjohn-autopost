# Autopilot: make the week's posts

This runs every 3 hours, every day of the week. Whenever less than a full week (63) is waiting, it makes the next week (63 more) at once, so the following week is always uploaded ahead of time. Work without asking questions. The publisher posts 9 a day (one an hour, 9 am-5 pm), so a week is 63 carousels.

0. Run `git pull --rebase` in this folder first. Publishing happens on GitHub, so `published.json` and `autopost.log` here are only current after a pull.
1. Count the unpublished folders in `queue/`, meaning any folder not listed in `published.json` and without a `HOLD` file. If 63 or more are waiting (a full week or more), stop without changing anything (no log line, no commit).
2. Make 63 new carousels (the next week), taking topics from the top of `backlog.md`. Remove each topic you use from `backlog.md`. If the backlog has fewer topics than you need, first add enough new evergreen topics in the same one-line style to cover the shortfall plus 20, varied across buyers, sellers and owners and across Treasure Valley towns.
   Date the folders so each day gets 9: fill the latest day that is already in the queue up to 9, then start the next day, and so on. Never date a new folder earlier than tomorrow. Name them `queue/<YYYY-MM-DD>-<NN>-<slug>/`, numbering NN 01-09 within each day.
3. For each topic, follow `skill/SKILL.md`:
   - one promise, a cover question or claim, 4 guide slides that each make one concrete point, and a close with one "Message me 'KEYWORD'" action;
   - a cover photo from `skill/assets/idaho-covers/` (see the rotation rule there), with the label set to the place or topic.
4. Render: `.venv/bin/python skill/scripts/render.py queue/<folder>/post.json queue/<folder>/png`. Convert each PNG to JPEG (quality 92, using `.venv/bin/python` and Pillow) in `queue/<folder>/slides/`, then delete `png/`. Image paths in `post.json` are relative to the post folder, for example `../../skill/assets/idaho-covers/boise-foothills.jpg`.
5. Write `caption.txt`: a hook line, one or two short lines, the "Message me" keyword, "Save this for…", then 5 hashtags.
6. Look at each cover at thumbnail size. Fix clipped text or a cover whose top half is plain sky (crop a copy of the photo and add it to `credits.csv`).
7. Add a line to `autopilot-log.md` with the date, the folders created and anything skipped. Do not post anything yourself: the hourly GitHub Actions workflow (`publish_next.py`) publishes the queue.
8. Send the work to GitHub, or nothing you made will be posted: `git add -A && git commit -m "Queue: <date range>" && git push`. If the push is refused, `git pull --rebase` and push again. Also commit and push on a day that only adds a log line.
