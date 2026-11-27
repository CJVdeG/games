# Games

The directory at https://games.chrisdegruijter.com/ is served by a Cloudflare Worker.

## Add a project

Place its web build at `<slug>/dist/index.html`, with relative links to its assets. Use a lowercase hyphenated folder name. The build discovers it automatically and uses the HTML title and description. An optional `<slug>/listing.json` can set the card title, description, tag and site-relative image URL. For a project with browser files at its root, list the exact distributable filenames in `publicFiles`, including `index.html`.

Every published project page gets a header link to Games Arcade. To style it as part of your project, include `<a data-directory-home href="https://games.chrisdegruijter.com/">Games Arcade</a>` in your header. The absolute URL works in the standalone project. The directory build points the link to its own homepage for local previews and production.

## Preview and publish

Run `python3 scripts/build.py` and `python3 -m http.server --bind 127.0.0.1 --directory .site` for a local preview. Run `python3 tests/test_directory_build.py` for catalog build tests. To publish, run `wrangler deploy` from the repository root. The Worker build regenerates the directory and runs the shared Gitleaks check before upload.
