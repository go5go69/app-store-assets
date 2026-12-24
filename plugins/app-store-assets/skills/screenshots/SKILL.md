---
name: screenshots
description: Exports App Store screenshots at exact pixel sizes, with the app's screen on a 3D phone or tablet (generic, no real product; tilted or facing front) or inside Apple's official iPhone / iPad bezel, or without a device frame when asked, and a short caption outside the screen. If the app's code is at hand, Claude reads it and draws the screens; if the user already has screenshots, those are used. Use for requests like "make App Store screenshots", "create screenshots for the store", "put my screenshots in an iPhone frame", "frame these screenshots with a bezel", "tilted screenshots", "3D phone mockup screenshots", "screenshots without a device frame", "replace the screenshots for this release", "screenshots announcing a new feature", "iPad screenshots too", "App Store screenshot sizes", and in Japanese 「ストア用のスクショを作って」「App Store のスクリーンショット」「このアプリのスクショを用意して」「リリース用にスクショを差し替えたい」「iPhone のフレームに入れて」「スクショをベゼルに入れて」「傾けたスクショ」「立体のスマホにはめたスクショ」「端末の枠なしで」「新機能を告知するスクショ」「iPad のスクショも」「スクショのサイズ規定」. Works for any iOS app, whatever its framework or repository. Product page header and search result images are made with the creative-assets skill, not this one.
---

# App Store screenshots

