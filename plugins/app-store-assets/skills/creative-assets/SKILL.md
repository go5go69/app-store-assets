---
name: creative-assets
description: Makes the App Store product page header and search result images (Apple's "Creative assets", optional slots shown on iOS 27 and later). Surveys the headers of popular apps in the same genre, proposes compositions for the user to choose from, and exports them at exact pixel sizes from a config file. Use for requests like "make a product page header", "App Store header image", "header for my app's product page", "search result image", "search results asset", "creative assets", "header safe area", "header size specs", and in Japanese 「ヘッダ画像を作って」「ヘッダー画像」「製品ページのヘッダ」「App Store のヘッダ」「検索結果の画像」「検索結果のアセット」「クリエイティブアセット」「ヘッダのセーフエリア」「ヘッダのサイズ規定」. Needs only a logo and colors; no screenshots or bezels. Screenshots framed in a device are made with the screenshots skill, not this one.
---

# App Store header and search result images

Makes the product page header and search result images (Apple calls them Creative assets) from a logo or a short phrase, plus background art and decoration. No screenshots of the app and no device bezels are used. A logo and colors are enough.

The product page header and search results are optional slots that started in 2026-10 (shown only on iOS 27 / iPadOS 27 and later, and subject to App Review). Their purpose differs from screenshots (they show the value and brand of the app as a whole), and so does how they are made.

Screenshots framed in a device are made with the `screenshots` skill of the same plugin (`/app-store-assets:screenshots`), not with this skill. If asked for them, use that skill. Both skills share one working folder and one `config.json`.

Only still images are made. A header can also be a 5–30 second looping video, and about 1 in 5 headers registered by developers is one (19 of 105; 15 of 54 in the US, 4 of 51 in Japan; the survey in "Composition types" of `${CLAUDE_PLUGIN_ROOT}/skills/creative-assets/references/composition.md`), but this skill does not make video. If asked, say so.

**Language.** Converse and report in the user's language: the language the user writes their own words in. This file, script output or earlier answers being in English is no reason to switch; when unsure, use the language of the user's latest own words. Any text in the image is written in the language of the store listing it is for, which may differ from the conversation.

Scripts, templates, the spec summary and example configs are in the plugin root, `${CLAUDE_PLUGIN_ROOT}/scripts/`, `templates/`, `references/` and `examples/`, shared with the `screenshots` skill. Claude Code replaces `${CLAUDE_PLUGIN_ROOT}` with the real location when the plugin is loaded; if it is still there unexpanded, read it as the `plugins/app-store-assets/` directory that contains this skill. Files in `references/` are plain text read with Read, so paths in them are not expanded: `<scripts>/…` there means `${CLAUDE_PLUGIN_ROOT}/scripts/` and `<plugin>/…` means `${CLAUDE_PLUGIN_ROOT}/`.

**This skill's details are in `${CLAUDE_PLUGIN_ROOT}/skills/creative-assets/references/`, one file per step.** Each step below says which file to open. Open it when you enter that step, every time, even if you read it earlier in the conversation (it may have been summarized away). Do not work a step from memory of its file.

## Rules
- **Do not use the app icon as is (the rounded square, or the square artwork it is cut from) as the logo.** The App Store shows the icon right below the header, so the same picture would appear twice
- **Inside the safe area: only what must be seen** (the logo, or a short phrase). **Outside the safe area: only art and decoration that may be cut off; no meaningful text, faces or parts of the logo.** Keep the top-left and top-right corners free of anything important
- No prices, discounts, URLs, copyright symbols, awards or names of other platforms. Content must suit a 4+ rating
- Images downloaded in the survey are reference for composition only. Do not copy their art, layout or wording. Do not distribute them outside the working folder
- Ask before making: the user chooses the composition (step 3) before anything is exported
- A script stops because of the Python environment (Pillow): tell the user what the message says and ask. **Without asking, do not switch to another Python, do not make a virtual environment, and do not install packages**

## When the user has to choose
- **Keep the report of findings apart from the questions.** First tell what the survey found (share of apps with a header, common types, color tendencies; also when an earlier survey is reused or the request is a redo), what assets exist, and the result of the spec check, as reply text (your thinking is not shown to the user). Then have the user choose a composition with the question tool (AskUserQuestion). Do not tack questions onto the end of the report
- **The composition question's text must carry the findings, every time**: in 2–3 short sentences, the share of apps with a header, the common types and the color tendencies (with the survey's date when an earlier survey is reused), then "Which composition?". For example: "Of the top 30, 6 have a header; most are the brand color with a large logo, in greens and blues. Which composition?"
- **Write each option's description so that the user can choose from the descriptions alone**: what is in the center and how large, what is outside, and the colors, kept short (e.g. "Center: white wordmark, filling the safe area. Outside: donuts and cups scattered around. Colors: deep green, cream"), not just the type's name or its merits. A `preview` may add to it, but some screens refuse it: if the tool does, ask the same question again without `preview`. Do not rely on reply text before the question to show the options
- Other questions with fixed answers (where to put the working folder, which slots to make, etc.) may also use the tool
- Stay within the tool's limits: up to 4 questions per call, 2–4 options per question. The tool adds "Other" (free text) itself, so do not add it as an option
- Without the tool, ask the same thing in prose, with numbered options

