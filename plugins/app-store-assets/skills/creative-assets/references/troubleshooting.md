Open this when a script stops, prints an error or a `Note:`, or the output does not look as expected.

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Troubleshooting

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Troubleshooting
- The logo is not the expected size: check `logo_size` in the config (unset = fills the safe area). A `.safe .logo` size in `content_css` may take effect instead. If the size changed after carrying over a previous config, fix it with `logo_size`
- Changing the values of the gradient that darkens around the logo does not change the export: see the `radial-gradient` notes under "Config" in config.md (the sample's `.backdrop .shade` is stronger, so the added rule has no effect)
- `Fix the config: <path>`: a file named in the config (fonts, `logo`, `icon`, `background_html`, `content_css`, `content_html`) does not exist. Fix the key and path shown (`Files named in the config were not found:` lists them with `looked at:`). An invalid `lang` stops it the same way. When a previous config was carried over, copy the assets into `source/` and rewrite the paths
- The outside art does not show: check that `/` is written after `{{BASE}}` (`{{BASE}}/art/bg.png`)
- The review image has a red box, or `render.py` prints `Note: content spills out of the safe area`: `title` is too long (it does not wrap automatically). Break it with `\n`, shorten it, or make it smaller in `content_css`
- The survey returns 0, or stops with `Could not read the ranking: … Nothing in --out was changed; try again later`: see "When it gets nothing" in survey.md
- Text renders in an unexpected font or with the wrong glyph forms: check `lang` and the paths in `style.fonts` (OTF/TTF). Without fonts, the default font for `lang` is used. `Note: the headlines use Chinese characters without kana…` means `lang` should be set
- `Note: … does not have these letters of the headlines: …`: the font in `style.fonts` lacks them, and they would come out in another typeface. Remove `style.fonts` and tell the user in a line. `could not read which letters … has`: look at the text in the image; only OTF / TTF files can be checked
- The survey shows apps from the wrong country: pass `--country`
- `Chrome not found`: add `"chrome": "<path to the executable>"` to the config
- `Chrome failed with exit code …` (followed by Chrome's stderr): `render.py` has already tried that page twice. On an Apple silicon Mac, an x86_64 Python (such as Anaconda's) starts Chrome under Rosetta (the stderr mentions `Rosetta`), where it tends to fail while the Mac is busy: render again when it is less busy, or tell the user that a Python for Apple silicon avoids this (do not switch Python without asking; see the next item)
- `Chrome did not finish rendering … within 180 seconds`: `render.py` has already tried that page twice; the Mac is probably very busy. Tell the user, and render again when it is less busy (in the background; `--only` leaves out the part not needed now). When the message says that this Python is built for Intel, tell the user that too: a Python for Apple silicon avoids the slow start (do not switch Python without asking; see the next item). Do not work around it by writing a script that starts Chrome another way
- `Chrome laid out … at WxH instead of WxH`: `render.py` has already tried that page twice and did not export it, because the bottom of the image could be missing. This Chrome is probably too old: tell the user, and ask them to update it (or put the path of a newer one in `"chrome"` in the config), then render again
- A script stops because of the Python environment (`Pillow (the Python imaging library) is not installed for this Python.` or `… is installed for this Python but cannot be loaded:`): tell the user what the message says, including the way to fix it that it gives (a pip command for the same Python that ran the script, `brew install pillow` or a virtual environment when pip cannot install into that Python, or starting it again as the same CPU type when Pillow was built for another one), and ask what to do. **Without asking, do not switch to another Python, do not make a virtual environment, and do not install packages.** Run a command from the message only after the user says yes. Do not add `--break-system-packages`

**Next:** go back to the step you were in.
