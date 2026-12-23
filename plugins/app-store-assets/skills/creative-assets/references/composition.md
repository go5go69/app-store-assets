Open this at the start of step 3 of SKILL.md (proposing compositions), and again in step 4 when placing the logo and art.

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 3: composition types and what goes where

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Proposing options (step 3)
3. Before any question, tell in prose what the survey found (share of apps with a header, common types, color tendencies), also when an earlier survey was reused or the request is a redo; the question's text carries them too ("When the user has to choose" in SKILL.md). Then, from the survey and the "Composition types", **propose 2–3 options for the user to choose from**. Mix options that follow the genre's common type with ones that deliberately break from it to stand out. For each, give what goes in the center (which logo: the wordmark, a mark with the wordmark, or the app name set in text; never the app icon as is, see "Check and ask first" (check-first.md)), what fills the outside, the colors, and **how large the logo (or phrase) sits in the safe area** ("What goes where" below). Put all of that, in short, in each option's description, so the user can choose without a preview. How to ask: "When the user has to choose" in SKILL.md

## Composition types

Classified from the top 30 free apps in 11 genres (games overall, casual and puzzle games, entertainment, photo & video, health & fitness, productivity, lifestyle, shopping, education, finance) in Japan and the US, 2026-12-16: 660 apps looked at, 170 headers (each app counted once per country), 105 of them registered by the developer. The types are named by what fills the outside of the safe area; the shares are of those 105.

- About 3 in 10 of the top apps have a header (Japan 29%, US 35%): about half of the games, about 1 in 7 in finance and lifestyle, and 1 in 10 in Japanese shopping
- In the safe area: logo only 33, nothing at all 31 (no logo, or the logo outside it), logo with a small picture 23, logo and a short phrase 13, phrase only 5. Only 1 lines up explanatory copy
- **The app name is normally there; the app icon is not.** Of the 69 with a logo in the safe area, 65 have a wordmark (the app name as designed lettering): wordmark only 44, a mark with the wordmark 15, the icon beside the wordmark 6. The icon itself (the rounded square) appears in 7 of the 105, and only 1 makes it the centerpiece alone. The App Store shows the icon right below the header, so do not repeat it. The marks paired with a wordmark are mostly the symbol or mascot from the icon, taken out of its rounded square
- By genre, the most frequent type: a scene in games (15 of 36) and the brand color in education (6 of 15) and health & fitness (4 of 12); with these small counts, read them as tendencies. Entertainment tiles its titles, and photo & video uses photos

| Type | Share | Center (safe area) | Outside | Suits |
|---|---:|---|---|---|
| Scene | 26% | Nothing (half of them), or the logo | One illustration or 3D picture of the world, or of the app being played or used | Games; the world is the selling point. Needs art |
| Brand color | 22% | Logo, large enough to nearly fill the safe area (sometimes with a small mascot or a short phrase) | Solid color, gradient or a faint pattern across the whole image, with no other art | No art assets; the app is known by its color |
| Photo | 15% | A white logo over the photo, or nothing | Photos of people, food, places or products | Needs photos you shot or have the rights to use |
| Scattered objects | 10% | Logo, with clear space around it | Icons, products or the things the app handles, scattered around the logo | The app has things or features that read as icons |
| Tiling | 10% | Logo, over tiles darkened behind it | The same kind of thing (titles, products, board cells) laid out edge to edge; still works when cut off | Quantity or variety is the selling point |
| Characters | 10% | Logo beside them, or nothing | A mascot or characters as the subject, on a plain background | The app has a mascot. Needs art |
| UI and screens | 7% | Logo or a short phrase | The app's screens, cards or game board, darkened or enlarged | Distinctive screen components or board |

Without art or photo assets, Brand color, Scattered objects, Tiling and UI and screens can be made from the logo, colors and the app's own parts in HTML.

Avoid: the **ad banner type** (long copy, numbers and lists of selling points across the whole image; 1 of the 105). It breaks when the sides are cut and is unreadable when shrunk. Leave feature explanations to screenshots.

## What goes where (safe area rules)

The basis is the "Art safe area" on Apple's creative assets specifications page (the center 1646×661 of the 3840×1646 header; the center 2168×1030 of the 3840×2560 search result), the same values as the "ART SAFE AREA" in Apple's template (values and sources in specs.md). Do not measure the crop per device or orientation; follow these rules.

- **Inside the safe area: only what must be seen** (the logo, or a short phrase). The area is only about 43% of the width: on a 6.7-inch iPhone the 3840px header is drawn about 467pt wide (about 430pt of it shows), so the safe area is only about 200pt wide, and if made too small it cannot be read (other iPhone sizes have not been checked). Decide the size as part of the composition, from the survey's tendencies and the art behind it (whether it fits inside a circle or band laid behind it), write it in the option and have the user choose. The default (when nothing is set) fills the safe area; consider shrinking from there when art fills the outside (with only the brand color outside, keep it near the default; see below)
- **Outside the safe area: only art and decoration that may be cut off.** The outside is cropped by device and orientation. **Do not put meaningful text, faces or parts of the logo outside.** Outside art must work wherever it is cut (repeats of the same thing, a continuing background)
  - On iPhone (6.7-inch, portrait, iOS 27; checked 2026-12-17), the full height and about 92% of the width show (about 4% cut off on each side), and the app icon, name and Get button appear right below the header, not over it. iPad, other iPhone sizes and the search result image have not been checked, so the safe area stays the rule
  - **Keep the top-left and top-right corners free of anything important.** On iPhone, the back and share buttons sit over them, down to about 20% of the image height
- **Decoration may enter the safe area.** Stopping art at the safe area line makes the box visible and looks unnatural. In the survey, scenes, photos and tiling run the art straight across the safe area. The only rule is not to cover or hurt the readability of what must be seen. If it enters, leave a margin around the logo and keep it behind the logo (darker, smaller)
- **The outside may be art, or just the brand color** (a solid color, gradient or faint pattern; the Brand color type, 23 of the 105 surveyed). **With only the color outside, make the logo (or phrase) nearly fill the safe area.** Placed small on a plain ground, it looks like a small cluster in the center on wide devices. Of the 74 surveyed headers with a logo or text, 47 make it fill the safe area or larger (22 fill it, 25 run past it), 13 about 80%, 11 about half, 1 smaller and 2 outside it
- About 1 in 3 surveyed headers with a logo or text let it run past the safe area or sit outside it (27 of 74). On an iPhone in portrait most of them probably still show in full, but nobody has checked iPad or other iPhone sizes, and you cannot check them yourself before release. Do not imitate them; filling the safe area is the upper limit
- Compositions with several devices side by side do not fit

**Next:** once the user has chosen a composition, step 4 of SKILL.md (write the config, export and check); when you enter it, open `config.md`. If you opened this file during step 4, go back to step 4.
