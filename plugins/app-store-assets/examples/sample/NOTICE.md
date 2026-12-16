# Sample: Food Truck

A sample you can render once with the two skills, `screenshots` and `creative-assets`, without preparing an app of your own. It is based on "Food Truck", sample code published by Apple.

## Source and license

- Based on: Food Truck (https://github.com/apple/sample-food-truck , commit `3954a769e99f3cc53297d94f2b960ceb2665b3d6`)
- Food Truck is licensed under the MIT License (Copyright © 2023 Apple Inc.). The full text is in `LICENSE-FoodTruck.txt` in this folder
- Files in this folder made from Food Truck:
  - `raw/`: screens from Food Truck (Truck, Donuts, Orders). They were rendered by running the Food Truck code in Simulator, using the "render from code" route (SwiftUI) of the `screenshots` skill. The names and numbers on the screens are the fictional data that ships with Food Truck
  - `truck.png`: the truck artwork from the header of the Food Truck app (`FoodTruckKit/Sources/Assets.xcassets/header/truck/Frame 1.imageset/foodTruck_frame1@3x.png`), unchanged. The header and search result images put it to the left of the app name set in text (`lockup.html`), instead of the app icon: the App Store already shows the icon right below the header. It is drawn at its own size or smaller, never enlarged
  - `donuts/`: donut artwork from Food Truck (the dough, glaze and topping images in `FoodTruckKit/Sources/Assets.xcassets/donut/`), layered in the same combinations as the app's menu
- The other files in this folder (`config.json`, `creative_backdrop.html`, `creative.css`, `lockup.html`) and the headline text were written for this plugin
- This plugin and this sample are not made or endorsed by Apple, and are not affiliated with Apple. Food Truck is not an app on the App Store, and the images here are not Apple's store images
- Apple's bezels (device frames) are not included. To render the screenshots, get them yourself from Apple Design Resources (step 3 of the `screenshots` skill)

## Try it

Copy this folder as the `source/` folder of a working folder, then render. The output folder in `config.json` is `store_assets/`, one level up, so rendering inside this folder would create the output inside the plugin.

```sh
mkdir -p ~/Desktop/FoodTruck_sample_store
cp -R "<this folder>" ~/Desktop/FoodTruck_sample_store/source
cd ~/Desktop/FoodTruck_sample_store/source
python3 "<plugin>/scripts/render.py" config.json --only creatives   # header and search result (no bezels needed)
python3 "<plugin>/scripts/render.py" config.json --only slides      # screenshots (bezels needed)
```

- The bezels used for the screenshots are `iPhone 18 Pro Max - Silver - Portrait.png` (6.9-inch) and `iPhone 18 Pro - Silver - Portrait.png` (6.3-inch)
- No fonts are included. Headlines and the app name in the header are rendered in the default font
- Food Truck also runs on iPad, so a real App Store submission would also need iPad 13-inch screenshots. This sample covers iPhone only
