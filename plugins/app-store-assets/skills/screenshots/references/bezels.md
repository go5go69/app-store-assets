Open this at the start of step 4 of SKILL.md (getting the bezels), only when the official bezel was chosen in step 3.

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 4: get the bezels (not bundled)

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Get the bezels
Skip this step unless the official bezel was chosen in step 3 (a set where every slide is frameless needs no bezels).

Apple's license does not allow redistributing bezels, so this plugin does not include them. Keep them in this Mac's shared folder `~/Library/Application Support/app-store-assets/bezels/` and reuse them (the path has a space; quote it in the shell).

- The folder can be changed with the environment variable `APP_STORE_ASSETS_HOME`

1. `<scripts>/fetch_bezels.sh --list` shows what is in the folder
2. If there are none, or they are **not the latest generation of devices**, check the DMG name in Apple Design Resources (Product Bezels at https://developer.apple.com/design/resources/) and download: `<scripts>/fetch_bezels.sh <DMG name> --accept-license` (e.g. `Bezel-iPhone-18`, `"Bezel-iPad-Pro-(M5)"`)
   - `--accept-license` means agreeing to the "Apple Design Resources License". **The one who agrees is the user**, so confirm with the user before running it with that flag. If it was run without confirming, always tell the user
   - The license covers "creating mockups of apps that run on Apple's operating systems and showing them as images". Do not put bezels in a repository or anything distributed
3. In the config's `bezels`, write **just the file name** and the one in the folder is used (no need to copy it into the working folder)
   - iPhone 6.9-inch is the Pro Max, 6.3-inch the Pro, iPad 13-inch the iPad Pro 13" `… - Portrait.png`
   - On a dark background, a light color such as Silver stands out

**Next:** step 5 of SKILL.md (write the config); when you enter it, open `config.md`.