Turns raw screenshots (the app's screen before it is framed) into App Store images with a caption outside the screen. The screen goes on the bundled 3D phone (a tablet at the iPad size), which is no real product, or inside Apple's official bezel, upright and whole. The user chooses once the raw screenshots are in, from an image of their own screen in both (step 3). Without a device, the same forms work frameless: the screen itself as a card with rounded corners. The raw screenshots are drawn from the app's code, supplied by the user, or taken together in the Simulator (step 2).

Product page header and search result images are made with the `creative-assets` skill (`/app-store-assets:creative-assets`), which shares the working folder and `config.json`.

**Language.** Converse and report in the user's language: the language the user writes their own words in. English in this file, script output or earlier answers is no reason to switch. Captions are written in the language of the store listing they are for, which may differ from the conversation.

Scripts, templates, the spec summary and example configs are in the plugin root, `${CLAUDE_PLUGIN_ROOT}/scripts/`, `templates/`, `references/` and `examples/`, shared with the `creative-assets` skill. Claude Code replaces `${CLAUDE_PLUGIN_ROOT}` with the real location when the plugin is loaded; if it is still there unexpanded, read it as the `plugins/app-store-assets/` directory that contains this skill. Files in `references/` are plain text read with Read, so paths in them are not expanded: `<scripts>/…` there means `${CLAUDE_PLUGIN_ROOT}/scripts/` and `<plugin>/…` means `${CLAUDE_PLUGIN_ROOT}/`.

**This skill's details are in `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/`, one file per step.** Each step below says which file to open. Open it when you enter that step, every time, even if you read it earlier in the conversation (it may have been summarized away). Do not work a step from memory of its file.

## Rules
Apple's marketing guidelines:
- Do not tilt, rotate, add shadows or reflections to, crop, or cover any part of the bezel (no overlapping devices, no enlarged UI parts on top of it)
- Captions and art go outside the device, never on top of it
- **The only devices that may be drawn are the bundled 3D phone and tablet** (the `phone…` layouts; iPad sizes show the tablet), as they are. Do not add anything that makes it look like an Apple product (notch, Dynamic Island, buttons, logo), and do not call them an iPhone or iPad in captions or to the user: they are generic devices (Apple does not allow drawings or 3D renderings that imitate its hardware)
- Frameless slides: do not draw a device around the screen, by hand or with `extra_css` / `background_html`. For an upright device, use `phone-front` / `phone-front-bleed`. Captions stay outside the card, as with the bezel
- UI callout (only on `card`, `bleed`, `phone-front`, `phone-front-bleed`; never on the bezel): the enlarged part is a piece of that slide's own screenshot, never made-up or redrawn UI
- In one set, do not mix screens in a device with screens without one
- Use the bezel of the latest generation of the device, in the colors provided
- Screenshots show the app actually in use

Also:
- Ask before making: the user chooses the set and captions (step 1) and the form (step 3) before anything is exported
- Every raw screenshot goes through the checks of step 2 before framing; every export is checked (step 6)
- Bezels: `--accept-license` is the user's agreement; ask first. Do not put bezels in a repository or anything distributed (step 4)
- Content uses made-up names and text, never the repository's test data as is or real people's information (step 2)
- A script stops because of the Python environment (Pillow): tell the user what the message says and ask. **Without asking, do not switch to another Python, do not make a virtual environment, and do not install packages**

## When the user has to choose
- **Keep the report of findings apart from the questions.** First tell what you found in prose (supported devices, specs, bezels, working-folder candidates, check results). Then ask what needs choosing with the question tool (AskUserQuestion). Do not tack questions onto the end of the report
- Ask with the tool: how to present the screens, the background and the per-slide additions (step 3, after showing the comparison image), how to get the raw screenshots (when checks found problems and the choice is retake / redraw / use as is), and the set of screenshots with their captions (step 1, "what to show"). Other questions with fixed answers (where to put the working folder, etc.) may also use the tool
- **Write each option's description so that the user can choose from the descriptions alone.** For a set of screenshots: every slide in order with its caption, kept short ("1 Orders at a glance → 2 Build your own donut → …"), not just the idea behind the set. A `preview` may add to it, but some screens refuse it: if the tool does, ask the same question again without `preview`. Do not rely on reply text before the question to show the options
- Stay within the tool's limits: up to 4 questions per call, 2–4 options per question. The tool adds "Other" (free text) itself, so do not add it as an option; users who want to change the wording can write there. With 5 or more options, narrow them down first or ask in two rounds
- Without the tool, ask in prose, with numbered options

## Workflow

### 1. Check and ask first
**Open `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/check-first.md` now.** Settle these before starting; finding out later means redoing work:
- How to get the raw screenshots: check whether the app's code is at hand and there is a guide for it (step 2). If both, say you can draw the screens from code; otherwise ask whether the user already has screenshots
- Supported devices: an app that also runs on iPad **must also have iPad 13-inch screenshots** (check with the `xcodebuild` command in the file)
- Current specs (`${CLAUDE_PLUGIN_ROOT}/references/specs.md`), and the working folder: **ask whether the user wants it somewhere else before** creating it
- Caption font: **the app's own font, without asking** (find its files in the code and copy them; what to do when there is none or a letter is missing: the file)
- What to show: propose sets of screenshots with caption wording and **have the user choose before making them** (open `planning.md` in the same folder before proposing). What a caption claims must match the actual app. **Say in the question which sizes will be made** (e.g. "iPhone 6.9 and 6.3 inch and iPad 13 inch")

### 2. Get the raw screenshots
**Open `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/raw-screenshots.md` now**, and the guide for the kind of app when drawing from code. Use the first path, from the top, whose conditions are met (it may differ per screen):

1. Draw from code (first choice): the app's code is at hand and there is a guide (in the same folder: `flutter-capture.md`, `swiftui-capture.md`)
2. Use the user's images
3. Take them together in the Simulator: the user brings up the screens; Claude overrides the status bar and takes the screenshots

Claude does not, as a rule, operate the app itself to reach screens. Names and text on screen follow "Where made-up names and text come from" in raw-screenshots.md. Before framing:
- **Path 1: show the user a list of differences from the real device, and the names and text shown with their sources** (always; if there are none, say so), then have the user decide with the question tool
- **Check the collected images** (every path; that section of raw-screenshots.md): run `check_screenshots.py` and look at each image with Read. Tell the user what is missing or does not fit, in prose, then have them choose with the question tool. Do not silently use an image that cannot be fixed

### 3. Choose how to present the screens
**Open `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/forms.md` now.** Ask this unprompted, before getting bezels:
- **The user already asked for no device frame** (「端末の枠なしで」): go straight to frameless, as the file says. Do not ask "3D device or bezel" or recommend the 3D device
- **Render the comparison image** (`render.py config.json --compare`: the official bezel and the 3D device) **and show it first** (open it with Read, give its path)
- **Ask with the question tool, in two questions**: first **3D device (Recommended)** or **Apple's official bezel**, only these two, naming their numbers in the image; then, for the 3D device, larger running off the bottom or the whole screen (recommended one first, with the reason)
- **In an option's description of that second question, say in a phrase that the frame can be removed later, keeping the form** (not a question of its own). When asked, switch each layout to its frameless twin (table in the file) and go on
- Screens the 3D device cannot take (landscape, an iPhone without Face ID): offer the official bezel and frameless instead
- **Once the form is answered, ask about the background and the per-slide additions: two questions in one call** (never in the same turn as the form questions). Recommended option first, with the reason
- **Background**: 2–3 options from the app's own surfaces, materials and colors, each saying the color, the material and where in the app it is from. One color and material for the whole set
- **Additions** (their options depend on the form): options from this user's screens, naming the slides. **3D device: ask here instead: mix tilted and front-facing slides, enlarging a part of the UI on the front-facing ones (usually recommended); tilt all; face all to the front; and always, as a fourth, join two slides (`span`).** Frameless: `callout` and `span`, and always "No additions" (first, with the reason, if nothing suits). Only what the form allows (forms.md). Look at every slide before offering `callout`: it suits captions about one small part of the screen
- **If the form changes later** (even after exporting, for the whole set or some slides) **and `callout` or `span` becomes possible on slides where it was not, offer the additions once more, one time**, with the question tool, before exporting again
- **With the official bezel, ask only about the background**: no addition works on it

### 4. Get the bezels (not bundled)
Only if the official bezel was chosen. **Open `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/bezels.md` now.** Bezels are kept in `~/Library/Application Support/app-store-assets/bezels/`. **Confirm with the user before running `fetch_bezels.sh` with `--accept-license`.**

### 5. Write the config
If the background (or, except with the official bezel, the additions) was not asked in step 3, go back and ask first.
**Open `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/config.md` now** (and `forms.md` for its keys). Start from `${CLAUDE_PLUGIN_ROOT}/examples/config.example.json`, or add to a `config.json` from the `creative-assets` skill.

### 6. Export and check
**Open `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/export-and-troubleshooting.md` now.**
```sh
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/render.py" config.json --only slides   # add --size 6.9 to try one size first
```
- **When a `Note:` says a headline runs into the device, shorten the text or move the `\n`, and export again**
- Check the `_preview_*.png`: line breaks, device positions, stray placeholder text, and whether each slide says something different

### 7. Hand over to the user
- **Start with the count per device** (e.g. "iPhone: 7 slides × 2 sizes, iPad: 7 slides") **and show each device's `_preview_` image**; then the output location and the App Store Connect slots (6.9-inch and 6.3-inch iPhone, 13-inch iPad)
- **What publishing depends on**: if the screenshots show features or data not yet in production (new content, etc.), say clearly "do not publish until that is in production"
- The caption font, in a few words (and to check its license when it is someone else's)
- About the raw screenshots: images used despite a warning from the checks (slightly cut off, rough, inconsistent status bar), and the list of differences from the real device for screens drawn from code (missing ads, etc.; the list shown in step 2, path 1)
- Any license agreed on the user's behalf, Simulator settings restored
- **Temporary files**: delete the folders and files this session created outside the working folder (under `/tmp` etc.) and say what was deleted; for any not deleted, say where they are. Never delete what the user brought or what existed before. Backups inside the working folder (`raw_prev_…`, `config.prev_…`, etc.) are kept: say where they are
- Header and search result images: mention in a line that the `creative-assets` skill makes them

## Troubleshooting
When a script stops, prints an error or a `Note:`, or the output does not look as expected, open `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/export-and-troubleshooting.md`.
