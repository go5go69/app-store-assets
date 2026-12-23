# app-store-assets

English | [日本語](README.ja.md)

**Product page headers and search result images for the App Store's new creative-asset slots (iOS 27), plus screenshots in Apple's official device bezels or frameless — at the exact pixel sizes App Store Connect asks for.**

![Product page header rendered from the Food Truck sample](images/header.jpg)

![Three iPhone 6.9-inch screenshots rendered from the Food Truck sample without a device frame: the screens run off the bottom edge, the first two are joined into one picture, and the last one has an order row enlarged across it](images/screenshots-frameless.jpg)

![The same three screenshots, each in Apple's bezel with a caption above it](images/screenshots.jpg)

For the header, Claude surveys the headers of popular apps in your app's genre and proposes compositions for you to choose from. The header and search result images need only a logo and colors. The same plugin makes your screenshots. Give Claude Code your app's code or screen captures you already have, pick the captions, and get upload-ready PNGs: every size checked, no transparency, the bezel never tilted or covered. Or leave the device out: the screen itself as a card with rounded corners, upright or tilted, whole or running off the bottom. Once your screens are in, Claude shows one of them in every form side by side, and you pick from that.

> **Status: v0.2.** A Claude Code plugin with two skills, for iOS apps, on macOS. The images on this page come from the bundled sample, based on Apple's Food Truck sample code.

## What it looks like

![One screen of the sample in all seven forms, numbered 1 to 7: the official bezel, then six frameless forms](images/layouts.jpg)

Screenshots come in seven forms, shown above with the same screen. Claude makes a sheet like this from one of your screens, and you pick from it.

1. `bezel`: in the official bezel, upright and whole
2. `card`: frameless card, upright and whole
3. `bleed`: frameless card, large, running off the bottom
4. `tilt`: frameless card, tilted, whole
5. `tilt-bleed`: frameless card, tilted and large, running off the bottom
6. `depth`: frameless card, turned to one side in perspective, whole
7. `depth-bleed`: frameless card, turned to one side in perspective and large, running off the bottom

- **UI callout** (`callout`): one part of the same screen, enlarged over an upright frameless card, across it or over one side. The last frameless screenshot at the top of the page enlarges an order row.
- **Joined slides** (`span`): two neighboring screenshots as one picture, a tilted card running across the seam over the next one, or a background that runs on. The first two frameless screenshots at the top of the page are joined.

At the top of the page: the product page header and screenshots, frameless and in the bezel (iPhone 6.9-inch, 1320×2868 each, shown side by side), all rendered from the sample.

These screenshots were made from the three screens below. The screens are saved as images just as the app shows them (iPhone 6.9-inch, 1320×2868). The skill puts each one into Apple's bezel or sets it as a frameless card, places a caption above it, and exports every size you need (here 6.9-inch and 6.3-inch).

![The sample's three app screens before they go into the bezel: Truck, Donuts, Orders](images/raw-screens.jpg)

Below is the search result image (3840×2560). Like the header at the top of the page (3840×1646), it is rendered from the sample's truck artwork, app name, donut artwork and colors. The app icon is not used: the App Store shows it right below the header.

![Search result image rendered from the Food Truck sample](images/search.jpg)

Each export comes with review images. Left: the safe area as a dotted line (content spilling out of it gets a red box). Right: everything outside the safe area darkened, since devices may crop it. On iPhone, the app name and Get button appear right below the header, not over it.

![Safe area review images of the header](images/header-safe-area.jpg)

## Install

```sh
claude plugin marketplace add go5go69/app-store-assets
claude plugin install app-store-assets@app-store-assets
```

### Updating

Auto-update is off at first. We recommend turning it on once, right after installing: in Claude Code, run `/plugin`, open the **Marketplaces** tab, select `app-store-assets`, and choose **Turn on auto-update**.

To update by hand:

```sh
claude plugin marketplace update app-store-assets
claude plugin update app-store-assets@app-store-assets
```

In sessions that are already open, run `/reload-plugins` or restart Claude Code to use the new version.

### Requirements

- **macOS only.** Images are rendered with headless Google Chrome from `/Applications`, bezel DMGs are opened with `hdiutil`, and screens are captured with the iOS Simulator (`xcrun simctl`).
- Python 3.9 or later with [Pillow](https://pypi.org/project/Pillow/) (tested with Python 3.10 and Pillow 10.2). The `python3` that comes with Xcode has no Pillow: `python3 -m pip install --user Pillow`. Homebrew's `python3` refuses pip installs ("externally-managed-environment"): use `brew install pillow` or a virtual environment instead.
- Google Chrome, Chromium, or Playwright's Chromium. If none is found, put the path in `"chrome"` in the config.
- Xcode, when the app's code is at hand: to check whether the app runs on iPad, to draw screens from SwiftUI code, and to capture the app's screens together in the Simulator. Not needed for header and search result images, or when you bring your own screen captures.
- A network connection, to download bezels and to survey other apps' headers.

## Use

Ask in your own words, inside your app's repository or anywhere else:

> Make a product page header and a search result image for my app.

> Make App Store screenshots for this app.

Or call a skill by name:

| Skill | Makes |
| --- | --- |
| `/app-store-assets:creative-assets` | Product page header (3840×1646) and search result (3840×2560) images, or one universal image (5244×2950). Shown on iOS 27 and later |
| `/app-store-assets:screenshots` | Screenshots: the app's screen in Apple's iPhone / iPad bezel, or frameless (tilted, turned in perspective or running off the bottom), with a caption outside it. iPhone 6.9", 6.5", 6.3", 6.1" and iPad 13" |

Claude asks before it starts (which devices, where the working folder goes, which captions) and, once the screens are in, how to present them (from an image of your screen in every form), then writes a `config.json` and renders from it. Both skills share one working folder (by default `~/Desktop/<AppName>_v<version>_store/`, with `source/` for assets and the config and `store_assets/` for the output) and one `config.json`, so a later release starts from the previous one.

Headlines and the text below them use your app's own font when its files are in the app's code. If the code is not at hand, or the app loads its font from the internet, give Claude the font files (OTF or TTF). Otherwise the system font for the language is used.

The app's screens (the images that go into the bezel) come from one of three places, picked per screen:

1. **Drawn from code.** With the code at hand, Claude reads it and builds the real screens with made-up data. Guides exist for SwiftUI and Flutter apps.
2. **Your own images.** Checked for size, aspect ratio and transparency before use.
3. **Taken together in the Simulator.** You bring up each screen; Claude sets the status bar to 9:41 with full signal and takes the shot.

## Try the sample

The plugin includes a sample based on Food Truck. It renders without an app of your own. You need Pillow and Google Chrome (see "Requirements" above). The `python3` that comes with Xcode has no Pillow, so install it first:

```sh
python3 -m pip install --user Pillow
```

If pip stops with "externally-managed-environment" (Homebrew's `python3`), use `brew install pillow` or a virtual environment instead.

Header and search result images need no bezels, so start there:

```sh
git clone https://github.com/go5go69/app-store-assets.git
PLUGIN="$PWD/app-store-assets/plugins/app-store-assets"
mkdir -p ~/Desktop/FoodTruck_sample_store
cp -R "$PLUGIN/examples/sample" ~/Desktop/FoodTruck_sample_store/source
cd ~/Desktop/FoodTruck_sample_store/source
python3 "$PLUGIN/scripts/render.py" config.json --only creatives
```

The images land in `~/Desktop/FoodTruck_sample_store/store_assets/`: `header_3840x1646.png`, `search_3840x2560.png`, and the `_preview_*.png` review images. Rendering takes under a minute.

The frameless screenshots need no bezels either:

```sh
python3 "$PLUGIN/scripts/render.py" config_frameless.json
```

They land in `~/Desktop/FoodTruck_sample_store/store_assets_frameless/`: the same three screens without a device, running off the bottom, the first two joined into one picture and an order row enlarged on the last.

For the screenshots in the bezel, first download the iPhone bezels from Apple (see "Bezels" below). Without `--accept-license`, the script only shows the license terms and downloads nothing:

```sh
"$PLUGIN/scripts/fetch_bezels.sh" Bezel-iPhone-18
```

Read the terms. Only if you agree to them, download the bezels:

```sh
"$PLUGIN/scripts/fetch_bezels.sh" Bezel-iPhone-18 --accept-license
```

Then render the screenshots:

```sh
python3 "$PLUGIN/scripts/render.py" config.json --only slides
```

This writes three screenshots each to `screenshots_6.9inch/` and `screenshots_6.3inch/`, with a `_preview_screenshots_*.png` showing each set side by side.

## Bezels

Apple's device bezels come from [Apple Design Resources](https://developer.apple.com/design/resources/) under the Apple Design Resources License, which does not allow redistributing them. So this plugin does not include them: you download them yourself with `scripts/fetch_bezels.sh <DMG name> --accept-license` (for example `Bezel-iPhone-18`, `"Bezel-iPad-Pro-(M5)"`). Passing `--accept-license` means **you** agree to that license. When Claude is about to run it for you, it asks first.

The license allows using the bezels to make mock-ups of apps for Apple's platforms and showing them in images. Do not put the bezel files in a repository or anything you distribute.

Bezels and a small cache are kept in `~/Library/Application Support/app-store-assets/` (`bezels/`, `cache/`), shared by every project on the Mac. Set `APP_STORE_ASSETS_HOME` to use another folder. `fetch_bezels.sh --list` shows what is there.

## Header survey

Before proposing header compositions, the `creative-assets` skill can look at the headers of popular apps in the same genre (`scripts/fetch_headers.py`). It reads rankings from Apple's public RSS feed and headers from data embedded in the web pages of the App Store. Neither is a documented interface, so the survey may stop working at any time; the skill then proposes compositions without it.

The downloaded images belong to other developers. They stay in your working folder as reference for composition only: do not copy their artwork or layout, and do not share them.

## Limitations

- **No video.** Headers and search results may also be short videos, and screenshots can come with app previews; this plugin makes still images only.
- **Portrait screenshots only**, for iPhone and iPad. iPhone Duo is not supported yet. No Mac, Apple Watch, Apple TV or Apple Vision Pro screenshots.
- **The bezel stays as Apple ships it**, following Apple's marketing guidelines: devices are not tilted, cropped, overlapped or covered with text, and captions go outside the device. Tilting and running off the edge are done frameless only, and no device is drawn around a frameless screen.
- **Frameless comes in six fixed forms**: upright card, running off the bottom, tilted, tilted and running off the bottom, turned in perspective (depth), turned in perspective and running off the bottom. The depth forms show the flat screen only, never a device with thickness or sides. Two neighboring screenshots can also be joined into one picture, in two fixed forms: the two screenshots as tilted cards, one running across the seam over the other, or a background that runs on. No free placement.
- **A UI callout enlarges one part of the same screenshot** over an upright frameless card, across the screen or over one side, one per slide, in a fixed look. It cannot add UI that is not on the screen, and it is not used on the bezel or on tilted cards.
- Drawing screens from code has guides for SwiftUI and Flutter only. Other apps use their own screen captures or the Simulator.
- Claude does not tap through your app to reach screens. When screens come from the Simulator, you bring them up.
- Header and search result images are checked against Apple's template safe area only. Check the final look in the App Store Connect preview.

## Privacy and security

The plugin collects no data about you and has no server, analytics or telemetry. Which sites it fetches from and what the requests contain: [`PRIVACY.md`](PRIVACY.md). To report a security problem privately: [`SECURITY.md`](SECURITY.md).

## Repository layout

```
.claude-plugin/marketplace.json            marketplace manifest
plugins/app-store-assets/
  README.md                                short description that ships with the plugin
  skills/screenshots/SKILL.md              screenshots skill
  skills/screenshots/references/           details of each step, read when needed, and guides for drawing screens from code (SwiftUI, Flutter)
  skills/creative-assets/SKILL.md          header and search result skill
  skills/creative-assets/references/       details of each step, read when needed
  scripts/                                 render.py, check_screenshots.py, fetch_bezels.sh, fetch_headers.py, ...
  templates/                               HTML layouts for screenshots and header / search images
  references/specs.md                      App Store image specs, with sources and the date checked
  examples/                                example configs, and sample/ (the Food Truck sample)
images/                                    images used in this README
```

## Trademarks and the sample

This project is not made, endorsed or sponsored by Apple, and is not affiliated with Apple. Apple, App Store, iPhone, iPad, Xcode and other Apple names are trademarks of Apple Inc., used here only to say what the plugin works with.

The sample and the images on this page are based on Food Truck, sample code by Apple (MIT License, © 2023 Apple Inc.). Food Truck is not an app on the App Store, and these are not Apple's store images. Source, license and what was changed: [`plugins/app-store-assets/examples/sample/NOTICE.md`](plugins/app-store-assets/examples/sample/NOTICE.md).

## License

MIT. Food Truck's own license is in [`LICENSE-FoodTruck.txt`](plugins/app-store-assets/examples/sample/LICENSE-FoodTruck.txt). Apple's bezels are not part of this repository and stay under Apple's license.
