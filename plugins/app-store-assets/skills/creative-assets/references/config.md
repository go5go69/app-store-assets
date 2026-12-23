Open this at the start of step 4 of SKILL.md (writing the config and exporting).

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 4: write the config and export

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Config
Write `creatives` in `source/config.json`. Example: `<plugin>/examples/creatives.example.json`. Paths are relative to the config or absolute.

- When there is no `config.json` yet (making only the header and search result): copy the example to `source/config.json` and also copy the samples it points to (`creative_backdrop.html` and `creative.css` in `<plugin>/examples/`) into `source/`. It exports as is at that point (the samples are made-up art; rewrite them for the app). Remove unused keys. `sizes`, `bezels` and `slides` are not needed
- When a `config.json` from the `screenshots` skill already exists: do not make a new one; add `creatives` to it. `style` (colors, fonts) is shared with the screenshots

```sh
python3 "<scripts>/render.py" config.json --only creatives
```

`--only creatives` exports only the header and search result. Without it, `slides` in `config.json` are exported as screenshots too.

- The basic approach is to make the header (`header`, 3840×1646) and search result (`search`, 3840×2560) **separately**. `universal` (5244×2950), one image for both, has the narrowest safe area; do not use it without a particular reason
- Inside the safe area:
  - `logo` (an image; transparent PNG or SVG; a wordmark, a mark with the wordmark, or a mark alone to go with `title`; not the app icon) or `title` (a phrase or the app name; `**emphasis**` uses the accent color). Normally use only one of them. The exception is a mark alone in `logo` with the app name in `title`: the mark is drawn above the name. To put the mark beside the name, use `content_html` instead (as the worked sample does)
  - The logo's size is `logo_size` (a number above 0 up to 1; default 1). The logo is fitted, keeping its aspect ratio, into a box of that fraction of the safe area's width and height (a wide logo gets that fraction of the width, a tall one of the height). Together with `title` etc., up to the remaining height. Header and search result can differ (e.g. `"header": {"logo": "logo.png", "logo_size": 0.9}`, `"search": {"logo": "logo.png", "logo_size": 0.75}`). Record the size chosen here in the config. Do not set the size in CSS
  - Small images are also enlarged to fit the box, so when drawn larger than the original, `render.py` prints `Note: the logo image (W×H) is enlarged about N.Nx and may look blurry. …` (at any `logo_size`). **Then tell the user it may look blurry.** If there is a larger image or an SVG, swap it in. If not, let the user decide whether to reduce `logo_size` or use it as is (an SVG does not blur when enlarged, so there is no warning)
  - `title` is **not wrapped automatically**. Write `\n` where it should break (e.g. `"title": "A short phrase\nin two lines"`). With text only (no `logo`, `icon` or `subtitle`), **up to 7 full-width (CJK) characters or roughly 15 lowercase Latin letters per line, 2 lines** fit in the safe area (the same for header, search result and `universal`; the size follows the slot's safe area). Longer lines stick out, so break at a natural point or shorten. A `title` together with `logo` or `subtitle` is smaller, up to 10 full-width characters or roughly 20 lowercase Latin letters per line
  - `icon` and `subtitle` appear only when written. Not shown by default. `icon` is a small image with rounded corners above the `title`; putting the app icon there gives the icon-beside-the-name layout, which only 6 of the 105 surveyed use (the icon is shown right below the header). Do not set it unless the user asks for that layout
  - For elaborate content, replace it with `content_html` (an HTML fragment)
- Art and decoration outside the safe area: `background_html` (an HTML fragment laid over the whole image, behind the safe area). Set size and position in `content_css`
- CSS goes in `content_css`. In `background_html`, `content_html` and `content_css`, `{{BASE}}` becomes the URL of the config's folder. **It has no trailing `/`**, so write the `/` yourself: `{{BASE}}/art/bg.png`, `url({{BASE}}/art/bg.png)` (`{{BASE}}art/…` does not load the image)
- Classes usable in `content_css`: `.backdrop` (the full layer holding `background_html`), `.safe` (the safe area; its content is centered both ways), `.safe .logo`, `.safe .icon`, `.safe .title` (text only also gets `.title.solo`), `.safe .subtitle`, `.hl` (text marked `**emphasis**`)
- CSS variables: `--w`, `--h` (whole image size), `--safe-x`, `--safe-y`, `--safe-w`, `--safe-h` (safe area position and size), `--scale` (scale of default sizes; 1 for the header), `--text`, `--subtext`, `--accent` (colors from `style.colors`)
- **Write sizes in fragments as fractions of `--w`** (`width: calc(var(--w) * 0.1)` etc.). Header and search result have the same width, so the same fragment comes out the same size. Fractions of `--h` come out too large in the taller search result. Positions may be in `%`
- Minimal samples: `<plugin>/examples/creative_backdrop.html` (art scattered outside and a layer that darkens the center) and `creative.css` (its CSS, with a list of usable classes and variables)
- To find positions, e.g. to highlight (brighten) part of tiled art, `background_html` may contain a `<script>`. Read sizes and the safe area from the CSS variables `--w`, `--h`, `--safe-x`, `--safe-y`, `--safe-w`, `--safe-h` so the same fragment works for header and search result. `getBoundingClientRect()` of a rotated element is its bounding box, so it measures larger than the element
  - `background_html` comes before `.safe`, so its `<script>` runs before the content of `.safe` (logo, title) exists. To measure elements, wrap it in `document.addEventListener("DOMContentLoaded", () => { … })`. If image sizes (`naturalWidth`) are needed, use `window.addEventListener("load", …)`
- When the art continues behind the logo, darken just the area around the logo with a `radial-gradient`. The search result shows small in a list, so make it stronger than in the header. For art that does not suit gradients (flat poster style, etc.), a flat circle or band behind the logo may be used instead of darkening
  - The ellipse size can be written as fractions of the safe area, like `.backdrop .shade` in the sample `creative.css`: `radial-gradient(ellipse calc(var(--safe-w) * 0.7) calc(var(--safe-h) * 0.75) at 50% 50%, …)`. The two values are the horizontal and vertical **radii**
  - When using a copy of the sample, **edit the sample's `.backdrop .shade` rule.** Adding a separate `.shade { … }` rule after it loses to the sample's (higher specificity), and changing values does not change the export. If something seems to have no effect, look for a stronger rule that still applies to the same element
- **If the logo has semi-transparent parts (a translucent frame, shadow, glass-like surface), put no art behind the logo.** Even darkened, the art behind (text especially) shows through and can be read. Keep the area where the logo is drawn clear and place the art outside it. The `.safe .logo` element is `logo_size` times the safe area's width and height, and the image is fitted inside it keeping its aspect ratio (`getBoundingClientRect()` returns the element's size, not the image's), so compute where it is drawn from the image's original aspect ratio and the safe area size
- `lang` (top level, optional): the language of the text, as a tag (`en`, `ja`, `zh-Hans`, `zh-Hant`, `ko`, etc.); shared with the screenshots. Without it, it is guessed from the text (kana → `ja`, Hangul → `ko`, Chinese characters without kana → `zh-Hans`, otherwise `en`). **Always set it for Chinese apps** (Simplified or Traditional cannot be told from the characters), and for Japanese text with no kana (only kanji and Latin letters), which would otherwise be rendered as Simplified Chinese
- Colors and fonts: `style.colors` (`background`, `text`, `subtext`, `accent`) and `style.fonts` (`bold`, `regular`). Background glows are `style.glows`, and can be replaced per slot with `glows`
- **`style.fonts` is the app's own font by default**, copied into `source/fonts/` ("Font for text in the image" in step 1; check-first.md). When `render.py` prints `Note: … does not have these letters of the headlines`, remove `style.fonts` and tell the user in a line
- **Without font files (OTF/TTF), do not write `style.fonts`** (remove any dummy paths left from the example). Without it, text is drawn in bold in the default font for `lang` (Japanese: Hiragino Sans; English and other Latin: the system font, SF; Chinese: PingFang SC / TC / HK; Korean: Apple SD Gothic Neo). `style.fonts.fallback` overrides it for every language
- For text that must not wrap, such as speech bubbles, use `white-space: nowrap` and break lines with `<br>`
- No prices, discounts, URLs, copyright symbols, awards or names of other platforms. Content must suit a 4+ rating

## Files of the plugin
- Survey: `<scripts>/fetch_headers.py` (collects headers of popular apps in the same genre)
- Export: `<scripts>/render.py <config.json> --only creatives` (renders with headless Chrome, writes PNGs without transparency and checks their sizes)
- Layout: `<plugin>/templates/creative.html`
- Spec summary: `<plugin>/references/specs.md` (sizes, safe area values, sources; with the date checked)
- Example config: `<plugin>/examples/creatives.example.json`. Samples of outer art and CSS: `<plugin>/examples/creative_backdrop.html` and `creative.css`
- A worked sample (based on Apple's Food Truck sample code): `<plugin>/examples/sample/` (source and how to try it in its `NOTICE.md`)

**Next:** after the checks of step 4, step 5 of SKILL.md (hand over and upload); it has no file here, so follow step 5 in SKILL.md.
