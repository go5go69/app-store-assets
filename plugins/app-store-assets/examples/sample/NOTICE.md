# Sample: Food Truck

A sample you can render once with the two skills, `screenshots` and `creative-assets`, without preparing an app of your own. It is based on "Food Truck", sample code published by Apple.

## Source and license

- Based on: Food Truck (https://github.com/apple/sample-food-truck , commit `3954a769e99f3cc53297d94f2b960ceb2665b3d6`)
- Food Truck is licensed under the MIT License (Copyright © 2023 Apple Inc.). The full text is in `LICENSE-FoodTruck.txt` in this folder
- Files in this folder made from Food Truck:
  - `raw/`: screens from Food Truck (Truck, Donuts, Orders). They were rendered by running the Food Truck code in Simulator, using the "render from code" route (SwiftUI) of the `screenshots` skill. The names and numbers on the screens are the fictional data that ships with Food Truck
  - `logo.png`: the Food Truck app icon (`App/Assets.xcassets/AppIcon.appiconset/FoodTruckIcon.png`) with rounded corners
  - `donuts/`: donut artwork from Food Truck (the dough, glaze and topping images in `FoodTruckKit/Sources/Assets.xcassets/donut/`), layered in the same combinations as the app's menu
- The other files in this folder (`config.json`, `creative_backdrop.html`, `creative.css`) and the headline text were written for this plugin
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
- No fonts are included. Headlines are rendered in the default font
- Food Truck also runs on iPad, so a real App Store submission would also need iPad 13-inch screenshots. This sample covers iPhone only
