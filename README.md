# Brand & Media

This repository contains the official King of Gores (KoG) brand assets used for drawings, official graphics, and marketing materials.

## Purpose

This directory is the single source of truth for KoG visual identity assets. Designers, developers, and community contributors should use these files for any official or approved KoG artwork, social media graphics, and promotional materials.

## Usage Guidelines (short)

- Use vector formats (SVG, AI) for print and high-resolution output. Use PNG for raster/web fallbacks.
- Do not alter logo artwork or create derivative marks without explicit approval from the KoG design team. The repository's `LICENSE` (Attribution-NonCommercial-NoDerivatives 4.0) governs permitted uses—read it before publishing.
- Prefer original source files where available. If you must resize raster assets, preserve aspect ratio and avoid upscaling beyond the original resolution.

## Recommended file formats & naming

- Keep master/vector files as: `logo-name.source.svg` or `logo-name.source.ai`.
- Exported raster variants may use size and color suffixes, for example:
	- `logo-name.fullcolor.512.png`
	- `logo-name.monochrome.128.png`

# Brand & Media — KoG Visual Identity

This repository contains the official King of Gores (KoG) brand and media assets. It is the single source
of truth for logo artwork, color palettes, typography assets, and canonical design sources used for
marketing, community, and product materials.

## Repository structure

| Path | Description |
|---|---|
| `brand/logo/env/<environment>/` | Logo files per environment; `production` holds the master logo files. |
| `LICENSE` | Governing license for assets in this repository. Review before reuse. |

## Purpose

Use these assets for any official KoG graphics: promotional graphics, streams, social media, website, and
internal collateral. When in doubt about usage or distribution, consult the `LICENSE` and contact the
design maintainers (see Contact below).

## Key guidelines

- Prefer vector/source files (SVG, AI) for print and high-resolution work. Use exported PNGs/WebP for
    web and lightweight needs.
- Do not publish altered or derivative logos without explicit sign-off from the design maintainers.
- Preserve aspect ratio when resizing. Do not upscale raster exports beyond their original resolution.

## Corporate identity — KoG 2.0

KoG has evolved into a recognizable community brand. With KoG 2.0 we focus on a clean, simple, and
recognizable presentation that scales across platforms.

### Color palette

Primary and supporting colors for KoG 2.0:

- KoGrange (primary): #FF5A1F
- Secondary: #FFA585
- Neutral light: #212529
- Neutral dark: #0A0C0C

Guidance: use KoGrange for accents, CTAs, and primary branding. Secondary and neutral tones are for
backgrounds, typographic hierarchy, and UI elements.

### Logo and mascot

The current logo and mascot (inspired by the Greyfox skin) were developed by the design team. The
logo should remain a consistent mark for recognition: keep proportions, clearspace, and color usage as
provided in the source files. Avoid adding effects, strokes, or filters unless approved.

## Canonical design sources (Figma)

The canonical design files are maintained in Figma. Do not rely on ad-hoc copies — link to the live
document or export official packages and include them in the appropriate `brand/logo/<asset>/` folder.
Add the Figma link and version information to an asset `metadata.md` when you add or update files.

## File naming and export conventions

- Master sources: `asset-name.source.svg` or `asset-name.source.ai`
- Raster exports: `asset-name.<variant>.<size>.png` (e.g., `kog-logo.fullcolor.512.png`)
- Metadata: `metadata.md` beside each asset folder with fields: author, date, version, source (Figma URL).

## Contribution process

1. Add a new folder under `brand/logo/<asset-name>/` containing sources, exports, and `metadata.md`.
2. Describe intended use and color profile in `metadata.md`.
3. Open a pull request describing the change and tag `design` or `brand` maintainers for review.

## Licensing & attribution

All assets are covered by the `LICENSE` at the repository root. Currently this is Creative Commons
Attribution-NonCommercial-NoDerivatives 4.0. In short: attribution is required, use must be
non-commercial, and derivatives are not permitted without explicit permission. Always confirm licensing
before publishing assets externally.

## Environment logos

Every environment has a folder `brand/logo/env/<environment>/`; use these files. Production is the original logo,
and the generator fails if the production colors in `environments.yaml` do not reproduce its SVGs. The other environments use the same fox mark
in another color, so a Discord server, browser tab or status page shows at a glance where you are.

Moved on 2026-12-08: the original logo files now live in `brand/logo/env/production/` (same file names, same bytes,
moved with `git mv` so history follows). Links pinned to a commit keep working; links to `main` need the new path.

| Old path | New path |
|---|---|
| `brand/logo/<file>` (`logo_short_*`, `logo_long_*`, `KoG-Logo.eps`, `favicon_*.ai`, `logo_short_black.png`) | `brand/logo/env/production/<file>` |

| Environment | Color | Folder |
|---|---|---|
| production | KoGrange `#EB5C2B`, original artwork | `brand/logo/env/production/` |
| dev | blue `#1E6FE0` | `brand/logo/env/dev/` |
| canary | purple `#6B21A8` | `brand/logo/env/canary/` |

Each folder holds the short and long logo as SVG (in production these are the original files, the sources the other environments are derived from) (`_black` for light backgrounds, `_white` for dark ones), the short mark
as PNG in 1024, 512, 256, 128, 64, 32 and 16 pixels, `favicon.ico` (16, 32, 48; `favicon_white.ico` for dark tabs),
`apple-touch-icon.180.png`, `discord-icon.512.png` (with a safe margin for the round crop), `discord-icon-preview.512.png`
and `banner.960x540.png`.

Use them for Discord server icons, website favicons and header badges, status pages, and Grafana and Argo CD tabs. Use the folder of the environment you are in, and do not recolor by hand.

The colors are data in `brand/logo/environments.yaml`; a new environment or a color change is an edit there followed by

```sh
scripts/make_env_logos.py          # needs rsvg-convert (librsvg); everything else is Python standard library
python3 -m unittest discover -s tests   # fails when the committed files are stale
```

The generator also checks the stored contrast ratios and that all environments, production included, stay
distinguishable for deuteranopia and protanopia.

The license above applies to these files as well.

## Review checklist (quick)

- Vector/source included and intact (SVG/AI)?
- Raster exports for common sizes (32, 64, 128, 512) provided where appropriate?
- `metadata.md` present with author, date, version, and Figma link?
- License and attribution guidance included?

## Contact / approvals

For approvals, logo variants, or commercial licensing requests, open an issue in this repository and tag
the `design` or `brand` maintainers. Do not publish modified logos without explicit written approval.

---

Maintainers: keep this document and the `brand` tree synchronized with any brand policy changes.
