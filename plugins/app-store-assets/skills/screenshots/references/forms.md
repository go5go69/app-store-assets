Open this at the start of step 3 of SKILL.md (choosing how to present the screens), and in step 5 when a slide is frameless (`span`, `depth`, `callout`, `lean`).

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 3: how to present the screens, frameless keys and UI callout

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Choose how to present the screens (step 3)
Ask this now, once the raw screenshots are in and before getting bezels (step 4), even if the user did not bring it up. **Show what each form looks like with the user's own screen first, then ask.** Do not open with "bezel or no bezel": without seeing the frameless forms, the familiar bezel gets picked.

1. **Render the comparison.** Write the config as in step 5, with `sizes`, `style` (as background, the one you will recommend in 4) and `slides` (screenshots and captions as planned in step 1) but without `layout` (bezels are not needed for this), and run:
   ```sh
   python3 "<scripts>/render.py" config.json --compare
   ```
   It takes the first slide that shows a screen and renders it in every form, numbered side by side, into `_compare_layouts_6.9inch.png` in the output folder (the first size in `sizes`, or the one given with `--size`). No store images are written. If the bezel for that size is not at hand yet, the official bezel is left out and a line on top of the image says what it looks like (the screen upright and whole in Apple's iPhone / iPad frame, like the sample); do not fetch bezels just for the comparison
2. **Show the image**: open it with Read, tell the user its path, and say in a line what the numbers are
3. **Ask with the question tool, in two questions** (the second after the first is answered)
   - First, the family, with the official bezel among them as an equal option: **Upright** (`card`, `bleed`), **Tilted** (`tilt`, `tilt-bleed`), **In depth** (`depth`, `depth-bleed`), **Apple's official bezel**. One option per family in the comparison image. In each option's description, name its numbers in the image (e.g. "images 2 and 3"). For the official bezel, add that it is never tilted, cropped or covered, and that fetching bezels means agreeing to Apple's license (step 4)
   - Then, unless the official bezel was chosen: **Larger, running off the bottom** (`bleed`, `tilt-bleed`, `depth-bleed`: the screen is bigger; the bottom of the screen is not shown) or **The whole screen** (`card`, `tilt`, `depth`: everything on the screen is shown, smaller). Again name the image numbers
   - **Put the recommended option first, with "(Recommended)" and the reason in its description.** Recommend from the app and its screens, not a fixed default (most popular apps move the screen; "What popular apps do" in planning.md):
     - What matters is in the top half of the screens (lists, home, feeds): upright, running off the bottom (`bleed`). It shows the screen largest, and running off the edge is the most common form among popular apps
     - What matters reaches the bottom (a tab bar, a button or result at the bottom, a screen that is one picture as a whole): the whole screen (`card`), or the official bezel
     - Tilting suits 1–2 highlight slides rather than the base of the set ("Planning the set" in planning.md). Recommend the tilted family as the base only when the user wants a livelier set
     - In depth: when the user wants the set to look more three-dimensional than a flat tilt, and the screens have no small or important text along one side (that side recedes)
     - The official bezel: when the user wants the screens shown in a real iPhone / iPad
4. **Ask about the background and the per-slide additions, as two questions in one call of the question tool** (after the form is answered, as the additions depend on it: never in the same turn as the two above, and not a line tacked onto a report). With the official bezel, ask only about the background.

   **Background**: "Choosing the background" below. 2–3 options, the recommended one first, with "(Recommended)" and the reason. Each description says the color, the material (or "plain") and **where in the app it comes from** (e.g. "Cream paper with a faint grain, like the note cards on the home screen")

   **Additions** (not with the official bezel). What to offer for each kind: "Planning the set" in planning.md
   - Name the slide and what is added, from this user's screens: `callout` (e.g. "Slide 3: enlarge the newest order row, across") and `span` (e.g. "Join slides 1 and 2 (`card`): the truck screen runs into slide 2"). Always include "No additions"
   - Additions can be combined (a `callout` and a `span`): make the question multi-select, or make an option that combines them. Stay within 2–4 options
   - **Put the recommended option first, with "(Recommended)" and the reason.** When nothing suits these screens, put "No additions" first, with the reason
   - Offer only what the chosen form allows: `callout` only on `card` / `bleed` slides; a `card` span not with `depth` / `depth-bleed` (offer `backdrop` there) and its slides take no `callout`; `backdrop` with every frameless form ("Config keys for frameless slides" below)
   - Tilted or depth highlights for 1–2 slides (when the base is `bleed`): in the same question, or in a line with it
   - **With the official bezel, do not ask about additions**: neither `callout` nor `span` works on it
   - **Before offering `callout`, go through every slide**: does its caption point at one small part of the screen (a number, a badge, one row, a button)? Offer it for those, not just for the first one found. When the form rules it out on such a slide, say so in a line
   - **When the form changes later** (the user asks for upright instead of tilted, frameless instead of the bezel, or another form on some slides; also after exporting), check what the new form newly allows: `callout` on slides that are now `card` / `bleed`, `span` on slides that are now frameless. If something suits, offer it **once more, one time**, with the question tool, before exporting again: go through every slide again, name the slide and the part, and include "No additions". Do not ask again about additions the user already turned down on slides where they were possible, and do not ask about the background again
5. Write the chosen form as the top-level `layout`, the chosen background in `style` (and `background_html` for a material), and the chosen additions on their slides (step 5). Fetch bezels (step 4) only if the official bezel was chosen

## Choosing the background
Look before choosing: read the code of the app's surfaces (a table, paper, cloth, wallpaper, a photo; theme colors, background images, `CustomPainter` / `Canvas` drawing) and look at the ground color of the raw screenshots.

- **One color and one material for the whole set.** Do not give each slide its own color or gradient. Change the color between slides only when it carries a meaning (e.g. one color per mode, as in the app) or the user asked for it
- Options come from the app: its surface or material, its brand color, a darker or lighter tone of the screens' ground color. Do not offer colors the app does not have
- Offer a material (grain, weave, wood) **only when the app has that material**. A flat, plain app gets a plain color, or a gradient within that one color
- The screens must stand out from the background (a cream screen on the same cream gets lost: go a few steps darker or use the brand color), and the headline must read easily on it
- If the user already said what background they want, use it and do not ask. When a previous release's config was carried over, its background is the first option
- How to make a material: "A background with a material" in config.md (step 5)

## The forms
The forms:
- `bezel`: Apple's official bezel, upright and whole
- `card`: the whole screen as an upright card
- `bleed`: a larger card, the bottom runs off the image
- `tilt`: the whole card, tilted
- `tilt-bleed`: tilted and larger, the bottom and one side run off the image: the left side when it leans right (default), the right side when it leans left. Use it on screens with nothing important along that side; if there is, lean it the other way (`lean`) or use `bleed`
- `depth-bleed`: the card turned to one side in perspective (25°), as wide as a `bleed` card, the bottom runs off the image. The side it faces recedes and gets smaller: the right side when it faces right (`lean`, default), the left side when it faces left. Both upper corners stay in view. For a set that should look more three-dimensional than a flat tilt
- `depth`: the same turn, the whole card (a little smaller than `card`, as the near side is taller)
- Depth shows only the flat screen: no thickness, sides, edge, buttons or reflections are drawn, and the angle is fixed at 25° so it reads as a card, not as a device lying at an angle (Apple does not allow drawings or 3D renderings that imitate its hardware). Text on the far side gets smaller; face the card so the side with the small or important text is near (lean the other way), or use `bleed`

- The official bezel is never tilted, cropped or covered (Rules in SKILL.md). Tilting and cropping are only for frameless slides. If the user asks for a tilted or cropped device, offer `tilt` / `tilt-bleed` instead and say why
- On upright frameless slides (`card`, `bleed`), one part of the screen can also be enlarged and laid over the card (`callout`, "UI callout" below). It is an addition to a slide, not a form of its own

## Config keys for frameless slides (step 5)
- `layout` and `lean` for every form: config.md (step 5)
- `span` (per slide, frameless only): joins the slide to the next one, so they read as one picture when the App Store shows them side by side. Each slide is still exported as its own PNG at the required size. Write it on the first slide of the pair. The look is fixed and takes no numbers
  - `card`: **always two screenshots**: both slides keep their own `screenshot` and `title` (the config check stops otherwise). One card (A) is held in its slide, tilted 12° away from the other slide, and runs about 0.3 of a slide across the seam; the other slide's card (B) is smaller (0.7 of the slide's width), tilted 12° the other way and whole, in that slide's upper part, away from A. The two overlap at B's lower corner, A in front. Both headlines stay on top. On iPad, which is wider and shorter, A runs less far, the two barely overlap, and B's bottom may run off a little
  - `span_anchor` (with `card`): which slide holds A. `first` (default): A is the first slide's screenshot and runs into the second; `second`: the other way round (A is the second slide's screenshot and runs into the first). `lean` is not used on a `card` span
  - `backdrop`: only the background (`style` colors and `glows` of this slide, spread over the slides it joins) runs on into the next slide; each slide keeps its own card. Write it on several slides in a row to join 3 or more. It works with every frameless form
  - **Pick B so that nothing important is on the side A covers** (its lower left with `first`, its lower right with `second`); if it is, switch `span_anchor`. Each slide's caption talks about its own screen. After exporting, place the two slides side by side and check that B's title and what its caption talks about are not hidden
  - A slide takes part in only one `card` span. Both slides must be frameless; the official bezel is never cut at a seam. `card` uses `card`, `bleed`, `tilt` or `tilt-bleed` slides, not `depth` / `depth-bleed` (use `backdrop` with those), and its slides take no `callout` (the config check stops and says what to change)
  - The slides are joined edge to edge. The App Store leaves a small gap between screenshots; the picture still reads as one, so nothing is added for it
