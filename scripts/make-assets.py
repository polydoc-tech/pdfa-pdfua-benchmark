"""Makes the fonts and the pictures of the test pages. The results are committed in
src/fonts and src/images, so this runs only when a page needs another font or picture.

Usage: make-assets.py <folder with the original fonts>

The originals are the variable fonts of https://github.com/google/fonts (Open Sans,
Noto Sans Arabic, Noto Sans JP, all under the SIL Open Font License) and Liberation Sans 2."""

import math
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "src" / "fonts"
IMAGES = ROOT / "src" / "images"
SOURCE = Path(sys.argv[1])

LATIN = [*range(0x20, 0x180), *range(0x2010, 0x2027), 0x2030, 0x20AC, 0x2122, 0x2212]
ARABIC = [*range(0x20, 0x7F), 0xA0, *range(0x600, 0x700), *range(0xFB50, 0xFE00), *range(0xFE70, 0xFF00)]
# Hiragana, katakana and the characters of the page: the whole font has 9 MB.
JAPANESE = [
    *range(0x20, 0x7F),
    *range(0x3000, 0x3100),
    *range(0xFF01, 0xFF5F),
    *{ord(c) for c in (ROOT / "src/pages/09-languages.html").read_text("utf-8") if 0x4E00 <= ord(c) <= 0x9FFF},
]


def web_font(source, name, unicodes=None, **axes):
    font = TTFont(SOURCE / source)
    if axes:
        font = instancer.instantiateVariableFont(font, axes, updateFontNames=True)
    if unicodes:
        options = subset.Options(layout_features=["*"], name_IDs=["*"], notdef_outline=True)
        subsetter = subset.Subsetter(options)
        subsetter.populate(unicodes=unicodes)
        subsetter.subset(font)
    font.flavor = "woff2"
    font.save(FONTS / f"{name}.woff2")


def drawing(width, height, draw, background=(0, 0, 0, 0), scale=3):
    image = Image.new("RGBA", (width * scale, height * scale), background)
    draw(ImageDraw.Draw(image), scale)
    return image.resize((width, height), Image.LANCZOS)


def coast(d, s):
    for y in range(400 * s):
        part = y / (400 * s)
        d.line([(0, y), (1200 * s, y)], fill=(int(250 - 20 * part), int(170 + 50 * part), int(120 + 80 * part)))
    d.rectangle([0, 400 * s, 1200 * s, 640 * s], fill=(70, 110, 140))
    d.ellipse([820 * s, 250 * s, 940 * s, 370 * s], fill=(255, 236, 190))
    for left, top, colour in ((700, 330, (150, 140, 150)), (420, 290, (105, 105, 120)), (0, 240, (60, 70, 80))):
        points = [(0, 640), (0, top)]
        points += [(x, top + 12 * math.sin(x / 40) + max(0, x - left * 0.6 - 200) * 0.7) for x in range(0, left + 500, 10)]
        points += [(left + 500, 640)]
        d.polygon([(x * s, min(y, 640) * s) for x, y in points], fill=colour)
    d.polygon([(x * s, y * s) for x, y in ((185, 250), (195, 110), (225, 110), (235, 250))], fill=(250, 250, 250))
    d.rectangle([192 * s, 85 * s, 228 * s, 110 * s], fill=(190, 60, 50))


def wave(d, s):
    d.line([(x * s, (30 + 14 * math.sin(x / 19)) * s) for x in range(10, 471)], fill=(90, 140, 170, 255), width=4 * s)


def profile(d, s):
    def height(km):
        peaks = ((6, 150), (14, 210), (23, 180), (32, 205), (42, 160))
        return 8 + sum(top * math.exp(-(((km - at) / 2.6) ** 2)) for at, top in peaks)

    line = [(60 + km / 2 * 11.5, 310 - height(km / 2) * 1.2) for km in range(0, 193)]
    d.polygon([(x * s, y * s) for x, y in [(60, 310), *line, (line[-1][0], 310)]], fill=(178, 205, 190))
    d.line([(x * s, y * s) for x, y in line], fill=(45, 100, 80), width=4 * s)
    d.line([(60 * s, 310 * s), (line[-1][0] * s, 310 * s)], fill=(60, 60, 60), width=2 * s)


