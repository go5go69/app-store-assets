# app-store-assets

English | [日本語](README.ja.md)

**Product page headers and search result images for the App Store's new creative-asset slots (iOS 27), plus iPhone and iPad screenshots on a 3D phone or tablet, or in Apple's official device bezels — at the exact pixel sizes App Store Connect asks for.**

![Three iPhone 6.9-inch screenshots rendered from the Food Truck sample on a 3D phone, each with a caption: one large tilted phone running across the first two, with a smaller one leaning the other way behind it, and one facing front with an order row enlarged across it](images/screenshots-phone.jpg)

![Product page header rendered from the Food Truck sample](images/header.jpg)

![Three iPhone 6.9-inch screenshots rendered from the Food Truck sample without a device frame: the screens run off the bottom edge, the first two are joined into one picture, and the last one has an order row enlarged across it](images/screenshots-frameless.jpg)

For the header, Claude surveys the headers of popular apps in your app's genre and proposes compositions for you to choose from. The header and search result images need only a logo and colors. The same plugin makes your screenshots. Give Claude Code your app's code or screen captures you already have, pick the captions, and get upload-ready PNGs for iPhone and iPad: every size checked, no transparency. Your screens go on a 3D phone or tablet (generic ones, not an iPhone or iPad), tilted or facing front, light or dark to suit your background, or in Apple's official bezel, never tilted or covered. Once your screens are in, Claude shows one of them in these forms side by side, and you pick from that. If you would rather have no device frame, say so: the same forms work with the screen itself as a card with rounded corners.

> **Status: v0.3.** A Claude Code plugin with two skills, for iOS apps, on macOS. The images on this page come from the bundled sample, based on Apple's Food Truck sample code.

## What it looks like

![One screen of the sample in all thirteen forms, numbered 1 to 13. Top row: the official bezel, then six with the 3D phone. Bottom row: the same six without a device](images/layouts.jpg)

Screenshots come in thirteen forms, shown above with the same screen: the official bezel, six with the 3D phone, and the same six without a device. Claude makes a sheet of the first seven from one of your screens, and you pick from it; ask for no device frame, and it shows the other six.

1. `bezel`: in the official bezel, upright and whole
2. `phone-front`: 3D phone, facing straight ahead, whole
3. `phone-front-bleed`: 3D phone, facing straight ahead and large, running off the bottom
4. `phone-tilt`: 3D phone, facing straight ahead, tilted, whole
5. `phone-tilt-bleed`: 3D phone, facing straight ahead, tilted and large, running off the bottom
6. `phone`: 3D phone, floating at an angle, whole
7. `phone-bleed`: 3D phone, turned to one side and large, running off the bottom
8. `card`: like 2, without a device
9. `bleed`: like 3, without a device
10. `tilt`: like 4, without a device
11. `tilt-bleed`: like 5, without a device
12. `depth`: turned to one side like 6, without a device
13. `depth-bleed`: like 7, without a device

The sample's three screens in the official bezel:

