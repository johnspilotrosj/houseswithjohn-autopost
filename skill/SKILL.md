---
name: spilotros-instagram
description: Create and restyle John Spilotros's Idaho real estate Instagram carousels (always with scenic Idaho cover photos), Reel covers, hooks and shot lists to match spilotrosrealty.com. Use for @houseswithjohn listing tours, buyer guides, market comparisons, profile-grid consistency and current real estate Instagram trends. Includes a fixed visual system and a 14-day research refresh.
---

# Spilotros Instagram

Make the first slide recognizable as John's at thumbnail size. Change the property, question or Idaho scene across posts. Keep the cover grid, type, signature and color roles constant. **Every carousel cover uses a scenic Idaho photo.**

## Start each content request

1. Read [Current research](references/current-research.md). Look up the [live research note](https://docs.google.com/document/d/1FX_mb4SYG80Q2PZf7XPDpUuV5LJXupKBn5Rj3iy-E7g/edit) using the user's connected Drive if available. Compare verified-through dates with the bundled note or a user-provided newer copy. Use the newest verified research. At an age of **14 calendar days or more**, or if no date is present, run [the refresh](references/refresh.md) before making current-performance claims. If only a graphic restyle is requested, proceed with the fixed brand even when research access is unavailable.
2. Identify the audience, one promise and one next action. For a batch, map each existing post to its own folder and cover. Preserve requested order, supplied facts, approved imagery, attribution and intent. Keep copy verbatim on a styling-only request unless John approves a rewrite. Reflow dense copy over more slides when permitted. If the original count is fixed and copy cannot fit, surface the affected slide.
3. For property marketing, use John's supplied or authorized source media. Respect his restriction to Amber Muir listings for new discovery unless he specifies a different authorized listing or scope. Verify the listing agent's actual spelling and brokerage from the listing before crediting. Listing photos go on detail slides, never the cover. Use a clean original for a new graphic. If a flattened image is the only source, extract the text and use a clean crop only where it preserves the subject and credit. Ask for the original if previous text or a watermark would need to be covered. Do not pull old feed photos for new listings, use competitor assets, imply John is the listing agent, invent prices or present an illustrative property as a live listing.
4. Render the requested output. A request to restyle or create a carousel calls for actual slide files when file creation is available. A request for copy, an audit or a Reel shot list calls for the requested text. Keep publication separate from content creation.

## Fixed visual system

Since 2026-12-14 the website's headings and logo name use **Cormorant Garamond Bold** (John's pick). For John's single-font feed, use **the bundled Cormorant Garamond Bold for every word and number** including prices, page labels, captions burned into a video, and credits. The bundled file is the site's own self-hosted variable font (`assets/CormorantGaramond-latin.woff2`, weight set to 700 by the renderer). Use size and spacing for hierarchy. Never synthesize an italic, use another weight, or substitute a system font. Italiana is retired; its file stays only for older posts.

The logo is the website's: the "JS" monogram under a roofline with a ground line, J and roof in the slide's ink color, S in gold. The renderer draws it in every footer beside "John Spilotros". Since 2026-12-22 every post is co-branded with Andrew Holt (@theholtrealtygroup): the footer shows each agent's round headshot, mark, name and phone number (John on the left, Andrew on the right, a gold × between), with "Keller Williams Realty Boise" centred beneath, and the closing slide carries both logos above the question. The Holt logo files and both headshots are in `assets/collab/`; names and numbers are the `PEOPLE` list in the renderer; don't redraw or recolor them beyond the bundled light and dark versions. Don't use the old boxed-roof mark.

| Website color in sRGB | Use on Instagram |
|---|---|
| Paper #F8F7F4 | Information slides |
| Charcoal #212428 and deep charcoal #16191C | Dark covers, photo scrim, closing slide |
| Ink #1E2226 and ivory #F2F0EC | Main type on light and dark backgrounds respectively |
| Gold #AE9562 and light gold #CBBC9A | Thin rules and small accents |
| Hero label #E2D3AF and deep gold #81632F | Small labels on dark and light surfaces respectively |

The color values are the website's CSS tokens converted to sRGB, plus its literal hero label. The home page supplies the wide-tracked eyebrow, left-aligned display title over a shaded hero image, open ivory sections and centered dark contact band. See [the brand source](https://spilotrosrealty.com/).

## Carousel production

Use [scripts/render.py](scripts/render.py) and the bundled Cormorant Garamond Bold. Use a new output directory for each carousel. Default to 1080 × 1350 PNGs. For every first slide keep the same 90 px left inset, short gold rule, single uppercase label, 98 px headline and low signature. Every cover is a scenic Idaho landscape photo with a focal point: mountains, rivers, foothills, lakes, farmland or skylines from the Treasure Valley and the rest of Idaho. This applies to listing, guide and market posts alike. Never use a plain charcoal cover, a listing photo or a non-Idaho scene on a cover. Match the scene to the post's city when the library has one (Boise foothills for a Boise post, Payette Lake for McCall). Do not repeat the previous post's scene. Keep the hook within three lines. Use the label for a city or topic. Put a long address, price breakdown, detail and credits on subsequent slides as needed. Make slide two deliver something the cover promises.

