---
name: screenshots
description: Exports App Store screenshots at exact pixel sizes, with the app's screen inside Apple's official iPhone / iPad bezel and a short caption outside the device. If the app's code is at hand, Claude reads it and draws the screens; if the user already has screenshots, those are used. Use for requests like "make App Store screenshots", "create screenshots for the store", "put my screenshots in an iPhone frame", "frame these screenshots with a bezel", "replace the screenshots for this release", "screenshots announcing a new feature", "iPad screenshots too", "App Store screenshot sizes", and in Japanese 「ストア用のスクショを作って」「App Store のスクリーンショット」「このアプリのスクショを用意して」「リリース用にスクショを差し替えたい」「iPhone のフレームに入れて」「スクショをベゼルに入れて」「新機能を告知するスクショ」「iPad のスクショも」「スクショのサイズ規定」. Works for any iOS app, whatever its framework or repository. Product page header and search result images are made with the creative-assets skill, not this one.
---

# App Store screenshots

Turns raw screenshots (the app's screen before it is framed) into App Store images: the screen inside Apple's official bezel, with a caption outside the device. There are three ways to get the raw screenshots (step 2). If the app's code is at hand and there is a way to draw it, Claude reads the code and draws the screens. If images already exist, use them. Otherwise, take them together in the Simulator.

Product page header and search result images are made with the `creative-assets` skill of the same plugin (`/app-store-assets:creative-assets`), not with this skill. If asked for them, use that skill. Both skills share one working folder and one `config.json`.

**Language.** Converse and report in the user's language: the language the user writes their own words in. This file, script output or earlier answers being in English is no reason to switch; when unsure, use the language of the user's latest own words. Captions are written in the language of the store listing they are for, which may differ from the conversation.

Scripts, templates, the spec summary and example configs are in the plugin root, `${CLAUDE_PLUGIN_ROOT}/scripts/`, `templates/`, `references/` and `examples/`, shared with the `creative-assets` skill. Claude Code replaces `${CLAUDE_PLUGIN_ROOT}` with the real location when the plugin is loaded; if it is still there unexpanded, read it as the `plugins/app-store-assets/` directory that contains this skill. This skill's own `references/` are next to this SKILL.md (`${CLAUDE_PLUGIN_ROOT}/skills/screenshots/`). Files in `references/` are plain text read with Read, so paths in them are not expanded: `<scripts>/…` there means `${CLAUDE_PLUGIN_ROOT}/scripts/` as written here.

- Export: `${CLAUDE_PLUGIN_ROOT}/scripts/render.py <config.json>` (renders with headless Chrome, writes PNGs without transparency and checks their sizes)
- Check supplied images: `${CLAUDE_PLUGIN_ROOT}/scripts/check_screenshots.py <image or folder>` (size, aspect ratio, transparency)
- Layout: `${CLAUDE_PLUGIN_ROOT}/templates/slide.html`
- Get bezels: `${CLAUDE_PLUGIN_ROOT}/scripts/fetch_bezels.sh` (downloads from Apple into this Mac's shared bezel folder)
- Spec summary: `${CLAUDE_PLUGIN_ROOT}/references/specs.md` (with sources and the date checked)
- Example config: `${CLAUDE_PLUGIN_ROOT}/examples/config.example.json`
- A worked sample (based on Apple's Food Truck sample code): `${CLAUDE_PLUGIN_ROOT}/examples/sample/` (source and how to try it in its `NOTICE.md`)
- Guides for drawing screens from code: `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/`, one per kind of app (listed under step 2, path 1)

## Workflow

### When the user has to choose
- **Keep the report of findings apart from the questions.** First tell what you found in prose (supported devices, specs, bezels, working-folder candidates, check results). Then ask what needs choosing with the question tool (AskUserQuestion). Do not tack questions onto the end of the report
- Ask with the tool: how to get the raw screenshots (when checks found problems and the choice is retake / redraw / use as is), and the set of screenshots with their captions (step 1, "what to show"). Other questions with fixed answers (where to put the working folder, etc.) may also use the tool
- For options with a lot in them, such as a set of screenshots, put the content in the preview, not the option description (order, caption and subtitle of each screenshot)
- Stay within the tool's limits: up to 4 questions per call, 2–4 options per question. The tool adds "Other" (free text) itself, so do not add it as an option; users who want to change the wording can write there. With 5 or more options, narrow them down first or ask in two rounds
- Without the tool, ask the same thing in prose, with numbered options

### 1. Check and ask first
Settle these before starting. Finding out later means redoing work.

- **How to get the raw screenshots**: before asking, Claude checks two things itself: whether the app's code is at hand (the current repository), and whether there is a guide for that kind of app (the table in step 2, path 1). Open the conversation according to the result
  - Both: say "I can read the code and draw the screens myself; you don't need to do anything. If you already have screenshots, I'll use those." Unless told that images exist, go with path 1
  - Either is missing: ask "Do you already have screenshots, or will we take them now?" If they exist, get their location and use path 2; if not, path 3
- **Supported devices**: an app that also runs on iPad **must also have iPad 13-inch screenshots**. If the Xcode project is at hand, check with `xcodebuild -workspace <ws> -scheme <scheme> -configuration <Release configuration> -showBuildSettings | grep TARGETED_DEVICE_FAMILY` (`1` is iPhone only; containing `2` means iPad too). Reading the pbxproj by eye leads to mistakes, so always use this command. If the project is not at hand (only images were given), ask the user
  - **When the command fails** (e.g. a freshly checked-out worktree): some kinds of app need dependencies resolved or files generated before the Xcode project opens. If the guide for that kind of app (step 2, path 1) has a "Before checking supported devices" section, read just that section and run it first, **whichever path you take** (even with the user's own images). For kinds not in the table, follow the app's README or build instructions
  - Scheme and configuration names come from `xcodebuild -project <name>.xcodeproj -list`. `-list` on the `-workspace` may fail for the same reason before that preparation
- **Current specs**: `${CLAUDE_PLUGIN_ROOT}/references/specs.md` is what was true when it was checked (the date is in its heading). Within 30 days of that date, no need to recheck. Past that, check the official pages for changes in sizes, required classes and new slots, and tell the user what differs. Do not edit the plugin's files (specs.md, `render.py`)
- **Working folder**: defaults to `~/Desktop/<AppName>_v<version>_store/` (`source/` = assets and config, `store_assets/` = output). **Ask whether the user wants it somewhere else before** creating it. If there is a working folder from a previous version or from the `creative-assets` skill, carry its config over. Look for a previous version's config not only in working folders but also in copies inside the app's repository (`design/store/`, `fastlane/`, etc.)
- **Copy assets into the working folder**: copy fonts, logos, art and other assets into the working folder's `source/` (e.g. `source/fonts/`) and refer to them from the config by paths relative to `source/config.json`. Do not point by absolute path at files inside the app's repository or a worktree; once the worktree is cleaned up or the repository moves, the export can no longer be redone. If a carried-over config points into a repository, copy the files and rewrite the paths (bezels are different: write just the file name in the config and they are read from this Mac's shared folder; step 3)
- **What to show**: is there a new feature to announce in this release, or a screen that must be included? Propose sets of screenshots (see "Planning the set" below) and have the user choose before making them. **Propose caption wording together with the set** (`title` and `subtitle` for each; two options where unsure). Have the user choose or edit the wording before exporting
  - **What a caption claims (counts, limits, capabilities) must match the actual app.** When the code is at hand, read the code of the screens to show before proposing (limit constants, on-screen text, available actions). The store description and in-app text are also clues. Do not state as fact what you cannot confirm
  - If you notice a mismatch after proposing (e.g. while reading screen code for path 1), tell the user and fix it before exporting, even if they already chose that wording

### 2. Get the raw screenshots
There are three paths. Use the first one, from the top, whose conditions are met. **The path may differ per screen** (e.g. only screens that could not be drawn go to path 2 or 3).

| Path | When | What happens |
|---|---|---|
| 1. Draw from code (first choice) | The app's code is at hand and there is a guide for that kind of app | Claude reads the code and builds the app's real screens with made-up data, and saves them as images. The user does nothing |
| 2. Use the user's images | The user already has images (if they say so, this comes before path 1) | Receive, check and use them |
| 3. Take them together in the Simulator | Neither of the above, and Xcode is available | The user brings up the screens; Claude overrides the status bar and takes the screenshots |

Claude does not, as a rule, operate the app itself to reach screens (tapping through it in the Simulator or on a device, logging in, entering test data). Login, test data and multi-user connections differ too much between apps. Path 1 is different: it does not navigate the app, it builds the screens directly from code. In path 3, bringing up the screens is left to the user.

On every path, raw screenshots must meet these:

- From the largest screen size (iPhone 6.9-inch = 1320×2868, iPad 13-inch = 2064×2752). iPhone 6.3-inch versions can be scaled down from 6.9-inch ones. **iPad needs images from an iPad screen** (iPhone images cannot be reused)
- Status bar shows network, Wi-Fi and battery full (Apple's guidelines). Time is customarily 9:41
- No debug indicators (DEBUG banner, flavor ribbon, etc.)
- Content uses made-up names and text: no placeholder text, test data or real people's information (see "Where made-up names and text come from" below)
- Stored in the working folder's `source/raw/` (for iPad, `source/raw_ipad/` etc.)

#### Where made-up names and text come from
For people's names and text such as messages and posts shown on screen, look in this order and use the first found. This applies both when drawing on path 1 and when the user brings up screens on path 3.

1. **The project's rules**: if `CLAUDE.md` or a document on rights or wording sets rules for example names or text, follow them
2. **Names and text the app already shows publicly**: landing page or website, current App Store screenshots, sample data shipped in the app (onboarding, demo content, etc.)
3. **If neither exists, common first names only.** Avoid surnames and combinations that suggest celebrities or characters from well-known works. Text should be natural use of the app and belong to no one

- **Do not reuse names or text from the repository's test data as is.** They were not chosen to be published (they may be people close to the developer or in-jokes)
- The app's actual content (prompts, items, etc.) is taken from what the app really contains (do not invent it)
- Where each name and text came from goes in the list shown before framing (path 1, item 5; for images from paths 2 and 3, report it in item 3 of "Check the collected images")

#### Path 1: Draw from code (first choice)
How to draw is in a guide per kind of app. There are two now. For kinds not in the table, use path 2 or 3.

| Kind of app | How to tell | Guide |
|---|---|---|
| Flutter | The repository has a `pubspec.yaml` containing `flutter:` | `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/flutter-capture.md` |
| SwiftUI | No `pubspec.yaml`; there is an `.xcodeproj`, and the Swift code has `import SwiftUI` and an `App` marked `@main` | `${CLAUDE_PLUGIN_ROOT}/skills/screenshots/references/swiftui-capture.md` |

1. Read the guide with Read. It holds only a skeleton and the pitfalls every app hits. It is not a finished tool
2. Read the code of the screens to show. Find where each screen reads its data, what the app layers on at its outermost level, and how long entry animations run, and adapt the skeleton to the app. Also check that the chosen captions agree with the code you read (step 1, "what to show")
3. Draw with made-up data and save the images. After the first screen, open it with Read and check it before doing the rest
4. **Screens that cannot be drawn go to path 2 or 3.** Do not keep at a screen that still fails after a few fixes. Tell the user which screen takes which path
5. **Show the user a list of differences from the real device** (always; if there are none, say so). E.g. ads are missing, a button label differs, the map is empty. **List the names and text shown too, each with its source** (1–3 in "Where made-up names and text come from" above), whatever the source, so the user can stop it here. When drawing is done, before framing and exporting (step 5), show the list in prose, then have the user decide with the question tool: use as is, switch that screen to another path, or change names or text
6. Do not leave code written for drawing (tests etc.) in the repository. Delete it at the end and confirm with `git status`

If another tool that turns screens into images is at hand, it may be used; this skill does not depend on one. When the app has its own capture tool, check how long it waits for animations to finish (look at the captured images side by side). Even when real screens were captured, show the names shown and their sources in a list before framing (same as item 5 above).

#### Path 2: Use the user's images
1. Receive the images and put them in `source/raw/`. Do not modify the originals
2. Go on to "Check the collected images" below. For images that do not fit, ask for retakes or move just that screen to path 1 or 3

#### Path 3: Take them together in the Simulator
Keep the split: **the user brings up the screens; Claude overrides the status bar and takes the screenshots.**

- For apps whose content comes from server data, ask the user before shooting whether to prepare development data to get the content wanted on screen
- For apps that need several devices (e.g. multiplayer), decide first how many rounds to play per role (which role's screens are taken in which round) and share it with the user

1. Ask the user to launch the app in the largest Simulator (iPhone: the 6.9-inch Pro Max; iPad Pro 13-inch if iPad is required), set up so no debug banner shows (a release-like build, or a setting that hides the banner)
   - After launch, check that no forced-update or announcement screen is showing. If one is, have the user dismiss it or set things up so it does not appear
   - **Flutter apps run only as debug builds in the Simulator** (asking for "a release-like build" does not work). For the shoot only, have the user add `debugShowCheckedModeBanner: false` to `MaterialApp` and temporarily set any flavor banner (shown via `kDebugMode`) to off. Do not commit these edits; revert them after shooting
2. Claude finds the booted Simulator and sets the status bar
   ```sh
   xcrun simctl list devices booted
   xcrun simctl status_bar <UDID> override --time 9:41 --dataNetwork wifi --wifiMode active --wifiBars 3 \
     --cellularMode active --cellularBars 4 --batteryState discharging --batteryLevel 100
   ```
   `--batteryState charged` shows the green charging icon; `discharging` shows the normal full battery. On iPad, today's date appears next to the time (in the Simulator's language setting)
3. Ask the user to bring up a screen to show (with made-up names and text) and to say when it is ready
4. Claude takes it: `xcrun simctl io <UDID> screenshot <working folder>/source/raw/<name>.png`. Open the image with Read, check it is the intended screen with no banner or placeholder text, show it to the user and move to the next screen. Repeat 3 and 4 for each screen
   - For a screen that shows only for a moment (an animation, etc.), have the user stop just before it; on their cue, Claude takes many shots in a row. Pick one afterwards
5. If dark mode screens are needed too, Claude switches with `xcrun simctl ui <UDID> appearance dark` (back to `light` when done)
6. When done, restore the status bar: `xcrun simctl status_bar <UDID> clear`

Without Xcode, or if the app cannot run in the Simulator, have the user take them on a device and go back to path 2.

#### Check the collected images (every path)
1. **Check size, aspect ratio and transparency with the script.** Pass the sizes to make with `--sizes` (the same keys as `sizes` in the config)
   ```sh
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_screenshots.py" source/raw --sizes 6.9 6.3
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_screenshots.py" source/raw_ipad --sizes ipad13
   ```
   For each image it says which device screen it matches, and for each size whether it can be used and what does not fit. The exit code is 1 if anything does not fit
2. **Open each image with Read and look at it** (the script does not check this). Look for:
   - **An already exported store image with a frame and caption.** It has the same size as a raw screenshot, so the script passes it as an exact fit. If a device frame, background or caption shows, it is not a raw screenshot; do not use it
   - Status bar: the time, and full cellular, Wi-Fi and battery; no green charging icon or yellow Low Power Mode
   - A DEBUG banner or flavor ribbon in the top corner, placeholder text, real people's names, notifications
   - Names and text shown (would they be fine in the store, judged against "Where made-up names and text come from" above)
3. **Tell the user what is missing or does not fit before framing.** Say specifically what does not fit and how to fix it. Tell it in prose, then have the user choose what to do (retake, redraw, use as is, etc.) with the question tool. For example:
   - "These 2 are 16:9 images (iPhone with a Home button); in the 6.9-inch frame 18% is cut off on the sides. Images taken on a 6.9-inch screen are needed."
   - "This image is only 33% of a 6.9-inch screen and will look rough when enlarged."
   - "The app runs on iPad, so separate images taken on an iPad 13-inch screen are needed."
   - "In the 3rd one the battery is red and the time differs from the others. Retake it, or take it together in the Simulator."
   - "The 2nd one is charging (green battery with a bolt). Retake with the cable unplugged and a full battery, or take it together in the Simulator."
   - "This is a transparent image with rounded corners cut out; the image before cutting is needed."
   - "These 12 are already exported images with frames and captions. The screen images before framing are needed. If there are none, I can draw them or we can take them together."
4. Images the check passes go on to step 3 as they are. A smaller size (e.g. 6.1-inch used for 6.9-inch) may be used if the check says it can. In the framed image the device is drawn scaled down, so a small difference does not look rough
5. Do not silently use an image that cannot be fixed. If it cannot be retaken, tell the user how it will look (cut off, rough, inconsistent status bar) and let them decide whether to use it

### 3. Get the bezels (not bundled)
Apple's license does not allow redistributing bezels, so this plugin does not include them. Keep them in this Mac's shared folder `~/Library/Application Support/app-store-assets/bezels/` and reuse them (the path has a space; quote it in the shell).

- The folder can be changed with the environment variable `APP_STORE_ASSETS_HOME`

1. `${CLAUDE_PLUGIN_ROOT}/scripts/fetch_bezels.sh --list` shows what is in the folder
2. If there are none, or they are **not the latest generation of devices**, check the DMG name in Apple Design Resources (Product Bezels at https://developer.apple.com/design/resources/) and download: `${CLAUDE_PLUGIN_ROOT}/scripts/fetch_bezels.sh <DMG name> --accept-license` (e.g. `Bezel-iPhone-18`, `"Bezel-iPad-Pro-(M5)"`)
   - `--accept-license` means agreeing to the "Apple Design Resources License". **The one who agrees is the user**, so confirm with the user before running it with that flag. If it was run without confirming, always tell the user
   - The license covers "creating mockups of apps that run on Apple's operating systems and showing them as images". Do not put bezels in a repository or anything distributed
3. In the config's `bezels`, write **just the file name** and the one in the folder is used (no need to copy it into the working folder)
   - iPhone 6.9-inch is the Pro Max, 6.3-inch the Pro, iPad 13-inch the iPad Pro 13" `… - Portrait.png`
   - On a dark background, a light color such as Silver stands out

### 4. Write the config
Copy `${CLAUDE_PLUGIN_ROOT}/examples/config.example.json` to `source/config.json`. Paths are relative to the config or absolute. If a `config.json` from the `creative-assets` skill already exists, do not make a new one: add `sizes`, `bezels` and `slides` to it (do not remove `creatives`).

- `lang` (top level, optional): the headline language as a tag (`en`, `ja`, `zh-Hans`, `zh-Hant`, `zh-HK`, `ko`, etc.). Without it, it is guessed from the headlines: kana → `ja`, Hangul → `ko`, Chinese characters without kana → `zh-Hans`, anything else → `en`. **Always set it for Chinese apps** (Simplified or Traditional cannot be told from the characters). Also set it for Japanese headlines with no kana at all (only kanji and Latin letters); they would be rendered as Simplified Chinese. It sets the default font and line-break rules
- `slides`: about 5–7 (10 at most). **Search results show the first 3**
- `name`: becomes the output file name. **Do not number it** (the order number `01_` is prefixed automatically; `"name": "01_core"` becomes `01_01_core.png`)
- `title`: up to 2 lines (`\n` breaks the line, `**emphasis**` uses the accent color). `subtitle`: 1 line. The caption says in a few words what is happening in that screenshot
- Keep terms consistent (do not call the same thing "reply" in one place and "response" in another). Match the words used in the app and the store description
- No prices, discounts, URLs, copyright symbols, awards or names of other platforms in the text
- Fonts, colors and background glows (`style.fonts` / `colors` / `glows`) match the app. Without `style.fonts`, the default font depends on `lang` (Japanese: Hiragino Sans; English and other Latin: the system font, SF; Chinese: PingFang SC / TC / HK; Korean: Apple SD Gothic Neo). `style.fonts.fallback` overrides it for every language
- `sizes`: for iPhone `["6.9", "6.3"]`. If iPad is required, add `"ipad13"` and swap in the iPad screenshot with the slide's `by_size` (e.g. `"by_size": {"ipad13": {"screenshot": "raw_ipad/word.png"}}`)
- To change the look of one slide: give that slide `style` (`colors`, `glows`; overrides the global style), `background_html` (an HTML fragment laid behind the caption and device; `{{BASE}}` can be used, and it has no trailing `/`, so write `{{BASE}}/art/bg.png`) or `extra_css`. The slide's `name` is added to `<body>` as a class, so positions can be changed with `.<name> .caption { … }`
- A slide without a device: write `html` (an HTML file for the whole page) instead of `screenshot`. Inside, `{{W}}`, `{{H}}`, `{{BASE}}`, `{{LANG}}`, `{{FONT_BOLD}}` and `{{FONT_REGULAR}}` can be used. Write sizes as ratios like `calc(var(--w) / 100)` so it looks the same at every size (iPad has a different aspect ratio, so a tighter layout may be needed for it)

### 5. Export and check
```sh
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/render.py" config.json --only slides --size 6.9   # try one size
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/render.py" config.json --only slides              # all sizes
```
- `--only slides` exports only screenshots. Without it, `creatives` (header and search result) in `config.json` are exported too
- About a minute for 10 slides (a bezel used for the first time adds over ten seconds each to compute the screen opening). With many sizes or slides, run it in the background and wait. While refining the wording, use `--size 6.9`
- If a caption runs into the device on some slide (too long, so the overflowing lines hide behind the device), `render.py` prints `Note: the headline of screenshots_6.9inch/04_long.png runs into the device (title). …`. The export does not stop. English captions hit this even at ordinary lengths. **When this note appears, shorten the text or move the `\n` line break, and export again.** If handing it over without fixing, tell the user which slide
- A single word longer than a line (in languages that separate words with spaces) makes that headline smaller so the word fits on one line (down to 60%); if it still does not fit, the word breaks in the middle. Both print a `Note:` naming the slide. Use a shorter word, so the headline keeps the same size as the other slides
- With a config mistake (an unknown `sizes` key, a missing `bezels` entry, a `--size` not in `sizes`) or a file named in the config that does not exist (fonts, `screenshot`, `html`, `background_html`, `extra_css`), it stops before exporting with `Fix the config: <path>` and a list of the keys and paths (`Files named in the config were not found:` … `(looked at: <absolute path>)`). Fix as it says. An invalid `lang` stops it the same way
- Check the `_preview_*.png` (scaled-down images side by side): caption line breaks, consistent device positions, stray placeholder text, and **whether each slide says something different when lined up**
- Exported images are RGB (no transparency) and their sizes are checked

### 6. Hand over to the user
- Output location, count and sizes, and where they go in App Store Connect (the 6.9-inch and 6.3-inch iPhone slots and the 13-inch iPad slot)
- **What publishing depends on**: if the screenshots show features or data not yet in production (new content, etc.), say clearly "do not publish until that is in production"
- About the raw screenshots: images used despite a warning from the checks (slightly cut off, rough, inconsistent status bar), and the list of differences from the real device for screens drawn from code (missing ads, etc.; the list shown in step 2, path 1)
- Any license agreed on the user's behalf, temporary files deleted, Simulator settings restored
- If header and search result images are also needed, mention in a line that the `creative-assets` skill makes them

## Planning the set

- **Separate "images that stay" from "images for this release".** Put a new-feature announcement on its own slide at the front, and replace only that one each release. Keep version-specific talk ("New!" etc.) out of the rest so they can be reused next release
- **The first 3 must tell what the app is** (only these show in search results). Even with an announcement slide at the front, make the 2nd and 3rd the core experience
- **The announcement slide may look different from the rest.** Invert the background, drop the device frame and show part of the UI large, etc. But Apple wants "the app in use", so **the star is the app's UI** (real buttons, cards, parts of the screen). Redrawn UI art must not contradict the real screen; tell the user that App Review may flag it
- **When showing part of the screen enlarged, put the enlarged part outside the device** (in the margin beside or below it, or on a slide without a device). Overlapping the device (bezel) so it sticks out hides part of the bezel, which breaks the Apple Design Resources terms. If the user still wants it to overlap, tell them it breaks the terms and let them decide
- **Show counts and amounts with pictures, not words.** Do not just write "270+ items"; show the real things (cards, items, photos) tiled across the background so the amount is visible. Tiles can be as small as barely readable
  - **Proof figures are different.** A rank, download count, award or rating may be stated in large numerals or as a badge, as 19% of surveyed first slides do ("The first slide does one of four jobs" below). **Use only a figure that is true and whose source the user can show** (the chart, App Store Connect analytics, the award's page). Never invent, round up or estimate one; if there is no source, leave the figure out
- **When showing several things side by side, make them distinct by color and icon.** In one color they look like "only one thing". Give each newly added thing its own color and make the existing ones neutral, so "what was added" is visible. Carry that color coding through captions, UI and notes
- **One message per slide.** One caption, one point, matching what happens in the screenshot. A smaller one-line subtitle may support that same point (a title with a subtitle appears on 33% of surveyed listings: 42% in Japan, 25% in the US), but do not use it for a second selling point
- **When unsure about the composition, propose 2–3 options before making them** (with the question tool, as in "When the user has to choose" above; the content in the preview). Faster than reworking finished slides

### What popular apps do
Defaults to start a proposal from. Source: the first 5 iPhone screenshots of the top 30 free apps in Japan and the US in 11 categories (games overall, casual and puzzle games, entertainment, photo & video, health & fitness, productivity, lifestyle, shopping, education, finance), 660 listings, collected 2026-12-16. Only what this plugin can make is listed here.

- **Count: 6–8.** About 60% of the listings use 6–8 slides (median 7; games 6). Fewer than 5 is rare (under 10%)
- **Games and apps are built differently.** Games mostly show gameplay full-screen with a short line in a colored band below, or no caption at all; this plugin does not make that form (it needs a frameless screen). For apps, 84% put the screen in a device and 85% put the caption above it. That is this plugin's default
- **The first slide does one of four jobs** (non-game apps): the main benefit (31%), what the app is (23%), proof such as a No.1 rank, download count, award or rating (19%), or the brand (16%). Proof leads more often in education (35%), health & fitness (30%), lifestyle (25%) and finance (22%); productivity and photo & video lead with the benefit or what the app is. Propose proof only when the user has a real, citable figure
- **A first slide without a device is common.** 43% of non-game apps make one slide (almost always the first) of art, a photo, the logo or a large claim, then switch to devices. Use a slide without a device (`html`) for it
- **One brand color throughout, or one color per slide.** 56% of non-game apps use a solid background, 21% a gradient. A photo or illustrated background is the minority
- **Caption length differs by country.** Japanese listings more often pair a title with a smaller subtitle (42% vs 25% in the US); US captions are more often one short line (53% vs 34%). Write captions in the store language's convention, still with one point per slide
- **Time-limited announcements lead the set in about 5% of listings** (campaigns, renewals, seasonal sales), mostly in shopping (22%). This matches keeping the announcement on its own replaceable first slide

## Rules (Apple's marketing guidelines)
- Do not tilt, rotate, add shadows or reflections to, crop, or cover any part of the bezel (no overlapping devices, no enlarged UI parts on top of it)
- Captions and art go outside the device, never on top of it
- Use the bezel of the latest generation of the device, in the colors provided
- Screenshots show the app actually in use

## Troubleshooting
- Another frame or caption shows inside the frame: an exported store image is being used instead of a raw screenshot. Replace it with the screen image before framing
- The screenshot is cut off on the sides or bottom inside the frame, or looks rough: the raw screenshot is the wrong size. Check with `check_screenshots.py` (step 2, "Check the collected images")
- `Bezel not found: <name>`: it is not in the folder shown after `Looked in:`. Check names with `fetch_bezels.sh --list`, or download it (step 3)
- `The center of the bezel is not transparent`: a Landscape image or another asset was given. Use the Portrait PNG
- The caption runs to 3+ lines and hides behind the device (`render.py` prints `Note: the headline of … runs into the device`): shorten the text or move the `\n` line break (the template's height is fixed for a 2-line title + 1-line subtitle; the device size does not change)
- Elements overlap on iPad: the template makes captions smaller on wide screens, but a slide without a device (`html`) needs its own iPad layout
- Text renders in an unexpected font or with the wrong glyph forms (e.g. Japanese drawn as Chinese): check `lang` (step 4). With nothing in `style.fonts`, the default font for that language is used. If a path written there has no file, it stops before exporting
- `Note: the headlines use Chinese characters without kana, so they are rendered as Simplified Chinese`: set `lang` (`zh-Hans`, `zh-Hant` or `ja`)
- Images in `background_html` or `extra_css` do not show: `{{BASE}}` has no trailing `/`. Write `{{BASE}}/art/bg.png`
- `Chrome not found`: add `"chrome": "<path to the executable>"` to the config
- `Chrome failed with exit code …` (followed by Chrome's stderr): `render.py` has already tried that page twice. On an Apple silicon Mac, an x86_64 Python (such as Anaconda's) starts Chrome under Rosetta (the stderr mentions `Rosetta`), where it tends to fail while the Mac is busy: render again when it is less busy, or tell the user that a Python for Apple silicon avoids this (do not switch Python without asking; see the next item)
- A script stops because of the Python environment (`Pillow (the Python imaging library) is not installed for this Python.` or `… is installed for this Python but cannot be loaded:`): tell the user what the message says, including the way to fix it that it gives (a pip command for the same Python that ran the script, `brew install pillow` or a virtual environment when pip cannot install into that Python, or starting it again as the same CPU type when Pillow was built for another one), and ask what to do. **Without asking, do not switch to another Python, do not make a virtual environment, and do not install packages.** Run a command from the message only after the user says yes. Do not add `--break-system-packages`
