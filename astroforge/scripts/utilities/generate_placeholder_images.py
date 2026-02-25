#!/usr/bin/env python3
"""
Generate Placeholder Images for ASTROFORGE

This script generates all necessary placeholder images for SEO compliance:
- Open Graph images (multiple sizes for different platforms)
- Logo placeholder
- Favicon files

OG Image Sizes:
- Facebook/LinkedIn: 1200x630 (1.91:1 ratio)
- Twitter Summary Large Image: 1200x628 (similar to Facebook)
- Twitter Summary Card (small): 800x800 (1:1 ratio)

Favicon Sizes:
- favicon.ico (multi-resolution: 16x16, 32x32, 48x48)
- favicon-16x16.png
- favicon-32x32.png
- apple-touch-icon.png (180x180)
- android-chrome-192x192.png
- android-chrome-512x512.png

Logo:
- logo.png (200x200)

Usage:
    python scripts/utilities/generate_placeholder_images.py
"""

import os

from PIL import Image, ImageDraw, ImageFont


def create_placeholder_image(
    width: int,
    height: int,
    text: str,
    bg_color: tuple = (30, 30, 30),
    text_color: tuple = (150, 150, 150),
    accent_color: tuple = (100, 100, 100),
) -> Image.Image:
    """Create a professional-looking placeholder image."""
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)

    # Draw subtle grid pattern
    grid_spacing = 40
    for x in range(0, width, grid_spacing):
        draw.line([(x, 0), (x, height)], fill=(40, 40, 40), width=1)
    for y in range(0, height, grid_spacing):
        draw.line([(0, y), (width, y)], fill=(40, 40, 40), width=1)

    # Draw border
    border_width = 2
    draw.rectangle(
        [(border_width, border_width), (width - border_width - 1, height - border_width - 1)],
        outline=accent_color,
        width=border_width,
    )

    # Draw center rectangle with dimensions
    rect_width = min(width // 3, 200)
    rect_height = min(height // 4, 80)
    rect_x = (width - rect_width) // 2
    rect_y = (height - rect_height) // 2
    draw.rectangle(
        [(rect_x, rect_y), (rect_x + rect_width, rect_y + rect_height)],
        outline=accent_color,
        width=1,
    )

    # Add text - dimensions at top
    dims_text = f"{width}x{height}"
    try:
        # Try to use a monospace font
        font_size = min(width, height) // 10
        font = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", font_size)
    except OSError:
        try:
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", font_size
            )
        except OSError:
            font = ImageFont.load_default()

    # Draw dimensions
    dims_bbox = draw.textbbox((0, 0), dims_text, font=font)
    dims_width = dims_bbox[2] - dims_bbox[0]
    dims_x = (width - dims_width) // 2
    dims_y = rect_y + rect_height // 4
    draw.text((dims_x, dims_y), dims_text, fill=text_color, font=font)

    # Draw description text below
    try:
        small_font = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", font_size // 2)
    except OSError:
        try:
            small_font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", font_size // 2
            )
        except OSError:
            small_font = ImageFont.load_default()

    desc_bbox = draw.textbbox((0, 0), text, font=small_font)
    desc_width = desc_bbox[2] - desc_bbox[0]
    desc_x = (width - desc_width) // 2
    desc_y = dims_y + font_size + 10
    draw.text((desc_x, desc_y), text, fill=(100, 100, 100), font=small_font)

    return img


