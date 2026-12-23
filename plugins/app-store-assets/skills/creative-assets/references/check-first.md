Open this at the start of step 1 of SKILL.md (check and ask first), before asking the user anything.

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 1: check and ask first

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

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
- **Slots to make**: by default, the header and search result, 2 images ("Config" in config.md)
- **Current specs**: `<plugin>/references/specs.md` is what was true when it was checked (the date is in its heading). Within 30 days of that date, no need to recheck. Past that, check the official pages for changes in sizes, formats and safe areas, and tell the user what differs. Do not edit the plugin's files (specs.md, `render.py`)
- **Working folder**: defaults to `~/Desktop/<AppName>_v<version>_store/` (`source/` = assets and config, `store_assets/` = output). **Ask whether the user wants it somewhere else before** creating it. If there is a working folder from the `screenshots` skill or from a previous version, use it and carry its config over. Also look for a previous version's config in copies inside the app's repository (`design/store/`, `fastlane/`, etc.)
  - When a previous version's config was carried over, recheck the logo size in the review images after exporting. The plugin's defaults may have changed, so the logo size may differ from before (e.g. sticking out of the art behind it). If the previous size is better, fix it with `logo_size` ("Config" in config.md)
- **Copy assets into the working folder**: copy fonts, logos, art and other assets into the working folder's `source/` (e.g. `source/fonts/`) and refer to them from the config by paths relative to `source/config.json`. Do not point by absolute path at files inside the app's repository or a worktree; once the worktree is cleaned up or the repository moves, the export can no longer be redone. If a carried-over config points into a repository, copy the files and rewrite the paths

**Next:** step 2 of SKILL.md (survey popular apps in the same genre); when you enter it, open `survey.md`.
