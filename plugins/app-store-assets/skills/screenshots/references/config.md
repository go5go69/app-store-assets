Open this at the start of step 5 of SKILL.md (writing the config), for every set (official bezel or frameless).

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 5: write the config

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Write the config
Copy `<plugin>/examples/config.example.json` to `source/config.json`. Paths are relative to the config or absolute. If a `config.json` from the `creative-assets` skill already exists, do not make a new one: add `sizes`, `bezels` and `slides` to it (do not remove `creatives`).

- `layout` (top level, or per slide; per size with `by_size`): how the screen is shown. `bezel` (default when absent: Apple's official bezel, upright and whole), the bundled 3D phone, a 3D tablet at `ipad13`: `phone-front` (facing straight ahead), `phone-tilt` (facing straight ahead and leaning), `phone` (floating at an angle), and `phone-front-bleed`, `phone-tilt-bleed`, `phone-bleed` (turned to one side), which are large and run off the bottom; frameless, the same forms without a device: `card`, `tilt`, `depth` (in perspective) and `bleed`, `tilt-bleed`, `depth-bleed`. Write the main form chosen in step 3 at the top level; set it on a slide only where that slide differs (e.g. the few tilted slides, or the front-facing ones of a 3D set). The look of the frameless forms (corner radius, edge, angle, how far it runs off) is fixed and takes no numbers. `lean` (per slide): `right` (default) or `left`, the direction a tilted card or `phone-tilt…` leans (on `depth…`, `phone` and `phone-bleed`, the side that recedes); not with `phone-front` / `phone-front-bleed`, which have no side. `bezels` is needed only for slides in `bezel`
- Keys for the 3D phone and frameless slides (`span`, `span_anchor`, `depth` / `depth-bleed`, `phone_color`, `callout`) are in forms.md ("Config keys for the 3D phone and frameless slides")
- `lang` (top level, optional): the headline language as a tag (`en`, `ja`, `zh-Hans`, `zh-Hant`, `zh-HK`, `ko`, etc.). Without it, it is guessed from the headlines: kana → `ja`, Hangul → `ko`, Chinese characters without kana → `zh-Hans`, anything else → `en`. **Always set it for Chinese apps** (Simplified or Traditional cannot be told from the characters). Also set it for Japanese headlines with no kana at all (only kanji and Latin letters); they would be rendered as Simplified Chinese. It sets the default font and line-break rules
- `slides`: about 5–7 (10 at most). **Search results show the first 3**
- `name`: becomes the output file name. **Do not number it** (the order number `01_` is prefixed automatically; `"name": "01_core"` becomes `01_01_core.png`)
- `title`: up to 2 lines (`\n` breaks the line, `**emphasis**` uses the accent color). `subtitle`: 1 line. The caption says in a few words what is happening in that screenshot
- Keep terms consistent (do not call the same thing "reply" in one place and "response" in another). Match the words used in the app and the store description
- No prices, discounts, URLs, copyright symbols, awards or names of other platforms in the text
- `style.fonts` (`bold`: titles, `regular`: subtitles; OTF / TTF): **the app's own font by default**, copied into `source/fonts/` ("Caption font" in step 1; check-first.md). Remove the example's dummy paths when there is no file. When `render.py` prints `Note: … does not have these letters of the headlines`, remove `style.fonts` and tell the user in a line. Without `style.fonts`, the default font depends on `lang` (Japanese: Hiragino Sans; English and other Latin: the system font, SF; Chinese: PingFang SC / TC / HK; Korean: Apple SD Gothic Neo). `style.fonts.fallback` overrides it for every language
- `style.colors` / `glows`: the background chosen in step 3, **the same on every slide** (unless the colors carry a meaning, or the user asked). `glows` are optional; keep them within the background's own color, and remove the example's
- `sizes`: for iPhone `["6.9", "6.3"]`. If iPad is required, add `"ipad13"` and swap in the iPad screenshot with the slide's `by_size` (e.g. `"by_size": {"ipad13": {"screenshot": "raw_ipad/word.png"}}`)
- To change the look of one slide: give that slide `style` (`colors`, `glows`; overrides the global style), `background_html` (an HTML fragment laid behind the caption and device; `{{BASE}}` can be used, and it has no trailing `/`, so write `{{BASE}}/art/bg.png`) or `extra_css`. The slide's `name` is added to `<body>` as a class, so positions can be changed with `.<name> .caption { … }`
- A slide without a device: write `html` (an HTML file for the whole page) instead of `screenshot`. Inside, `{{W}}`, `{{H}}`, `{{BASE}}`, `{{LANG}}`, `{{FONT_BOLD}}` and `{{FONT_REGULAR}}` can be used. Write sizes as ratios like `calc(var(--w) / 100)` so it looks the same at every size (iPad has a different aspect ratio, so a tighter layout may be needed for it)

## A background with a material
Only when the user chose one that is in the app (paper, cloth, wood, etc.; step 3).
1. Read how the app makes the surface. If it is an image in the app, copy it to `source/art/`. If it is drawn in code (`CustomPainter`, gradients, noise), write a small Pillow script that draws the same thing, with the same colors and layers, into one PNG as large as the largest size (2064×2868 covers every iPhone and iPad size). Fix the random seed, and keep the script in `source/`
2. Lay it on every slide with one shared fragment, e.g. `source/background.html`: `<img src="{{BASE}}/art/paper.png" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">`, and `"background_html": "background.html"` on each slide. Set `style.colors.background` to its average color and leave `glows` out
3. Keep it quiet: low contrast, with grain or threads of about 3–6 px (finer detail disappears when the store shows the image small). It must not compete with the headline or the screen. No dark edges or single large marks when slides are joined (`span`), as they would show at the seam
4. Look at one exported slide at full size and at the small `_preview_`: the material should be recognizable, and the headline easy to read

## The worked sample
- A worked sample (based on Apple's Food Truck sample code): `<plugin>/examples/sample/`, with `config_phone.json` (the 3D phone, and the 3D tablet at `ipad13` with iPad screens in `by_size`: slides 1-2 joined by `"span": "card"` on iPhone, a `callout` across slide 3), `config.json` (official bezel) and `config_frameless.json` (frameless); source and how to try it in its `NOTICE.md`

## Files of the plugin
- Export: `<scripts>/render.py <config.json>` (renders with headless Chrome, writes PNGs without transparency and checks their sizes); with `--compare`, one screen in the official bezel and on the 3D device side by side, to choose from (step 3); `--forms frameless` or `--forms all` with it for the other forms
- Check supplied images: `<scripts>/check_screenshots.py <image or folder>` (size, aspect ratio, transparency)
- Layout: `<plugin>/templates/slide.html`
- Get bezels: `<scripts>/fetch_bezels.sh` (downloads from Apple into this Mac's shared bezel folder)
- Spec summary: `<plugin>/references/specs.md` (with sources and the date checked)
- Example config: `<plugin>/examples/config.example.json`
- Guides for drawing screens from code: `<plugin>/skills/screenshots/references/`, one per kind of app (listed under step 2, path 1)

**Next:** step 6 of SKILL.md (export and check); when you enter it, open `export-and-troubleshooting.md`.
