# Flutter apps: drawing screens from code

Use this in step 2 of SKILL.md, path 1 (draw from code). If the workflow and Rules of SKILL.md are not in front of you (for example, after the conversation was summarized), open SKILL.md again before going on: it is in the folder one level above the folder of this file (`../SKILL.md` from this file).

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
1. Read the code of the screens to show. Look for four things
   - Where the screen reads its data (Provider, Repository, Bloc, etc.). Replace it with made-up data
   - The app's outermost level (where `MaterialApp` is built). Look at the theme and what is layered on with `builder`
   - How long entry animations run
   - Whether `pubspec.yaml` depends on `google_fonts`. If it does, follow "Apps using google_fonts" below
2. Write a temporary test, `test/store_screenshots_test.dart` (the skeleton below + the parts adapted to the app). **Do not commit it**
3. Draw just one screen first and open the image with Read to check it. Choose a screen with text in the app's language and Latin letters and digits, and check both. Breakage like square boxes for text, black boxes for shadows, missing images or a leftover overlay is covered in "Pitfalls". Also search the test output for `google_fonts was unable to load font`: the test passes even then, and the text is in another typeface. Draw the rest once all of this is fixed
4. There is no status bar, so overlay one taken from the Simulator ("Overlaying the status bar" below)
5. Delete the test (and the font folder of "Apps using google_fonts") and confirm with `git status` that nothing is left
6. Go back to "Check the collected images" in SKILL.md. Show the user the list of differences from the real device (including the names and text shown and their sources) before framing and exporting

## Export skeleton
Usable as is (2026-12-10, Flutter 3.44: real app screens were exported at iPhone 6.9-inch and iPad 13-inch and the test passed. The system fonts part: 2026-12-18, Flutter 3.41.6 and macOS 27).

```dart
// flutter test --dart-define=OUT=<absolute output path> [--dart-define=IPAD=true] [--dart-define=DARK=true] test/store_screenshots_test.dart
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/cupertino.dart';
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

// iOS system fonts, read from this Mac (see "Load fonts" in "Pitfalls"). Text left to the system font
// is SF on a real device, and characters the font lacks fall back to Hiragino Sans (Japanese)
const systemFontNames = ['CupertinoSystemText', 'CupertinoSystemDisplay', 'Roboto'];
final fallbackFamilies = <String>['HiraginoSans'];   // added to every text style by withFallback / withCupertinoFallback

Future<void> loadSystemFonts() async {
  for (final name in systemFontNames) {
    await loadFont(name, ['/System/Library/Fonts/SFNS.ttf']);
  }
  await loadFont('HiraginoSans', [                  // W3 up to medium, W6 for semibold and bold, as on iOS
    '/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc',
    '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc',
  ]);
}

// Add the fallback to Material's text styles (wrap the app's theme and darkTheme)
ThemeData withFallback(ThemeData theme) => theme.copyWith(
      textTheme: theme.textTheme.apply(fontFamilyFallback: fallbackFamilies),
      primaryTextTheme: theme.primaryTextTheme.apply(fontFamilyFallback: fallbackFamilies),
    );

// Add the fallback to Cupertino's text styles and plain Text (wrap what the app's builder returns)
Widget withCupertinoFallback(BuildContext context, Widget child) {
  final theme = CupertinoTheme.of(context);
  final t = theme.textTheme;
  TextStyle f(TextStyle s) => s.copyWith(fontFamilyFallback: fallbackFamilies);
  return CupertinoTheme(
    data: theme.copyWith(
      textTheme: t.copyWith(
        textStyle: f(t.textStyle),
        actionTextStyle: f(t.actionTextStyle),
        actionSmallTextStyle: f(t.actionSmallTextStyle),
        tabLabelTextStyle: f(t.tabLabelTextStyle),
        navTitleTextStyle: f(t.navTitleTextStyle),
        navLargeTitleTextStyle: f(t.navLargeTitleTextStyle),
        navActionTextStyle: f(t.navActionTextStyle),
        pickerTextStyle: f(t.pickerTextStyle),
        dateTimePickerTextStyle: f(t.dateTimePickerTextStyle),
      ),
    ),
    child: DefaultTextStyle.merge(style: TextStyle(fontFamilyFallback: fallbackFamilies), child: child),
  );
}

// Draw as on iOS (Material uses the iOS fonts and widgets). Pass to every testWidgets
final ios = TargetPlatformVariant.only(TargetPlatform.iOS);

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
    await loadSystemFonts();                                             // every app
    await loadFont('<app font family>', ['assets/fonts/<file>.otf']);   // as in pubspec.yaml's fonts (none if it declares none)
    await loadFont('MaterialIcons', [
      '${Platform.environment['FLUTTER_ROOT']}/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf',
    ]);
  });

  Widget app(Widget home, {List overrides = const []}) => ProviderScope(   // match the app's state management
        overrides: [...overrides],             // Providers / Repositories returning made-up data
        child: MaterialApp(
          debugShowCheckedModeBanner: false,
          theme: withFallback(<the app's theme>),              // the same as the app's MaterialApp
          darkTheme: withFallback(<the app's dark theme>),
          themeMode: dark ? ThemeMode.dark : ThemeMode.light,
          builder: (context, child) => withCupertinoFallback(context, <the same layering as the app's builder, or child!>),
          home: home,
        ),
      );

  testWidgets('home', (tester) async {
    await shot(tester, 'home', app(const HomePage(), overrides: [...]));
  }, variant: ios);
}
```

