# Idaho cover photos

Every carousel cover uses a scenic Idaho photo. Keep approved photos in `assets/idaho-covers/` so the renderer can pick them by name.

## Naming

Use lowercase place names with hyphens, such as `boise-foothills.jpg`, `boise-river-greenbelt.jpg`, `table-rock.jpg`, `eagle-island.jpg`, `lake-lowell.jpg`, `payette-lake-mccall.jpg`, `sawtooth-range.jpg`, `shoshone-falls.jpg`. A manifest picks one with `"scene": "boise-foothills"`.

## What makes a good cover photo

- Landscape scenery from Idaho only: mountains, rivers, lakes, foothills, farmland, canyons or a Boise skyline.
- Interest in the top half. The renderer darkens the lower half for the headline, so keep the subject above the middle and set `focus` to place it.
- At least 1080 × 1350 after cropping. No people who can be identified, no logos, no text or watermarks.
- Match the post's city or region when possible. Rotate so two posts in a row never share a scene.

## Allowed sources

1. John's own photos (best option, no credit needed).
2. Public domain photos from federal agencies such as the National Park Service, US Forest Service or Bureau of Land Management.
3. Photos under a license that allows commercial use without on-image credit, such as the Unsplash or Pexels license.
4. CC BY photos only with the required credit in the Instagram caption.

Never use photos from other agents, listing sites, stock sites that require payment, or images found by search without a verified license. Record each photo's source and license in `assets/idaho-covers/credits.csv` with columns `file,place,source_url,license,credit`.