def create_logo_placeholder(size: int = 200) -> Image.Image:
    """Create a placeholder logo image."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Draw circle background
    padding = 10
    draw.ellipse(
        [(padding, padding), (size - padding, size - padding)],
        fill=(50, 50, 50),
        outline=(100, 100, 100),
        width=2,
    )

    # Draw "LOGO" text
    try:
        font_size = size // 5
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except OSError:
        try:
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size
            )
        except OSError:
            font = ImageFont.load_default()

    text = "LOGO"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) // 2
    y = (size - text_height) // 2
    draw.text((x, y), text, fill=(150, 150, 150), font=font)

    return img


def create_favicon_ico(output_path: str):
    """Create multi-resolution favicon.ico file."""
    sizes = [16, 32, 48]
    images = []

    for size in sizes:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Simple rocket emoji-like shape
        padding = size // 8
        draw.ellipse(
            [(padding, padding), (size - padding, size - padding)],
            fill=(80, 80, 80),
            outline=(120, 120, 120),
        )

        # Add a simple "A" for ASTROFORGE
        try:
            font_size = size // 2
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except OSError:
            try:
                font = ImageFont.truetype(
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size
                )
            except OSError:
                font = ImageFont.load_default()

        text = "A"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size - text_width) // 2
        y = (size - text_height) // 2
        draw.text((x, y), text, fill=(200, 200, 200), font=font)

        images.append(img)

    # Save as ICO with multiple sizes
    images[0].save(
        output_path, format="ICO", sizes=[(s, s) for s in sizes], append_images=images[1:]
    )


def create_favicon_png(size: int) -> Image.Image:
    """Create a favicon PNG of specified size."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Draw circular background
    padding = size // 10
    draw.ellipse(
        [(padding, padding), (size - padding, size - padding)],
        fill=(60, 60, 60),
        outline=(100, 100, 100),
        width=max(1, size // 30),
    )

    # Add "A" text
    try:
        font_size = size // 2
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except OSError:
        try:
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size
            )
        except OSError:
            font = ImageFont.load_default()

    text = "A"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) // 2
    y = (size - text_height) // 2
    draw.text((x, y), text, fill=(200, 200, 200), font=font)

    return img


def main():
    # Output directory
    public_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "templates_astro",
        "public",
    )

    # Create subdirectories
    og_images_dir = os.path.join(public_dir, "placeholder")
    os.makedirs(og_images_dir, exist_ok=True)

    print(f"Generating placeholder images in: {public_dir}")
    print("=" * 60)

    # ==========================================================================
    # OG Images
    # ==========================================================================
    og_images = [
        # (filename, width, height, description)
        ("og-default.png", 1200, 630, "Facebook/LinkedIn OG"),
        ("og-twitter-large.png", 1200, 628, "Twitter Large Image"),
        ("og-twitter-summary.png", 800, 800, "Twitter Summary"),
        ("og-square.png", 1200, 1200, "Square OG Image"),
    ]

    for filename, width, height, desc in og_images:
        path = os.path.join(og_images_dir, filename)
        img = create_placeholder_image(width, height, desc)
        img.save(path, "PNG", optimize=True)
        print(f"  Created: placeholder/{filename} ({width}x{height})")

    # ==========================================================================
    # Logo
    # ==========================================================================
    logo_path = os.path.join(og_images_dir, "logo.png")
    logo = create_logo_placeholder(200)
    logo.save(logo_path, "PNG", optimize=True)
    print("  Created: placeholder/logo.png (200x200)")

    # Also create a larger logo variant
    logo_large_path = os.path.join(og_images_dir, "logo-large.png")
    logo_large = create_logo_placeholder(512)
    logo_large.save(logo_large_path, "PNG", optimize=True)
    print("  Created: placeholder/logo-large.png (512x512)")

    # ==========================================================================
    # Favicons
    # ==========================================================================
    favicon_configs = [
        ("favicon-16x16.png", 16),
        ("favicon-32x32.png", 32),
        ("apple-touch-icon.png", 180),
        ("android-chrome-192x192.png", 192),
        ("android-chrome-512x512.png", 512),
    ]

    for filename, size in favicon_configs:
        path = os.path.join(og_images_dir, filename)
        img = create_favicon_png(size)
        img.save(path, "PNG", optimize=True)
        print(f"  Created: placeholder/{filename} ({size}x{size})")

    # Create favicon.ico
    favicon_ico_path = os.path.join(og_images_dir, "favicon.ico")
    create_favicon_ico(favicon_ico_path)
    print("  Created: placeholder/favicon.ico (16x16, 32x32, 48x48)")

    # ==========================================================================
    # Summary
    # ==========================================================================
    print()
    print("=" * 60)
    print("Placeholder images created successfully!")
    print()
    print("To use these placeholders:")
    print("  1. Copy from /placeholder/ to root of /public/ as needed")
    print("  2. Or configure your site to use /placeholder/og-default.png")
    print()
    print("Recommended image paths in site_config.yaml:")
    print('  logo_url: "/placeholder/logo.png"')
    print('  og_image_url: "/placeholder/og-default.png"')
    print('  favicon_url: "/placeholder/favicon.ico"')


if __name__ == "__main__":
    main()