![Three iPhone 6.9-inch screenshots rendered from the Food Truck sample, each in Apple's bezel with a caption above it](images/screenshots.jpg)

The 3D phone was modeled for this plugin and is no real product. It faces right, left or straight ahead, and comes in silver or near black: the plugin measures your background and takes the one that stands out, the same for the whole set. iPad screenshots go on a 3D tablet made the same way, in the same six forms (see "iPad" below). Tilted and front-facing slides mix in one set: of the 3D phone screenshots at the top of the page, the first two are tilted (and joined, see below) and the last one is `phone-front-bleed`.

### iPad

![Three iPad 13-inch screenshots rendered from the Food Truck sample on a 3D tablet, each with a caption: the Truck screen on a tablet turned to the right, the Donuts screen on one turned to the left, and the Orders screen facing front with an order row enlarged across it](images/screenshots-ipad.jpg)

An app that also runs on iPad needs iPad 13-inch screenshots (2064×2752) as well. They come from the same settings file as the iPhone ones: the captions and colors stay, and the iPad screens go on the 3D tablet. These three are the sample's iPad screens, two tablets turned to one side and one facing front with an order row enlarged. The official bezel works for iPad too.

### Enlarged UI and joined slides

- **UI callout** (`callout`): one part of the same screen, enlarged over a 3D phone or tablet facing front or an upright frameless card, across it or over one side. The last 3D phone screenshot and the last frameless one at the top of the page enlarge an order row.
- **Joined slides** (`span`): two neighboring screenshots as one picture, a 3D phone or a tilted card running across the seam over the next one, or a background that runs on. At the top of the page, the first two screenshots are joined in both the 3D phone set and the frameless set.

At the top of the page: screenshots on the 3D phone, the product page header, and frameless screenshots (screenshots: iPhone 6.9-inch, 1320×2868 each, shown side by side), all rendered from the sample.

These screenshots were made from the three screens below. The screens are saved as images just as the app shows them (iPhone 6.9-inch, 1320×2868). The skill puts each one onto the 3D phone, into Apple's bezel, or sets it as a frameless card, places a caption above it, and exports every size you need (here 6.9-inch and 6.3-inch).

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
| `/app-store-assets:screenshots` | Screenshots: the app's screen in Apple's iPhone / iPad bezel, on a 3D phone or tablet, or frameless (tilted, turned in perspective or running off the bottom), with a caption outside it. iPhone 6.9", 6.5", 6.3", 6.1" and iPad 13" |

Claude asks before it starts (which devices, where the working folder goes, which captions) and, once the screens are in, how to present them (from an image of your screen in every form), then writes a `config.json` and renders from it. Both skills share one working folder (by default `~/Desktop/<AppName>_v<version>_store/`, with `source/` for assets and the config and `store_assets/` for the output) and one `config.json`, so a later release starts from the previous one.

Headlines and the text below them use your app's own font when its files are in the app's code. If the code is not at hand, or the app loads its font from the internet, give Claude the font files (OTF or TTF). Otherwise the system font for the language is used.

The app's screens (before they go into the bezel, onto the phone or on a card) come from one of three places, picked per screen:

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

Nor does the 3D phone:

```sh
python3 "$PLUGIN/scripts/render.py" config_phone.json
```

These land in `~/Desktop/FoodTruck_sample_store/store_assets_phone/`: two tilted phones, and one facing front with the order row enlarged across it. `screenshots_ipad13/` has the same three with the sample's iPad screens on the 3D tablet.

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
- **The bezel stays as Apple ships it**, following Apple's marketing guidelines: devices are not tilted, cropped, overlapped or covered with text, and captions go outside the device. Tilting and running off the edge are done with the 3D phone and tablet or frameless only.
- **The 3D phone and tablet are generic devices, not an iPhone or iPad**, in fixed poses: facing straight ahead, the same tilted, and turned to one side in two angles. iPhone screenshots go on the phone and iPad 13-inch ones on the tablet. Their shape, angles and light cannot be changed.
- **Frameless comes in six fixed forms**: upright card, running off the bottom, tilted, tilted and running off the bottom, turned in perspective (depth), turned in perspective and running off the bottom. The depth forms show the flat screen only, never a device with thickness or sides. Two neighboring screenshots can also be joined into one picture, in two fixed forms: the two screenshots as tilted cards (or on two 3D phones or tablets turned at an angle), one running across the seam over the other, or a background that runs on. No free placement.
- **A UI callout enlarges one part of the same screenshot** over an upright frameless card or a 3D phone or tablet facing straight ahead, across the screen or over one side, one per slide, in a fixed look. It cannot add UI that is not on the screen, and it is not used on the bezel, on tilted cards or on a 3D phone or tablet that is tilted or turned to one side.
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
  templates/                               HTML layouts for screenshots and header / search images, and the 3D phone's and tablet's images
  references/specs.md                      App Store image specs, with sources and the date checked
  examples/                                example configs, and sample/ (the Food Truck sample)
images/                                    images used in this README
```

## Trademarks and the sample

This project is not made, endorsed or sponsored by Apple, and is not affiliated with Apple. Apple, App Store, iPhone, iPad, Xcode and other Apple names are trademarks of Apple Inc., used here only to say what the plugin works with.

The sample and the images on this page are based on Food Truck, sample code by Apple (MIT License, © 2023 Apple Inc.). Food Truck is not an app on the App Store, and these are not Apple's store images. Source, license and what was changed: [`plugins/app-store-assets/examples/sample/NOTICE.md`](plugins/app-store-assets/examples/sample/NOTICE.md).

## License

MIT. Food Truck's own license is in [`LICENSE-FoodTruck.txt`](plugins/app-store-assets/examples/sample/LICENSE-FoodTruck.txt). Apple's bezels are not part of this repository and stay under Apple's license.
