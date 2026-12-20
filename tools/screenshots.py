#!/usr/bin/env python3
"""Make the images of README and handbook from the test pages, with neutral demo data.

Thermostat card (website/assets/karte/card-{kompakt,ring,kachel}-{de,en}-{light,dark}.png):
tests/card/harness.html?shot=1, card positions from ?rects=1, three rows cut out:
compact (cards 0-2), ring (3-4), tile (5-6).

Pop-up of the living room card (website/assets/karte/popup-{temp,week}-{de,en}-{light,dark}.png):
?dialog=0, tab "Fenster" (help of the duration open) and tab "Wochenprogramm" with Saturday open, cut to the pop-up.

Page "eQ-3 MAX!" (website/assets/panel*.png): tests/card/panel-harness.html, made-up
devices on two radio modules, the user's own order in the ground floor.
  panel-{de,en}.png        whole page, 1440 px wide
  panel-hero-{de,en}.png   top left part (radio modules, first cards) for README and home page
  panel-handy-{de,en}.png  phone width, "Anordnen" on, upper floor folded
  abgleich-{de,en}.png     tab "Abgleich" (?balancing=suggest&tab=abgleich), four made-up rooms on two floors
  abgleich-karte-{de,en}.png  balancing card (overview-harness.html?shot=balancingcard)

Tour for the README (website/assets/tour-{de,en}.gif): panel, reception overview (?rf=1), card
with pop-up, week program – four captioned slides; uses the images above, so make them first.

Social preview (website/assets/social-preview.png, 1280 x 640): logo, claim and the English
hero; upload by hand under GitHub → Settings → Social preview (there is no API for it).

Serves the repository on 127.0.0.1, renders with headless Chromium. Needs chromium (or
chromium-browser, google-chrome),
Pillow and the network (icon font from jsdelivr).

    python3 tools/screenshots.py               # all images
    python3 tools/screenshots.py popups        # only some: cards, popups, panel, tour, social
"""

from __future__ import annotations

import functools
import http.server
import json
import re
import shutil
import sys
import subprocess
import tempfile
import threading
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "website" / "assets"
CARD_CUTS = {"kompakt": (0, 3), "ring": (3, 5), "kachel": (5, 7)}


@functools.cache
def browser() -> str:
    for name in ("chromium", "chromium-browser", "google-chrome"):
        if found := shutil.which(name):
            return found
    raise SystemExit("no chromium, chromium-browser or google-chrome found")


def chromium(width: int, height: int, *args: str, scale: int = 1) -> str:
    return subprocess.run(
        [browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-prefers-reduced-motion", "--virtual-time-budget=5000",
         f"--window-size={width},{height}", f"--force-device-scale-factor={scale}", *args],
        capture_output=True, text=True, timeout=120, check=True,
    ).stdout


def rects(url: str, width: int, height: int, attr: str) -> Any:
    dom = chromium(width, height, "--dump-dom", url + "&rects=1")
    found = re.search(rf'{attr}="([^"]+)"', dom)
    if not found:
        raise SystemExit(f"no positions for {url}")
    return json.loads(found.group(1).replace("&quot;", '"'))


def shot(url: str, width: int, height: int, scale: int = 1) -> Image.Image:
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "page.png"
        chromium(width, height, f"--screenshot={target}", url, scale=scale)
        return Image.open(target).copy()


def save(image: Image.Image, target: Path) -> None:
    image.save(target, optimize=True)
    print(target.relative_to(ROOT), image.size[0], "x", image.size[1])


def cards(base: str) -> None:
    width, height = 1120, 1500
    for lang in ("de", "en"):
        for theme in ("light", "dark"):
            url = f"{base}/tests/card/harness.html?shot=1&lang={lang}&theme={theme}"
            boxes_all = rects(url, width, height, "data-rects")
            page = shot(url, width, height)
            for name, (first, last) in CARD_CUTS.items():
                boxes = boxes_all[first:last]
                box = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                       max(b[2] for b in boxes), max(b[3] for b in boxes))
                save(page.crop(box), ASSETS / "karte" / f"card-{name}-{lang}-{theme}.png")


# Pop-up tab → URL parameters; the week tab with Saturday in the editor.
POPUPS = {"temp": "tab=window&help=fenster_dauer", "week": "tab=week&day=Samstag"}


