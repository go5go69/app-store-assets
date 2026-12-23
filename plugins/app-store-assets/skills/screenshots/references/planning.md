Open this in step 1 of SKILL.md before proposing the set of screenshots and their captions, and in step 3 when asking about per-slide additions.

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Planning the set

"Step N" means the step of that number in SKILL.md.

## Contents
- Planning the set
- What popular apps do

## Planning the set

- **Separate "images that stay" from "images for this release".** Put a new-feature announcement on its own slide at the front, and replace only that one each release. Keep version-specific talk ("New!" etc.) out of the rest so they can be reused next release
- **Frameless forms may be mixed on purpose; the bezel and frameless are not.** For example, make `bleed` the base of the set and tilt only 1–2 highlight slides (`tilt-bleed`). The cards are the same size in both, so the slides still read as one set. Do not mix official-bezel slides and frameless slides in one set
  - `depth-bleed` mixes with `bleed` the same way (its card is as wide as a `bleed` card); turn 1–2 slides in depth, or make the whole set `depth-bleed` and alternate `lean` from slide to slide
  - For each tilted slide, pick the direction (`lean`) whose cut side has nothing important (`tilt-bleed` cuts the left side when leaning right, the right side when leaning left). Look at the exported slide to check what was cut
- **Join two slides when they should be seen together** (`span`, frameless only): two screens that tell one story in a row, or slides 1–2, which are seen first. Use it on one pair (or two at most) in a set; joining every slide makes each slide hard to read on its own. With `card`, choose the pair so that the second screen (B) has nothing important where the first one (A) overlaps it, and let each caption talk about its own screen. Check the joined pair by placing the exported slides side by side (the `_preview_` image does this with gaps)
- **The first 3 must tell what the app is** (only these show in search results). Even with an announcement slide at the front, make the 2nd and 3rd the core experience
- **The announcement slide may look different from the rest.** Invert the background (in the set's own colors), drop the device frame and show part of the UI large, etc. But Apple wants "the app in use", so **the star is the app's UI** (real buttons, cards, parts of the screen). Redrawn UI art must not contradict the real screen; tell the user that App Review may flag it
- **Once the form is chosen (step 3), ask about additions slide by slide, naming the slides, as one question, in the same call as the background question** (how to ask: step 3, 4 in forms.md; not with the official bezel). Say which slide gets which and why, and let the user choose. The options come from these:
  - `callout` (on `card` / `bleed` slides): for each slide whose caption is about one small part of the screen, name the slide and the part to enlarge (e.g. "Orders: enlarge the newest order row, across"). At most 1–2 slides ("UI callout" in forms.md)
  - Tilted or depth highlights (when the base is `bleed`): the 1–2 slides to tilt or turn, and which way they lean or face
  - `span` (frameless only): the pair of neighboring slides to join, usually slides 1–2, and which form. For `card`, which screen runs across the seam (A) and which stays behind (B), and why (e.g. "Truck + Donuts: the truck screen runs into slide 2; the Donuts title and top row stay clear"). Choose B with nothing important where A overlaps it. The comparison image (step 3) shows one screen per form and does not show spans, so offer them in this question
- **When showing part of the screen enlarged, put the enlarged part outside the device** (in the margin beside or below it, or on a slide without a device). Overlapping the device (bezel) so it sticks out hides part of the bezel, which breaks the Apple Design Resources terms. If the user still wants it to overlap, tell them it breaks the terms and let them decide
  - Frameless slides (`card`, `bleed`) may overlap the enlarged part on the screen: use `callout` ("UI callout" in forms.md)
- **Show counts and amounts with pictures, not words.** Do not just write "270+ items"; show the real things (cards, items, photos) tiled across the background so the amount is visible. Tiles can be as small as barely readable
  - **Proof figures are different.** A rank, download count, award or rating may be stated in large numerals or as a badge, as 19% of surveyed first slides do ("The first slide does one of four jobs" below). **Use only a figure that is true and whose source the user can show** (the chart, App Store Connect analytics, the award's page). Never invent, round up or estimate one; if there is no source, leave the figure out
- **When showing several things side by side, make them distinct by color and icon.** In one color they look like "only one thing". Give each newly added thing its own color and make the existing ones neutral, so "what was added" is visible. Carry that color coding through captions, UI and notes
- **One message per slide.** One caption, one point, matching what happens in the screenshot. A smaller one-line subtitle may support that same point (a title with a subtitle appears on 33% of surveyed listings: 42% in Japan, 25% in the US), but do not use it for a second selling point
- **When unsure about the composition, propose 2–3 options before making them** (with the question tool, as in "When the user has to choose" in SKILL.md; the content in each option's description, so the user can choose without a preview). Faster than reworking finished slides


## What popular apps do
Defaults to start a proposal from. Source: the first 5 iPhone screenshots of the top 30 free apps in Japan and the US in 11 categories (games overall, casual and puzzle games, entertainment, photo & video, health & fitness, productivity, lifestyle, shopping, education, finance), 660 listings, collected 2026-12-16. Only what this plugin can make is listed here.

- **Count: 6–8.** About 60% of the listings use 6–8 slides (median 7; games 6). Fewer than 5 is rare (under 10%)
- **Games and apps are built differently.** Games mostly show gameplay full-screen with a short line in a colored band below, or no caption at all; this plugin does not make that form. For apps, 84% put the screen in a device and 85% put the caption above it
- **Most apps move the screen.** Of the 660 listings, 190 show the device or screen whole and upright, 259 run it off the edge (mostly the bottom), 136 tilt it and run it off, and 8 only tilt it. Most of those use a simplified drawn device frame, not Apple's bezel. This plugin does the same movement frameless (`bleed`, `tilt-bleed`), because the official bezel may not be tilted or cropped and the plugin does not draw devices
- **16% of apps join slides into one picture**, mostly slides 1–2 (1% of games). The most common form is a large tilted device crossing the seam, its bottom running off (in 14 measured listings: median about 11°, half of them 10–13°); next, background lines, curves or photos that run across. This plugin does it frameless (`span`: `card`, `backdrop`)
- **The first slide does one of four jobs** (non-game apps): the main benefit (31%), what the app is (23%), proof such as a No.1 rank, download count, award or rating (19%), or the brand (16%). Proof leads more often in education (35%), health & fitness (30%), lifestyle (25%) and finance (22%); productivity and photo & video lead with the benefit or what the app is. Propose proof only when the user has a real, citable figure
- **Many apps lay an enlarged part of the UI over the screen.** At least 40 of the 660 listings (noted while classifying, not counted as a category) lay a card, row, label or button, enlarged, over the device so it sticks out. The two most common forms: a row or card a little larger than the screen, at its own height, running past both sides; and a small part enlarged more, over one side. The rest of the screen is left as is. This plugin makes both on frameless slides (`callout`: `across`, `left` / `right`)
- **A first slide without a device is common.** 43% of non-game apps make one slide (almost always the first) of art, a photo, the logo or a large claim, then switch to devices. Use a slide without a device (`html`) for it
- **One brand color throughout, or one color per slide.** 56% of non-game apps use a solid background, 21% a gradient. A photo or illustrated background is the minority. This plugin's default is one color and material for the whole set ("Choosing the background" in forms.md)
- **Caption length differs by country.** Japanese listings more often pair a title with a smaller subtitle (42% vs 25% in the US); US captions are more often one short line (53% vs 34%). Write captions in the store language's convention, still with one point per slide
- **Time-limited announcements lead the set in about 5% of listings** (campaigns, renewals, seasonal sales), mostly in shopping (22%). This matches keeping the announcement on its own replaceable first slide

**Next:** go back to the step you came from (step 1, proposing the set and captions; or step 3, asking about per-slide additions).
