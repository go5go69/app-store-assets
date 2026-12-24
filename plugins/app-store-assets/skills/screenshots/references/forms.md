Open this at the start of step 3 of SKILL.md (choosing how to present the screens), and in step 5 when a slide is on the 3D phone or frameless (`span`, `depth`, `callout`, `lean`, `phone_color`).

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 3: how to present the screens, 3D phone and frameless keys, and UI callout

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Choose how to present the screens (step 3)
Ask this now, once the raw screenshots are in and before getting bezels (step 4), even if the user did not bring it up. **Show what each form looks like with the user's own screen first, then ask.** The choice is between the 3D device and the official bezel; frameless is there for users who do not want a device in the picture.

**When the user already asked for no device frame** (e.g. "without a device frame", 「端末の枠なしで」), go straight to frameless: render the comparison with `--compare --forms frameless`, show it, and in 3 ask only the frameless question (3b). Do not ask "3D device or bezel", and do not recommend the 3D device or say it would look better.

1. **Render the comparison.** Write the config as in step 5, with `sizes`, `style` (as background, the one you will recommend in 4) and `slides` (screenshots and captions as planned in step 1) but without `layout` (bezels are not needed for this), and run:
   ```sh
   python3 "<scripts>/render.py" config.json --compare
   ```
   It takes the first slide that shows a screen and renders it in the official bezel and in the six forms of the 3D device, numbered side by side, into `_compare_layouts_6.9inch.png` in the output folder (the first size in `sizes`, or the one given with `--size`). No store images are written. If the bezel for that size is not at hand yet, the official bezel is left out and a line on top of the image says what it looks like (the screen upright and whole in Apple's iPhone / iPad frame, like the sample); do not fetch bezels just for the comparison. When the screenshot does not fit the 3D device, the six frameless forms are shown in its place (3c)
2. **Show the image**: open it with Read, tell the user its path, and say in a line what the numbers are
3. **Ask with the question tool, in two questions** (the second after the first is answered)
   - First, two options only, each naming its numbers in the image (e.g. "images 2 to 7"):
     - **3D phone (Recommended)**, always first: it may be tilted, turned and run off the edge, slides can be mixed or joined and a part of the UI enlarged, and no bezel has to be fetched. Say that it is a generic phone, not an iPhone, light or dark to suit the background. If the set has iPad screenshots, add that they show a generic tablet, not an iPad (for iPad only, call the option **3D tablet**)
     - **Apple's official bezel**: the screens in a real iPhone / iPad. Say that it is never tilted, cropped or covered, and that fetching bezels means agreeing to Apple's license (step 4)
   - Then, for the 3D device: **Larger, running off the bottom** (`phone-bleed`, `phone-tilt-bleed`, `phone-front-bleed`: the screen is bigger; the bottom of the screen is not shown) or **The whole screen** (`phone`, `phone-tilt`, `phone-front`: everything on the screen is shown, smaller). Again name the image numbers
     - **In the description of the first of these options, add in one phrase that the device frame can be taken off later with the form kept** (e.g. "If you would rather have no device frame, say so: the same form works without it"). Only a phrase, never an option or a question of its own ("Taking the device frame off" below)
   - **Put the recommended option first, with "(Recommended)" and the reason in its description.** Recommend from the app and its screens, not a fixed default (most popular apps move the screen; "What popular apps do" in planning.md):
     - What matters is in the top half of the screens (lists, home, feeds): larger, running off the bottom. It shows the screen largest and keeps its text readable, and running off the edge is the most common form among popular apps
     - What matters reaches the bottom (a tab bar, a button or result at the bottom, a screen that is one picture as a whole): the whole screen

   **3b. Frameless** (only when the user asked for no device frame): the same two questions, from the image of `--forms frameless`. First how the card stands: **Upright** (`card`, `bleed`), **Tilted** (`tilt`, `tilt-bleed`) or **In perspective** (`depth`, `depth-bleed`); then larger or the whole screen. Recommend upright as the base (tilting suits 1–2 highlight slides, "Planning the set" in planning.md), tilted when the user wants a livelier set, perspective when they want depth and the screens have no small or important text along one side (that side recedes)

   **3c. The 3D device does not take the screens** (landscape, an iPhone without Face ID, another shape; `--compare` prints `Note: the 3D phone is left out`): offer the official bezel and frameless instead, both shown in the image, and say in a line why the 3D device is not there. For frameless, go on with 3b
4. **Ask about the background and the per-slide additions, as two questions in one call of the question tool** (after the form is answered, as the additions depend on it: never in the same turn as the two above, and not a line tacked onto a report). With the official bezel, ask only about the background.

   **Background**: "Choosing the background" below. 2–3 options, the recommended one first, with "(Recommended)" and the reason. Each description says the color, the material (or "plain") and **where in the app it comes from** (e.g. "Cream paper with a faint grain, like the note cards on the home screen")

   **3D device: how the devices face** (this takes the place of the additions question; still one call with the background). Four options, each naming the slides (three only when the fourth is not possible, below):
   - **Mix tilted and facing front, with a part of the UI enlarged on the front-facing slides** (usually recommended: a set that only tilts gets monotonous, and only a front-facing device can carry a `callout`). Say which slides face front and what is enlarged on each (e.g. "Slides 2 and 4 face front: enlarge the Water now button, and the week row, across; 1, 3 and 5 tilt"). How to choose them: "Planning the set" in planning.md. When no slide has a part worth enlarging, still offer the mix, and say so
   - **Tilt all** (`phone-bleed` / `phone`, alternating `lean`)
   - "Tilt" in these options means the device turned to one side, `phone-bleed` / `phone`, which is what to recommend. In the descriptions of the mix and of "Tilt all", name the other kind too, with its numbers in the image: `phone-tilt-bleed` / `phone-tilt`, the device facing front and just leaning, flat (e.g. "turned to one side as in image 7; if you prefer it flat and leaning, image 5, say so"). Make it the recommended one when the screens have small or important text along both sides, as a turned device makes the far side smaller. Keep to one kind of tilt in a set. A joined pair (`span`: `card`) is always the turned kind
   - **All facing front** (`phone-front-bleed` / `phone-front`), with the enlarged parts named the same way
   - Straight slides in a 3D set are always `phone-front` / `phone-front-bleed`, never frameless cards. If a joined background (`span`: `backdrop`) suits the set, name it in the option it goes with
   - **Always the fourth: the same mix with one phone running across two slides** (`span`: `card`, usually slides 1–2, which are seen first). Whether to recommend it depends on the screens. Choose the pair, the screen that runs across the seam (A) and the side (`span_anchor`) that fit best ("Pick A" under `span` below), and say which screen is A and which stays whole (B), e.g. "Slides 1 and 2 become one picture: the streak screen runs across into slide 2, Today stands behind it; then 3 faces front, 4 tilts, 5 faces front". When something noticeable is cut at the seam, do not drop the option: say it in the description and let the user choose (e.g. "The check marks at the right end of the list are cut at the seam"). Both slides of the pair are tilted and take no enlarged part, so the front-facing ones come after them. Leave the option out only when there are no two neighboring slides that show a screen, or when every pair, either way round, cuts or hides a screen's title or the part a caption talks about


   **Additions** (frameless forms). What to offer for each kind: "Planning the set" in planning.md
   - Name the slide and what is added, from this user's screens: `callout` (e.g. "Slide 3: enlarge the newest order row, across") and `span` (e.g. "Join slides 1 and 2 (`card`): the truck screen runs into slide 2"). Always include "No additions"
   - **Whenever the form allows a `card` span, always offer one**, with the pair and the side that fit best. If something noticeable is cut at the seam, say it in the description instead of dropping the option. Leave it out only in the cases given for the 3D device above
   - Additions can be combined (a `callout` and a `span`): make the question multi-select, or make an option that combines them. Stay within 2–4 options
   - **Put the recommended option first, with "(Recommended)" and the reason.** When none of them would help these screens, put "No additions" first, with the reason
   - Offer only what the chosen form allows: `callout` only on `card` / `bleed` / `phone-front` / `phone-front-bleed` slides; a `card` span not with `depth` / `depth-bleed` (offer `backdrop` there), nor on the 3D device with anything but `phone` / `phone-bleed`, and its slides take no `callout`; `backdrop` with every form but the official bezel ("Config keys for the 3D phone and frameless slides" below)
   - Tilted or depth highlights for 1–2 slides (when the base is `bleed`): in the same question, or in a line with it
   - **With the official bezel, do not ask about additions**: neither `callout` nor `span` works on it
   - **Before offering `callout`, go through every slide**: does its caption point at one small part of the screen (a number, a badge, one row, a button)? Offer it for those, not just for the first one found. When the form rules it out on such a slide, say so in a line
   - **When the form changes later** (the user asks for upright instead of tilted, frameless instead of the bezel, or another form on some slides; also after exporting), check what the new form newly allows: `callout` on slides that are now `card` / `bleed` / `phone-front` / `phone-front-bleed`, `span` on slides that are now frameless or on the 3D phone. If something suits, offer it **once more, one time**, with the question tool, before exporting again: go through every slide again, name the slide and the part, and include "No additions". Do not ask again about additions the user already turned down on slides where they were possible, and do not ask about the background again
5. Write the chosen form as the top-level `layout` (for a mix, the form most slides use; `layout` on the others), the chosen background in `style` (and `background_html` for a material), and the chosen additions on their slides (step 5). Fetch bezels (step 4) only if the official bezel was chosen

## Taking the device frame off
When the user, after choosing the 3D device (at any point, also after exporting), says they want no device frame, do not start over and do not ask the form again. Write the frameless twin of each slide's `layout`, which has the same pose and size, and go on from where you were:

| 3D device | Frameless |
|---|---|
| `phone-front` / `phone-front-bleed` | `card` / `bleed` |
| `phone-tilt` / `phone-tilt-bleed` | `tilt` / `tilt-bleed` |
| `phone` / `phone-bleed` | `depth` / `depth-bleed` |

- Change every slide that shows a screen: a set does not mix the two (Rules in SKILL.md). `lean`, the background and `span`: `backdrop` stay as they are; `callout` stays on the front-facing slides. Remove `phone_color`
- A joined pair (`span`: `card`): write `tilt-bleed` on both slides, as it does not work with `depth…`. The picture stays the same: one large card across the seam, a smaller one behind it
- To show the frameless forms first, render `--compare --forms frameless` (`_compare_frameless_….png`)
- The other way round (frameless slides that should get a device) works the same way, from the right column to the left

## Choosing the background
Look before choosing: read the code of the app's surfaces (a table, paper, cloth, wallpaper, a photo; theme colors, background images, `CustomPainter` / `Canvas` drawing) and look at the ground color of the raw screenshots.

- **One color and one material for the whole set.** Do not give each slide its own color or gradient. Change the color between slides only when it carries a meaning (e.g. one color per mode, as in the app) or the user asked for it
- Options come from the app: its surface or material, its brand color, a darker or lighter tone of the screens' ground color. Do not offer colors the app does not have
- Offer a material (grain, weave, wood) **only when the app has that material**. A flat, plain app gets a plain color, or a gradient within that one color
- The screens must stand out from the background (a cream screen on the same cream gets lost: go a few steps darker or use the brand color), and the headline must read easily on it
- If the user already said what background they want, use it and do not ask. When a previous release's config was carried over, its background is the first option
- How to make a material: "A background with a material" in config.md (step 5)

## The forms
- `bezel`: Apple's official bezel, upright and whole

The bundled 3D phone:
- `phone-front`: facing straight ahead, whole
- `phone-front-bleed`: the same, large, the bottom runs off the image. About as wide as `phone-bleed`, so the two mix in one set. A part of the UI can be enlarged over it (`callout`)
- `phone-tilt`: facing straight ahead and leaning 8° (`lean`: `right`, the default, is clockwise), whole. The screen stays flat, so text is the same size on both sides
- `phone-tilt-bleed`: the same, large, the bottom and one side run off the image: the left side when it leans right, the right side when it leans left. Both upper corners stay in view
- `phone`: the phone floating at an angle (turned 30°, leaning back a little and rolled 9°), whole. The text on the screen gets much smaller than on `phone-bleed`, so use it for screens that read as a picture
- `phone-bleed`: the phone turned to one side (28°), large, the bottom runs off the image
- At `ipad13` all six show the bundled 3D tablet instead; `phone` / `phone-bleed` are turned a little less there (24°) so the text on the far side stays readable. The same `layout` works for both devices; only the iPad screenshot goes in `by_size`, as with every form
- The 3D phone and tablet are generic models made for this plugin: no real products, no notch, Dynamic Island, camera or logo. The phone has one long button on its left side and two shorter ones on its right side; the tablet has them the other way round. Their shape, angles, light and shadow are fixed. Use them as they are and do not call them an iPhone or iPad (Rules in SKILL.md). The phone takes iPhone screenshots only, the tablet iPad 13-inch ones only; `render.py` stops when a screenshot has another shape

Frameless (no device; when the user asked for that):
- `card`: the whole screen as an upright card
- `bleed`: a larger card, the bottom runs off the image
- `tilt`: the whole card, tilted
- `tilt-bleed`: tilted and larger, the bottom and one side run off the image: the left side when it leans right (default), the right side when it leans left. Use it on screens with nothing important along that side; if there is, lean it the other way (`lean`) or use `bleed`
- `depth`: the card turned to one side in perspective (25°), whole (a little smaller than `card`, as the near side is taller)
- `depth-bleed`: the same turn, as wide as a `bleed` card, the bottom runs off the image. The side it faces recedes and gets smaller: the right side when it faces right (`lean`, default), the left side when it faces left. Both upper corners stay in view. For a set that should look more three-dimensional than a flat tilt
- Depth shows only the flat screen: no thickness, sides, edge, buttons or reflections are drawn, and the angle is fixed at 25° so it reads as a card, not as a device lying at an angle. Text on the far side gets smaller; face the card so the side with the small or important text is near (lean the other way), or use `bleed`

- The official bezel is never tilted, cropped or covered (Rules in SKILL.md). Tilting and cropping are only for the other forms. If the user asks for a tilted or cropped iPhone or iPad, offer the 3D phone (a generic phone or tablet) instead and say why
- On upright frameless slides (`card`, `bleed`) and on the 3D phone facing front (`phone-front`, `phone-front-bleed`), one part of the screen can also be enlarged and laid over it (`callout`, "UI callout" below). It is an addition to a slide, not a form of its own

## Config keys for the 3D phone and frameless slides (step 5)
- `layout` and `lean` for every form: config.md (step 5)
- `span` (per slide; not with the official bezel): joins the slide to the next one, so they read as one picture when the App Store shows them side by side. Each slide is still exported as its own PNG at the required size. Write it on the first slide of the pair. The look is fixed and takes no numbers
  - `card`: **always two screenshots**: both slides keep their own `screenshot` and `title` (the config check stops otherwise). One card (A) is held in its slide, tilted 12° away from the other slide, and runs about 0.3 of a slide across the seam; the other slide's card (B) is smaller (0.7 of the slide's width), tilted 12° the other way and whole, in that slide's upper part, away from A. The two overlap at B's lower corner, A in front. Both headlines stay on top. On iPad, which is wider and shorter, A runs less far, the two barely overlap, and B's bottom may run off a little
  - `span_anchor` (with `card`): which slide holds A. `first` (default): A is the first slide's screenshot and runs into the second; `second`: the other way round (A is the second slide's screenshot and runs into the first). `lean` is not used on a `card` span
  - `backdrop`: only the background (`style` colors and `glows` of this slide, spread over the slides it joins) runs on into the next slide; each slide keeps its own card or phone. Write it on several slides in a row to join 3 or more. It works with every form but the official bezel
  - **With the 3D phone** (`card`, both slides `phone` or `phone-bleed`): the same picture with two 3D phones (tablets at `ipad13`). A is large, its lower part across the seam and off the bottom; B is small and whole, leaning the other way, behind A. Same keys, nothing else to write; `phone` or `phone-bleed` makes no difference on these two slides. Not with one 3D slide and one frameless one, nor with a device facing straight ahead, upright or leaning (`phone-front…`, `phone-tilt…`; the config check stops and says what to change)
  - **Pick A** (frameless and 3D phone alike) **so that the seam does not cut its title or the part its caption talks about.** Only these two matter. Check marks, arrows and prices at the right end of rows, small text, pictures and charts may cross the seam: joined slides of popular apps are cut in the middle of a screen too. With `first` the seam cuts A's right part, about three quarters across at the top and nearer the middle further down (on iPad, about three quarters all the way); with `second` it cuts the left part the same way, so a title at the upper left is usually safe with `first` and cut with `second`. Among the pairs that pass, prefer an A whose point is in the middle or on the near side (a large number, a picture)
  - **Pick B so that A does not cover its title or the part its caption talks about** (A covers its lower left with `first`, its lower right with `second`); if it does, switch `span_anchor` or the pair. Each slide's caption talks about its own screen. After exporting, place the two slides side by side and check the same things: on both screens, the title and the part the caption talks about are neither cut at the seam nor hidden. If one is, switch `span_anchor` (per size in `by_size` when only one size has the problem) or the pair
  - A slide takes part in only one `card` span. The official bezel is never cut at a seam. `card` uses `card`, `bleed`, `tilt` or `tilt-bleed` slides, or `phone` / `phone-bleed` on both; not `depth…` / `phone-front…` / `phone-tilt…` (use `backdrop` with those), and its slides take no `callout` (the config check stops and says what to change)
  - The slides are joined edge to edge. The App Store leaves a small gap between screenshots; the picture still reads as one, so nothing is added for it
