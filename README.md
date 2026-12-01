<p align="center">
  <img src=".github/images/decklink-logo.png" alt="DeckLink Store Registry" width="150" />
</p>

<h1 align="center">DeckLink Store Registry</h1>

<p align="center">
  <strong>Official plugin, icon pack, and announcements registry for <a href="https://github.com/Yeek-Ltd/DeckLink">DeckLink</a>.</strong><br />
  Maintained by <a href="https://github.com/Yeek-Ltd">Yeek Ltd</a>.
</p>

---

This repository hosts the package catalog and release announcements consumed by [DeckLink Desktop](https://github.com/Yeek-Ltd/DeckLink):

- **`plugins/`** — 41+ open-source out-of-process DeckLink / Macro Deck 3 plugins
- **`icon-packs/`** — 5 curated open-licensed icon packs
- **`templates/`** — Profile, folder, widget, and automation templates
- **`announcements/latest.json`** — Live announcement banner shown to DeckLink Desktop users (bump `"number"` to publish a new announcement)

## How DeckLink Uses This Registry

DeckLink Desktop fetches this repository directly over HTTPS from:

```text
https://raw.githubusercontent.com/Yeek-Ltd/DeckLink-Store-Registry/main/
```

Announcements are fetched from:

```text
https://raw.githubusercontent.com/Yeek-Ltd/DeckLink-Store-Registry/main/announcements/latest.json
```

## Publishing a Plugin or Icon Pack

Community submissions are welcome via Pull Request! See **[CONTRIBUTING.md](CONTRIBUTING.md)** for the full step-by-step guide and manifest templates.

Quick overview:

1. Build your plugin using [Yeek-Ltd/DeckLink-Plugin-Template](https://github.com/Yeek-Ltd/DeckLink-Plugin-Template) (see [Yeek-Ltd/DeckLink-Sample-Plugins](https://github.com/Yeek-Ltd/DeckLink-Sample-Plugins) for examples).
2. Host your `.macroDeckPlugin` (or `.macroDeckIconPack`) and icon over HTTPS (GitHub Releases recommended) and compute exact hashes with `python scripts/rebuild_manifest.py --hash <file>`.
3. Add your manifest & version entry under `plugins/<package-id>/` (or `icon-packs/<package-id>/`) and register the ID alphabetically in `index.json`.
4. Run `python scripts/rebuild_manifest.py` to regenerate `registry-manifest.json` and verify validation passes, then open a Pull Request.

## Ecosystem by [Yeek Ltd](https://github.com/Yeek-Ltd)

- Desktop App: [Yeek-Ltd/DeckLink](https://github.com/Yeek-Ltd/DeckLink)
- Mobile & Tablet App: [Yeek-Ltd/DeckLink-Mobile](https://github.com/Yeek-Ltd/DeckLink-Mobile)
- Plugin Template: [Yeek-Ltd/DeckLink-Plugin-Template](https://github.com/Yeek-Ltd/DeckLink-Plugin-Template)
- Sample Plugins: [Yeek-Ltd/DeckLink-Sample-Plugins](https://github.com/Yeek-Ltd/DeckLink-Sample-Plugins)

*Upstream catalog originally forked from Macro Deck Store Registry; upstream plugin certificates and signatures remain intact.*
