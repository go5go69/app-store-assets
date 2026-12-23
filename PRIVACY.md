# Privacy policy

Last updated: 2026-12-24

This policy covers the `app-store-assets` plugin for Claude Code.

**The plugin does not collect or share data about you.** Its developer runs no server for it and receives nothing from it. There are no accounts, analytics, telemetry or advertising.

## What stays on your Mac

- Your logos, screen captures, captions, settings file and the finished images, in the working folder you choose
- Apple's bezels and a small cache, in `~/Library/Application Support/app-store-assets/` (or the folder set in `APP_STORE_ASSETS_HOME`)
- Temporary files made while rendering, in your Mac's temporary folder. The rendering script deletes them when it ends, unless it is run with `--keep-work`

The plugin's scripts upload none of these. The files stay until you delete them.

## What is sent, and to whom

The plugin's scripts and instructions fetch files from the sites below. Like any web request, each one shows the site your IP address. The requests contain no name, email address or account, and none of your images or text.

| Site | What the request contains | Why |
| --- | --- | --- |
| `itunes.apple.com` (Apple) | Country and genre codes, and an App Store app ID when the genre is looked up from an app (this can be your own app's ID) | To read the ranking of popular apps |
| `apps.apple.com` and Apple's image servers | The App Store app IDs of the apps being looked at, and the country | To read those apps' product page headers |
| `devimages-cdn.apple.com` (Apple) | The name of the bezel file | To download Apple's bezels, after you agree to Apple's license |
| `developer.apple.com` (Apple) | The address of the page | To check the current image specifications and bezel names |
| `fonts.gstatic.com` (Google) | The address of the font file | To download fonts your Flutter app uses, when it does not bundle them |

Requests to `itunes.apple.com`, `apps.apple.com` and Apple's image servers also carry a language setting for the chosen country and a fixed browser identification (Safari on a Mac) that is the same for every user.

## Other software involved

- **Claude.** Claude reads your request, your app's code and the images needed for the work, as it does for any task. Anthropic's terms and [privacy policy](https://www.anthropic.com/legal/privacy) apply to that
- **Google Chrome.** The plugin renders files on your Mac with Chrome, using a temporary profile that is deleted afterwards. When Chrome starts, it makes connections of its own to Google, such as update checks. The plugin does not add your content to them. [Google's privacy policy](https://policies.google.com/privacy) applies
- **Xcode and Flutter.** When your app is built to draw its screens, these tools may download the packages your project depends on, and your app may make its own connections while it runs in the Simulator
- **Apple.** Apple's [privacy policy](https://www.apple.com/legal/privacy/) applies to the requests to Apple listed above

If you put web addresses in the HTML or CSS of your own settings file, Chrome loads them when rendering.

## Changes and questions

Changes to this policy are made in this file, and its history is public in this repository. Ask questions in [GitHub issues](https://github.com/go5go69/app-store-assets/issues). Issues are public, so do not include private information.
