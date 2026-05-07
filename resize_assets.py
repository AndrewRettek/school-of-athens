#!/usr/bin/env python3
"""Batch resize downloaded Midjourney images to correct dimensions for School of Athens.

Place downloaded images in a 'downloads/' folder at project root, organized by type:
  downloads/portraits/     — Character portraits (socrates_1.png, etc.)
  downloads/avatars/       — Character headshots (socrates.png, etc.)
  downloads/backgrounds/   — menu_bg.png, desktop_bg.png, chat_bg.png
  downloads/ui/            — logo.png, bubble_player.png, bubble_npc.png, etc.
  downloads/phone/         — phone_body.png, phone_shadow.png

Run: python resize_assets.py
"""

import os
import sys
from PIL import Image

BASE_DIR = os.path.dirname(__file__)
DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")

# Target sizes and output paths (relative to project root)
ASSETS = {
    "portraits": {
        "size": (360, 600),
        "output_dir": os.path.join("game", "images", "characters", "portraits"),
        "files": [
            f"{name}_{i}.png"
            for name in ["socrates", "aristotle", "heraclitus", "epicurus", "herodotus", "diogenes"]
            for i in range(1, 5)
        ],
    },
    "avatars": {
        "size": (256, 256),
        "output_dir": os.path.join("game", "images", "characters"),
        "files": [
            f"{name}.png"
            for name in ["socrates", "aristotle", "heraclitus", "epicurus", "herodotus", "diogenes"]
        ],
    },
    "backgrounds": {
        "output_dir": os.path.join("game", "images", "ui"),
        "files_with_sizes": {
            "menu_bg.png": (1920, 1080),
            "desktop_bg.png": (1920, 1080),
            "chat_bg.png": (630, 1050),
        },
    },
    "ui": {
        "output_dir": os.path.join("game", "images", "ui"),
        "files_with_sizes": {
            "logo.png": (750, 300),
        },
    },
    "phone": {
        "output_dir": os.path.join("game", "gui", "phone"),
        "files_with_sizes": {
            "phone_body.png": (420, 540),
            "phone_shadow.png": (460, 580),
            "phone_bg.png": (1280, 720),
            "bubble_player.png": (72, 54),
            "bubble_npc.png": (72, 54),
            "contact_card.png": (150, 54),
            "contact_card_hover.png": (150, 54),
            "input_field.png": (90, 54),
            "send_btn.png": (90, 54),
            "send_btn_hover.png": (90, 54),
        },
    },
}


def resize_image(src_path, dst_path, target_size):
    """Resize image to target size, preserving transparency."""
    try:
        img = Image.open(src_path).convert("RGBA")
    except Exception as e:
        print(f"  ERROR opening {src_path}: {e}")
        return False

    # Crop to target aspect ratio first, then resize
    tw, th = target_size
    target_ratio = tw / th
    iw, ih = img.size
    img_ratio = iw / ih

    if img_ratio > target_ratio:
        # Image is wider — crop sides
        new_w = int(ih * target_ratio)
        left = (iw - new_w) // 2
        img = img.crop((left, 0, left + new_w, ih))
    else:
        # Image is taller — crop bottom
        new_h = int(iw / target_ratio)
        img = img.crop((0, 0, iw, new_h))

    img = img.resize(target_size, Image.LANCZOS)
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    img.save(dst_path)
    print(f"  {os.path.basename(src_path)} -> {dst_path} ({tw}x{th})")
    return True


def process_category(category, config):
    """Process all files in a download category."""
    src_dir = os.path.join(DOWNLOAD_DIR, category)
    if not os.path.exists(src_dir):
        print(f"\n[{category}] No downloads/{category}/ folder found, skipping.")
        return 0

    output_dir = os.path.join(BASE_DIR, config["output_dir"])
    count = 0

    if "files_with_sizes" in config:
        # Each file has its own target size
        for filename, size in config["files_with_sizes"].items():
            src = os.path.join(src_dir, filename)
            if os.path.exists(src):
                dst = os.path.join(output_dir, filename)
                if resize_image(src, dst, size):
                    count += 1
            else:
                print(f"  SKIP {filename} — not found in downloads/{category}/")
    elif "files" in config:
        # All files share the same target size
        size = config["size"]
        for filename in config["files"]:
            src = os.path.join(src_dir, filename)
            if os.path.exists(src):
                dst = os.path.join(output_dir, filename)
                if resize_image(src, dst, size):
                    count += 1
            # Don't warn for missing files in bulk lists — many may not exist yet

    return count


def main():
    if not os.path.exists(DOWNLOAD_DIR):
        print(f"No 'downloads/' folder found at {DOWNLOAD_DIR}")
        print("Create it and add your Midjourney downloads organized by subfolder:")
        print("  downloads/portraits/    — socrates_1.png, socrates_2.png, ...")
        print("  downloads/avatars/      — socrates.png, aristotle.png, ...")
        print("  downloads/backgrounds/  — menu_bg.png, desktop_bg.png, chat_bg.png")
        print("  downloads/ui/           — logo.png")
        print("  downloads/phone/        — phone_body.png, bubble_player.png, ...")
        sys.exit(1)

    print("Resizing downloaded assets...\n")
    total = 0
    for category, config in ASSETS.items():
        print(f"\n[{category}]")
        total += process_category(category, config)

    print(f"\n\nDone! {total} assets resized and placed.")
    print("\nNext steps:")
    print("  1. Run 'python process_portraits.py' for background removal on portraits")
    print("  2. Run 'python generate_phone_assets.py' to generate circular avatars + icons")
    print("  3. Launch Ren'Py to verify all assets display correctly")


if __name__ == "__main__":
    main()