## Pitfalls
- **Do not use golden tests (`matchesGoldenFile`).** They produce small images at logical size (1x). Save with `toImage(pixelRatio:)` as in the skeleton
- **Load fonts.** A test uses no fonts from the OS and does not fall back to other fonts for missing characters. Text whose font is not loaded is drawn with the test font: characters it has (Latin letters, digits, a few kanji) as filled boxes, the rest (most Japanese) as hollow boxes. In `setUpAll`, load:
  - **For every app**, the system fonts with `loadSystemFonts()`, and pass `withFallback`, `withCupertinoFallback` and `variant: ios` as in "Parts written per app". This covers apps that declare no fonts (the system font on a real device), apps that declare only a Latin font (Japanese falls back to Hiragino Sans on a real device) and Cupertino widgets (SF on a real device, whatever font the app declares). For an app whose declared font covers Japanese, it changes only the Cupertino widgets
  - If the app itself declares a font under one of the names in `systemFontNames` (e.g. `Roboto`), remove that name from `systemFontNames`. When the same name is loaded twice, the one loaded last is used, so the result would depend on the order in `setUpAll`
  - The app's fonts as in `pubspec.yaml`, and icon fonts. A package's font family is `packages/<package>/<name>`. Cupertino widgets' icons (chevrons, etc.) are `packages/cupertino_icons/CupertinoIcons`, from `assets/CupertinoIcons.ttf` in the folder given as `rootUri` of `cupertino_icons` in `.dart_tool/package_config.json`
  - For text in a script Hiragino Sans does not cover (Korean, Chinese), load the macOS font for it the same way and add its family to `fallbackFamilies`
  - **If some text is still squares**, its style does not come through `textTheme`: a style set directly in a component theme (`appBarTheme.titleTextStyle`, a button theme's `textStyle`, etc.) or a `TextStyle(inherit: false)`. Latin letters as filled boxes mean the style names no loaded font (no `fontFamily`, which is the system font on a real device); Japanese alone as hollow boxes means the fallback does not reach it. Find the style in the app's code. If it is in the theme, give it the font and the fallback in the test's `app`, as in `appBarTheme: theme.appBarTheme.copyWith(titleTextStyle: theme.appBarTheme.titleTextStyle?.copyWith(fontFamily: 'CupertinoSystemText', fontFamilyFallback: fallbackFamilies))`. If it is written in a screen's code, the test cannot reach it: do not export that screen with squares. Tell the user, and take just that screen on another path (the user's images, or the Simulator; path 2 or 3 in SKILL.md). The list of differences is only for differences that are not squares, such as letter shapes and weights
  - **If a font file is not found**, `loadFont` stops the test with `PathNotFoundException` (the location or name can differ between macOS versions). Do not remove the line and go on with squares. Find the file in `/System/Library/Fonts/` (or with Font Book's Show in Finder), fix the path, and tell the user. The Hiragino Sans file names contain Japanese and spaces; write them as in the skeleton
  - Still different from a real device: SF in large text (headings) comes out slightly heavier and wider, because the optical size is not adjusted. Add this to the list of differences
- **Emoji render as squares.** Load them with `loadFont('Emoji', ['/System/Library/Fonts/Apple Color Emoji.ttc'])` and add them to the fallback with `fallbackFamilies.add('Emoji')` in `setUpAll`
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

## Apps using google_fonts
`google_fonts` fetches its fonts from the internet while the app runs. A test has no network, so the fetch fails, but **the test still passes**: text in those fonts comes out with Latin letters as filled boxes and Japanese in Hiragino Sans (the fallback), not the app's typeface, which is hard to notice by looking. The output shows, for each font it could not load:

```
Error: google_fonts was unable to load font NotoSansJP-Regular because the following exception occurred:
Exception: Failed to load font with url: https://fonts.gstatic.com/s/a/<hash>.ttf
```

1. **If the app bundles the fonts as assets** (files such as `NotoSansJP-Regular.ttf` in a folder listed under `assets:` in `pubspec.yaml`, usually with `GoogleFonts.config.allowRuntimeFetching = false`), the test reads them from the assets. Nothing more is needed; just check the output as in 4
2. Otherwise, make a folder outside the repository (`mktemp -d`), add `serveGoogleFonts('<folder>')` (below) as the first line of `setUpAll`, and add `import 'dart:convert';` to the test. It shows the font files in the folder to google_fonts as if they were bundled assets
3. Run the test. Download each font the output names into the folder, with the name and URL from the output: `curl -fsSL -o '<folder>/NotoSansJP-Regular.ttf' '<url>'`. Take them from the output, not from google_fonts' source (it differs between versions). Download only URLs that start with `https://fonts.gstatic.com/`; if a URL points anywhere else, do not download it and tell the user
4. Run again, and repeat 3 until no `google_fonts was unable to load font` remains, so that every typeface and weight the screens use is loaded. Export only then
- **If a font cannot be downloaded** (no network, the URL fails), do not export those screens with squares or another typeface. Tell the user, and take them on another path (the user's images, or the Simulator; path 2 or 3 in SKILL.md)
- **If the line for a font remains although its file is in the folder**, do not repeat 3 any further; treat it as a font that cannot be downloaded (above). Older google_fonts versions may read a different asset list, which this does not cover. Checked with google_fonts 8.2.1
- Do not put the files in the app's repository, and do not change its `pubspec.yaml` or assets. If the captions use the app's font (step 1), copy the headline and body fonts into the working folder's `source/fonts/` first. Delete the folder when done
- Google Fonts typefaces are distributed under open licenses (mostly the SIL Open Font License); here they are only downloaded to the user's Mac and read there, not redistributed. Licenses can differ per typeface; if in doubt, check the typeface's page on Google Fonts

```dart
// google_fonts: show the font files in dir (outside the repository) to google_fonts as bundled assets
void serveGoogleFonts(String dir) {
  const prefix = 'store_shot_fonts/';
  final assets = Platform.environment['UNIT_TEST_ASSETS'];   // the app's own assets, as flutter test serves them
  final fonts = [
    for (final f in Directory(dir).listSync())
      if (f.path.endsWith('.ttf') || f.path.endsWith('.otf')) f.uri.pathSegments.last,
  ];
  TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
      .setMockMessageHandler('flutter/assets', (message) async {
    final key = utf8.decode(message!.buffer.asUint8List());
    if (key.startsWith(prefix)) {
      return ByteData.sublistView(File('$dir/${key.substring(prefix.length)}').readAsBytesSync());
    }
    var file = File('$assets/$key');
    final app = 'packages/${Platform.environment['APP_NAME']}/';   // as flutter test does: retry without the app's own package prefix
    if (!file.existsSync() && key.startsWith(app)) {
      file = File('$assets/${key.substring(app.length)}');
    }
    if (key == 'AssetManifest.bin') {                   // add the fonts to the list of assets
      final manifest = file.existsSync()
          ? const StandardMessageCodec().decodeMessage(ByteData.sublistView(file.readAsBytesSync())) as Map<Object?, Object?>
          : <Object?, Object?>{};
      for (final name in fonts) {
        manifest['$prefix$name'] = [{'asset': '$prefix$name'}];
      }
      return const StandardMessageCodec().encodeMessage(manifest);
    }
    return assets != null && file.existsSync() ? ByteData.sublistView(file.readAsBytesSync()) : null;
  });
}
```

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

**Next:** when the screens are drawn (and the status bar overlaid), go back to `raw-screenshots.md` in this folder for the rest of step 2 of SKILL.md: show the list of differences from the real device and the names and text with their sources, and check the collected images. Then step 3 (open `forms.md`).
