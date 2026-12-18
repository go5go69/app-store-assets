---
name: creative-assets
description: Makes the App Store product page header and search result images (Apple's "Creative assets", optional slots shown on iOS 27 and later). Surveys the headers of popular apps in the same genre, proposes compositions for the user to choose from, and exports them at exact pixel sizes from a config file. Use for requests like "make a product page header", "App Store header image", "header for my app's product page", "search result image", "search results asset", "creative assets", "header safe area", "header size specs", and in Japanese 「ヘッダ画像を作って」「ヘッダー画像」「製品ページのヘッダ」「App Store のヘッダ」「検索結果の画像」「検索結果のアセット」「クリエイティブアセット」「ヘッダのセーフエリア」「ヘッダのサイズ規定」. Needs only a logo and colors; no screenshots or bezels. Screenshots framed in a device are made with the screenshots skill, not this one.
---

# App Store header and search result images

Makes the product page header and search result images (Apple calls them Creative assets) from a logo or a short phrase, plus background art and decoration. No screenshots of the app and no device bezels are used. A logo and colors are enough.

The product page header and search results are optional slots that started in 2026-10 (shown only on iOS 27 / iPadOS 27 and later, and subject to App Review). Their purpose differs from screenshots (they show the value and brand of the app as a whole), and so does how they are made.

Screenshots framed in a device are made with the `screenshots` skill of the same plugin (`/app-store-assets:screenshots`), not with this skill. If asked for them, use that skill. Both skills share one working folder and one `config.json`.

Only still images are made. A header can also be a 5–30 second looping video, and about 1 in 5 headers registered by developers is one (19 of 105; 15 of 54 in the US, 4 of 51 in Japan; the survey under "Composition types"), but this skill does not make video. If asked, say so.

**Language.** Converse and report in the user's language: the language the user writes their own words in. This file, script output or earlier answers being in English is no reason to switch; when unsure, use the language of the user's latest own words. Any text in the image is written in the language of the store listing it is for, which may differ from the conversation.

Scripts, templates, the spec summary and example configs are in the plugin root, `${CLAUDE_PLUGIN_ROOT}/scripts/`, `templates/`, `references/` and `examples/`, shared with the `screenshots` skill. Claude Code replaces `${CLAUDE_PLUGIN_ROOT}` with the real location when the plugin is loaded; if it is still there unexpanded, read it as the `plugins/app-store-assets/` directory that contains this skill.

- Survey: `${CLAUDE_PLUGIN_ROOT}/scripts/fetch_headers.py` (collects headers of popular apps in the same genre)
- Export: `${CLAUDE_PLUGIN_ROOT}/scripts/render.py <config.json> --only creatives` (renders with headless Chrome, writes PNGs without transparency and checks their sizes)
- Layout: `${CLAUDE_PLUGIN_ROOT}/templates/creative.html`
- Spec summary: `${CLAUDE_PLUGIN_ROOT}/references/specs.md` (sizes, safe area values, sources; with the date checked)
- Example config: `${CLAUDE_PLUGIN_ROOT}/examples/creatives.example.json`. Samples of outer art and CSS: `${CLAUDE_PLUGIN_ROOT}/examples/creative_backdrop.html` and `creative.css`
- A worked sample (based on Apple's Food Truck sample code): `${CLAUDE_PLUGIN_ROOT}/examples/sample/` (source and how to try it in its `NOTICE.md`)

## Workflow

1. **Check and ask first** (below)
2. **Survey popular apps in the same genre** ("Survey" below)
3. From the survey and the "Composition types", **propose 2–3 options for the user to choose from**. Mix options that follow the genre's common type with ones that deliberately break from it to stand out. For each, give what goes in the center (which logo: the wordmark, a mark with the wordmark, or the app name set in text; never the app icon as is, see "Check and ask first"), what fills the outside, the colors, and **how large the logo (or phrase) sits in the safe area** ("What goes where" below). How to ask: "When the user has to choose" below
4. Write the config, export, and check the review images
5. Hand over to the user (output location, where to upload, what to check)

## When the user has to choose
- **Keep the report of findings apart from the questions.** First tell in prose what the survey found (share of apps with a header, common types, color tendencies), what assets exist, and the result of the spec check. Then have the user choose a composition with the question tool (AskUserQuestion). Do not tack questions onto the end of the report
- Put composition options in the preview, not the option description (center, outside, colors, logo size; a simple layout sketch in text makes them easier to compare)
- Other questions with fixed answers (where to put the working folder, which slots to make, etc.) may also use the tool
- Stay within the tool's limits: up to 4 questions per call, 2–4 options per question. The tool adds "Other" (free text) itself, so do not add it as an option
- Without the tool, ask the same thing in prose, with numbered options

## Check and ask first
Settle these before starting. Finding out later means redoing work.

- **Assets**: is there a logo (transparent PNG or SVG; a PNG large enough not to look rough when enlarged to the safe area width, 1646–2168px)? Brand colors, fonts (OTF/TTF), and art, icons or UI parts usable outside? If the app's repository is at hand, look there
  - **A logo here means a wordmark (the app name as lettering), or a mark together with the wordmark. Do not use the app icon as is (the rounded square, or the square artwork it is cut from) as the logo**, even if it is the only image there is. The App Store shows the icon right below the header (checked on an iPhone with iOS 27, 2026-12-17), so the same picture would appear twice ("Composition types")
  - When the user has only the app icon, say so, and let the user choose how to go on (with the question tool, like the composition):
    - Set the app name in text with `title` (the font and colors from the brand, or the default font). This works with any icon
    - If the icon's symbol or mascot can be taken out of its square, put it, without the square, above or beside the app name set in text. Beside: write the pair in `content_html` (the worked sample does this; its `lockup.html` and `creative.css`). Above: the symbol in `logo` and the app name in `title`. Ask first whether the user has the symbol alone (a transparent PNG or SVG, or a design file to export it from). Cutting it out of the icon image works only for a flat symbol on a plain background; show the result to the user before using it
    - Have the user prepare a wordmark first, then come back
  - If there is neither a logo nor an icon, use a short phrase (the app name or a tagline) with `title`
- **Genre**: the App Store Connect category (used for the survey). For a published app, it can be looked up from the app ID
- **Slots to make**: by default, the header and search result, 2 images ("Config" below)
- **Current specs**: `${CLAUDE_PLUGIN_ROOT}/references/specs.md` is what was true when it was checked (the date is in its heading). Within 30 days of that date, no need to recheck. Past that, check the official pages for changes in sizes, formats and safe areas, and tell the user what differs. Do not edit the plugin's files (specs.md, `render.py`)
- **Working folder**: defaults to `~/Desktop/<AppName>_v<version>_store/` (`source/` = assets and config, `store_assets/` = output). **Ask whether the user wants it somewhere else before** creating it. If there is a working folder from the `screenshots` skill or from a previous version, use it and carry its config over. Also look for a previous version's config in copies inside the app's repository (`design/store/`, `fastlane/`, etc.)
  - When a previous version's config was carried over, recheck the logo size in the review images after exporting. The plugin's defaults may have changed, so the logo size may differ from before (e.g. sticking out of the art behind it). If the previous size is better, fix it with `logo_size` ("Config" below)
- **Copy assets into the working folder**: copy fonts, logos, art and other assets into the working folder's `source/` (e.g. `source/fonts/`) and refer to them from the config by paths relative to `source/config.json`. Do not point by absolute path at files inside the app's repository or a worktree; once the worktree is cleaned up or the repository moves, the export can no longer be redone. If a carried-over config points into a repository, copy the files and rewrite the paths

## Survey: look at headers of popular apps in the same genre

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fetch_headers.py" --list-genres
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fetch_headers.py" --genre <genre ID> --out <working folder>/source/header_research
```

- Match the genre to the App Store Connect category; if unsure, ask the user. For a published app, `--app <app ID>` looks up the genre. If competitors are known, name them with `--ids`
- **Pass the main country of the user's app with `--country`** (e.g. `jp`, `de`; the default is `us`). Rankings and headers differ per storefront
- It goes down the top 30 free apps and stops once it has 9 headers (change with `--scan`, `--max`, `--chart`, `--country`). Each takes about 4 seconds, so run it in the background and wait
- Look at the output `_headers.png` (an overview with numbers and dotted safe area lines) against the names in `headers.json`. Look at:
  - What sits inside the safe area (logo only, logo and a phrase, no text)
  - How much of the safe area the logo fills (all of it, about 80%, about half) and the margin around it. Base the logo size options on this. Read only tendencies in size and margin; do not copy a particular app's layout
  - What fills the outside (one of the types below)
  - Color tendencies (which colors would not get lost among them)
  - The share of apps with a header (if few, just having one stands out). `apps` in `headers.json` lists every app looked at, with `rank`, `name` and `header` (`true`, `false`, or `null` when the page could not be read); count from the readable ones. If it stopped at `--max`, the apps below were not looked at (`unchecked`)
- Entries with `source` `developer` are headers registered by the developer (3840×1646, or 5244×2950 universal). `other` may be art prepared by Apple's editors (e.g. 4320×1080), a slot you cannot make yourself, so use it only as reference. Dotted safe area lines are drawn only on those two sizes (3840×1646 and 5244×2950)
- When the App Store refuses too many requests (HTTP 429), it waits longer and tries again (it prints `rate limited (HTTP 429); waiting …`). Pages still unreadable are counted at the end; read them again later with `--ids`
- **When it gets nothing** (0 results, or many unreadable pages): widen to a nearby genre (for games, the parent 6014). If still nothing, propose from the types below alone. Rankings come from Apple's public RSS and headers from data embedded in the web App Store pages; neither is a promised interface. Failures may mean the page structure changed
- Downloaded images are reference for composition only. Do not copy their art, layout or wording. Do not distribute them outside the working folder

## Composition types

Classified from the top 30 free apps in 11 genres (games overall, casual and puzzle games, entertainment, photo & video, health & fitness, productivity, lifestyle, shopping, education, finance) in Japan and the US, 2026-12-16: 660 apps looked at, 170 headers (each app counted once per country), 105 of them registered by the developer. The types are named by what fills the outside of the safe area; the shares are of those 105.

- About 3 in 10 of the top apps have a header (Japan 29%, US 35%): about half of the games, about 1 in 7 in finance and lifestyle, and 1 in 10 in Japanese shopping
- In the safe area: logo only 33, nothing at all 31 (no logo, or the logo outside it), logo with a small picture 23, logo and a short phrase 13, phrase only 5. Only 1 lines up explanatory copy
- **The app name is normally there; the app icon is not.** Of the 69 with a logo in the safe area, 65 have a wordmark (the app name as designed lettering): wordmark only 44, a mark with the wordmark 15, the icon beside the wordmark 6. The icon itself (the rounded square) appears in 7 of the 105, and only 1 makes it the centerpiece alone. The App Store shows the icon right below the header, so do not repeat it. The marks paired with a wordmark are mostly the symbol or mascot from the icon, taken out of its rounded square
- By genre, the most frequent type: a scene in games (15 of 36) and the brand color in education (6 of 15) and health & fitness (4 of 12); with these small counts, read them as tendencies. Entertainment tiles its titles, and photo & video uses photos

| Type | Share | Center (safe area) | Outside | Suits |
|---|---:|---|---|---|
| Scene | 26% | Nothing (half of them), or the logo | One illustration or 3D picture of the world, or of the app being played or used | Games; the world is the selling point. Needs art |
| Brand color | 22% | Logo, large enough to nearly fill the safe area (sometimes with a small mascot or a short phrase) | Solid color, gradient or a faint pattern across the whole image, with no other art | No art assets; the app is known by its color |
| Photo | 15% | A white logo over the photo, or nothing | Photos of people, food, places or products | Needs photos you shot or have the rights to use |
| Scattered objects | 10% | Logo, with clear space around it | Icons, products or the things the app handles, scattered around the logo | The app has things or features that read as icons |
| Tiling | 10% | Logo, over tiles darkened behind it | The same kind of thing (titles, products, board cells) laid out edge to edge; still works when cut off | Quantity or variety is the selling point |
| Characters | 10% | Logo beside them, or nothing | A mascot or characters as the subject, on a plain background | The app has a mascot. Needs art |
| UI and screens | 7% | Logo or a short phrase | The app's screens, cards or game board, darkened or enlarged | Distinctive screen components or board |

Without art or photo assets, Brand color, Scattered objects, Tiling and UI and screens can be made from the logo, colors and the app's own parts in HTML.

Avoid: the **ad banner type** (long copy, numbers and lists of selling points across the whole image; 1 of the 105). It breaks when the sides are cut and is unreadable when shrunk. Leave feature explanations to screenshots.

## What goes where (safe area rules)

The basis is the "Art safe area" on Apple's creative assets specifications page (the center 1646×661 of the 3840×1646 header; the center 2168×1030 of the 3840×2560 search result), the same values as the "ART SAFE AREA" in Apple's template (values and sources in specs.md). Do not measure the crop per device or orientation; follow these rules.

- **Inside the safe area: only what must be seen** (the logo, or a short phrase). The area is only about 43% of the width: on a 6.7-inch iPhone the 3840px header is drawn about 467pt wide (about 430pt of it shows), so the safe area is only about 200pt wide, and if made too small it cannot be read (other iPhone sizes have not been checked). Decide the size as part of the composition, from the survey's tendencies and the art behind it (whether it fits inside a circle or band laid behind it), write it in the option and have the user choose. The default (when nothing is set) fills the safe area; consider shrinking from there when art fills the outside (with only the brand color outside, keep it near the default; see below)
- **Outside the safe area: only art and decoration that may be cut off.** The outside is cropped by device and orientation. **Do not put meaningful text, faces or parts of the logo outside.** Outside art must work wherever it is cut (repeats of the same thing, a continuing background)
  - On iPhone (6.7-inch, portrait, iOS 27; checked 2026-12-17), the full height and about 92% of the width show (about 4% cut off on each side), and the app icon, name and Get button appear right below the header, not over it. iPad, other iPhone sizes and the search result image have not been checked, so the safe area stays the rule
  - **Keep the top-left and top-right corners free of anything important.** On iPhone, the back and share buttons sit over them, down to about 20% of the image height
- **Decoration may enter the safe area.** Stopping art at the safe area line makes the box visible and looks unnatural. In the survey, scenes, photos and tiling run the art straight across the safe area. The only rule is not to cover or hurt the readability of what must be seen. If it enters, leave a margin around the logo and keep it behind the logo (darker, smaller)
- **The outside may be art, or just the brand color** (a solid color, gradient or faint pattern; the Brand color type, 23 of the 105 surveyed). **With only the color outside, make the logo (or phrase) nearly fill the safe area.** Placed small on a plain ground, it looks like a small cluster in the center on wide devices. Of the 74 surveyed headers with a logo or text, 47 make it fill the safe area or larger (22 fill it, 25 run past it), 13 about 80%, 11 about half, 1 smaller and 2 outside it
- About 1 in 3 surveyed headers with a logo or text let it run past the safe area or sit outside it (27 of 74). On an iPhone in portrait most of them probably still show in full, but nobody has checked iPad or other iPhone sizes, and you cannot check them yourself before release. Do not imitate them; filling the safe area is the upper limit
- Compositions with several devices side by side do not fit

## Config
Write `creatives` in `source/config.json`. Example: `${CLAUDE_PLUGIN_ROOT}/examples/creatives.example.json`. Paths are relative to the config or absolute.

- When there is no `config.json` yet (making only the header and search result): copy the example to `source/config.json` and also copy the samples it points to (`creative_backdrop.html` and `creative.css` in `${CLAUDE_PLUGIN_ROOT}/examples/`) into `source/`. It exports as is at that point (the samples are made-up art; rewrite them for the app). Remove unused keys. `sizes`, `bezels` and `slides` are not needed
- When a `config.json` from the `screenshots` skill already exists: do not make a new one; add `creatives` to it. `style` (colors, fonts) is shared with the screenshots

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/render.py" config.json --only creatives
```

`--only creatives` exports only the header and search result. Without it, `slides` in `config.json` are exported as screenshots too.

- The basic approach is to make the header (`header`, 3840×1646) and search result (`search`, 3840×2560) **separately**. `universal` (5244×2950), one image for both, has the narrowest safe area; do not use it without a particular reason
- Inside the safe area:
  - `logo` (an image; transparent PNG or SVG; a wordmark, a mark with the wordmark, or a mark alone to go with `title`; not the app icon) or `title` (a phrase or the app name; `**emphasis**` uses the accent color). Normally use only one of them. The exception is a mark alone in `logo` with the app name in `title`: the mark is drawn above the name. To put the mark beside the name, use `content_html` instead (as the worked sample does)
  - The logo's size is `logo_size` (a number above 0 up to 1; default 1). The logo is fitted, keeping its aspect ratio, into a box of that fraction of the safe area's width and height (a wide logo gets that fraction of the width, a tall one of the height). Together with `title` etc., up to the remaining height. Header and search result can differ (e.g. `"header": {"logo": "logo.png", "logo_size": 0.9}`, `"search": {"logo": "logo.png", "logo_size": 0.75}`). Record the size chosen here in the config. Do not set the size in CSS
  - Small images are also enlarged to fit the box, so when drawn larger than the original, `render.py` prints `Note: the logo image (W×H) is enlarged about N.Nx and may look blurry. …` (at any `logo_size`). **Then tell the user it may look blurry.** If there is a larger image or an SVG, swap it in. If not, let the user decide whether to reduce `logo_size` or use it as is (an SVG does not blur when enlarged, so there is no warning)
  - `title` is **not wrapped automatically**. Write `\n` where it should break (e.g. `"title": "A short phrase\nin two lines"`). With text only (no `logo`, `icon` or `subtitle`), **up to 7 full-width (CJK) characters or roughly 15 lowercase Latin letters per line, 2 lines** fit in the safe area (the same for header, search result and `universal`; the size follows the slot's safe area). Longer lines stick out, so break at a natural point or shorten. A `title` together with `logo` or `subtitle` is smaller, up to 10 full-width characters or roughly 20 lowercase Latin letters per line
  - `icon` and `subtitle` appear only when written. Not shown by default. `icon` is a small image with rounded corners above the `title`; putting the app icon there gives the icon-beside-the-name layout, which only 6 of the 105 surveyed use (the icon is shown right below the header). Do not set it unless the user asks for that layout
  - For elaborate content, replace it with `content_html` (an HTML fragment)
- Art and decoration outside the safe area: `background_html` (an HTML fragment laid over the whole image, behind the safe area). Set size and position in `content_css`
- CSS goes in `content_css`. In `background_html`, `content_html` and `content_css`, `{{BASE}}` becomes the URL of the config's folder. **It has no trailing `/`**, so write the `/` yourself: `{{BASE}}/art/bg.png`, `url({{BASE}}/art/bg.png)` (`{{BASE}}art/…` does not load the image)
- Classes usable in `content_css`: `.backdrop` (the full layer holding `background_html`), `.safe` (the safe area; its content is centered both ways), `.safe .logo`, `.safe .icon`, `.safe .title` (text only also gets `.title.solo`), `.safe .subtitle`, `.hl` (text marked `**emphasis**`)
- CSS variables: `--w`, `--h` (whole image size), `--safe-x`, `--safe-y`, `--safe-w`, `--safe-h` (safe area position and size), `--scale` (scale of default sizes; 1 for the header), `--text`, `--subtext`, `--accent` (colors from `style.colors`)
- **Write sizes in fragments as fractions of `--w`** (`width: calc(var(--w) * 0.1)` etc.). Header and search result have the same width, so the same fragment comes out the same size. Fractions of `--h` come out too large in the taller search result. Positions may be in `%`
- Minimal samples: `${CLAUDE_PLUGIN_ROOT}/examples/creative_backdrop.html` (art scattered outside and a layer that darkens the center) and `creative.css` (its CSS, with a list of usable classes and variables)
- To find positions, e.g. to highlight (brighten) part of tiled art, `background_html` may contain a `<script>`. Read sizes and the safe area from the CSS variables `--w`, `--h`, `--safe-x`, `--safe-y`, `--safe-w`, `--safe-h` so the same fragment works for header and search result. `getBoundingClientRect()` of a rotated element is its bounding box, so it measures larger than the element
  - `background_html` comes before `.safe`, so its `<script>` runs before the content of `.safe` (logo, title) exists. To measure elements, wrap it in `document.addEventListener("DOMContentLoaded", () => { … })`. If image sizes (`naturalWidth`) are needed, use `window.addEventListener("load", …)`
- When the art continues behind the logo, darken just the area around the logo with a `radial-gradient`. The search result shows small in a list, so make it stronger than in the header. For art that does not suit gradients (flat poster style, etc.), a flat circle or band behind the logo may be used instead of darkening
  - The ellipse size can be written as fractions of the safe area, like `.backdrop .shade` in the sample `creative.css`: `radial-gradient(ellipse calc(var(--safe-w) * 0.7) calc(var(--safe-h) * 0.75) at 50% 50%, …)`. The two values are the horizontal and vertical **radii**
  - When using a copy of the sample, **edit the sample's `.backdrop .shade` rule.** Adding a separate `.shade { … }` rule after it loses to the sample's (higher specificity), and changing values does not change the export. If something seems to have no effect, look for a stronger rule that still applies to the same element
- **If the logo has semi-transparent parts (a translucent frame, shadow, glass-like surface), put no art behind the logo.** Even darkened, the art behind (text especially) shows through and can be read. Keep the area where the logo is drawn clear and place the art outside it. The `.safe .logo` element is `logo_size` times the safe area's width and height, and the image is fitted inside it keeping its aspect ratio (`getBoundingClientRect()` returns the element's size, not the image's), so compute where it is drawn from the image's original aspect ratio and the safe area size
- `lang` (top level, optional): the language of the text, as a tag (`en`, `ja`, `zh-Hans`, `zh-Hant`, `ko`, etc.); shared with the screenshots. Without it, it is guessed from the text (kana → `ja`, Hangul → `ko`, Chinese characters without kana → `zh-Hans`, otherwise `en`). **Always set it for Chinese apps** (Simplified or Traditional cannot be told from the characters), and for Japanese text with no kana (only kanji and Latin letters), which would otherwise be rendered as Simplified Chinese
- Colors and fonts: `style.colors` (`background`, `text`, `subtext`, `accent`) and `style.fonts` (`bold`, `regular`). Background glows are `style.glows`, and can be replaced per slot with `glows`
- **Without font files (OTF/TTF), do not write `style.fonts`** (remove any dummy paths left from the example). Without it, text is drawn in bold in the default font for `lang` (Japanese: Hiragino Sans; English and other Latin: the system font, SF; Chinese: PingFang SC / TC / HK; Korean: Apple SD Gothic Neo). `style.fonts.fallback` overrides it for every language
- For text that must not wrap, such as speech bubbles, use `white-space: nowrap` and break lines with `<br>`
- No prices, discounts, URLs, copyright symbols, awards or names of other platforms. Content must suit a 4+ rating

## Check
- `_preview_<slot>_safe_area.png`: a scaled-down image with the safe area as a dotted line. If content of the safe area (elements inside `.safe`) sticks out, it gets a red box. Overflow is also reported in `render.py`'s output as `Note: content spills out of the safe area (…)` (the exit code stays 0)
- `_preview_<slot>_safe_only.png`: a scaled-down image with the outside of the safe area darkened. **Check that what stays bright alone tells what the app is.** Also check that nothing in the dark outside would be a problem if cut
- **Check that the center is not the app icon** (a rounded square with the same picture as the icon). If it is, go back to the options under Assets in "Check and ask first"
- The final look is checked in the preview in App Store Connect after uploading (per device, orientation and language). Before that, only the safe area is known

## Hand over and upload
- Output location and the images made (`header_3840x1646.png`, `search_3840x2560.png`). They are PNG, as the header and universal slots require (search results also accept JPEG). The `_preview_*.png` are for review; do not upload them
- If the logo was enlarged beyond its original size (`render.py` warned), remind the user it may look blurry
- Where to upload in App Store Connect: on the Header and Search Results tab, the header image goes under Header and the search result image under Search Results. If `universal` was made, upload it as the header and turn on "Use header asset in search results"
- Subject to App Review (guideline 2.3.14). While the app has no approved version, the assets go in the same submission as the first app version; after that they can also be submitted on their own from the Asset Library. Shown only on iOS 27 / iPadOS 27 and later
- Have the user check the final look in the preview after uploading
- Do not distribute other companies' images downloaded in the survey (`source/header_research/`) outside the working folder. They may be deleted when no longer needed
- If screenshots are also needed, mention in a line that the `screenshots` skill makes them

## Troubleshooting
- The logo is not the expected size: check `logo_size` in the config (unset = fills the safe area). A `.safe .logo` size in `content_css` may take effect instead. If the size changed after carrying over a previous config, fix it with `logo_size`
- Changing the values of the gradient that darkens around the logo does not change the export: see the `radial-gradient` notes under "Config" (the sample's `.backdrop .shade` is stronger, so the added rule has no effect)
- `Fix the config: <path>`: a file named in the config (fonts, `logo`, `icon`, `background_html`, `content_css`, `content_html`) does not exist. Fix the key and path shown (`Files named in the config were not found:` lists them with `looked at:`). An invalid `lang` stops it the same way. When a previous config was carried over, copy the assets into `source/` and rewrite the paths
- The outside art does not show: check that `/` is written after `{{BASE}}` (`{{BASE}}/art/bg.png`)
- The review image has a red box, or `render.py` prints `Note: content spills out of the safe area`: `title` is too long (it does not wrap automatically). Break it with `\n`, shorten it, or make it smaller in `content_css`
- The survey returns 0: see "When it gets nothing" above
- Text renders in an unexpected font or with the wrong glyph forms: check `lang` and the paths in `style.fonts` (OTF/TTF). Without fonts, the default font for `lang` is used. `Note: the headlines use Chinese characters without kana…` means `lang` should be set
- The survey shows apps from the wrong country: pass `--country`
- `Chrome not found`: add `"chrome": "<path to the executable>"` to the config
- `Chrome failed with exit code …` (followed by Chrome's stderr): `render.py` has already tried that page twice. On an Apple silicon Mac, an x86_64 Python (such as Anaconda's) starts Chrome under Rosetta (the stderr mentions `Rosetta`), where it tends to fail while the Mac is busy: render again when it is less busy, or tell the user that a Python for Apple silicon avoids this (do not switch Python without asking; see the next item)
- A script stops because of the Python environment (`Pillow (the Python imaging library) is not installed for this Python.` or `… is installed for this Python but cannot be loaded:`): tell the user what the message says, including the way to fix it that it gives (a pip command for the same Python that ran the script, `brew install pillow` or a virtual environment when pip cannot install into that Python, or starting it again as the same CPU type when Pillow was built for another one), and ask what to do. **Without asking, do not switch to another Python, do not make a virtual environment, and do not install packages.** Run a command from the message only after the user says yes. Do not add `--break-system-packages`
