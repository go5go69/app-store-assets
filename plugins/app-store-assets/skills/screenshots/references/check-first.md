Open this at the start of step 1 of SKILL.md (check and ask first), before asking the user anything.

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 1: check and ask first

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Check and ask first
Settle these before starting. Finding out later means redoing work.

- **How to get the raw screenshots**: before asking, Claude checks two things itself: whether the app's code is at hand (the current repository), and whether there is a guide for that kind of app (the table in step 2, path 1). Open the conversation according to the result
  - Both: say "I can read the code and draw the screens myself; you don't need to do anything. If you already have screenshots, I'll use those." Unless told that images exist, go with path 1
  - Either is missing: ask "Do you already have screenshots, or will we take them now?" If they exist, get their location and use path 2; if not, path 3
- **Supported devices**: an app that also runs on iPad **must also have iPad 13-inch screenshots**. If the Xcode project is at hand, check with `xcodebuild -workspace <ws> -scheme <scheme> -configuration <Release configuration> -showBuildSettings | grep TARGETED_DEVICE_FAMILY` (`1` is iPhone only; containing `2` means iPad too). Reading the pbxproj by eye leads to mistakes, so always use this command. If the project is not at hand (only images were given), ask the user
  - **When the command fails** (e.g. a freshly checked-out worktree): some kinds of app need dependencies resolved or files generated before the Xcode project opens. If the guide for that kind of app (step 2, path 1) has a "Before checking supported devices" section, read just that section and run it first, **whichever path you take** (even with the user's own images). For kinds not in the table, follow the app's README or build instructions
  - Scheme and configuration names come from `xcodebuild -project <name>.xcodeproj -list`. `-list` on the `-workspace` may fail for the same reason before that preparation
- **Current specs**: `<plugin>/references/specs.md` is what was true when it was checked (the date is in its heading). Within 30 days of that date, no need to recheck. Past that, check the official pages for changes in sizes, required classes and new slots, and tell the user what differs. Do not edit the plugin's files (specs.md, `render.py`)
- **Working folder**: defaults to `~/Desktop/<AppName>_v<version>_store/` (`source/` = assets and config, `store_assets/` = output). **Ask whether the user wants it somewhere else before** creating it. If there is a working folder from a previous version or from the `creative-assets` skill, carry its config over. Look for a previous version's config not only in working folders but also in copies inside the app's repository (`design/store/`, `fastlane/`, etc.)
- **Copy assets into the working folder**: copy fonts, logos, art and other assets into the working folder's `source/` (e.g. `source/fonts/`) and refer to them from the config by paths relative to `source/config.json`. Do not point by absolute path at files inside the app's repository or a worktree; once the worktree is cleaned up or the repository moves, the export can no longer be redone. If a carried-over config points into a repository, copy the files and rewrite the paths (bezels are different: write just the file name in the config and they are read from this Mac's shared folder; step 4)
- **What to show**: is there a new feature to announce in this release, or a screen that must be included? Propose sets of screenshots (see "Planning the set" in planning.md) and have the user choose before making them. **Propose caption wording together with the set** (`title` and `subtitle` for each; two options where unsure). Have the user choose or edit the wording before exporting
  - **What a caption claims (counts, limits, capabilities) must match the actual app.** When the code is at hand, read the code of the screens to show before proposing (limit constants, on-screen text, available actions). The store description and in-app text are also clues. Do not state as fact what you cannot confirm
  - If you notice a mismatch after proposing (e.g. while reading screen code for path 1), tell the user and fix it before exporting, even if they already chose that wording

**Next:** step 2 of SKILL.md (get the raw screenshots); when you enter it, open `raw-screenshots.md`, and the guide for the kind of app when drawing from code (`flutter-capture.md` or `swiftui-capture.md`).
