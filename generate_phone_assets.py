#!/usr/bin/env python3
"""Generate procedural phone assets that are too small for AI generation.

Generates:
- Circular character avatars (from source PNGs + colored border)
- Nav icons (back, circle, square)
- Status bar icons (signal, battery, wifi)
- Misc small elements (camera dot, home indicator)

Other phone UI assets (phone body, bubbles, buttons, backgrounds) are now
AI-generated via Midjourney. See midjourney_prompts.md for details.
Use resize_assets.py to process downloaded Midjourney images.
"""

import os
from PIL import Image, ImageDraw

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "game", "gui", "phone")
CHAR_DIR = os.path.join(os.path.dirname(__file__), "game", "images", "characters")

CHAR_BORDER_COLORS = {
    "socrates": "#c4a265",
    "aristotle": "#2c5f8a",
    "heraclitus": "#d4722a",
    "epicurus": "#5a8a4e",
    "herodotus": "#8a3040",
    "diogenes": "#7a6540",
}

CHARACTERS = ["socrates", "aristotle", "heraclitus", "epicurus", "herodotus", "diogenes"]

NAV_ICON_COLOR = (122, 106, 80, 255)  # #7a6a50


def hex_to_rgba(hex_color, alpha=255):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (r, g, b, alpha)


def gen_circular_avatar(name):
    """Generate circular avatar with colored border ring from source PNG."""
    avatar_path = os.path.join(CHAR_DIR, f"{name}.png")
    if not os.path.exists(avatar_path):
        print(f"  Skipping {name} - avatar not found at {avatar_path}")
        return

    size = 128
    border = 4
    inner = size - border * 2

    avatar = Image.open(avatar_path).convert("RGBA").resize((inner, inner), Image.LANCZOS)

    mask = Image.new("L", (inner, inner), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([(0, 0), (inner - 1, inner - 1)], fill=255)

    output = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    border_draw = ImageDraw.Draw(output)
    border_color = CHAR_BORDER_COLORS.get(name, "#c4a265")
    border_draw.ellipse([(0, 0), (size - 1, size - 1)], fill=border_color)
    border_draw.ellipse(
        [(border - 1, border - 1), (size - border, size - border)],
        fill=(0, 0, 0, 40),
    )

    avatar.putalpha(mask)
    output.paste(avatar, (border, border), avatar)
    output.save(os.path.join(OUTPUT_DIR, f"avatar_{name}_circle.png"))
    print(f"  Generated avatar_{name}_circle.png")


def gen_nav_icons():
    size = 30
    scale = 2
    ss = size * scale

    # Back triangle
    img = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.polygon([(48, 6), (12, 30), (48, 54)], fill=NAV_ICON_COLOR)
    img = img.resize((size, size), Image.LANCZOS)
    img.save(os.path.join(OUTPUT_DIR, "icon_nav_back.png"))

    # Home circle
    img = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([(6, 6), (53, 53)], outline=NAV_ICON_COLOR, width=5)
    img = img.resize((size, size), Image.LANCZOS)
    img.save(os.path.join(OUTPUT_DIR, "icon_nav_circle.png"))

    # Recent apps square
    img = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([(10, 10), (49, 49)], radius=8, outline=NAV_ICON_COLOR, width=5)
    img = img.resize((size, size), Image.LANCZOS)
    img.save(os.path.join(OUTPUT_DIR, "icon_nav_square.png"))


def gen_status_icons():
    scale = 2

    # Signal bars
    w, h = 30, 21
    img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    bar_heights = [12, 20, 30, 40]
    x = 2
    for bh in bar_heights:
        draw.rounded_rectangle(
            [(x * scale, (h * scale) - bh), ((x + 5) * scale, h * scale)],
            radius=2,
            fill=(245, 240, 224, 200),
        )
        x += 7
    img = img.resize((w, h), Image.LANCZOS)
    img.save(os.path.join(OUTPUT_DIR, "icon_signal.png"))

    # Battery
    w, h = 36, 18
    img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [(0, 4), (60, 32)], radius=6, outline=(245, 240, 224, 200), width=3
    )
    draw.rounded_rectangle([(63, 11), (71, 25)], radius=2, fill=(245, 240, 224, 200))
    draw.rounded_rectangle([(4, 8), (54, 28)], radius=3, fill=(140, 160, 100, 200))
    img = img.resize((w, h), Image.LANCZOS)
    img.save(os.path.join(OUTPUT_DIR, "icon_battery.png"))

    # WiFi arcs
    w, h = 27, 24
    img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = w * scale // 2, h * scale - 4
    for r in [42, 30, 18]:
        draw.arc(
            [(cx - r, cy - r), (cx + r, cy + r)],
            start=225, end=315,
            fill=(245, 240, 224, 200), width=5,
        )
    draw.ellipse([(cx - 5, cy - 3), (cx + 5, cy + 7)], fill=(245, 240, 224, 200))
    img = img.resize((w, h), Image.LANCZOS)
    img.save(os.path.join(OUTPUT_DIR, "icon_wifi.png"))


def gen_misc():
    # Camera dot
    img = Image.new("RGBA", (15, 15), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([(2, 2), (12, 12)], fill="#4a3d2a")
    img.save(os.path.join(OUTPUT_DIR, "camera_dot.png"))

    # Home indicator bar
    scale = 2
    w, h = 80, 4
    img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [(0, 0), (w * scale - 1, h * scale - 1)],
        radius=h * scale // 2,
        fill=(120, 100, 70, 180),
    )
    img = img.resize((w, h), Image.LANCZOS)
    img.save(os.path.join(OUTPUT_DIR, "home_indicator.png"))


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("Generating procedural phone assets (icons + avatars)...")

    print("  Circular avatars...")
    for name in CHARACTERS:
        gen_circular_avatar(name)

    print("  Nav icons...")
    gen_nav_icons()

    print("  Status bar icons...")
    gen_status_icons()

    print("  Misc elements...")
    gen_misc()

    print(f"\nDone! Assets saved to {OUTPUT_DIR}")
    print("\nNote: Phone body, bubbles, buttons, and backgrounds are now AI-generated.")
    print("See midjourney_prompts.md and use resize_assets.py to process downloads.")


if __name__ == "__main__":
    main()
