<div align="center">

# Astvion Data

### The open catalog behind Astvion Store — 2,096 open-source Android apps.

[![Catalog](https://img.shields.io/badge/catalog-2,096%20apps-f59e0b.svg)](apps.json)
[![Categories](https://img.shields.io/badge/categories-15-blue.svg)](#catalog-at-a-glance)
[![Store](https://img.shields.io/badge/Astvion%20Store-Android-3ddc84.svg)](https://github.com/saha-likhon/Astvion-Store)
[![Website](https://img.shields.io/badge/website-astvionstore.vercel.app-black.svg)](https://astvionstore.vercel.app)
[![Submissions](https://img.shields.io/badge/submissions-open-brightgreen.svg)](#submit-your-app-developers)

[Catalog](#catalog-at-a-glance) ·
[Submit your app](#submit-your-app-developers) ·
[Review flow](#review--approval-flow) ·
[Schema](#entry-schema-appsjson) ·
[Config](#configjson) ·
[Astvion Store](https://github.com/saha-likhon/Astvion-Store)

</div>

---

This repository is the **remote catalog** for
[Astvion Store](https://github.com/saha-likhon/Astvion-Store), a free,
open-source alternative Android app store. The app fetches this catalog at
runtime, so newly approved apps appear in everyone's store **without an app
update**. APKs are never hosted here — every download goes straight to the
developer's own GitHub release.

## Files

| File | Purpose |
|---|---|
| [`apps.json`](apps.json) | The full catalog — a JSON array of 2,096 app entries ([schema](#entry-schema-appsjson)) |
| [`config.json`](config.json) | Remote config: `catalogVersion`, `minAppVersion`, optional announcement, submission links |
| `README.md` | This file |

Raw URLs:

- Catalog — `https://raw.githubusercontent.com/saha-likhon/Astvion-Data/main/apps.json`
- Config — `https://raw.githubusercontent.com/saha-likhon/Astvion-Data/main/config.json`

## Catalog at a glance

2,096 apps across 15 categories:

| Category | Apps | Category | Apps |
|---|---:|---|---:|
| Utility | 500 | Reading | 82 |
| Music | 241 | Development | 68 |
| Media | 218 | Anime | 59 |
| Tools | 191 | Games | 55 |
| Productivity | 184 | Health | 54 |
| Privacy | 141 | Browsers | 41 |
| Customization | 122 | Education | 40 |
| Social | 100 |  |  |

## Submit your app (developers)

The easiest way is from inside Astvion Store:

1. Open Astvion Store → **Submit app**.
2. Paste your GitHub / GitLab / Codeberg repository URL — name, category,
   description, icon and package name are prefilled for you to review.
3. The app opens a **prefilled GitHub issue** in this repository — just
   press **Submit new issue**. (GitHub itself requires a free GitHub
   account; Astvion never asks for your password.)
4. Prefer doing it by hand? Open an issue directly:
   https://github.com/saha-likhon/Astvion-Data/issues/new

Once listed, add the badge to your README:

```markdown
[![Get it on Astvion Store](https://img.shields.io/badge/Get%20it%20on-Astvion%20Store-f59e0b.svg)](https://astvionstore.vercel.app)
```

### What we look for

- **Open source** (or a cleaned build) with public source code.
- **APKs on your own releases** — Astvion downloads straight from your
  release assets, so keep asset names stable. Unusual asset name? Mention a
  keyword in the issue and it becomes `assetKeyword`.
- **Clean apps** — no ad- or tracking-heavy builds.
- **A working icon URL** (PNG, ideally 512×512) so your listing looks right.

## Review & approval flow

| Step | What happens |
|---|---|
| 1. Issue opened | Your submission lands as a GitHub issue in this repo |
| 2. Review | The maintainer checks the repo, licence, release APKs and that the app matches its description |
| 3. Approved | Your entry is added to `apps.json`, `catalogVersion` is bumped, and the issue is closed — your app appears in Astvion on the next catalog refresh, no app update needed |
| 4. Changes requested | The maintainer replies on the issue with what to fix; comment on the same issue when done — no need to open a new one |

To update a listing later (description, icon, category), open a new issue
mentioning your app `id`. Version updates are automatic: Astvion always
offers the latest release from your repo.

## Entry schema (`apps.json`)

Each entry is one object in the top-level JSON array:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `id` | string | yes | Unique slug, lowercase with hyphens (e.g. `nokshi-keyboard`). Never reuse or change it |
| `name` | string | yes | Display name of the app |
| `author` | string | yes | Developer / maintainer name shown in the store |
| `category` | string | yes | One of the 15 categories above, e.g. `Tools`, `Music`, `Privacy` |
| `repo` | string | yes | GitHub repo as `owner/name` (e.g. `saha-likhon/Nokshi-Keyboard`); releases are read from here |
| `packageName` | string | yes | Android package name (e.g. `com.likhon.nokshikeyboard`), used to detect installs and updates |
| `description` | string | yes | One short sentence shown on the app card |
| `rating` | number | yes | Store rating shown on the card, 0–5 (e.g. `4.8`) |
| `featured` | boolean | yes | `true` puts the app in the home featured row. Maintainer-set |
| `source` | string | yes | Where releases come from. Currently always `GitHub` |
| `license` | string | yes | Licence label shown in the store, e.g. `Open source`, `GPL-3.0`, `MIT` |
| `iconUrl` | string | no | Direct URL to the app icon PNG. Empty = Astvion shows a letter tile |
| `assetKeyword` | string | no | Keyword to pick the right APK among several release assets (e.g. `arm64`). Empty = first `.apk` |

Example entry:

```json
{
  "id": "nokshi-keyboard",
  "name": "Nokshi Keyboard",
  "author": "Saha Likhon",
  "category": "Tools",
  "repo": "saha-likhon/Nokshi-Keyboard",
  "packageName": "com.likhon.nokshikeyboard",
  "description": "Bangla-first keyboard with themes, glide typing and GIF.",
  "rating": 4.8,
  "featured": true,
  "source": "GitHub",
  "license": "Open source",
  "iconUrl": "https://raw.githubusercontent.com/saha-likhon/Nokshi-Keyboard/main/assets/icon.png",
  "assetKeyword": ""
}
```

## `config.json`

| Field | Meaning |
|---|---|
| `catalogVersion` | Bump on every catalog change (`YYYY.MM.DD.N`); the app uses it to detect a new catalog |
| `minAppVersion` | Oldest Astvion version allowed to use this catalog; older apps are asked to update |
| `announcement` | Optional in-app banner: `enabled: true` with `title`, `message` and optional `url` |
| `submissionRepo` / `submissionUrl` | Where developer submissions go (this repo's issues) |
| `catalogUrl` | Raw URL of `apps.json` in this repo |
| `appCount` / `updatedAt` | Bookkeeping: entry count and last update date |

## FAQ

<details>
<summary><b>Why is the catalog a separate repository?</b></summary>

So the store can grow without app updates, and so every listing, review and
approval happens in public where anyone can inspect it.
</details>

<details>
<summary><b>Does Astvion host my APK?</b></summary>

No. Downloads go directly to your own release assets. You keep full
control of distribution, signing and updates.
</details>

<details>
<summary><b>How fast do approved apps appear?</b></summary>

On the next catalog refresh in the app — typically the next time a user
opens Astvion after `catalogVersion` is bumped.
</details>

## Licence

Catalog data is maintained for Astvion Store (GPL-3.0). Each listed app
remains under its own licence, shown in its entry.

---

<div align="center">

**Astvion Data** — the open catalog for
[Astvion Store](https://github.com/saha-likhon/Astvion-Store) ·
[Website](https://astvionstore.vercel.app)

<sub>Keywords: android app catalog, open source android apps, app store catalog,
Astvion Store data, developer submissions, remote catalog JSON, alternative app store</sub>

</div>