- `depth` / `depth-bleed` (frameless, step 3): `lean` also works on these: `right` (default) turns the card so its right side recedes, `left` the left side. The angle (25°) and the perspective are fixed and take no numbers
- `callout` (per slide, at most one; only on `card` and `bleed` slides): enlarges one part of that slide's own screenshot and lays it over the card. `"callout": {"crop": [x, y, width, height], "place": "across"}`. `crop` is the part in the raw screenshot's pixels; `place` is `across` (a row or card at least 60% of the screen's width: made wider than the card, running past both sides), `left` or `right` (a part at most 40% of the screen's width, such as a button, number or label: enlarged 1.5x, running a little past that side of the card). The part stays at its own height. The look is fixed and takes no numbers. On an official-bezel or tilted slide it stops with how to fix it. How to choose and prepare it: "UI callout" below

## UI callout
Enlarges one part of the screen (a row, a card, a button, a number) and lays it over the card, to point at the one feature the slide is about. Many popular apps do this ("What popular apps do" in planning.md). Only on upright frameless slides (`card`, `bleed`); the official bezel is never covered, and a tilted card would push the part off the image.

- **When to use**: on the 1–2 slides whose caption is about one thing that is a small part of the screen (a new kind of row, a total, a button). Not on every slide, and not when the whole screen is the point
- **Which part**: the thing the caption talks about, as it actually is on that screen. `across` for a row or card that spans the screen; `left` / `right` for a small part, on the side where it is (or the side with less to hide)
- **The part is the real screen.** It is cut from the slide's own screenshot, so nothing made up can get in. Do not add made-up UI, redrawn parts or badges with `extra_css` or `background_html`; if the part the user wants is not on the screen, take or draw a screen that has it (step 2)
- **Getting `crop`** (pixels of the raw screenshot, `[x, y, width, height]`):
  - From an image (any path): open the raw screenshot, find the part's edges, and measure. A small Pillow script that prints the size and checks a few rows and columns of pixels is quicker and more exact than guessing from the picture. What to take depends on `place`:
    - `across`: the part's whole background (the card's rounded edge, the row's full width), not just its text
    - `left` / `right`: the small part itself, by its own shape (the whole button, badge or label, not just its text and not the row behind it), with a small margin that is **about the same on all four sides**. Measure the part's edges and add the same number of pixels to each
  - Drawing from code (path 1): the screen's code (padding, row heights, the order of views) tells roughly where the part is; still measure it on the drawn image
  - Check the cut by saving just that crop and looking at it before exporting. For `left` / `right`, the part sits in the middle, with no empty strip of the row on one side
  - `crop` is in the pixels of that slide's raw screenshot. When a size uses another screenshot (`by_size` swapping `screenshot`, e.g. iPad), write a `callout` measured on that screenshot in the same `by_size`. A `crop` outside the other image stops the export, but one that fits inside cuts a different part; `render.py` prints a `Note:` when a size swaps the screenshot but keeps the slide's `callout`
- **Look at the exported slide for what the part covers.** It stays at its own height and is larger than the original, so it hides what is around it. It must not hide the screen's title or what the caption talks about. If it does, use the other side (`left` / `right`), a smaller part, or another slide
- **Check that the margins around the enlarged part are even**: it must not sit to one side of its box. If they are uneven, measure again and fix `crop`
- The original part stays on the screen as is, under or next to the enlarged one (it is not dimmed). If an edge of the original peeks out beside a `left` / `right` part, widen the margin by the same amount on all four sides, never on one side only
- `render.py` checks the headline against the enlarged part as well as the card

**Next:** once the form is chosen and the background (and, unless it is the official bezel, the additions) is answered: step 4 of SKILL.md (get the bezels; open `bezels.md`) only when the official bezel was chosen, otherwise step 5 (write the config; open `config.md`). If you opened this file during step 5, go back to step 5.
