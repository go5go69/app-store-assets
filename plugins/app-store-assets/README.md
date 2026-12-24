# app-store-assets

Makes product page headers and search result images for the App Store's creative-asset slots (iOS 27 and later), plus App Store screenshots for iPhone and iPad, as still images at the pixel sizes App Store Connect asks for. You describe what you want; Claude proposes, you choose, and the plugin renders PNG files on your Mac.

![Three iPhone screenshots rendered from the bundled Food Truck sample on a 3D phone, each with a caption: a large tilted phone running across the first two, and one facing front with an order row enlarged across it](images/screenshots-phone.jpg)

![Product page header rendered from the same sample](images/header.jpg)

**It works only on macOS, and needs Google Chrome and Python 3.9 or later with Pillow.** It runs scripts on your Mac, so use it in Claude Code there. It does not work in chat or on Windows or Linux.

## What you need

- **macOS**
- **Google Chrome** (or Chromium). The images are drawn with it, without opening a window
- **Python 3.9 or later with [Pillow](https://pypi.org/project/Pillow/)**. If Pillow is missing, the scripts stop and print the install command that fits your Python. The skills tell Claude to ask you before installing anything
- **Xcode**, only for screenshots: to check whether the app runs on iPad, to draw screens from SwiftUI code, or to capture them in the Simulator
- **Flutter**, only to draw screens from a Flutter app's code

Headers and search result images need only a logo (or the app's name) and your colors.

## Install

In Claude Code 2.1.275 or later:

```
/plugin install app-store-assets --marketplace go5go69/app-store-assets
```

For older versions and for updates, see [the project's README](https://github.com/go5go69/app-store-assets#install).

## Examples

Ask in your own words:

1. > Make a product page header for my app. The logo is in the assets folder and the brand color is dark green.

   Claude looks at the headers of popular apps in your genre, proposes two or three compositions, and renders the one you choose (3840×1646), with review images that show the safe area.
2. > Make a search result image that matches the header.

   Renders the 3840×2560 image from the same settings file.
3. > Make App Store screenshots for this app, for iPhone and iPad.

   Claude reads the app's code and draws its screens with made-up data (SwiftUI and Flutter), proposes captions, shows one of your screens on a 3D device and in Apple's bezel, and renders the set you choose. If you would rather have no device frame, say so: the same layouts work without one.
4. > Put these screen captures in an iPhone frame and add short captions.

   Checks the size and transparency of your images, then places them in Apple's bezel with the caption outside the device.
5. > Show my screens on a 3D phone and tablet.

   Puts iPhone screens on the bundled 3D phone and iPad screens on the 3D tablet, generic ones that are no real products, light or dark to suit the background. Turned, tilted and front-facing slides can be mixed, and a part of the UI enlarged over the front-facing ones.

You can also call the skills by name: `/app-store-assets:creative-assets` (headers and search results) and `/app-store-assets:screenshots`.

## What it runs on your Mac

There are no hooks, MCP servers or background services. Claude runs these only while working on your request:

- **The plugin's own scripts** (Python and one shell script, all readable source): rendering, checking image sizes, painting a status bar, the header survey and the bezel download
- **Google Chrome, headless**, to turn local HTML pages into PNG files. It uses a temporary profile that is deleted afterwards, not your own Chrome profile
- **`hdiutil` and `curl`**, to download and open Apple's bezel disk image, only after you agree (see below)
- **`xcodebuild` and `xcrun simctl`**, for screenshots from an Xcode project: reading build settings, building the app, and creating, setting up and capturing a Simulator
- **`flutter pub get`, `flutter build ios --config-only` and `flutter test`**, for screenshots from a Flutter project

To draw screens from code, Claude temporarily adds drawing code to your project, and the skill tells it to remove that code and check with `git status` afterwards.

Files are written to a working folder you choose (by default on the Desktop), to temporary folders, and to `~/Library/Application Support/app-store-assets/` for bezels and a small cache.

## What it fetches from the internet

| What | From | When |
| --- | --- | --- |
| App rankings, app genres, product pages and header images of other apps | Apple: `itunes.apple.com`, `apps.apple.com` and Apple's image servers | The survey before a header is proposed |
| Device bezels (a disk image) | Apple: `devimages-cdn.apple.com` | Only if you choose the bezel and agree to Apple's license |
| Current image specifications | Apple: `developer.apple.com` | When the bundled summary is more than 30 days old, or to find a bezel's file name |
| Fonts your Flutter app uses | Google Fonts: `fonts.gstatic.com` | Only for Flutter apps that load Google Fonts and do not bundle them |
| Packages your own project depends on | Wherever your project gets them | When Xcode or Flutter resolves them to build your app |

Google Chrome also makes connections of its own to Google when it starts, such as update checks. The pages it renders are files on your Mac.

**Other apps' headers.** The survey downloads the headers of popular apps so that Claude can describe what is common in your genre. These images belong to other developers. They are used only as reference for composition, stay in your working folder, and the plugin does not put them into your images. The rankings come from Apple's public RSS feed and the headers from data in the App Store's web pages, which is not a documented interface, so the survey can stop working. Claude can propose compositions without it: tell it to skip the survey if you prefer.

**Apple's bezels.** They are not included, because Apple's license does not allow redistributing them. If you choose the bezel, Claude asks whether you agree to the Apple Design Resources License before downloading. Only then does it run the download script with `--accept-license`, which answers "agree" to the license prompt of the disk image for you. Without that option the script downloads nothing. Frameless screenshots, headers and search result images need no bezels.

## Privacy

The plugin collects no data about you and has no server, account, analytics or telemetry. What is sent to the sites above, and what stays on your Mac, is in the [privacy policy](https://github.com/go5go69/app-store-assets/blob/main/PRIVACY.md).

## Limits

- Still images only, no video. Portrait screenshots only, for iPhone and iPad
- It does not upload anything to App Store Connect. You do that, and Apple reviews the images

## Help

- When something fails, the scripts say what is wrong and what to do. Ask Claude to look at the message: both skills have a troubleshooting section
- Full guide, with a sample to try: [the project's README](https://github.com/go5go69/app-store-assets#readme)
- Questions and bugs: [GitHub issues](https://github.com/go5go69/app-store-assets/issues)
- Security problems: report them privately, as described in the [security policy](https://github.com/go5go69/app-store-assets/blob/main/SECURITY.md)

## License and trademarks

MIT. The sample and the images on this page are based on Food Truck, sample code by Apple (MIT License, © 2023 Apple Inc.); its source and license are in the sample's [notice](examples/sample/NOTICE.md).

This project is not made, endorsed or sponsored by Apple, and is not affiliated with Apple. Apple, App Store, iPhone, iPad and Xcode are trademarks of Apple Inc., used here only to say what the plugin works with.
