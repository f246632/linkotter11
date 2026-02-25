# Image Assets & Favicon System

> Complete guide to managing images, OG graphics, and favicons in ASTROFORGE.

---

## Table of Contents

1. [Overview](#overview)
2. [Placeholder Images](#placeholder-images)
3. [Configuration Options](#configuration-options)
4. [Platform-Specific Requirements](#platform-specific-requirements)
5. [Fallback Logic](#fallback-logic)
6. [Custom Image Setup](#custom-image-setup)
7. [Testing & Validation](#testing--validation)

---

## Overview

ASTROFORGE provides a complete image asset system with:

- **Automatic placeholder fallbacks** - Every page has OG/Twitter images even without configuration
- **Platform-optimized sizes** - Different sizes for Facebook, LinkedIn, Twitter
- **Multi-format favicon support** - ICO, SVG, PNG, Apple Touch Icon, Android Chrome
- **Centralized configuration** - Site-wide defaults in `site_config.yaml`
- **Per-page overrides** - Custom images via page SEO configuration

### Key Principle

**No page should ever be missing social sharing images.** The system ensures this by:
1. Using page-specific images if configured
2. Falling back to site-wide default images
3. Falling back to placeholder images

---

## Placeholder Images

Located in `templates_astro/public/placeholder/`:

### Open Graph Images

| File | Size | Aspect Ratio | Use Case |
|------|------|--------------|----------|
| `og-default.png` | 1200x630 | 1.91:1 | Facebook, LinkedIn, WhatsApp |
| `og-twitter-large.png` | 1200x628 | ~1.91:1 | Twitter Summary Large Image |
| `og-twitter-summary.png` | 800x800 | 1:1 | Twitter Summary Card |
| `og-square.png` | 1200x1200 | 1:1 | Instagram, Pinterest |

### Logo Images

| File | Size | Use Case |
|------|------|----------|
| `logo.png` | 200x200 | Header, footer, structured data |
| `logo-large.png` | 512x512 | High-resolution displays |

### Favicon Images

| File | Size | Format | Use Case |
|------|------|--------|----------|
| `favicon.ico` | 16/32/48 | ICO (multi-res) | Legacy browsers |
| `favicon-16x16.png` | 16x16 | PNG | Modern browsers |
| `favicon-32x32.png` | 32x32 | PNG | Retina displays |
| `apple-touch-icon.png` | 180x180 | PNG | iOS home screen |
| `android-chrome-192x192.png` | 192x192 | PNG | Android Chrome |
| `android-chrome-512x512.png` | 512x512 | PNG | Android splash screen |

---

## Configuration Options

### Site-Wide Configuration

In `site_config.yaml`:

```yaml
# =============================================================================
# SITE-WIDE IMAGE ASSETS
# =============================================================================
# If empty or not set, placeholder images from /placeholder/ will be used.
#
# To use your own images:
#   1. Place images in your project's public/ directory
#   2. Set paths below (e.g., "/images/logo.png")
#   3. For CDN: use full URL (e.g., "https://cdn.example.com/logo.png")

# Site logo - used in header, footer, and structured data
# Leave empty to use placeholder: /placeholder/logo.png
logo_url: ""

# Default Open Graph image - used when pages don't specify their own
# Appears on Facebook, LinkedIn, WhatsApp, etc.
# Leave empty to use placeholder: /placeholder/og-default.png
default_og_image_url: ""

# Favicon - browser tab icon
# Leave empty to use placeholder: /placeholder/favicon.ico
favicon_url: ""
```

### Site Identity Logo

The logo in `site_identity` is used for Schema.org structured data:

```yaml
site_identity:
  type: "Organization"
  name: "My Company"
  logo_url: "/images/logo-structured-data.png"  # Used in JSON-LD
```

**Priority order for logo:**
1. `logo_url` (top-level)
2. `site_identity.logo_url`
3. `/placeholder/logo.png`

### Per-Page Image Configuration

In page YAML files:

```yaml
en:
  seo:
    title: "My Page"
    meta_description: "Page description"

    # OG Image override for this specific page
    og_images_override:
      - url: "/images/pages/my-page-og.png"
        alt: "My Page Preview"
        width: 1200
        height: 630
        type: "image/png"

    # Twitter Image override
    twitter_images_override:
      - url: "/images/pages/my-page-twitter.png"
        alt: "My Page Twitter Preview"
```

---

## Platform-Specific Requirements

### Facebook / LinkedIn

- **Recommended size**: 1200x630 pixels
- **Aspect ratio**: 1.91:1
- **Minimum size**: 600x315 pixels
- **Format**: PNG or JPG
- **File size**: Under 8MB
- **Meta tags generated**:
  ```html
  <meta property="og:image" content="..." />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:type" content="image/png" />
  <meta property="og:image:alt" content="..." />
  ```

### Twitter Summary Large Image

- **Recommended size**: 1200x628 pixels
- **Aspect ratio**: 1.91:1 (same as Facebook)
- **Minimum size**: 300x157 pixels
- **Maximum size**: 4096x4096 pixels
- **Format**: PNG, JPG, GIF (not animated)
- **Card type**: `summary_large_image`
- **Meta tags generated**:
  ```html
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="..." />
  <meta name="twitter:image:alt" content="..." />
  ```

### Twitter Summary Card (Small)

- **Recommended size**: 800x800 pixels
- **Aspect ratio**: 1:1
- **Minimum size**: 144x144 pixels
- **Card type**: `summary`
- **Meta tags generated**:
  ```html
  <meta name="twitter:card" content="summary" />
  <meta name="twitter:image" content="..." />
  ```

### WhatsApp / Telegram / Discord

These platforms use Open Graph tags (`og:image`), so the Facebook/LinkedIn image works.

---

## Fallback Logic

The `base-head.astro.j2` template implements this fallback chain:

### OG Images

```
1. Page has og_images_override? → Use override images
2. Site has default_og_image_url? → Use site default
3. Neither? → Use /placeholder/og-default.png
```

### Twitter Images

```
1. Page has twitter_images_override? → Use override images
2. Twitter card is "summary_large_image"? → Use site default or placeholder
3. Twitter card is "summary"? → Use square placeholder
4. Neither? → Use first OG image
```

### Favicon

```
1. Site has favicon_url? → Use configured favicon
2. No favicon_url? → Use /placeholder/favicon.ico
```

### Code Implementation

From `base-head.astro.j2`:

```typescript
// Placeholder paths
const PLACEHOLDER_OG_IMAGE = "/placeholder/og-default.png";
const PLACEHOLDER_TWITTER_LARGE = "/placeholder/og-twitter-large.png";
const PLACEHOLDER_TWITTER_SUMMARY = "/placeholder/og-twitter-summary.png";
const PLACEHOLDER_FAVICON = "/placeholder/favicon.ico";

// Effective paths with fallbacks
const effectiveFaviconUrl = siteConfig.favicon_url || PLACEHOLDER_FAVICON;
const siteDefaultOgImage = siteConfig.default_og_image_url || PLACEHOLDER_OG_IMAGE;

// OG image selection
let finalOgImages = [];
if (ogImagesOverride && ogImagesOverride.length > 0) {
    finalOgImages = ogImagesOverride;
} else {
    finalOgImages.push({
        url: siteDefaultOgImage,
        alt: effectiveOgTitle,
        width: 1200,
        height: 630,
        type: "image/png"
    });
}
```

---

## Custom Image Setup

### Step 1: Create Your Images

Create images with these specifications:

| Image Type | Recommended Size | Format | Notes |
|------------|------------------|--------|-------|
| OG Image | 1200x630 | PNG/JPG | Include brand, title, visual |
| Twitter Large | 1200x628 | PNG/JPG | Can reuse OG image |
| Logo | 200x200+ | PNG/SVG | Transparent background |
| Favicon | 32x32 (+ sizes) | ICO/PNG | Simple, recognizable |

### Step 2: Place Images

Place images in your project's public directory:

```
config/<project>/public/
├── images/
│   ├── logo.png
│   ├── logo.svg
│   ├── og-default.png
│   └── pages/
│       ├── home-og.png
│       ├── about-og.png
│       └── services-og.png
├── favicon.ico
├── favicon-16x16.png
├── favicon-32x32.png
└── apple-touch-icon.png
```

Or use a CDN:

```
https://cdn.example.com/
├── images/
│   ├── logo.png
│   └── og-default.png
```

### Step 3: Configure site_config.yaml

```yaml
# Using local paths
logo_url: "/images/logo.png"
default_og_image_url: "/images/og-default.png"
favicon_url: "/favicon.ico"

# OR using CDN
logo_url: "https://cdn.example.com/images/logo.png"
default_og_image_url: "https://cdn.example.com/images/og-default.png"
favicon_url: "https://cdn.example.com/favicon.ico"
```

### Step 4: Per-Page Overrides (Optional)

For pages needing unique images:

```yaml
# config/<project>/pages/services.yaml
en:
  seo:
    title: "Our Services"
    og_images_override:
      - url: "/images/pages/services-og.png"
        alt: "Our Services - Custom Preview"
        width: 1200
        height: 630
```

### Step 5: Regenerate and Test

```bash
just web <project>
just test-output-schemas-full <project>
```

---

## Testing & Validation

### Structured Data Test

Tests OG and Twitter meta tags against platform requirements:

```bash
# Quick test (default preset)
just test-output-schemas <project>

# Full test (Google, Twitter, Facebook, SocialMedia presets)
just test-output-schemas-full <project>

# Export results as JSON
just test-output-schemas-json <project>
```

### Manual Verification

1. **Facebook Sharing Debugger**: https://developers.facebook.com/tools/debug/
2. **Twitter Card Validator**: https://cards-dev.twitter.com/validator
3. **LinkedIn Post Inspector**: https://www.linkedin.com/post-inspector/
4. **Open Graph Preview**: https://www.opengraph.xyz/

### Check Generated HTML

```bash
# View meta tags in generated HTML
cat output/<project>/index.html | grep -A 20 "<head>"
```

Expected output:
```html
<meta property="og:image" content="https://example.com/placeholder/og-default.png" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:type" content="image/png" />
<meta property="og:image:alt" content="Page Title" />

<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:image" content="https://example.com/placeholder/og-twitter-large.png" />
```

---

## Generating New Placeholders

If you need to regenerate or customize placeholder images:

```bash
python scripts/utilities/generate_placeholder_images.py
```

This script creates all placeholder images in `templates_astro/public/placeholder/`.

To customize:
1. Edit `scripts/utilities/generate_placeholder_images.py`
2. Modify colors, text, or dimensions
3. Run the script
4. Regenerate sites

---

## Troubleshooting

### Images Not Showing on Social Media

1. **Check image accessibility**: Images must be publicly accessible URLs
2. **Check image size**: Ensure images meet minimum size requirements
3. **Clear cache**: Use platform debuggers to refresh cached previews
4. **Check HTTPS**: Most platforms require HTTPS URLs

### Favicon Not Updating

1. **Hard refresh**: Ctrl+Shift+R or Cmd+Shift+R
2. **Clear browser cache**
3. **Check path**: Ensure favicon_url points to correct file
4. **Check format**: ICO for maximum compatibility

### Wrong Image Displayed

1. **Check override priority**: Page overrides > site defaults > placeholders
2. **Verify paths**: Paths must be absolute from root (start with `/`)
3. **Regenerate**: Run `just web` after config changes

---

*Last updated: 2026-01-18*
