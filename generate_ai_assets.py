#!/usr/bin/env python3
"""Generate all AI art assets for School of Athens using DeepInfra's Flux model.

Generates character portraits (24), backgrounds (3), and logo (1).
Saves raw downloads to downloads/ folders, then use resize_assets.py to process.

Usage: python generate_ai_assets.py [--model MODEL] [--portraits-only] [--backgrounds-only]
"""

import os
import sys
import time
import json
import argparse
import requests
from pathlib import Path

BASE_DIR = Path(__file__).parent
DOWNLOAD_DIR = BASE_DIR / "downloads"

API_KEY = os.environ.get("DEEPINFRA_API_KEY", "54zAQu0SdQW5TI8bViNNcuRw8geFx5zg")
API_URL = "https://api.deepinfra.com/v1/inference/"

# Model options (fast to high quality):
#   black-forest-labs/FLUX-1-schnell  — fastest, cheapest
#   black-forest-labs/FLUX-1-dev      — good quality
#   black-forest-labs/FLUX-2-dev      — best quality
DEFAULT_MODEL = "black-forest-labs/FLUX-1-dev"

# Shared style for visual consistency
STYLE = "stylized illustration, warm gold and marble palette, classical Greek influence, clean lines, soft painterly rendering, warm amber lighting, ancient Athens aesthetic"

# ─── Character Definitions ───────────────────────────────────────────────────

CHARACTERS = {
    "socrates": {
        "base": "Socrates, ancient Greek philosopher, 70 year old man, short stocky build, bald with full rough beard, broad flat nose, bulging eyes, thick lips, wearing threadbare off-white himation cloak, barefoot",
        "poses": {
            "1": "standing in the Agora, neutral calm expression, three-quarter view",
            "2": "amused smile, eyes twinkling with ironic humor, three-quarter view",
            "3": "hand on chin, contemplative expression, looking slightly upward, three-quarter view",
            "4": "sly knowing smile, raised eyebrow, playful expression, three-quarter view",
        },
    },
    "aristotle": {
        "base": "Aristotle, ancient Greek philosopher, late 40s man, average height, small sharp eyes, neatly trimmed dark beard, wearing fine blue-trimmed chiton and himation, scholarly bearing",
        "poses": {
            "1": "standing in the Lyceum, composed neutral expression, three-quarter view",
            "2": "pleased satisfied smile, eyes bright with intellectual excitement, three-quarter view",
            "3": "finger raised making a point, analytical expression, three-quarter view",
            "4": "subtle charming smile, head slightly tilted, confident expression, three-quarter view",
        },
    },
    "heraclitus": {
        "base": "Heraclitus, ancient Greek philosopher, 50s man, lean intense build, piercing dark eyes, wild dark beard, wearing simple rough brown himation, brooding solitary",
        "poses": {
            "1": "standing against dark background, brooding solitary expression, three-quarter view",
            "2": "rare slight smirk, fiery amusement in eyes, three-quarter view",
            "3": "deep brooding contemplation, arms crossed, gazing at fire, three-quarter view",
            "4": "intense knowing gaze, mysterious half-smile, three-quarter view",
        },
    },
    "epicurus": {
        "base": "Epicurus, ancient Greek philosopher, 50s man, thin gentle build, kind soft eyes, neat beard, wearing modest green-trimmed chiton",
        "poses": {
            "1": "standing in a garden with olive trees, warm approachable expression, three-quarter view",
            "2": "warm genuine smile, radiating gentle joy, three-quarter view",
            "3": "gentle thoughtful expression, hand resting on chin, serene contemplation, three-quarter view",
            "4": "shy warm smile, slightly bashful expression, three-quarter view",
        },
    },
    "herodotus": {
        "base": "Herodotus, ancient Greek historian, 50s man, solid build, full dark beard, tanned weathered skin, wearing practical traveling chiton in earthy red-brown tones, confident well-traveled bearing",
        "poses": {
            "1": "confident stance, neutral expression, three-quarter view",
            "2": "bright animated smile, eyes lit up telling a story, gesturing enthusiastically, three-quarter view",
            "3": "stroking beard thoughtfully, remembering something, three-quarter view",
            "4": "charming storyteller smile, leaning forward conspiratorially, three-quarter view",
        },
    },
    "diogenes": {
        "base": "Diogenes the Cynic, ancient Greek philosopher, 60s man, lean muscular sunburned, wild unkempt beard and hair, wearing only a rough dark cloak, barefoot",
        "poses": {
            "1": "holding wooden staff, standing near a large ceramic jar in the Agora, defiant proud expression, three-quarter view",
            "2": "laughing openly, wild gleeful expression, three-quarter view",
            "3": "squinting skeptically, holding up lantern, searching expression, three-quarter view",
            "4": "mischievous grin, provocative teasing expression, three-quarter view",
        },
    },
}

