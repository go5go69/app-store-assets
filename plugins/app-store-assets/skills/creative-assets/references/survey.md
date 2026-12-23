Open this at the start of step 2 of SKILL.md (surveying popular apps in the same genre), before running the survey.

If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

# Step 2: survey headers of popular apps in the same genre

"Step N" means the step of that number in SKILL.md. Paths here are not expanded: `<plugin>` is the plugin root and `<scripts>` its `scripts/`, as written at the top of SKILL.md.

## Survey
**First look for an earlier survey.** Do this step even when the request sounds like a redo ("make the header again", "redo the header and search result"); a survey left in the folder is not a reason to skip it.

If `<working folder>/source/header_research/headers.json` exists:
1. Tell the user when, for which genre and which country it was made: `date`, `genre` and `country` in `headers.json`. A survey made by an older version has no `date`; use the file's modification date instead (`stat -f %Sm -t %Y-%m-%d headers.json` on macOS)
2. **Same genre and country as now (for a survey made with `--ids`, whose `genre` is `null`: the same app IDs, as listed in `apps`), and 30 days old or less** (the same period as rechecking the specs in check-first.md): use it without running the survey again. Say in one sentence that you are using the survey of that date and that it can be run again if the user wants; do not ask a question about it. **Still open `_headers.png` and `headers.json` again and read them as below**, exactly as if just collected. Do not work from memory of an earlier read or from the file names
3. **Older than 30 days, a different genre or country, `headers.json` unreadable, or images it lists missing** (`_headers.png` or the `NN_<id>.jpg` named in `headers`): tell the user in one sentence that the old survey (its date) will be replaced, then run the commands below into the same folder. The script removes the old `NN_<id>.jpg` and `_headers.png` itself once the ranking is read (it prints `Removed N files of the previous survey …`); do not delete them yourself. If the ranking cannot be read, it stops and leaves the old survey untouched

Then, whether just collected or reused, tell what the survey found before step 3 (step 3 in SKILL.md).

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
  - The share of apps with a header (if few, just having one stands out). `headers.json` has `date` (the day of the survey), `country`, `genre` and `chart`; `apps` lists every app looked at, with `rank`, `name` and `header` (`true`, `false`, or `null` when the page could not be read); count from the readable ones. If it stopped at `--max`, the apps below were not looked at (`unchecked`)
- Entries with `source` `developer` are headers registered by the developer (3840×1646, or 5244×2950 universal). `other` may be art prepared by Apple's editors (e.g. 4320×1080), a slot you cannot make yourself, so use it only as reference. Dotted safe area lines are drawn only on those two sizes (3840×1646 and 5244×2950)
- When the App Store refuses too many requests (HTTP 429), it waits longer and tries again (it prints `rate limited (HTTP 429); waiting …`). Pages still unreadable are counted at the end; read them again later with `--ids`
- **When it gets nothing** (0 results, many unreadable pages, or it stops with `Could not read the ranking: … Nothing in --out was changed; try again later`): after that stop, wait a few minutes and run it once more; if it still stops, go on as below. An earlier survey left in the folder may then be used as reference after telling the user its date, genre and country, and always saying so when it is older than 30 days. Otherwise widen to a nearby genre (for games, the parent 6014). If still nothing, propose from the types in "Composition types" (composition.md) alone. Rankings come from Apple's public RSS and headers from data embedded in the web App Store pages; neither is a promised interface. Failures may mean the page structure changed
- Downloaded images are reference for composition only. Do not copy their art, layout or wording. Do not distribute them outside the working folder

**Next:** after reading the results, step 3 of SKILL.md (propose compositions); put what you found in the question's text. When you enter it, open `composition.md`.
