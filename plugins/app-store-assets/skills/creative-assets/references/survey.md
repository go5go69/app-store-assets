Open this at the start of step 2 of SKILL.md (surveying popular apps in the same genre), before running the survey.

# Step 2: survey headers of popular apps in the same genre

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Survey
```sh
python3 "<scripts>/fetch_headers.py" --list-genres
python3 "<scripts>/fetch_headers.py" --genre <genre ID> --out <working folder>/source/header_research
```

- Match the genre to the App Store Connect category; if unsure, ask the user. For a published app, `--app <app ID>` looks up the genre. If competitors are known, name them with `--ids`
- **Pass the main country of the user's app with `--country`** (e.g. `jp`, `de`; the default is `us`). Rankings and headers differ per storefront
- It goes down the top 30 free apps and stops once it has 9 headers (change with `--scan`, `--max`, `--chart`, `--country`). Each takes about 4 seconds, so run it in the background and wait
- Look at the output `_headers.png` (an overview with numbers and dotted safe area lines) against the names in `headers.json`. Look at:
  - What sits inside the safe area (logo only, logo and a phrase, no text)
  - How much of the safe area the logo fills (all of it, about 80%, about half) and the margin around it. Base the logo size options on this. Read only tendencies in size and margin; do not copy a particular app's layout
  - What fills the outside (one of the types in "Composition types", composition.md)
  - Color tendencies (which colors would not get lost among them)
  - The share of apps with a header (if few, just having one stands out). `apps` in `headers.json` lists every app looked at, with `rank`, `name` and `header` (`true`, `false`, or `null` when the page could not be read); count from the readable ones. If it stopped at `--max`, the apps below were not looked at (`unchecked`)
- Entries with `source` `developer` are headers registered by the developer (3840×1646, or 5244×2950 universal). `other` may be art prepared by Apple's editors (e.g. 4320×1080), a slot you cannot make yourself, so use it only as reference. Dotted safe area lines are drawn only on those two sizes (3840×1646 and 5244×2950)
- When the App Store refuses too many requests (HTTP 429), it waits longer and tries again (it prints `rate limited (HTTP 429); waiting …`). Pages still unreadable are counted at the end; read them again later with `--ids`
- **When it gets nothing** (0 results, or many unreadable pages): widen to a nearby genre (for games, the parent 6014). If still nothing, propose from the types in "Composition types" (composition.md) alone. Rankings come from Apple's public RSS and headers from data embedded in the web App Store pages; neither is a promised interface. Failures may mean the page structure changed
- Downloaded images are reference for composition only. Do not copy their art, layout or wording. Do not distribute them outside the working folder