## Workflow

### 1. Check and ask first
**Open `${CLAUDE_PLUGIN_ROOT}/skills/creative-assets/references/check-first.md` now.** Settle these before starting; finding out later means redoing work:
- Assets: a logo (a wordmark, or a mark with the wordmark; never the app icon as is), brand colors, art. **Font for text: the app's own, without asking** (find its files in the code and copy them; exceptions in the file). When the user has only the app icon, say so and let them choose how to go on, with the question tool
- Genre (the App Store Connect category), slots to make (header and search result by default), current specs (`${CLAUDE_PLUGIN_ROOT}/references/specs.md`)
- Working folder: **ask whether the user wants it somewhere else before** creating it; carry over a config from the `screenshots` skill or a previous version

### 2. Survey popular apps in the same genre
**Open `${CLAUDE_PLUGIN_ROOT}/skills/creative-assets/references/survey.md` now.** Run `${CLAUDE_PLUGIN_ROOT}/scripts/fetch_headers.py` with the genre and the main country of the user's app (`--country`), in the background, and look at `_headers.png` against `headers.json`. Read only tendencies; do not copy a particular app's layout.
Do this step for every request, a redo too. If `source/header_research/headers.json` is already there, tell the user its date, genre and country first, then reuse it (same genre and country, 30 days or less; open and read it again) or run the survey again, as survey.md says.

### 3. Propose compositions
**Open `${CLAUDE_PLUGIN_ROOT}/skills/creative-assets/references/composition.md` now.** First tell in prose what the survey found (share of apps with a header, common types, color tendencies): every time, whether the survey was just run or reused, and for a redo too. Then **propose 2–3 options with the question tool, the content in each option's description and the findings in the question's text** ("When the user has to choose"): mix ones that follow the genre's common type with ones that break from it to stand out. For each, give what goes in the center (which logo, never the app icon as is), what fills the outside, the colors, and **how large the logo (or phrase) sits in the safe area**. Have the user choose before making it.

### 4. Write the config, export and check
**Open `${CLAUDE_PLUGIN_ROOT}/skills/creative-assets/references/config.md` now.** Write `creatives` in `source/config.json` and export:
```sh
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/render.py" config.json --only creatives
```
- When `render.py` prints `Note: the logo image (W×H) is enlarged about N.Nx and may look blurry`, **tell the user it may look blurry**
- When it prints `Note: content spills out of the safe area`, or another `Note:` or error, fix it (open `${CLAUDE_PLUGIN_ROOT}/skills/creative-assets/references/troubleshooting.md`)

Check:
- `_preview_<slot>_safe_area.png`: a scaled-down image with the safe area as a dotted line. If content of the safe area (elements inside `.safe`) sticks out, it gets a red box. Overflow is also reported in `render.py`'s output as `Note: content spills out of the safe area (…)` (the exit code stays 0)
- `_preview_<slot>_safe_only.png`: a scaled-down image with the outside of the safe area darkened. **Check that what stays bright alone tells what the app is.** Also check that nothing in the dark outside would be a problem if cut
- **Check that the center is not the app icon** (a rounded square with the same picture as the icon). If it is, go back to the options under Assets in "Check and ask first"
- The final look is checked in the preview in App Store Connect after uploading (per device, orientation and language). Before that, only the safe area is known

### 5. Hand over and upload
- Output location and the images made (`header_3840x1646.png`, `search_3840x2560.png`). They are PNG, as the header and universal slots require (search results also accept JPEG). The `_preview_*.png` are for review; do not upload them
- The font used for text, in a few words (and to check its license when it is someone else's)
- If the logo was enlarged beyond its original size (`render.py` warned), remind the user it may look blurry
- Where to upload in App Store Connect: on the Header and Search Results tab, the header image goes under Header and the search result image under Search Results. If `universal` was made, upload it as the header and turn on "Use header asset in search results"
- Subject to App Review (guideline 2.3.14). While the app has no approved version, the assets go in the same submission as the first app version; after that they can also be submitted on their own from the Asset Library. Shown only on iOS 27 / iPadOS 27 and later
- Have the user check the final look in the preview after uploading
- Do not distribute other companies' images downloaded in the survey (`source/header_research/`) outside the working folder. They may be deleted when no longer needed
- If screenshots are also needed, mention in a line that the `screenshots` skill makes them

## Troubleshooting
When a script stops, prints an error or a `Note:`, or the output does not look as expected, open `${CLAUDE_PLUGIN_ROOT}/skills/creative-assets/references/troubleshooting.md`.
