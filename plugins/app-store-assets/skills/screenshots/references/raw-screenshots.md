Open this at the start of step 2 of SKILL.md (getting the raw screenshots), before taking any path, and again when checking the collected images.

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 2: get the raw screenshots

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md; the guides in the table under path 1 are next to this file.

## Contents
- Paths and what raw screenshots must meet
- Where made-up names and text come from
- Path 1: Draw from code (first choice)
- Path 2: Use the user's images
- Path 3: Take them together in the Simulator
- Check the collected images (every path)

## Paths and what raw screenshots must meet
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

## Where made-up names and text come from
For people's names and text such as messages and posts shown on screen, look in this order and use the first found. This applies both when drawing on path 1 and when the user brings up screens on path 3.

1. **The project's rules**: if `CLAUDE.md` or a document on rights or wording sets rules for example names or text, follow them
2. **Names and text the app already shows publicly**: landing page or website, current App Store screenshots, sample data shipped in the app (onboarding, demo content, etc.)
3. **If neither exists, common first names only.** Avoid surnames and combinations that suggest celebrities or characters from well-known works. Text should be natural use of the app and belong to no one

- **Do not reuse names or text from the repository's test data as is.** They were not chosen to be published (they may be people close to the developer or in-jokes)
- The app's actual content (prompts, items, etc.) is taken from what the app really contains (do not invent it)
- Where each name and text came from goes in the list shown before framing (path 1, item 5; for images from paths 2 and 3, report it in item 3 of "Check the collected images")

## Path 1: Draw from code (first choice)
How to draw is in a guide per kind of app. There are two now. For kinds not in the table, use path 2 or 3.

| Kind of app | How to tell | Guide |
|---|---|---|
| Flutter | The repository has a `pubspec.yaml` containing `flutter:` | `flutter-capture.md` |
| SwiftUI | No `pubspec.yaml`; there is an `.xcodeproj`, and the Swift code has `import SwiftUI` and an `App` marked `@main` | `swiftui-capture.md` |

1. Read the guide with Read. It holds only a skeleton and the pitfalls every app hits. It is not a finished tool
2. Read the code of the screens to show. Find where each screen reads its data, what the app layers on at its outermost level, and how long entry animations run, and adapt the skeleton to the app. Also check that the chosen captions agree with the code you read (step 1, "what to show")
3. Draw with made-up data and save the images. After the first screen, open it with Read and check it before doing the rest
4. **Screens that cannot be drawn go to path 2 or 3.** Do not keep at a screen that still fails after a few fixes. Tell the user which screen takes which path
5. **Show the user a list of differences from the real device** (always; if there are none, say so). E.g. ads are missing, a button label differs, the map is empty. **List the names and text shown too, each with its source** (1–3 in "Where made-up names and text come from" above), whatever the source, so the user can stop it here. When drawing is done, before framing and exporting (step 6), show the list in prose, then have the user decide with the question tool: use as is, switch that screen to another path, or change names or text
6. Do not leave code written for drawing (tests etc.) in the repository. Delete it at the end and confirm with `git status`

If another tool that turns screens into images is at hand, it may be used; this skill does not depend on one. When the app has its own capture tool, check how long it waits for animations to finish (look at the captured images side by side). Even when real screens were captured, show the names shown and their sources in a list before framing (same as item 5 above).

## Path 2: Use the user's images
1. Receive the images and put them in `source/raw/`. Do not modify the originals
2. Go on to "Check the collected images" below. For images that do not fit, ask for retakes or move just that screen to path 1 or 3

## Path 3: Take them together in the Simulator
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

## Check the collected images (every path)
1. **Check size, aspect ratio and transparency with the script.** Pass the sizes to make with `--sizes` (the same keys as `sizes` in the config)
   ```sh
   python3 "<scripts>/check_screenshots.py" source/raw --sizes 6.9 6.3
   python3 "<scripts>/check_screenshots.py" source/raw_ipad --sizes ipad13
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
4. Images the check passes go on to step 3 (choosing how to present them) as they are. A smaller size (e.g. 6.1-inch used for 6.9-inch) may be used if the check says it can. In the framed image the device is drawn scaled down, so a small difference does not look rough
5. Do not silently use an image that cannot be fixed. If it cannot be retaken, tell the user how it will look (cut off, rough, inconsistent status bar) and let them decide whether to use it

**Next:** once the collected images have passed the checks, step 3 of SKILL.md (choose how to present the screens); when you enter it, open `forms.md`.
