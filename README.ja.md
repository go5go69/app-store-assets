# app-store-assets

[English](README.md) | 日本語

**App Store の新しい枠(iOS 27 のクリエイティブアセット)に載せる、製品ページのヘッダと検索結果の画像を作ります。スクリーンショットも、Apple 公式のベゼル(端末の枠)に入れて、または枠なしで書き出します。どれも App Store Connect が求めるピクセル数どおりです。**

![Food Truck の作例から書き出した製品ページのヘッダ](images/header.jpg)

![Food Truck の作例から書き出した iPhone 6.9 インチのスクリーンショット 3 枚を、端末の枠なしにしたもの。画面を下の端にはみ出させ、1 枚目と 2 枚目を 1 つの絵につなげ、3 枚目は注文の行を 1 つ大きくして横に重ねた](images/screenshots-frameless.jpg)

![同じ 3 枚を、それぞれ Apple のベゼルに入れ、上に見出しを置いたもの](images/screenshots.jpg)

ヘッダは、Claude が同じジャンルの人気アプリのヘッダを調べて構図の案を出すので、そこから選べます。ヘッダと検索結果の画像は、ロゴと色があれば作れます。スクリーンショットも同じプラグインで作れます。アプリのコードか、手持ちの画面の画像を Claude Code に渡し、見出しを選べば、そのままアップロードできる PNG ができます。大きさはすべて検査され、透過も含みません。ベゼルを傾けたり、文字で覆ったりもしません。端末を描かずに、画面そのものを角丸のカードにして、まっすぐ、または傾けて、全体を見せたり下をはみ出させたりもできます。画面がそろったら、Claude がその 1 枚を全部の見せ方で並べた画像を見せるので、そこから選べます。

> **ステータス: v0.2**
> 2 つのスキルを持つ Claude Code のプラグインです。対象は iOS アプリで、macOS で動きます。このページの画像は、同梱の作例(Apple のサンプルコード Food Truck をもとにしたもの)から書き出しました。

## できあがる画像

![作例の 1 つの画面を 7 つの見せ方で並べたもの。1 から 7 の番号付きで、公式ベゼルと、枠なしの 6 つの型](images/layouts.jpg)

スクリーンショットの見せ方は 7 つあります。上は、同じ画面をその 7 つで並べたものです。Claude は、利用者の画面の 1 枚からこのような画像を作り、そこから選んでもらいます。

1. `bezel`: 公式ベゼルに入れる。まっすぐで、画面の全体を見せる
2. `card`: 枠なしのカード。まっすぐで、全体を見せる
3. `bleed`: 枠なしのカードを大きくし、下をはみ出させる
4. `tilt`: 枠なしのカードを傾ける。全体を見せる
5. `tilt-bleed`: 枠なしのカードを傾けて大きくし、下をはみ出させる
6. `depth`: 枠なしのカードを遠近法で片側へ向ける。全体を見せる
7. `depth-bleed`: 枠なしのカードを遠近法で片側へ向けて大きくし、下をはみ出させる

- **UI の飛び出し**(`callout`): 同じ画面の一部を大きくして、まっすぐな枠なしのカードに重ねます。左右にはみ出させるか、片側に置きます。ページの上の枠なしの 3 枚目は、注文の行を 1 つ大きくしています。
- **つながる絵**(`span`): となり合う 2 枚を 1 つの絵にします。傾けたカードを境目をまたいで次の枚に重ねるか、背景を続けます。ページの上の枠なしの 1 枚目と 2 枚目は、つながっています。

ページの上は、作例から書き出した製品ページのヘッダと、スクリーンショット(枠なしのものとベゼルに入れたもの。iPhone 6.9 インチ、1 枚 1320×2868 を横に並べたもの)です。

このスクリーンショットは、下の 3 つの画面から作りました。下は、アプリの画面をそのまま画像にしたものです(iPhone 6.9 インチ、1320×2868)。スキルは、これを 1 枚ずつ Apple のベゼルに入れるか、枠なしのカードとして置き、上に見出しを置いて、必要な大きさ(この作例では 6.9 インチと 6.3 インチ)ごとに書き出します。

![作例のアプリの画面 3 つ(ベゼルに入れる前): Truck、Donuts、Orders](images/raw-screens.jpg)

下は検索結果(3840×2560)の画像です。ページの上のヘッダ(3840×1646)と同じく、作例のトラックのイラスト、アプリ名、ドーナツのイラスト、色から書き出しました。アプリのアイコンは使っていません。App Store がヘッダのすぐ下に出すためです。

