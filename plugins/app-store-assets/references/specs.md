# App Store image specs (checked 2026-12-16)

Within 30 days of the date above, no need to recheck. Past that, check the official pages for changes and tell the user what differs (do not edit this installed file or `scripts/render.py`; fixing them is for the plugin's maintainers).

## Screenshots (iPhone)
Source: https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/

- 1–10 per size. `.jpeg` / `.jpg` / `.png`. **No alpha channel or transparency**
- If the UI is the same across sizes, providing only the largest required size is enough; App Store Connect scales it down for smaller sizes
- "Required" on the official page is at least one Dynamic Island (medium). Without Dynamic Island (large), Face ID (large) is also needed. To be safe, provide both 6.9 and 6.3

| Class | Main models | Portrait size | `render.py` key |
|---|---|---|---|
| Dynamic Island (large) | iPhone 18 Pro Max, 17 Pro Max, Air, etc. | 1320×2868 / 1290×2796 / 1260×2736 | `6.9` = 1320×2868 |
| Face ID (large) | 14 Plus, 13/12/11 Pro Max, etc. | 1284×2778 / 1242×2688 | `6.5` = 1284×2778 |
| Dynamic Island (medium) | iPhone 18 Pro, 17 Pro, 17, 16, etc. | 1206×2622 / 1179×2556 | `6.3` = 1206×2622, `6.1` = 1179×2556 |
| iPhone Duo | iPhone Duo | outer 1398×2034, inner 2007×2853 | Not supported (bezel is Bezel-iPhone-Duo.dmg) |

- iPhone Duo: **required from April 2027 for apps built with the iOS 27.1 SDK or later**. Providing it adds a Duo badge to the product page
- Apps that run on iPad also require iPad 13-inch (2064×2752 or 2048×2732; 11-inch etc. are scaled down from 13-inch). The bezel is "iPad Pro (M5) 13\"" in Bezel-iPad-Pro-(M5).dmg. The `render.py` key is `ipad13` (check Xcode's `TARGETED_DEVICE_FAMILY` with `xcodebuild -showBuildSettings`; reading the pbxproj by eye is error-prone)
- Search results show up to 3 screenshots depending on orientation (when no search result asset is registered; source: the asset best-practices page)

## Header and search results (creative assets)
Sources: https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications , https://developer.apple.com/help/app-store-connect/manage-app-information/manage-your-app-store-assets , https://developer.apple.com/news/?id=ljpl7kyn , https://developer.apple.com/app-store/asset-best-practices/

Optional slots available in App Store Connect since 2026-10. Shown only on iOS 27 / iPadOS 27 and later.

| Slot | Aspect ratio | Size | Format |
|---|---|---|---|
| Product page header | 21:9 | 3840×1646 | **png only** |
| Search results | 3:2 | 1920×1280 to 3840×2560 | jpeg / jpg / png |
| Universal (usable for both) | 16:9 | 5244×2950 | **png only** |

`render.py` always writes PNG, so its output fits every slot.

- Video is also allowed: header 21:9 3840×1646, search results 3:2. 30/60 fps, 5–30 seconds, mov/m4v/mp4, looping and muted by default (search results cannot be unmuted). There is no universal video; to use video for both, make two
- The option to use the header asset in search results ("Use header asset in search results" in App Store Connect) can be chosen only for universal assets. In App Store Connect, the slots are on the version's product page, on the Header and Search Results tab (Header / Search Results)
- No transparency
- **Safe area** ("Art safe area"): the specifications page lists it per slot, and the values match the "ART SAFE AREA" in Apple's template (linked from the best-practices page; the Sketch version, https://devimages-cdn.apple.com/design/resources/download/app-store/creative_assets-templates.sketch , is zip + JSON and can be read; both checked 2026-12-16). The specifications page gives the search results area for the maximum size (3840×2560). Values (x, y, width, height):

  | Slot | Whole | ART SAFE AREA |
  |---|---|---|
  | Universal | 5244×2950 | (1921, 660, 1402, 962). Centered horizontally; vertically 334px above center |
  | Header | 3840×1646 | (1097, 493, 1646, 661). Centered |
  | Search results | 3840×2560 | (836, 765, 2168, 1030). Centered |

  **Put what must be seen (logo, phrase) inside this area**; everything else is art and decoration that may be cut off. Decoration may cross the area's edge (details in "What goes where" in the `creative-assets` skill's SKILL.md). The outside is cropped by device and orientation. Compositions with several devices side by side do not fit
- **How the header shows on iPhone** (product pages of 3 apps on a 6.7-inch iPhone, 1290×2796, portrait, iOS 27, measured against the original header images; checked 2026-12-17). Apple's pages do not describe this:
  - The full height of the header shows, and about 92% of its width (about 4% is cut off on each side). It is drawn right below the status bar; behind the status bar, the top edge of the image is blurred and stretched
  - The app icon, app name and Get button appear **right below the header, not over it**. There is no fade or blur at the header's bottom edge
  - The back button (top left) and the share button (top right) sit over the header's top corners, down to about 20% of the image height. Keep anything important out of those corners
  - Not checked: iPad, iPhones of other sizes, and how the search results image is shown (what appears above or beside it). Keep what must be seen inside the safe area anyway: it is what Apple specifies for every device
- No prices, discounts, URLs, copyright symbols, unverifiable awards, names or logos of other platforms, or Apple awards. Content must suit a 4+ rating. Keep text short and localize it per language
- Subject to App Review (guideline 2.3.14, added on 2026-10-16: https://developer.apple.com/app-store/review/guidelines/ , https://developer.apple.com/news/?id=92th7e5i ). While the app has no approved version, assets go in the same submission as the first app version. After that, they can also be submitted on their own from the Asset Library (https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-assets-from-asset-library ), and approved assets can be published on a version already on the App Store without a new version

## Images of Apple products (bezels)
Sources: https://developer.apple.com/app-store/marketing/guidelines/#section-products , bezels: https://developer.apple.com/design/resources/ (Product Bezels; Bezel-iPhone-18.dmg, Bezel-iPad-Pro-(M5).dmg and Bezel-iPhone-Duo.dmg listed there on 2026-12-16)

- Use Apple-provided bezels "as is". Do not add reflections, shadows or highlights; do not crop, tilt, rotate or flip; do not cover any part
- Text goes beside the device (outside), never on top
- Use only the latest generation of devices, in the colors provided. At least 200px tall on screen
- Screen content shows the app actually in use. Use made-up account information. The status bar shows network, Wi-Fi and battery full
- Do not show next to other companies' devices
- Generic devices may be illustrated, without details unique to Apple products "such as the iPhone Home button, sensor housing, Ring/Silent switch, or volume controls" (checked 2026-12-24). The bundled 3D phone (the `phone…` layouts) is such a device (one long button on its left side, two on its right side, the reverse of an iPhone). So is the 3D tablet shown at the iPad size (two on its left side, one long one on its right side; an iPad 13-inch has its two volume buttons at the top of the right side, https://support.apple.com/guide/ipad/ , checked 2026-12-24). Add nothing to them
- Bezel license (Apple Design Resources License): only for creating UI mockups of apps for Apple's operating systems and showing them as images. Do not build bezels into products or redistribute them