# ─── Background & UI Definitions ─────────────────────────────────────────────

BACKGROUNDS = {
    "menu_bg": {
        "prompt": "ancient Athens Agora at golden hour, marble columns, the Parthenon visible on the Acropolis in background, warm gold sunlight, philosophers gathered in discussion, classical Greek architecture, soft painterly style, warm amber and marble tones, cinematic composition, no text, no people in foreground",
        "width": 1440,
        "height": 816,
        "folder": "backgrounds",
    },
    "desktop_bg": {
        "prompt": "subtle parchment and marble texture, warm cream and gold tones, faint classical Greek meander pattern border, soft aged paper look, warm amber lighting, minimal detail, elegant understated background",
        "width": 1440,
        "height": 816,
        "folder": "backgrounds",
    },
    "chat_bg": {
        "prompt": "dark parchment texture, aged papyrus, subtle warm brown grain, very dark muted tones, faint classical Greek decorative elements barely visible, tileable texture feel, warm amber undertone",
        "width": 630,
        "height": 1050,
        "folder": "backgrounds",
    },
}

LOGO = {
    "prompt": "elegant decorative frame with classical Greek borders, laurel wreath accents, meander pattern border, gold ornamental design on dark marble background, warm gold and cream tones, wide banner format, no text",
    "width": 750,
    "height": 300,
    "folder": "ui",
}