![Food Truck の作例から書き出した検索結果の画像](images/search.jpg)

書き出すたびに、確認用の画像も一緒にできます。左はセーフエリアを点線で示したもので、セーフエリアからはみ出した中身には赤い枠が付きます。右はセーフエリアの外を暗くしたものです。外側は端末によって切り取られることがあるので、外側が見えなくても伝わるかをここで確かめます。iPhone では、アプリ名と入手ボタンはヘッダに重ならず、すぐ下に出ます。

![ヘッダのセーフエリアの確認用画像](images/header-safe-area.jpg)

## インストール

```sh
claude plugin marketplace add go5go69/app-store-assets
claude plugin install app-store-assets@app-store-assets
```

### 更新

自動更新は、はじめはオフになっています。インストールしたら、一度だけオンにしておくのがおすすめです。Claude Code で `/plugin` を実行し、**Marketplaces** タブで `app-store-assets` を選んで、**Turn on auto-update** を選びます。

手で更新するときは、次のコマンドを実行します。

```sh
claude plugin marketplace update app-store-assets
claude plugin update app-store-assets@app-store-assets
```

すでに開いているセッションで新しいバージョンを使うには、`/reload-plugins` を実行するか、Claude Code を開き直します。

### 動作の前提

- **macOS 専用です。** 画像の書き出しには `/Applications` に入っている Google Chrome をヘッドレスで使い、ベゼルの DMG は `hdiutil` で開き、画面の撮影には iOS シミュレータ(`xcrun simctl`)を使います。
- Python 3.9 以上と [Pillow](https://pypi.org/project/Pillow/)。Python 3.10 と Pillow 10.2 で動作を確かめています。Xcode に付いてくる `python3` には Pillow が入っていないので、`python3 -m pip install --user Pillow` で入れてください。Homebrew の `python3` では pip が「externally-managed-environment」で断るので、`brew install pillow` か仮想環境で入れます。
- Google Chrome、Chromium、または Playwright の Chromium。見つからないときは、設定ファイルの `"chrome"` にパスを書きます。
- Xcode。アプリのコードが手元にあるときに、iPad で動くアプリかを調べる、SwiftUI のコードから画面を描く、シミュレータで一緒に撮る、の 3 つで使います。ヘッダと検索結果の画像だけを作るときや、自分で用意した画面の画像を使うときは要りません。
- ネットワーク。ベゼルのダウンロードと、ほかのアプリのヘッダの下調べで使います。

## 使い方

アプリのリポジトリの中でも外でも、ふだんの言葉で頼めます。

> 製品ページのヘッダと検索結果の画像を作って

> このアプリの App Store 用のスクショを作って

スキルの名前で呼ぶこともできます。

| スキル | 作るもの |
| --- | --- |
| `/app-store-assets:creative-assets` | 製品ページのヘッダ(3840×1646)と検索結果(3840×2560)の画像、または両方に使える 1 枚(5244×2950)。iOS 27 以降で表示される |
| `/app-store-assets:screenshots` | スクリーンショット。アプリの画面を Apple の iPhone / iPad のベゼルに入れるか、枠なしで(傾けたり、遠近をつけたり、下をはみ出させたりして)置き、その外に見出しを置く。iPhone の 6.9・6.5・6.3・6.1 インチと iPad の 13 インチ |

Claude は始める前に、対象の端末、作業フォルダの場所、見出しの文言などを確かめ、画面がそろったら見せ方(あなたの画面を全部の見せ方で並べた画像から選ぶ)を聞いてから、`config.json` を書き、そこから画像を書き出します。作業フォルダと `config.json` は 2 つのスキルで共通です。作業フォルダは、既定では `~/Desktop/<アプリ名>_v<バージョン>_store/` で、素材と設定を `source/` に、書き出した画像を `store_assets/` に置きます。次のリリースでは、前回の設定から始められます。

見出しとその下の文には、アプリのコードにフォントのファイルが入っていれば、そのフォントを使います。コードが手元にないときや、アプリがフォントをインターネットから読み込むときは、フォントのファイル(OTF / TTF)を Claude に渡してください。どちらも無ければ、その言語のシステムのフォントを使います。

ベゼルに入れるアプリの画面は、次の 3 つのどれかで用意します。画面ごとに変えてもかまいません。

1. **コードから描く。** コードが手元にあれば、Claude がコードを読み、架空のデータで実際の画面を組み立てます。手順書があるのは SwiftUI と Flutter のアプリです。
2. **手持ちの画像を使う。** 大きさ、縦横比、透過を検査してから使います。
3. **シミュレータで一緒に撮る。** 画面を出すのはあなたで、Claude はステータスバーを 9:41・電波と電池が満タンの表示にして撮ります。

## 作例で試す

プラグインには、Food Truck をもとにした作例が入っています。自分のアプリがなくても書き出せます。Pillow と Google Chrome が必要です(上の「動作の前提」を参照)。Xcode に付いてくる `python3` には Pillow が入っていないので、先に入れておきます。

```sh
python3 -m pip install --user Pillow
```

pip が「externally-managed-environment」で止まるとき(Homebrew の `python3`)は、`brew install pillow` か仮想環境で入れます。

ヘッダと検索結果の画像はベゼルなしで作れるので、こちらから試します。

```sh
git clone https://github.com/go5go69/app-store-assets.git
PLUGIN="$PWD/app-store-assets/plugins/app-store-assets"
mkdir -p ~/Desktop/FoodTruck_sample_store
cp -R "$PLUGIN/examples/sample" ~/Desktop/FoodTruck_sample_store/source
cd ~/Desktop/FoodTruck_sample_store/source
python3 "$PLUGIN/scripts/render.py" config.json --only creatives
```

`~/Desktop/FoodTruck_sample_store/store_assets/` に、`header_3840x1646.png`、`search_3840x2560.png` と、確認用の `_preview_*.png` ができます。書き出しにかかるのは 1 分足らずです。

枠なしのスクリーンショットも、ベゼルなしで書き出せます。

```sh
python3 "$PLUGIN/scripts/render.py" config_frameless.json
```

`~/Desktop/FoodTruck_sample_store/store_assets_frameless/` に、同じ 3 つの画面を、端末なしで下をはみ出させ、1 枚目と 2 枚目を 1 つの絵につなげ、3 枚目に注文の行を大きくして重ねたものができます。

ベゼルに入れたスクリーンショットを書き出すには、先に iPhone のベゼルを Apple からダウンロードします(下の「ベゼル」を参照)。`--accept-license` を付けずに実行すると、許諾の条件を表示するだけで、何もダウンロードしません。

```sh
"$PLUGIN/scripts/fetch_bezels.sh" Bezel-iPhone-18
```

表示された条件を読み、同意する場合だけ、ベゼルをダウンロードします。

```sh
"$PLUGIN/scripts/fetch_bezels.sh" Bezel-iPhone-18 --accept-license
```

ダウンロードできたら、スクリーンショットを書き出します。

```sh
python3 "$PLUGIN/scripts/render.py" config.json --only slides
```

`screenshots_6.9inch/` と `screenshots_6.3inch/` に 3 枚ずつ書き出され、それぞれを横に並べた `_preview_screenshots_*.png` もできます。

## ベゼル

Apple の端末のベゼルは [Apple Design Resources](https://developer.apple.com/design/resources/) で配られていて、その許諾(Apple Design Resources License)では再配布が認められていません。そのため、このプラグインにはベゼルを入れていません。利用者が自分で `scripts/fetch_bezels.sh <DMG の名前> --accept-license` を実行してダウンロードします。DMG の名前は、たとえば `Bezel-iPhone-18` や `"Bezel-iPad-Pro-(M5)"` です。`--accept-license` を付けることは、**あなた自身が**その許諾に同意したことを表します。Claude が代わりに実行するときは、先に確認します。

許諾が認めているのは、Apple のプラットフォーム向けアプリのモックアップを作り、それを画像で見せることです。ベゼルのファイルを、リポジトリや配布するものに入れないでください。

ベゼルと小さなキャッシュは `~/Library/Application Support/app-store-assets/`(`bezels/` と `cache/`)に置かれ、その Mac のすべてのプロジェクトで共有します。別の場所にするときは、環境変数 `APP_STORE_ASSETS_HOME` を設定します。何が入っているかは `fetch_bezels.sh --list` で見られます。

## ヘッダの下調べ

`creative-assets` のスキルは、ヘッダの構図を提案する前に、同じジャンルの人気アプリのヘッダを集めて見比べられます(`scripts/fetch_headers.py`)。ランキングは Apple の公開 RSS から、ヘッダは Web 版 App Store のページに埋め込まれたデータから読みます。どちらも公開された仕様ではないため、いつ動かなくなってもおかしくありません。動かないときは、下調べなしで構図を提案します。

下調べでダウンロードした画像は、ほかの開発者のものです。作業フォルダの中で構図を見る参考にとどめ、絵や配置をまねたり、ほかへ配ったりしないでください。

## 制限事項

- **動画は作りません。** ヘッダと検索結果には短い動画も使え、スクリーンショットにはアプリのプレビュー動画を添えられますが、このプラグインが作るのは静止画だけです。
- **スクリーンショットは縦向きの iPhone と iPad だけです。** iPhone Duo にはまだ対応していません。Mac、Apple Watch、Apple TV、Apple Vision Pro のスクリーンショットも作れません。
- **ベゼルは Apple が配ったままの形で使います。** Apple のマーケティングガイドラインに沿って、端末を傾けたり、切り抜いたり、ほかのものを重ねたり、文字で覆ったりはせず、見出しは端末の外に置きます。傾けたり、はみ出させたりするのは枠なしのときだけで、枠なしの画面のまわりに端末の絵は描きません。
- **枠なしの型は決まった 6 つです。** まっすぐなカード、下がはみ出す、傾ける、傾けて下がはみ出す、遠近をつけて斜めから見せる(奥行き)、奥行きをつけて下がはみ出す、です。奥行きの型も平らな画面 1 枚だけで、厚みや側面のある端末の形にはしません。となり合う 2 枚を 1 枚の絵としてつなげることもでき、形は決まった 2 つです(2 つのスクリーンショットを傾けたカードにして、片方を境目の向こうへ出して重ねる形と、続く背景)。自由な配置は作りません。
- **UI の飛び出しは、同じスクリーンショットの一部を大きくするだけです。** まっすぐな枠なしのカードに、左右へはみ出す帯か、片側に出る小札として、1 枚に 1 つ、決まった見た目で重ねます。画面に無い UI は足せず、ベゼルの枚や傾けたカードには使いません。
- コードから画面を描く手順書は、SwiftUI と Flutter の分だけです。それ以外のアプリは、手持ちの画像かシミュレータで用意します。
- Claude がアプリを操作して画面を進めることはしません。シミュレータで撮るときは、画面を出すのはあなたです。
- ヘッダと検索結果の画像で確かめられるのは、Apple のテンプレートのセーフエリアに収まっているかどうかまでです。最終的な見え方は、App Store Connect のプレビューで確かめてください。

## プライバシーとセキュリティ

このプラグインは、利用者についてのデータを集めません。サーバーも、利用状況の計測や送信の仕組みもありません。どのサイトから何を取りに行き、そのときに何を送るかは [`PRIVACY.md`](PRIVACY.md)(英語)にあります。セキュリティの問題を非公開で報告する方法は [`SECURITY.md`](SECURITY.md)(英語)にあります。

## ディレクトリ構成

```
.claude-plugin/marketplace.json            マーケットプレイスの定義
plugins/app-store-assets/
  README.md                                プラグインに同梱する短い説明(英語)
  skills/screenshots/SKILL.md              スクリーンショットのスキル
  skills/screenshots/references/           手順ごとの詳しい説明(必要なときに読む)と、コードから画面を描く手順書(SwiftUI、Flutter)
  skills/creative-assets/SKILL.md          ヘッダと検索結果のスキル
  skills/creative-assets/references/       手順ごとの詳しい説明(必要なときに読む)
  scripts/                                 render.py、check_screenshots.py、fetch_bezels.sh、fetch_headers.py など
  templates/                               スクリーンショットとヘッダ・検索結果の HTML のレイアウト
  references/specs.md                      App Store の画像の規定(出典と確認日つき)
  examples/                                設定ファイルの例と、sample/(Food Truck の作例)
images/                                    この README の画像
```

## 商標と作例について

このプロジェクトは Apple が作ったものでも、推奨・後援するものでもなく、Apple とは関係がありません。Apple、App Store、iPhone、iPad、Xcode などの Apple の名称は、Apple Inc. の商標です。ここでは、プラグインが何を対象にしているかを示すためだけに使っています。

作例とこのページの画像は、Apple のサンプルコード Food Truck(MIT License、© 2023 Apple Inc.)をもとにしています。Food Truck は App Store にあるアプリではなく、これらの画像も Apple のストアの画像ではありません。出どころ、ライセンス、変えたところは [`plugins/app-store-assets/examples/sample/NOTICE.md`](plugins/app-store-assets/examples/sample/NOTICE.md) にあります。

## ライセンス

MIT ライセンスです。Food Truck のライセンスの全文は [`LICENSE-FoodTruck.txt`](plugins/app-store-assets/examples/sample/LICENSE-FoodTruck.txt) にあります。Apple のベゼルはこのリポジトリに含まれず、Apple の許諾に従います。
