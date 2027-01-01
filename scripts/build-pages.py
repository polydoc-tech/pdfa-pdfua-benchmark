"""Writes pages/*.html from src/pages/*.html: puts the fonts and pictures into the file,
so that every tool gets the same single file and nothing depends on the machine.

In a source page, /*@font Open Sans 400 700i*/ becomes @font-face rules and
"@image name.png" becomes a data URI."""

import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TYPES = {"png": "image/png", "jpg": "image/jpeg"}


def encoded(path):
    return base64.b64encode(path.read_bytes()).decode()


def font_rules(match):
    family, styles = re.fullmatch(r"(.+?)((?: \d+i?)+)", match[1]).groups()
    return "\n      ".join(
        f'@font-face {{ font-family: "{family}"; font-weight: {style.rstrip("i")}; '
        f'font-style: {"italic" if style.endswith("i") else "normal"}; '
        f'src: url("data:font/woff2;base64,{encoded(ROOT / "src/fonts" / (family.replace(" ", "") + "-" + style + ".woff2"))}") '
        f'format("woff2"); }}'
        for style in styles.split()
    )


def image(match):
    return f'"data:{TYPES[match[1].rsplit(".")[-1]]};base64,{encoded(ROOT / "src/images" / match[1])}"'


for source in sorted((ROOT / "src/pages").glob("*.html")):
    page = source.read_text("utf-8")
    page = re.sub(r"/\*@font (.+?)\*/", font_rules, page)
    page = re.sub(r'"@image ([^"]+)"', image, page)
    (ROOT / "pages" / source.name).write_text(page, "utf-8")
    print(source.name, len(page))
