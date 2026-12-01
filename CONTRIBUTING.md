# Contributing to the DeckLink Store Registry

Thank you for contributing to the [DeckLink](https://github.com/Yeek-Ltd/DeckLink) ecosystem!  
Anyone can submit a new **plugin**, **plugin update**, or **icon pack** to the DeckLink Store by opening a Pull Request against this repository.

---

## Eligibility & Policy

Before opening a Pull Request, make sure your submission meets these guidelines:

1. **Open-source / open license required**
   - **Plugins:** Must use an OSI-approved open-source license (for example `MIT`, `Apache-2.0`, `GPL-3.0`, or `BSD-3-Clause`) and link to a public `https://` source repository.
   - **Icon Packs:** Must use a permissive or open redistribution license (for example `MIT`, `Apache-2.0`, `CC BY 4.0`, or `CC0-1.0`). Closed-source or "personal use only" packs cannot be listed.
2. **Permanent HTTPS artifact hosting**
   - Host your `.macroDeckPlugin` / `.macroDeckIconPack` archive, icon, and screenshots at permanent `https://` URLs. **GitHub Releases** are strongly recommended (DeckLink Desktop automatically follows GitHub Releases redirects).
3. **Valid Package ID & SemVer**
   - Package IDs use lowercase reverse-DNS notation, e.g. `com.yourname.my-plugin` (pattern: `^[a-z][a-z0-9]*(-[a-z0-9]+)*(\.[a-z][a-z0-9]*(-[a-z0-9]+)*)+$`).
   - Versions must follow Semantic Versioning (`1.0.0`, `1.2.3`, etc.).
4. **No malicious or deceptive behavior**
   - Packages must not obfuscate code, exfiltrate credentials, or execute undisclosed remote payloads.

---

## Submitting a New Plugin

### 1. Build & Package Your Plugin

Start from [Yeek-Ltd/DeckLink-Plugin-Template](https://github.com/Yeek-Ltd/DeckLink-Plugin-Template) (and browse [Yeek-Ltd/DeckLink-Sample-Plugins](https://github.com/Yeek-Ltd/DeckLink-Sample-Plugins) for examples) to build your `.macroDeckPlugin` release artifact.

### 2. Publish Release Artifacts Over HTTPS

Create a GitHub Release on your plugin's repository and upload:
- Your `.macroDeckPlugin` package
- A square plugin icon (`png`, `svg`, `webp`, `jpeg`, `gif`, or `avif` — max 20 MB)
- Optional screenshots (up to 10 images)

### 3. Compute Exact SHA-256 Hashes & Byte Sizes

Use the built-in helper script so hashes and byte sizes are exact on Windows, macOS, and Linux:

```bash
python scripts/rebuild_manifest.py --hash path/to/MyPlugin.macroDeckPlugin path/to/icon.png
```

### 4. Add Your Plugin Files

Fork this repository and create the following directory structure:

```text
plugins/<package-id>/
├── manifest.json
└── versions/
    └── <version>/
        ├── manifest.json
        ├── description.md
        └── changelog.md
```

#### `plugins/<package-id>/manifest.json`

```json
{
  "$schema": "../../schemas/plugin.schema.json",
  "kind": "plugin",
  "name": "My Awesome Plugin",
  "id": "com.yourname.my-awesome-plugin",
  "latestVersion": "1.0.0",
  "description": "Short one-sentence summary shown in the DeckLink Store (max 500 chars).",
  "publisher": "Your Name",
  "repository": "https://github.com/yourname/my-awesome-plugin",
  "license": "MIT",
  "createdAt": "2026-12-01T00:00:00+00:00",
  "updatedAt": "2026-12-01T00:00:00+00:00",
  "supportedRids": [
    "win-x64"
  ],
  "tags": [
    "productivity"
  ],
  "ai": {
    "interaction": false,
    "generatedContent": false,
    "generatedAssets": false
  }
}
```

- **Valid `supportedRids`:** `win-x64`, `win-arm64`, `osx-x64`, `osx-arm64`, `linux-x64`, `linux-arm64`, `linux-musl-x64`, `linux-musl-arm64`.
- **Curated category tags** (see `categories.json`): `streaming`, `music`, `smart-home`, `gaming`, `productivity`, `system`, `communication`, `icons`. You may include up to 10 lowercase hyphenated tags.
- Full schema: [`schemas/plugin.schema.json`](schemas/plugin.schema.json).

#### `plugins/<package-id>/versions/<version>/manifest.json`

```json
{
  "$schema": "../../../../schemas/release.schema.json",
  "url": "https://github.com/yourname/my-awesome-plugin/releases/download/v1.0.0/MyAwesomePlugin.macroDeckPlugin",
  "sha256": "<64-char-lowercase-sha256>",
  "size": 123456,
  "uploadedAt": "2026-12-01T00:00:00+00:00",
  "media": {
    "icon": {
      "url": "https://github.com/yourname/my-awesome-plugin/releases/download/v1.0.0/icon.png",
      "sha256": "<64-char-lowercase-sha256>",
      "size": 4096,
      "contentType": "image/png"
    },
    "screenshots": []
  },
  "source": {
    "tag": "v1.0.0",
    "commit": "<40-char-lowercase-git-commit-sha>"
  }
}
```

- `source` is optional but recommended so reviewers and users can trace the release to an exact commit.
- Full schema: [`schemas/release.schema.json`](schemas/release.schema.json).

#### `description.md` & `changelog.md`

- `description.md`: Markdown overview shown on the plugin's detail page in the DeckLink Store.
- `changelog.md`: Release notes for this version.

### 5. Register in `index.json`

Add your `<package-id>` in **alphabetical order** inside the `"plugins"` array in [`index.json`](index.json).

### 6. Rebuild & Validate the Registry Snapshot

Run:

```bash
python scripts/rebuild_manifest.py
```

This single command automatically:
- Normalizes LF (`\n`) line endings on tracked `.json`, `.md`, and `.sig` files (preventing Windows/Linux hash mismatches in CI)
- Checks that all JSON files parse cleanly and that `index.json` references valid manifests
- Regenerates `registry-manifest.json` with exact SHA-256 hashes, byte sizes, and an incremented `sequence`
- Runs `scripts/validate_registry.py` to confirm everything passes

### 7. Open a Pull Request

Push your branch and open a Pull Request against `main`. The **Validate registry** GitHub Action runs automatically on every PR and must be green before review.

---

## Updating an Existing Plugin

1. Upload your new `.macroDeckPlugin` release artifact over HTTPS and compute its hash/size with `python scripts/rebuild_manifest.py --hash ...`.
2. Add `plugins/<package-id>/versions/<new-version>/` with `manifest.json`, `description.md`, and `changelog.md`.
3. Update `"latestVersion"` and `"updatedAt"` in `plugins/<package-id>/manifest.json`.
4. Run `python scripts/rebuild_manifest.py` and open a Pull Request.

---

## Submitting an Icon Pack

Icon packs follow the exact same process under `icon-packs/<package-id>/`, with three differences:

1. Use `"$schema": "../../schemas/icon-pack.schema.json"` and `"kind": "iconPack"` in `icon-packs/<package-id>/manifest.json` (and omit `supportedRids`).
2. Add `"icons"` to `"tags"` so it appears in the Icons category.
3. Add `<package-id>` alphabetically under `"iconPacks"` in [`index.json`](index.json).

Full schema: [`schemas/icon-pack.schema.json`](schemas/icon-pack.schema.json).

---

## Note on Plugin Trust & Signing

DeckLink Desktop verifies the SHA-256 integrity of every package downloaded from this registry.  
Community plugins submitted via Pull Request are currently **unsigned** unless accompanied by a trusted publisher certificate. Users can install unsigned community plugins from the DeckLink Store by enabling **Developer Mode** in DeckLink Desktop settings and confirming the installation prompt. Official Yeek Ltd community signing is planned for a future release.