def generate_image(prompt, width, height, model, seed=None):
    """Call DeepInfra API to generate an image. Returns image bytes or None."""
    url = API_URL + model

    payload = {
        "prompt": prompt,
        "width": width,
        "height": height,
        "num_inference_steps": 28,
        "guidance_scale": 3.5,
    }
    if seed is not None:
        payload["seed"] = seed

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
        data = resp.json()

        # Flux models return base64 image in the response
        # Different models return images in different fields
        img_data = None
        if "images" in data and len(data["images"]) > 0:
            img_data = data["images"][0]
        elif "image" in data:
            img_data = data["image"]
        elif "image_url" in data:
            img_data = data["image_url"]
        else:
            print(f"  ERROR: Unexpected response format: {list(data.keys())}")
            return None

        if img_data.startswith("http"):
            img_resp = requests.get(img_data, timeout=60)
            img_resp.raise_for_status()
            return img_resp.content
        else:
            import base64
            if "," in img_data:
                img_data = img_data.split(",", 1)[1]
            return base64.b64decode(img_data)

    except requests.exceptions.RequestException as e:
        print(f"  ERROR: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"  Response: {e.response.text[:500]}")
        return None


def generate_portraits(model, characters=None):
    """Generate all character portraits."""
    output_dir = DOWNLOAD_DIR / "portraits"
    output_dir.mkdir(parents=True, exist_ok=True)

    chars = characters or list(CHARACTERS.keys())
    total = sum(len(CHARACTERS[c]["poses"]) for c in chars)
    done = 0

    for name in chars:
        char = CHARACTERS[name]
        for pose_num, pose_desc in char["poses"].items():
            filename = f"{name}_{pose_num}.png"
            filepath = output_dir / filename

            if filepath.exists():
                print(f"  SKIP {filename} — already exists")
                done += 1
                continue

            prompt = f"{STYLE}, stylized illustration of {char['base']}, {pose_desc}"
            # Portrait aspect ratio 3:5 -> 600x1000 (Flux needs multiples of 8)
            print(f"  [{done+1}/{total}] Generating {filename}...")

            img_bytes = generate_image(prompt, width=600, height=1000, model=model)
            if img_bytes:
                filepath.write_bytes(img_bytes)
                print(f"    Saved {filename} ({len(img_bytes)//1024}KB)")
            else:
                print(f"    FAILED {filename}")

            done += 1
            time.sleep(0.5)  # Brief pause between requests


def generate_backgrounds(model):
    """Generate background images."""
    for name, bg in BACKGROUNDS.items():
        folder = DOWNLOAD_DIR / bg["folder"]
        folder.mkdir(parents=True, exist_ok=True)
        filename = f"{name}.png"
        filepath = folder / filename

        if filepath.exists():
            print(f"  SKIP {filename} — already exists")
            continue

        prompt = f"{STYLE}, {bg['prompt']}"
        print(f"  Generating {filename} ({bg['width']}x{bg['height']})...")

        img_bytes = generate_image(prompt, bg["width"], bg["height"], model)
        if img_bytes:
            filepath.write_bytes(img_bytes)
            print(f"    Saved {filename} ({len(img_bytes)//1024}KB)")
        else:
            print(f"    FAILED {filename}")

        time.sleep(0.5)


def generate_logo(model):
    """Generate logo decorative frame."""
    folder = DOWNLOAD_DIR / LOGO["folder"]
    folder.mkdir(parents=True, exist_ok=True)
    filepath = folder / "logo.png"

    if filepath.exists():
        print(f"  SKIP logo.png — already exists")
        return

    prompt = f"{STYLE}, {LOGO['prompt']}"
    print(f"  Generating logo.png (750x300)...")

    img_bytes = generate_image(prompt, 752, 304, model)  # Round to multiples of 8
    if img_bytes:
        filepath.write_bytes(img_bytes)
        print(f"    Saved logo.png ({len(img_bytes)//1024}KB)")
    else:
        print(f"    FAILED logo.png")


def main():
    parser = argparse.ArgumentParser(description="Generate AI art assets for School of Athens")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"DeepInfra model (default: {DEFAULT_MODEL})")
    parser.add_argument("--portraits-only", action="store_true", help="Only generate portraits")
    parser.add_argument("--backgrounds-only", action="store_true", help="Only generate backgrounds")
    parser.add_argument("--logo-only", action="store_true", help="Only generate logo")
    parser.add_argument("--character", type=str, help="Generate for specific character only (e.g. socrates)")
    parser.add_argument("--fast", action="store_true", help="Use FLUX-1-schnell (faster, cheaper)")
    args = parser.parse_args()

    model = args.model
    if args.fast:
        model = "black-forest-labs/FLUX-1-schnell"

    print(f"Using model: {model}")
    print(f"Output dir: {DOWNLOAD_DIR}\n")

    specific = args.portraits_only or args.backgrounds_only or args.logo_only

    if not specific or args.portraits_only:
        print("=" * 60)
        print("GENERATING CHARACTER PORTRAITS")
        print("=" * 60)
        chars = [args.character] if args.character else None
        generate_portraits(model, chars)

    if not specific or args.backgrounds_only:
        print("\n" + "=" * 60)
        print("GENERATING BACKGROUNDS")
        print("=" * 60)
        generate_backgrounds(model)

    if not specific or args.logo_only:
        print("\n" + "=" * 60)
        print("GENERATING LOGO")
        print("=" * 60)
        generate_logo(model)

    print("\n" + "=" * 60)
    print("DONE!")
    print("=" * 60)
    print("\nNext steps:")
    print("  1. Review images in downloads/ folders")
    print("  2. Delete any you don't like and re-run to regenerate")
    print("  3. Run: python resize_assets.py")
    print("  4. Run: python process_portraits.py  (for background removal)")
    print("  5. Run: python generate_phone_assets.py  (for circular avatars)")


if __name__ == "__main__":
    main()