- `depth` / `depth-bleed` (frameless, step 3): `lean` also works on these: `right` (default) turns the card so its right side recedes, `left` the left side. The angle (25°) and the perspective are fixed and take no numbers
- `phone` / `phone-bleed` (3D phone, step 3): `lean` is the side the phone faces: `right` (default; the right side recedes, and the device's left side is seen) or `left` (the left side recedes, and its right side is seen). The bundled pictures are made for each side; do not mirror them. Turn the side with the small or important text toward the viewer, or alternate from slide to slide
  - `phone-tilt` / `phone-tilt-bleed`: `lean` is the way the phone leans: `right` (default) is clockwise, `left` counterclockwise. On `phone-tilt-bleed` the side opposite the lean runs off the image a little, so nothing important should be along that side
  - `phone-front` / `phone-front-bleed` take no `lean` (they face straight ahead); the config check stops when it is written with them. When `by_size` turns a tilted slide to the front at one size, the slide's `lean` may stay
  - `phone_color` (top level only): `auto` (default), `light` (silver) or `dark` (near black). `auto` measures the background around the phone, images and textures included, and takes the light phone on a dark background and the dark one on a light background, one color for the whole set, iPhone and iPad sizes alike. `render.py` prints which one it took (`Phone color: …`). Leave it out and do not ask; write `light` or `dark` only when the user wants the other one
- `callout` (per slide, at most one; only on `card`, `bleed`, `phone-front` and `phone-front-bleed` slides): enlarges one part of that slide's own screenshot and lays it over the card or the device. `"callout": {"crop": [x, y, width, height], "place": "across"}`. `crop` is the part in the raw screenshot's pixels; `place` is `across` (a row or card at least 60% of the screen's width: made wider than the card, running past both sides), `left` or `right` (a part at most 40% of the screen's width, such as a button, number or label: enlarged 1.5x, running a little past that side of the card). On the 3D phone facing front, `across` runs past the edges of the device on both sides, and `left` / `right` (enlarged 1.7x) past the edge on that side; do not adjust it with `extra_css`. The part stays at its own height. The look is fixed and takes no numbers. On an official-bezel, tilted or turned slide it stops with how to fix it. How to choose and prepare it: "UI callout" below

## UI callout
Enlarges one part of the screen (a row, a card, a button, a number) and lays it over the card or the 3D phone, to point at the one feature the slide is about. Many popular apps do this ("What popular apps do" in planning.md). Only on upright frameless slides (`card`, `bleed`) and the 3D phone facing front (`phone-front`, `phone-front-bleed`); the official bezel is never covered, and a tilted screen would push the part off the image or not match it.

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
- **Look at the exported slide for what the part covers.** It stays at its own height and is larger than the original, so it hides what is around it. It must not hide the screen's title or what the caption talks about, nor cut through the text just above or below it (a line half hidden looks like a mistake: it should be clear of the part, or fully behind it). If it does, use the other side (`left` / `right`), a smaller part, or another slide
- **Never cover the clock and status bar.** When the part is so near the top that it would at one size (often iPad, where the bar is thin and the content starts higher), leave the callout out at that size: write `callout` only in the `by_size` of the other sizes, not on the slide itself. `render.py` prints a `Note:` when this happens; also look, as a screenshot's bar may be lower
- **Check that the margins around the enlarged part are even**: it must not sit to one side of its box. If they are uneven, measure again and fix `crop`
- The original part stays on the screen as is, under or next to the enlarged one (it is not dimmed). If an edge of the original peeks out beside a `left` / `right` part, widen the margin by the same amount on all four sides, never on one side only
- `render.py` checks the headline against the enlarged part as well as the card or device

**Next:** once the form is chosen and the background (and, unless it is the official bezel, the additions) is answered: step 4 of SKILL.md (get the bezels; open `bezels.md`) only when the official bezel was chosen, otherwise step 5 (write the config; open `config.md`). If you opened this file during step 5, go back to step 5.
