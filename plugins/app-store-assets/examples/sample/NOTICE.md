# Sample: Food Truck

A sample you can render once with the two skills, `screenshots` and `creative-assets`, without preparing an app of your own. It is based on "Food Truck", sample code published by Apple.

## Source and license

- Based on: Food Truck (https://github.com/apple/sample-food-truck , commit `3954a769e99f3cc53297d94f2b960ceb2665b3d6`)
- Food Truck is licensed under the MIT License (Copyright © 2023 Apple Inc.). The full text is in `LICENSE-FoodTruck.txt` in this folder
- Files in this folder made from Food Truck:
  - `raw/`: screens from Food Truck (Truck, Donuts, Orders). They were rendered by running the Food Truck code in Simulator, using the "render from code" route (SwiftUI) of the `screenshots` skill. The names and numbers on the screens are the fictional data that ships with Food Truck
  - `raw/ipad/`: the same three screens on iPad (13-inch, 2064×2752), rendered the same way from the same commit in an iPad Simulator, for `config_phone.json`. For these captures only, the orders that Food Truck keeps adding while it runs were stopped, the order times were set to just before the 9:41 of the status bar, and the Orders table was sorted by status, as tapping its header does. The images were only recompressed, without loss
  - The truck artwork (the one image directly in this folder): from the header of the Food Truck app, unchanged. In Food Truck's source it is the 3x image of "Frame 1" in the `header/truck` group of the asset catalog `FoodTruckKit/Sources/Assets.xcassets`. The header and search result images put it to the left of the app name set in text (`lockup.html`), instead of the app icon: the App Store already shows the icon right below the header. It is drawn at its own size or smaller, never enlarged
  - `donuts/`: donut artwork from Food Truck (the dough, glaze and topping images in `FoodTruckKit/Sources/Assets.xcassets/donut/`), layered in the same combinations as the app's menu
- The other files in this folder (`config.json`, `config_frameless.json`, `config_phone.json`, `creative_backdrop.html`, `creative.css`, `lockup.html`) and the headline text were written for this plugin
- `config_frameless.json` shows the same three screens frameless: each screen image is used unchanged as a card with rounded corners, running off the bottom (`"layout": "bleed"`). No device is drawn around them. Two additions show what a frameless set can do:
  - Slides 1 and 2 are joined into one picture (`"span": "card"`): the Truck screen is a tilted card held in slide 1 that runs across the seam into slide 2, in front of the Donuts screen, a smaller card tilted the other way
  - Slide 3 has a UI callout (`"callout"`): one order row of its own screenshot, cut out unchanged and enlarged across the card. Nothing is added that is not on the screen
- `config_phone.json` shows the same three screens on the plugin's 3D phone (`"layout": "phone-bleed"`, with slides 1-2 joined by `"span": "card"`, and `phone-front-bleed` on slide 3, where the same order row as above is enlarged across the phone). At the iPad size (`ipad13`) the same slides show the iPad screens on the plugin's 3D tablet: slides 1-2 are turned to one side each instead of joined, and an order row of the iPad screen is enlarged on slide 3. The phone and tablet were modeled for this plugin; they are no real products
- This plugin and this sample are not made or endorsed by Apple, and are not affiliated with Apple. Food Truck is not an app on the App Store, and the images here are not Apple's store images
- Apple's bezels (device frames) are not included. To render the screenshots, get them yourself from Apple Design Resources (step 4 of the `screenshots` skill)

## Try it

Copy this folder as the `source/` folder of a working folder, then render. The output folder in `config.json` is `store_assets/`, one level up, so rendering inside this folder would create the output inside the plugin.

```sh
mkdir -p ~/Desktop/FoodTruck_sample_store
cp -R "<this folder>" ~/Desktop/FoodTruck_sample_store/source
cd ~/Desktop/FoodTruck_sample_store/source
python3 "<plugin>/scripts/render.py" config.json --only creatives   # header and search result (no bezels needed)
python3 "<plugin>/scripts/render.py" config_frameless.json         # frameless screenshots (no bezels needed; to store_assets_frameless/)
python3 "<plugin>/scripts/render.py" config_phone.json             # screenshots on the 3D phone and tablet (no bezels needed; to store_assets_phone/)
python3 "<plugin>/scripts/render.py" config.json --compare         # one screen in the bezel and on the 3D phone side by side (the bezel is left out until bezels are fetched; --forms all adds the frameless forms)
python3 "<plugin>/scripts/render.py" config.json --only slides      # screenshots in the bezel (bezels needed)
```

- The bezels used for the screenshots are `iPhone 18 Pro Max - Silver - Portrait.png` (6.9-inch) and `iPhone 18 Pro - Silver - Portrait.png` (6.3-inch)
- No fonts are included. Headlines and the app name in the header are rendered in the default font
- Food Truck also runs on iPad, so a real App Store submission would also need iPad 13-inch screenshots. `config_phone.json` makes them; `config.json` and `config_frameless.json` cover iPhone only