def popups(base: str) -> None:
    width, height = 1000, 1100
    for lang in ("de", "en"):
        for theme in ("light", "dark"):
            for name, params in POPUPS.items():
                url = f"{base}/tests/card/harness.html?shot=1&lang={lang}&theme={theme}&dialog=0&{params}"
                left, top, right, bottom, measured = rects(url, width, height, "data-dialog")
                page = shot(url, width, height)
                # --dump-dom gets a lower window than --screenshot; the pop-up sits in the middle.
                shift = (page.size[1] - measured) // 2
                save(page.crop((left - 2, top + shift - 2, right + 2, bottom + shift + 2)), ASSETS / "karte" / f"popup-{name}-{lang}-{theme}.png")


def panel(base: str) -> None:
    scale = 2
    for lang in ("de", "en"):
        url = f"{base}/tests/card/panel-harness.html?lang={lang}"
        info = rects(url, 1440, 900, "data-rects")
        height = int(info["height"]) + 16
        page = shot(url, 1440, height, scale)
        save(page, ASSETS / f"panel-{lang}.png")
        # Hero: from below the toolbar, 700 x 488 CSS pixels.
        save(page.crop((28 * scale, 68 * scale, 728 * scale, 556 * scale)), ASSETS / f"panel-hero-{lang}.png")

        url = f"{base}/tests/card/panel-harness.html?lang={lang}&narrow=1&arrange=1&collapsed=1"
        info = rects(url, 500, 900, "data-rects")
        height = int(info["height"]) + 16
        page = shot(url, 500, height, scale)
        top = int(info["areas"][0][1]) - 44  # the "Fertig" button above the first area
        bottom = int(info["areas"][-1][3]) + 12  # down to the folded upper floor
        save(page.crop((0, top * scale, 500 * scale, bottom * scale)), ASSETS / f"panel-handy-{lang}.png")


def balancing(base: str) -> None:
    """Tab "Abgleich" (website/assets/abgleich-{de,en}.png) with four made-up rooms on two floors, and the
    balancing card (abgleich-karte-{de,en}.png)."""
    scale = 2
    for lang in ("de", "en"):
        url = f"{base}/tests/card/panel-harness.html?lang={lang}&balancing=suggest&tab=abgleich&room=NEQ0000011"
        info = rects(url, 1200, 900, "data-rects")
        height = int(info["height"]) + 16
        page = shot(url, 1200, height, scale)
        left, top, right, bottom = (int(v) for v in info["balancing"])
        save(page.crop(((left - 8) * scale, (top - 8) * scale, (right + 8) * scale, (bottom + 8) * scale)), ASSETS / f"abgleich-{lang}.png")

        url = f"{base}/tests/card/overview-harness.html?lang={lang}&shot=balancingcard"
        page = shot(url, 480, 620, scale)
        bbox = page.convert("L").point(lambda v: 255 if v < 236 else 0).getbbox()
        if bbox:
            page = page.crop((max(0, bbox[0] - 16), max(0, bbox[1] - 16), min(page.width, bbox[2] + 16), min(page.height, bbox[3] + 16)))
        save(page, ASSETS / f"abgleich-karte-{lang}.png")


TOUR_SIZE = (1000, 680)
RF_BOTTOM = {"de": 606, "en": 586}  # CSS pixels: just below the reception overview at 980 px width
TOUR_CAPTIONS = {
    "en": ["Every thermostat, window and radio module on one page",
           "Which device is received badly – and which module hears it better",
           "The thermostat card: valve, battery, radio, every setting explained",
           "Week program and configuration right in the pop-up"],
    "de": ["Alle Thermostate, Fenster und Funkmodule auf einer Seite",
           "Welches Gerät schlecht empfangen wird – und welches Modul es besser hört",
           "Die Thermostatkarte: Ventil, Batterie, Funk, jede Einstellung erklärt",
           "Wochenprogramm und Konfiguration direkt im Pop-up"],
}


