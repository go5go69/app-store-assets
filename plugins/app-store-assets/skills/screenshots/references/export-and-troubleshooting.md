Open this at the start of step 6 of SKILL.md (exporting and checking), and whenever a script stops, prints an error or a `Note:`, or the output does not look as expected.

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 6: export and check; troubleshooting

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Export and check (step 6)
```sh
python3 "<scripts>/render.py" config.json --only slides --size 6.9   # try one size
python3 "<scripts>/render.py" config.json --only slides              # all sizes
```
- `--only slides` exports only screenshots. Without it, `creatives` (header and search result) in `config.json` are exported too
- About a minute for 10 slides (a bezel used for the first time adds over ten seconds each to compute the screen opening). With many sizes or slides, run it in the background and wait. While refining the wording, use `--size 6.9`
- If a caption runs into the device on some slide (too long, so the overflowing lines hide behind the device), `render.py` prints `Note: the headline of screenshots_6.9inch/04_long.png runs into the device (title). …`. The export does not stop. English captions hit this even at ordinary lengths. **When this note appears, shorten the text or move the `\n` line break, and export again.** If handing it over without fixing, tell the user which slide
- A single word longer than a line (in languages that separate words with spaces) makes that headline smaller so the word fits on one line (down to 60%); if it still does not fit, the word breaks in the middle. Both print a `Note:` naming the slide. Use a shorter word, so the headline keeps the same size as the other slides
- With a config mistake (an unknown `sizes` key, a missing `bezels` entry, a `--size` not in `sizes`) or a file named in the config that does not exist (fonts, `screenshot`, `html`, `background_html`, `extra_css`), it stops before exporting with `Fix the config: <path>` and a list of the keys and paths (`Files named in the config were not found:` … `(looked at: <absolute path>)`). Fix as it says. An invalid `lang` stops it the same way
- Check the `_preview_*.png` (scaled-down images side by side): caption line breaks, consistent device positions, stray placeholder text, and **whether each slide says something different when lined up**
- If the user wants the device frame off, swap each layout for its frameless twin ("Taking the device frame off" in forms.md; step 3 of SKILL.md) and export again. If the user asks for another form after seeing the slides (e.g. upright instead of tilted), offer the additions it newly allows once more before exporting again (step 3 of SKILL.md)
- With several devices, look at every `_preview_` image, iPad too, and show the user one per device when handing over (step 7 of SKILL.md)
- Exported images are RGB (no transparency) and their sizes are checked

## Troubleshooting
- Another frame or caption shows inside the frame: an exported store image is being used instead of a raw screenshot. Replace it with the screen image before framing
- The screenshot is cut off on the sides or bottom inside the frame, or looks rough: the raw screenshot is the wrong size. Check with `check_screenshots.py` (step 2, "Check the collected images")
- `Bezel not found: <name>`: it is not in the folder shown after `Looked in:`. Check names with `fetch_bezels.sh --list`, or download it (step 4)
- `The center of the bezel is not transparent`: a Landscape image or another asset was given. Use the Portrait PNG
- The caption runs to 3+ lines and hides behind the device or the frameless card (`render.py` prints `Note: the headline of … runs into the device`; a tilted card is compared by its real corners, and a `callout` by its own corners): shorten the text or move the `\n` line break (the template's height is fixed for a 2-line title + 1-line subtitle; the device size does not change)
- Elements overlap on iPad: the template makes captions smaller on wide screens, but a slide without a device (`html`) needs its own iPad layout
- Text renders in an unexpected font or with the wrong glyph forms (e.g. Japanese drawn as Chinese): check `lang` (step 5). With nothing in `style.fonts`, the default font for that language is used. If a path written there has no file, it stops before exporting
- `Note: … does not have these letters of the headlines: …`: the font in `style.fonts` lacks them, and they would come out in another typeface. Remove `style.fonts` (the default font for the language is used for every headline) and tell the user in a line. `could not read which letters … has`: look at the headlines in the image; only OTF / TTF files can be checked
- `Note: the headlines use Chinese characters without kana, so they are rendered as Simplified Chinese`: set `lang` (`zh-Hans`, `zh-Hant` or `ja`)
- Images in `background_html` or `extra_css` do not show: `{{BASE}}` has no trailing `/`. Write `{{BASE}}/art/bg.png`
- `Chrome not found`: add `"chrome": "<path to the executable>"` to the config
- `callout works only with layout card / bleed / phone-front / phone-front-bleed: …`: the slide is in the official bezel, tilted, turned to one side or in another form. Set that slide's `layout` to `card` or `bleed` (in a 3D set, `phone-front` or `phone-front-bleed`), or remove `callout`. Other `callout` messages name the key to fix (`place`, `crop` inside the screenshot, `across` for a part at least 60% of the screen's width, `left` / `right` for one at most 40%)
- `Note: the callout of … covers the clock and status bar of the screen at …`: leave the callout out at that size. Move `callout` from the slide into the `by_size` of the other sizes, or enlarge a part further down
- `layout phone-front… faces straight ahead and has no side to lean to`: remove `lean` from that slide, or use `phone-tilt…` (leaning) or `phone` / `phone-bleed` (turned to one side)
- `Chrome failed with exit code …` (followed by Chrome's stderr): `render.py` has already tried that page twice. On an Apple silicon Mac, an x86_64 Python (such as Anaconda's) starts Chrome under Rosetta (the stderr mentions `Rosetta`), where it tends to fail while the Mac is busy: render again when it is less busy, or tell the user that a Python for Apple silicon avoids this (do not switch Python without asking; see the next item)
- `Chrome did not finish rendering … within 180 seconds`: `render.py` has already tried that page twice; the Mac is probably very busy. Tell the user, and render again when it is less busy (in the background; `--only` leaves out the part not needed now). When the message says that this Python is built for Intel, tell the user that too: a Python for Apple silicon avoids the slow start (do not switch Python without asking; see the next item). Do not work around it by writing a script that starts Chrome another way
- `Chrome laid out … at WxH instead of WxH`: `render.py` has already tried that page twice and did not export it, because the bottom of the image could be missing. This Chrome is probably too old: tell the user, and ask them to update it (or put the path of a newer one in `"chrome"` in the config), then render again
- A script stops because of the Python environment (`Pillow (the Python imaging library) is not installed for this Python.` or `… is installed for this Python but cannot be loaded:`): tell the user what the message says, including the way to fix it that it gives (a pip command for the same Python that ran the script, `brew install pillow` or a virtual environment when pip cannot install into that Python, or starting it again as the same CPU type when Pillow was built for another one), and ask what to do. **Without asking, do not switch to another Python, do not make a virtual environment, and do not install packages.** Run a command from the message only after the user says yes. Do not add `--break-system-packages`

**Next:** after the checks of step 6, step 7 of SKILL.md (hand over to the user); it has no file here, so follow step 7 in SKILL.md. If you opened this file for troubleshooting, go back to the step you were in.