def logo(d, s):
    d.ellipse([10 * s, 20 * s, 90 * s, 100 * s], fill=(255, 205, 130, 255))
    d.ellipse([30 * s, 40 * s, 70 * s, 80 * s], fill=(255, 255, 255, 140))
    strokes = {
        "L": [(120, 30, 132, 92), (120, 80, 160, 92)],
        "U": [(175, 30, 187, 92), (205, 30, 217, 92), (175, 80, 217, 92)],
        "M": [(232, 30, 244, 92), (256, 30, 268, 92), (280, 30, 292, 92), (232, 30, 292, 42)],
        "E": [(307, 30, 319, 92), (307, 30, 347, 42), (307, 55, 342, 67), (307, 80, 347, 92)],
        "N": [(362, 30, 374, 92), (396, 30, 408, 92), (362, 30, 408, 42)],
    }
    for boxes in strokes.values():
        for box in boxes:
            d.rectangle([n * s for n in box], fill=(255, 255, 255, 255))


def lamp(d, s):
    for step in range(40):
        d.polygon(
            [(x * s, y * s) for x, y in ((470, 300), (610, 230), (700 + step, 690), (330 - step, 690))],
            fill=(255, 220, 130, 30 + step),
        )
    d.line([(n * s) for n in (260, 680, 260, 380)], fill=(50, 60, 90, 255), width=14 * s)
    d.line([(n * s) for n in (260, 380, 500, 200)], fill=(50, 60, 90, 255), width=14 * s)
    d.ellipse([242 * s, 362 * s, 278 * s, 398 * s], fill=(30, 36, 60, 255))
    d.ellipse([140 * s, 660 * s, 380 * s, 710 * s], fill=(50, 60, 90, 255))
    d.polygon([(x * s, y * s) for x, y in ((470, 170), (530, 140), (640, 225), (440, 315))], fill=(224, 138, 91, 255))


def shade(colour):
    def draw(d, s):
        d.polygon([(x * s, y * s) for x, y in ((110, 30), (190, 30), (270, 160), (30, 160))], fill=(*colour, 255))
        d.ellipse([30 * s, 145 * s, 270 * s, 175 * s], fill=(*[int(c * 0.8) for c in colour], 255))

    return draw


FONTS.mkdir(parents=True, exist_ok=True)
IMAGES.mkdir(parents=True, exist_ok=True)
for weight in (300, 400, 600, 700):
    web_font("opensans_OpenSans.ttf", f"OpenSans-{weight}", LATIN, wght=weight, wdth=100)
web_font("opensans_OpenSans-Italic.ttf", "OpenSans-400i", LATIN, wght=400, wdth=100)
web_font("opensans_OpenSans-Italic.ttf", "OpenSans-700i", LATIN, wght=700, wdth=100)
for weight in (400, 700):
    web_font("notosansarabic_NotoSansArabic.ttf", f"NotoSansArabic-{weight}", ARABIC, wght=weight, wdth=100)
web_font("notosansjp_NotoSansJP.ttf", "NotoSansJP-400", JAPANESE, wght=400)
web_font("LiberationSans-Regular.ttf", "LiberationSans-400")
web_font("LiberationSans-Bold.ttf", "LiberationSans-700")

drawing(1200, 640, coast, (255, 255, 255, 255), 2).convert("RGB").save(IMAGES / "coast.jpg", quality=85)
for name, width, height, draw in (
    ("wave", 480, 60, wave),
    ("profile", 1200, 360, profile),
    ("lumen-logo", 420, 120, logo),
    ("lamp", 780, 780, lamp),
    ("shade-orange", 300, 200, shade((224, 138, 91))),
    ("shade-blue", 300, 200, shade((80, 120, 190))),
    ("shade-green", 300, 200, shade((110, 160, 100))),
):
    drawing(width, height, draw).save(IMAGES / f"{name}.png", optimize=True)