| Slide kind | Use |
|---|---|
| cover | The hook slide. `title` is a specific hook of 12 words or fewer (a number, who it is for, what they get; never a vague teaser); `body` is a short teaser in parentheses. Always over a scenic Idaho photo. |
| detail | Put one photo above an ivory caption panel. Describe what the viewer can actually see. |
| guide | Use an ivory text slide for one decision, verified number, comparison or checklist step. |
| step | One numbered point (`num`, `title`, `body` up to 40 words) in light type over the post's own cover photo, blurred. Pick a `style` per post; see AUTOPILOT.md. |
| recap | The screenshot slide: an ivory slide with a title and a numbered `items` list (2 to 6 short lines) that reads with no context. It goes right before the close. |
| close | Use one proportionate action, centered on charcoal. Example for a listing with details ready to send: “Message me for the floor plan.” |

Write a UTF-8 JSON manifest with a slides list. For the cover, set image to a scenic Idaho photo, or set scene to a file name (without extension) from assets/idaho-covers/, or omit both and set a top-level scene_index to rotate through the library. The renderer refuses a cover without an Idaho photo. See [Idaho cover photos](references/idaho-covers.md) for sourcing and licensing. Provide kind, label, title and optional body. An image path is relative to the manifest; detail requires one. Optional focus is an x/y crop anchor from 0 to 1. For listing credits use the exact attribution in a guide/detail body and caption, or adapt the layout if a source requires other placement. Keep the branded footer separate from listing attribution.

```json
{"slides":[
  {"kind":"cover","label":"Boise buyer guide","title":"Which way does the driveway face?","scene":"boise-foothills","focus":[0.5,0.35]},
  {"kind":"guide","label":"At the showing","title":"Check the afternoon shade.","body":"Visit at the time you usually get home. Look at which parts of the driveway and front steps are still shaded."},
  {"kind":"close","label":"Next showing","title":"Save this for your next tour."}
]}
```

```sh
python /path/to/spilotros-instagram/scripts/render.py /path/to/post.json /path/to/new-slides
```

The renderer requires Python and Pillow. If unavailable, rebuild these layouts in a supported design tool with the bundled Cormorant Garamond Bold (weight 700) and the renderer's coordinates. Preserve the same type and color roles. For multiple posts, inspect a three-column cover sheet at approximately 125 px per tile, plus full-size PNGs for factual text and credits. Check a centered 3:4 and square crop for the title. Check for clipped descenders, awkward wrapping, unintended duplicate photos and mismatches between claims and images. Do not deliver a cover whose title needs zooming. Return ordered images grouped by post; include a contact sheet for a batch. Keep externally sourced benchmark examples out of exports.

## Reels

For a Reel cover, place the finished 4:5 cover in the vertical center of a 1080 × 1920 canvas (285 px above and below). Extend the same licensed Idaho photo into those areas. Check the center grid crop. For the actual video, start with evidence of the hook in the first shot. Write one short on-screen line, caption the spoken words, and keep critical text clear of the bottom and right-hand controls. Keep the branded cover independent of the first video frame so the video can open in motion. When asked for a plan, give the first shot and on-screen hook, the ordered shots and narration, the payoff and one CTA. Choose the length the story needs. A calendar refresh can change hooks and structures; only change the fixed styling at John's request.

## Autopilot (unattended runs)

When this skill runs on a schedule with nobody present, it fills the posting queue on its own. It never publishes: `publish_next.py` does that, 4 carousels a day at 9 am, 12 pm, 3 pm and 5 pm Boise time. Follow [AUTOPILOT.md](../AUTOPILOT.md) step by step and do not ask questions. Anything that would need John's approval is skipped and noted in `autopilot-log.md` instead:

- Post only evergreen buyer, seller and owner education. No listings, prices, rates, market statistics or other facts that need checking.
- Use only cover photos already in `assets/idaho-covers/` and listed in `credits.csv`. Download nothing.
- Never repeat the previous post's cover scene. Favor the least recently used photo.
- Since 2026-12-22 every post follows the `/ig-carousel` shape (John: "use this skill everytime you continue to upload thru the meta app"): hook cover, four numbered points (slide 2 is point 1), recap, one-action close, in one of nine rotating styles (AUTOPILOT.md). AUTOPILOT.md step 3 has the rules; the renderer numbers the slides and adds the handle.
- Build with `scripts/build.py` (it calls the renderer and exports the JPEGs). A slide that fails a fit check gets shorter copy, not a smaller font.
- Write each post as `queue/<YYYY-MM-DD>-<NN>-<slug>/` with `slides/01.jpg` onward, `caption.txt` and `post.json`.
