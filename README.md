# ひとぬり（HITONURI）

質感で選ぶコスメガイド。`public/` がそのまま公開されます（Cloudflare Pages）。

- `src/template.html` 文章とデザインの元
- `src/picks.json` 動画で紹介したコスメ。空の間はページが作られません
- `src/ads.js` 楽天・AmazonのID
- `python3 src/build.py` で `public/` を作り直します（beautifulsoup4 と pillow が必要）
