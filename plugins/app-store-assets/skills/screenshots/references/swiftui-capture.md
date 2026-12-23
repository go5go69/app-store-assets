# SwiftUI apps: drawing screens from code

Use this in step 2 of SKILL.md, path 1 (draw from code). If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

Build the app's real screens with made-up data and have the app itself save them as images. The app is launched in the Simulator, but its screens are not operated. Once launched, the app builds the chosen screens one by one, saves them, and quits by itself.
Screens that need server data (timelines, etc.) and particular states (a sheet open, a recording in progress) can also be drawn this way.

This holds only a skeleton and the pitfalls every app hits. Data entry points, state management and what the outermost level passes down differ per app, so **read the code of the screens to show and adapt the skeleton to the app**.

The app's code is changed temporarily (one file added, one line added to the entry point). Do not commit. **Every line added contains the text `StoreShot`.** At the end, search for that text and confirm nothing is left (flow steps 1 and 6).

**Create a dedicated Simulator for drawing and delete it at the end.** If the user's Simulator has the same app installed, it would be overwritten and its data lost.

## Before checking supported devices (when `xcodebuild -showBuildSettings` fails)
This section is needed even when not drawing from code (using the user's images, taking them in the Simulator). It is the preparation for checking iPad support in step 1 of SKILL.md.

Usually nothing is needed. `xcodebuild` resolves package dependencies itself (the first time takes a few minutes). If it fails, follow the build instructions in the app's README (e.g. creating a config file that is not in the repository by copying its template).

## Flow
1. Check before changing anything
   - Use `git status --short -- <file> …` to see whether the files to be changed (the entry point, and any file where a line to stop startup work will be added) have uncommitted changes. **If they do, tell the user before changing anything.** It is best to have them commit first. If told to go ahead as is, save the changes with `git diff -- <file> … > <temp folder>/before.diff`
   - Save the output of `git status --short`
   - Check that `grep -rn StoreShot --include='*.swift' .` prints nothing (if the app already uses that text, the check in step 6 does not work; if it prints something, mark added lines with a different text)
   - Confirm the build succeeds **with nothing added** (step 1 of "Build and launch" below). If it does not, see the first item of "Pitfalls"
2. Read the code of the screens to show. Look for four things
   - The app's entry point (the `App` marked `@main`: its `init` and the content of `WindowGroup`)
   - What the outermost level passes to screens (`.environment(…)`, `.modelContainer(…)`, themes, values set in `.task` or `.onAppear`)
   - Where the screens read their data (models, Repositories, a mechanism for swapping dependencies, network clients)
   - What runs at startup (analytics, purchases, push notification permission, login, sync)
3. Write a temporary file `StoreShots.swift` (the skeleton below + the parts adapted to the app). Add it to the app target and add one line to the entry point. Every line added to other files also contains the text `StoreShot` (put `// StoreShot` on lines that are only `}`)
4. Build and launch. Draw just one screen first and open the image with Read to check it. Breakage and missing parts are covered in "Pitfalls". Draw the rest once it is fixed
5. There is no status bar, so overlay one taken from the Simulator ("Overlaying the status bar" below)
6. Restore. Delete `StoreShots.swift`, the added lines, and any config files created (e.g. copied from a template; if git ignores them they do not show in `git status`, so remember what was created). Delete the drawing Simulator (`xcrun simctl shutdown <UDID>; xcrun simctl delete <UDID>`). Then confirm all three of these
   - `grep -rn StoreShot --include='*.swift' .` prints nothing (no added lines left; `git status` alone cannot catch lines left in files that already had changes)
   - `git status --short` matches the output saved in step 1
   - If `before.diff` was saved in step 1, `git diff -- <same files> … | diff - <temp folder>/before.diff` prints nothing
7. Go back to "Check the collected images" in SKILL.md. Show the user the list of differences from the real device (including the names and text shown and their sources) before framing and exporting

## Export skeleton
Usable as is (2026-12-11, Xcode 27.1 and the iOS 27.0 Simulator: screens of two differently built apps were exported at iPhone 6.9-inch and iPad 13-inch).

```swift
// StoreShots.swift (temporary file; do not commit)
import SwiftUI
import UIKit

@MainActor
enum StoreShot {
  nonisolated static let outDir = ProcessInfo.processInfo.environment["STORE_SHOTS_OUT"]
  nonisolated static var enabled: Bool { outDir != nil }
  static let dark = ProcessInfo.processInfo.environment["STORE_SHOTS_DARK"] == "1"

  struct Failure: Error, CustomStringConvertible { let description: String }

  /// Called from the app's entry point. Does nothing unless an output folder (STORE_SHOTS_OUT) is given
  static func runIfRequested() {
    guard enabled else { return }
    setUp()
    Task { @MainActor in
      do {
        try await screens()
        exit(0)
      } catch {
        FileHandle.standardError.write(Data("StoreShot: \(error)\n".utf8))
        exit(1)
      }
    }
  }

  /// Builds one screen and saves it as PNG. settle: seconds to wait until it is drawn. act: actions before saving
  static func shot(
    _ name: String,
    settle: TimeInterval = 2,
    act: (@MainActor () async throws -> Void)? = nil,
    @ViewBuilder _ content: () -> some View
  ) async throws {
    var scene: UIWindowScene?
    for _ in 0..<100 where scene == nil {
      scene = UIApplication.shared.connectedScenes
        .compactMap { $0 as? UIWindowScene }
        .first { $0.activationState == .foregroundActive }
      if scene == nil { try await Task.sleep(for: .milliseconds(100)) }
    }
    guard let scene else { throw Failure(description: "the app's window never appeared") }

    let window = UIWindow(windowScene: scene)          // laid over the app's real screen
    window.windowLevel = .statusBar
    window.overrideUserInterfaceStyle = dark ? .dark : .light
    window.rootViewController = UIHostingController(rootView: content())
    window.makeKeyAndVisible()
    defer { window.isHidden = true }

    try await Task.sleep(for: .seconds(settle))
    if let act {
      try await act()
      try await Task.sleep(for: .seconds(settle))
    }

    let format = UIGraphicsImageRendererFormat(for: window.traitCollection)
    format.opaque = true
    let image = UIGraphicsImageRenderer(bounds: window.bounds, format: format).image { _ in
      window.drawHierarchy(in: window.bounds, afterScreenUpdates: true)
    }
    let pixels = [Int(image.size.width * image.scale), Int(image.size.height * image.scale)]
    guard [[1320, 2868], [2064, 2752]].contains(pixels) else {   // iPhone 6.9-inch / iPad 13-inch
      throw Failure(description: "\(pixels) is not a store size; check the Simulator's device model")
    }
    try image.pngData()!.write(to: URL(fileURLWithPath: outDir!).appendingPathComponent("\(name).png"))
  }
}
```

## Parts written per app
`setUp()` and `screens()` are written per app, further down in the same `StoreShots.swift`. Below is the shape.

```swift
import <module with the screens and models>          // when screens live in a Swift package; @testable import to use internal types

extension StoreShot {
  // Called once, before the app's screens are created. Swap data entry points for made-up ones
  static func setUp() {
    <use the dependency-swapping mechanism to make storage, clock and network made-up>
    <if server data is needed, register StubServer below>
  }

  // Draw screens in order. Pass the app's outermost view (the same as WindowGroup's content)
  static func screens() async throws {
    try await shot("home") {
      <the app's outermost view>(<model filled with made-up data>)
        <the same .environment(…) etc. as the outermost level>
    }
    try await shot("detail", settle: 4) { … }                                  // a screen with long loading or animation
    try await shot("add", act: { <model>.addButtonTapped() }) { … }            // the state after an action
  }
}
```

At the entry point, add one line at the start of `init` of the `App` marked `@main` (if there is no `init`, add `init() { StoreShot.runIfRequested() }`).

```swift
  init() {
    StoreShot.runIfRequested()
    …
```

**For screens that need server data**, swap the network for data made locally. Writing JSON in the same shape the server returns means the screen code needs no changes.

```swift
final class StubServer: URLProtocol {              // if the project defaults to MainActor, prefix with nonisolated
  nonisolated(unsafe) static var respond: (URL) -> Data? = { _ in nil }   // URLs that return nil get 404
  override class func canInit(with request: URLRequest) -> Bool { true }
  override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }
  override func startLoading() {
    let url = request.url!
    let body = Self.respond(url)
    let response = HTTPURLResponse(url: url, statusCode: body == nil ? 404 : 200, httpVersion: nil, headerFields: nil)!
    client?.urlProtocol(self, didReceive: response, cacheStoragePolicy: .notAllowed)
    client?.urlProtocol(self, didLoad: body ?? Data("{}".utf8))
    client?.urlProtocolDidFinishLoading(self)
  }
  override func stopLoading() {}
}

// in setUp()
StubServer.respond = { url in
  if url.path.hasSuffix("/timelines/home") { return <made-up posts JSON> }
  if url.path.hasSuffix(".png") { return <PNG of a picture drawn on the spot> }      // avatars, photos
  return nil
}
URLProtocol.registerClass(StubServer.self)                 // works for networking that uses URLSession.shared
// for the app's own URLSession or image libraries, pass [StubServer.self] to that URLSessionConfiguration's protocolClasses
```

## Build and launch
Create a dedicated Simulator for drawing (0). Do not use the user's Simulators. Use store-size models (iPhone: the 6.9-inch Pro Max; iPad: iPad Pro 13-inch). If iPad is needed too, create an iPad one as well and repeat 2–4 (no need to rebuild).

```sh
# 0. Create a dedicated Simulator for drawing, named so it is clearly for drawing
xcrun simctl list devicetypes | grep -E 'Pro Max|iPad Pro 13'   # model names; take the newest
xcrun simctl list runtimes | grep iOS                            # iOS version IDs
UDID=$(xcrun simctl create "StoreShots iPhone 6.9" "<model name>" <iOS version ID>)   # for iPad, "StoreShots iPad 13"
# 1. Build (the first time takes a few minutes; -derivedDataPath outside the repository)
xcodebuild build -project <name>.xcodeproj -scheme <scheme> \
  -destination 'platform=iOS Simulator,id=<UDID>' -derivedDataPath <temp folder>/dd
# 2. The built app and its bundle ID
APP=$(find <temp folder>/dd/Build/Products -maxdepth 2 -name '*.app' | head -1)
BUNDLE_ID=$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$APP/Info.plist")
# 3. Install in the Simulator
xcrun simctl boot <UDID>; xcrun simctl bootstatus <UDID> -b
xcrun simctl install <UDID> "$APP"
# 4. Launch. Does not return until the app has saved everything and quit
SIMCTL_CHILD_STORE_SHOTS_OUT=<absolute output path> \
  xcrun simctl launch --console --terminate-running-process <UDID> "$BUNDLE_ID" -AppleLanguages "(ja)" -AppleLocale ja_JP
```

- `-AppleLanguages` and `-AppleLocale` set the app's display language and region. Match the language of the store listing (for English, `"(en)"` and `en_US`)
- For dark mode screens, also add `SIMCTL_CHILD_STORE_SHOTS_DARK=1` and draw into a separate output folder
- **Even if the app crashes midway, step 4 exits with 0.** Check whether images appeared in the output folder. The reason for a crash is in step 4's output (`Fatal error: …`, `StoreShot: …`)
- If step 4 never returns, it is stuck in `screens()`. Stop it with `xcrun simctl terminate <UDID> "$BUNDLE_ID"` and read the output

## Pitfalls
- **The build fails with nothing added** (compile errors with a new Xcode, link errors in dependency packages, etc.): a problem on the app's side; do not dig into it. Tell the user and switch to path 2 or 3. Link errors with `Undefined symbols` from inside dependency packages may go away by adding `SWIFT_COMPILATION_MODE=wholemodule` at the end of the build line
- **Adding `StoreShots.swift` to the target**: if `<name>.xcodeproj/project.pbxproj` has a `PBXFileSystemSynchronizedRootGroup`, placing it in the app's source folder adds it. Otherwise, append the whole skeleton to the end of the entry-point file (the one with `@main`) (`import` may be on a line in the middle). Do not edit `project.pbxproj`
- **Do not draw inside tests.** In tests not hosted by the app (Swift package tests, etc.), `drawHierarchy` draws nothing, text, colors and images in the app bundle cannot be read (text shows as keys), and the glass background of toolbars and tab bars does not show
- **The app's real screens also launch normally underneath.** For anything at startup that sends data out or touches production data (analytics, purchases, push notification registration, login, sync), temporarily add `if StoreShot.enabled { return }` before that line to stop it. To keep the real screens from being created at all, temporarily wrap `WindowGroup`'s content in `if StoreShot.enabled { Color.clear } else { … }`. These lines contain `StoreShot`, so the search in flow step 6 catches any left behind
- **Do not touch real servers.** End made-up server names in `.example`, like `social.example` (reserved never to exist). Having `StubServer` log requests helps check that only the intended paths were called
- **Crash: `No Observable object of type … found`** (a missing environment object): pass the same `.environment(…)`, `.environmentObject(…)` and `.modelContainer(…)` as the outermost level. For things SwiftUI passes automatically (the `UIApplicationDelegateAdaptor` delegate, etc.), create them yourself and pass them
- **Only some parts are missing** (images, badges, etc.): a value set by the outermost `.task` or `.onAppear` (not networking) is missing. Set the same value. Do not include a `.task` that starts networking or observation itself
- **Images are missing** (avatars, photos): images also arrive over the network. Have `StubServer` return a picture drawn on the spot. Do not use URLs of real images
- **Still loading, or midway through an entry animation**: increase `settle` (`shot("…", settle: 5)`)
- **States after interaction** (sheets, alerts, text entered, a screen pushed): first, create them through model state (set the navigation path or the property for the presented sheet and pass it). Only when that is not possible, call model methods in `act`
- **Dark mode does not apply**: for apps that switch themes with their own mechanism, switch that entry point according to `StoreShot.dark` in `setUp()`
- **A type with the same name exists** (`Duration`, etc.): types in the app or packages may hide standard ones. Qualify with the module name, as in `Swift.Duration`
- **What does not show**: the keyboard, system permission dialogs, the status bar and the home indicator. Other processes draw them, so this method cannot capture them. Maps, video and camera screens may come out empty. **They look different from the real device**, so add them to the list of differences. The same goes for anything stopped (ads, purchase UI, etc.) and anything `StubServer` returned empty (0 notifications, etc.)
- **Debug indicators**: this is a Debug build, so `#if DEBUG` banners or buttons may show. If they do, stop that display temporarily as well
- **System-provided parts stay in the Simulator's language** even with `-AppleLanguages` set (e.g. `SiriTipView`). Leave that screen out, or add it to the list of differences
- **iPad**: drawn with the iPad layout (a sidebar or second column appears). Prepare made-up data for what the second column shows too
- **What the app writes** (settings, files, keychain) disappears with the drawing Simulator in flow step 6
- **`xcrun simctl create` fails with `Incompatible device`**: that iOS version does not have that model (the newest version does not always support the newest model). Create it with the previous version
- **Made-up data**: choose names and text in the order of "Where made-up names and text come from" in SKILL.md (project rules → names the app shows publicly → common first names). Do not reuse names from test data as is. Actual content such as prompts and items is taken from what the app really contains. Make dates and times relative to now (so they show as "3 minutes ago")

## Overlaying the status bar
1. In the same dedicated Simulator used for drawing, set the status bar, switch to **dark mode**, and take a screen whose top is black (the Settings app)
   ```sh
   xcrun simctl status_bar <UDID> override --time 9:41 --dataNetwork wifi --wifiMode active --wifiBars 3 \
     --cellularMode active --cellularBars 4 --batteryState discharging --batteryLevel 100
   xcrun simctl ui <UDID> appearance dark; sleep 2
   xcrun simctl launch <UDID> com.apple.Preferences; sleep 6
   xcrun simctl io <UDID> screenshot status_bar_source.png
   ```
   - Open the image with Read and check it is a white status bar on black. Taken right after switching to dark mode, it may still be on white
   - `--batteryState charged` shows the green charging icon; `discharging` shows the normal full battery
   - On iPad, the date appears next to the time. Its language is the Simulator's language setting, not the app's. If it differs from the app's language, add it to the list of differences
2. Overlay: `python3 <scripts>/overlay_status_bar.py status_bar_source.png <height> <black|white> in.png out.png …` (`<scripts>` is the script location given at the top of SKILL.md)
   - Height is about 200 for iPhone 6.9-inch and 58 for iPad 13-inch. black for light screens, white for dark screens
3. When done shooting, delete the Simulator in flow step 6 (the status bar override and dark mode setting go with it)

**Next:** when the screens are drawn (and the status bar overlaid), go back to `raw-screenshots.md` in this folder for the rest of step 2 of SKILL.md: show the list of differences from the real device and the names and text with their sources, and check the collected images. Then step 3 (open `forms.md`).