def font(size: int) -> Any:
    from PIL import ImageFont

    found = subprocess.run(["fc-match", "-f", "%{file}", "Inter:bold"], capture_output=True, text=True).stdout
    try:
        return ImageFont.truetype(found or "DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default(size)


def slide(caption: str, *images: Image.Image) -> Image.Image:
    from PIL import ImageDraw

    width, height = TOUR_SIZE
    head = 64
    canvas = Image.new("RGB", TOUR_SIZE, (244, 246, 249))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, width, head), fill=(44, 52, 64))
    size = 26
    while size > 16 and draw.textlength(caption, font=font(size)) > width - 56:
        size -= 1
    draw.text((28, head // 2), caption, font=font(size), fill=(255, 255, 255), anchor="lm")
    gap = 16
    room_w, room_h = width - 2 * 28, height - head - 2 * 24 - gap * (len(images) - 1)
    scale = min(room_w / max(i.size[0] for i in images), room_h / sum(i.size[1] for i in images), 1.0)
    sized = [i.convert("RGB").resize((int(i.size[0] * scale), int(i.size[1] * scale)), Image.LANCZOS) for i in images]
    top = head + (height - head - sum(i.size[1] for i in sized) - gap * (len(sized) - 1)) // 2
    for image in sized:
        canvas.paste(image, ((width - image.size[0]) // 2, top))
        top += image.size[1] + gap
    return canvas


def tour(base: str) -> None:
    scale = 2
    for lang in ("de", "en"):
        rf_url = f"{base}/tests/card/panel-harness.html?lang={lang}&rf=1"
        rf = shot(rf_url, 980, 1100, scale)
        karte = ASSETS / "karte"
        slides = [
            slide(TOUR_CAPTIONS[lang][0], Image.open(ASSETS / f"panel-hero-{lang}.png")),
            slide(TOUR_CAPTIONS[lang][1], rf.crop((16 * scale, 76 * scale, 964 * scale, RF_BOTTOM[lang] * scale))),
            slide(TOUR_CAPTIONS[lang][2], Image.open(karte / f"card-kompakt-{lang}-light.png"),
                  Image.open(karte / f"popup-temp-{lang}-light.png")),
            slide(TOUR_CAPTIONS[lang][3], Image.open(karte / f"popup-week-{lang}-light.png")),
        ]
        frames = [s.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for s in slides]
        target = ASSETS / f"tour-{lang}.gif"
        frames[0].save(target, save_all=True, append_images=frames[1:], duration=3500, loop=0, optimize=True)
        print(target.relative_to(ROOT), *TOUR_SIZE, f"{target.stat().st_size // 1024} KiB")


def social(base: str) -> None:
    from PIL import ImageDraw, ImageFilter

    width, height = 1280, 640
    canvas = Image.new("RGB", (width, height), (244, 246, 249))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, height - 14, width, height), fill=(240, 112, 40))
    logo = Image.open(ASSETS / "logo.png").convert("RGBA")
    logo = logo.resize((380, int(logo.size[1] * 380 / logo.size[0])), Image.LANCZOS)
    canvas.paste(logo, (60, 60), logo)
    y = 60 + logo.size[1] + 36
    for text, size, colour in (("directly in Home Assistant", 40, (46, 58, 72)),
                               ("CUL stick or flashed MAX! Cube", 26, (90, 102, 116)),
                               ("no Homegear · no cloud · local", 26, (90, 102, 116))):
        draw.text((64, y), text, font=font(size), fill=colour)
        y += size + 16
    pill = "New: move from the MAX! Cube without re-pairing"
    pill_font = font(20)
    pill_w = int(draw.textlength(pill, font=pill_font)) + 40
    draw.rounded_rectangle((64, y + 24, 64 + pill_w, y + 72), radius=24, fill=(240, 112, 40))
    draw.text((84, y + 48), pill, font=pill_font, fill=(255, 255, 255), anchor="lm")

    hero = Image.open(ASSETS / "panel-hero-en.png").convert("RGB")
    hero = hero.resize((500, int(hero.size[1] * 500 / hero.size[0])), Image.LANCZOS)
    left, top = width - hero.size[0] - 50, (height - hero.size[1]) // 2 - 6
    shadow = Image.new("L", (width, height), 0)
    ImageDraw.Draw(shadow).rounded_rectangle((left + 6, top + 10, left + hero.size[0] + 6, top + hero.size[1] + 10), 14, fill=90)
    canvas.paste((150, 160, 175), (0, 0), shadow.filter(ImageFilter.GaussianBlur(14)))
    canvas.paste(hero, (left, top))
    save(canvas, ASSETS / "social-preview.png")


def main() -> None:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args: Any) -> None:
            pass

    handler = functools.partial(Quiet, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        parts = {"cards": cards, "popups": popups, "panel": panel, "balancing": balancing, "tour": tour, "social": social}
        chosen = sys.argv[1:] or list(parts)
        if unknown := [name for name in chosen if name not in parts]:
            raise SystemExit(f"unknown: {', '.join(unknown)} (choose from {', '.join(parts)})")
        for name in chosen:
            parts[name](base)
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
