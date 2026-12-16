# Flutter apps: drawing screens from code

Build the app's real widgets with made-up data and save them as images inside a widget test. The app is not launched.
Screens that need several users connected or server data, and particular states (midway through revealing results, etc.), can also be drawn this way.

This holds only a skeleton and the pitfalls every app hits. Data entry points, state management and how screens are layered differ per app, so **read the code of the screens to show and adapt the skeleton to the app**.

If the repository pins its Flutter version with a tool, run `flutter` commands through it (e.g. `fvm flutter` when there is a `.fvmrc`).

## Before checking supported devices (when `xcodebuild -showBuildSettings` fails)
This section is needed even when not drawing from code (using the user's images, taking them in the Simulator). It is the preparation for checking iPad support in step 1 of SKILL.md.

In a freshly checked-out worktree, package resolution fails (`FlutterGeneratedPluginSwiftPackage doesn't exist`, etc.). `xcodebuild -workspace ios/Runner.xcworkspace -list` fails for the same reason. Run these two first. What they generate is ignored by git.

```sh
flutter pub get
flutter build ios --config-only   # for apps with flavors, add --flavor <flavor>
```

Flavor (scheme) and configuration names can be found even before this preparation with `xcodebuild -project ios/Runner.xcodeproj -list`.

## Flow
1. Read the code of the screens to show. Look for three things
   - Where the screen reads its data (Provider, Repository, Bloc, etc.). Replace it with made-up data
   - The app's outermost level (where `MaterialApp` is built). Look at the theme and what is layered on with `builder`
   - How long entry animations run
2. Write a temporary test, `test/store_screenshots_test.dart` (the skeleton below + the parts adapted to the app). **Do not commit it**
3. Draw just one screen first and open the image with Read to check it. Breakage like square boxes for text, black boxes for shadows, missing images or a leftover overlay is covered in "Pitfalls". Draw the rest once it is fixed
4. There is no status bar, so overlay one taken from the Simulator ("Overlaying the status bar" below)
5. Delete the test and confirm with `git status` that nothing is left
6. Go back to "Check the collected images" in SKILL.md. Show the user the list of differences from the real device (including the names and text shown and their sources) before framing and exporting

## Export skeleton
Usable as is (2026-12-10, Flutter 3.44: real app screens were exported at iPhone 6.9-inch and iPad 13-inch and the test passed).

```dart
// flutter test --dart-define=OUT=<absolute output path> [--dart-define=IPAD=true] [--dart-define=DARK=true] test/store_screenshots_test.dart
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

const outDir = String.fromEnvironment('OUT');
const ipad = bool.fromEnvironment('IPAD');

// Choose logical size × pixel ratio = the store's pixel size
//   iPhone 6.9-inch: 440×956pt @3x = 1320×2868 / iPad 13-inch: 1032×1376pt @2x = 2064×2752
const dpr = ipad ? 2.0 : 3.0;
const logical = ipad ? Size(1032, 1376) : Size(440, 956);
const topInset = ipad ? 24.0 : 62.0;     // status bar / Dynamic Island
const bottomInset = ipad ? 20.0 : 34.0;  // home indicator
const shotKey = ValueKey('shot');

// Load a font from files (call in setUpAll)
Future<void> loadFont(String family, List<String> files) async {
  final loader = FontLoader(family);
  for (final file in files) {
    loader.addFont(Future.value(ByteData.sublistView(File(file).readAsBytesSync())));
  }
  await loader.load();
}

// app: the app's outermost widget (including MaterialApp). settle: how long until entry animations finish.
// act: actions before saving (taps, input, re-sending data)
Future<void> shot(
  WidgetTester tester,
  String name,
  Widget app, {
  Duration settle = const Duration(seconds: 2),
  Future<void> Function()? act,
}) async {
  tester.view.physicalSize = logical * dpr;
  tester.view.devicePixelRatio = dpr;
  tester.view.padding = const FakeViewPadding(top: topInset * dpr, bottom: bottomInset * dpr);
  tester.view.viewPadding = const FakeViewPadding(top: topInset * dpr, bottom: bottomInset * dpr);
  addTearDown(tester.view.reset);
  Future<void> advance() async {                  // pumpAndSettle never ends if an animation keeps running
    for (var t = Duration.zero; t < settle; t += const Duration(milliseconds: 100)) {
      await tester.pump(const Duration(milliseconds: 100));
    }
  }

  debugDisableShadows = false;                    // by default, shadows are drawn as black boxes
  try {
    await tester.pumpWidget(RepaintBoundary(key: shotKey, child: app));
    await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 300)));  // images (Image.asset etc.) load in real time
    await advance();
    if (act != null) {
      await act();
      await advance();
    }
    final boundary = tester.renderObject<RenderRepaintBoundary>(find.byKey(shotKey));
    await tester.runAsync(() async {              // toImage runs in real time, so inside runAsync
      final image = await boundary.toImage(pixelRatio: dpr);
      final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
      File('$outDir/$name.png').writeAsBytesSync(bytes!.buffer.asUint8List());
    });
    await tester.pumpWidget(const SizedBox());    // leave no timers behind
  } finally {
    debugDisableShadows = true;                   // restore here; addTearDown is too late and the test fails
  }
}
```

## Parts written per app
The `app` passed to the skeleton's `shot()` and `main()` are written per app. Below is the shape. The state-management wrapper (`ProviderScope`) is for Riverpod; replace it with the app's own (Provider, Bloc, GetIt, etc.; no wrapper if there is none).

```dart
const dark = bool.fromEnvironment('DARK');   // when drawing dark mode screens

void main() {
  setUpAll(() async {
    await loadFont('<app font family>', ['assets/fonts/<file>.otf']);   // as in pubspec.yaml's fonts
    await loadFont('MaterialIcons', [
      '${Platform.environment['FLUTTER_ROOT']}/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf',
    ]);
  });

  Widget app(Widget home, {List overrides = const []}) => ProviderScope(   // match the app's state management
        overrides: [...overrides],             // Providers / Repositories returning made-up data
        child: MaterialApp(
          debugShowCheckedModeBanner: false,
          theme: <the app's theme>,              // the same as the app's MaterialApp
          darkTheme: <the app's dark theme>,
          themeMode: dark ? ThemeMode.dark : ThemeMode.light,
          builder: <the same layering as the app's builder>,  // only if the app layers things with builder
          home: home,
        ),
      );

  testWidgets('home', (tester) async {
    await shot(tester, 'home', app(const HomePage(), overrides: [...]));
  });
}
```

## Pitfalls
- **Do not use golden tests (`matchesGoldenFile`).** They produce small images at logical size (1x). Save with `toImage(pixelRatio:)` as in the skeleton
- **Load fonts.** Tests render text as squares (Ahem) by default. Load the app's fonts and icon fonts in `setUpAll`. A package's font family is `packages/<package>/<name>`
- **Emoji render as squares.** Load them with `loadFont('Emoji', ['/System/Library/Fonts/Apple Color Emoji.ttc'])` and add to the theme with `theme.copyWith(textTheme: theme.textTheme.apply(fontFamilyFallback: ['Emoji']))`
- **Shadows**: restore `debugDisableShadows` inside `shot()` as in the skeleton. Restoring it in `addTearDown` is too late for the end-of-test check and fails with "The value of a painting debug variable was changed by the test"
- **Things the app layers on with `builder`** (overlays, banners, stamps, etc.) do not show if the screen is just put in `home:`. Read the `builder` of the app's `MaterialApp(.router)` and write the same layering in `app`. Do not layer debug banners (flavor ribbons, etc.)
- **Entry animations linger** (a dark overlay, elements midway): advance longer than the animation, as in `shot(..., settle: const Duration(seconds: 8))`. Find the length in the code (for Lottie, `op ÷ fr` seconds in the json)
- **States after interaction** (text entered, a card selected, a tooltip closed): create them with `act`, as in `act: () => tester.tap(find.text('…'))`
- **Parts that show only what arrives after mounting** (stamps, toasts, notifications, etc.) do not show even if put in the initial data. Send the made-up data again inside `act`. For ones that disappear after a few seconds, set `settle` to a length that lands while they are showing
- **What cannot be drawn**: ads (AdMob), maps, WebViews and other native views cannot be created in the test environment. Replace their Provider with one that does nothing, or swallow the exception to leave them empty (`ErrorWidget.builder = (_) => const SizedBox.shrink()` and ignoring just that exception in `FlutterError.onError`; restore both with `addTearDown`). **They look different from the real device**, so add them to the list of differences
- **Dark mode screens**: pass `darkTheme` and `themeMode` as in the example above, add `--dart-define=DARK=true`, and draw into a separate output folder. If the app has no `darkTheme`, there are no dark screens. For apps that switch themes with their own mechanism (a settings Provider, etc.), replace that entry point
- **Initialization such as flavors**: `main()` is not run, so set global configuration the screens read (flavor, DI) in `setUpAll`
- **iPad**: apps without an iPad layout stretch across the width and look sparse. They look the same on a real device, so ask the user whether to use them as is or fix the layout
- **Made-up data**: choose names and text in the order of "Where made-up names and text come from" in SKILL.md (project rules → names the app shows publicly → common first names). Do not reuse names from test data in `test/` as is. Actual content such as prompts and items is taken from what the app really contains

## Overlaying the status bar
1. Boot a Simulator of the same size, set the status bar, switch to **dark mode**, and take a screen whose top is black (the Settings app)
   ```sh
   xcrun simctl boot <UDID>; xcrun simctl bootstatus <UDID> -b
   xcrun simctl status_bar <UDID> override --time 9:41 --dataNetwork wifi --wifiMode active --wifiBars 3 \
     --cellularMode active --cellularBars 4 --batteryState discharging --batteryLevel 100
   xcrun simctl ui <UDID> appearance dark; sleep 2
   xcrun simctl launch <UDID> com.apple.Preferences; sleep 5
   xcrun simctl io <UDID> screenshot status_bar_source.png
   ```
   - Open the image with Read and check it is a white status bar on black. Taken right after switching to dark mode, it may still be on white
   - `--batteryState charged` shows the green charging icon; `discharging` shows the normal full battery
   - On iPad, the date appears next to the time
2. Overlay: `python3 <scripts>/overlay_status_bar.py status_bar_source.png <height> <black|white> in.png out.png …` (`<scripts>` is the script location given at the top of SKILL.md)
   - Height is about 200 for iPhone 6.9-inch and 58 for iPad 13-inch. black for light screens, white for dark screens
3. When done, restore: `xcrun simctl status_bar <UDID> clear; xcrun simctl ui <UDID> appearance light; xcrun simctl shutdown <UDID>`
