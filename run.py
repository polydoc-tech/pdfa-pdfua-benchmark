#!/usr/bin/env python3
"""Prints every page in pages/ with every tool, checks each PDF with veraPDF and writes
runs/<date>/: the PDFs, the raw veraPDF reports, results.json and results.md.

Needs docker and a PolyDoc API key in the file named by POLYDOC_API_KEY_FILE.

Usage: run.py [--only-results] <date>"""

import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = sorted((ROOT / "pages").glob("*.html"))

PUPPETEER = (
    "ghcr.io/puppeteer/puppeteer:26.3.0"
    "@sha256:a17db30d6972c4bfb849c04a6be562f0695cf8d907fe4e5e848bc768236020a4"
)
GOTENBERG = (
    "gotenberg/gotenberg:9.19.1-chromium"
    "@sha256:51b0f3c0a1da684c9f1ab4ef7b7255a05e219c3d21cef939cd5871dc6ccc0d36"
)
WEASYPRINT = "pdf-benchmark-weasyprint"  # tools/weasyprint/Dockerfile
VERAPDF = (
    "verapdf/cli:v1.30.4"
    "@sha256:63368707c56282f201d51c04b6697e0f25ba80fae48a855955cecb31512f2d88"
)
GOTENBERG_URL = "http://127.0.0.1:13123"
POLYDOC_URL = "https://api.polydoc.tech/pdf/convert"

# Each target is one PDF, checked against these veraPDF flavours.
TARGETS = {"ua": ["ua1"], "a": ["2b"], "both": ["ua1", "2b"]}
GOTENBERG_PROFILES = {"ua": "PDF/UA-1", "a": "PDF/A-2b", "both": ["PDF/A-2b", "PDF/UA-1"]}
WEASYPRINT_VARIANTS = {"ua": "pdf/ua-1", "a": "pdf/a-2b"}  # no variant is both
POLYDOC_OPTIONS = {
    "ua": {"pdfua": {}},
    "a": {"pdfa": {"level": "2b"}},
    "both": {"pdfua": {}, "pdfa": {"level": "2b"}},
}
SHOWCASE = 3  # the first pages are PolyDoc's own examples
RUN_TOOLS = ["puppeteer", "gotenberg", "gotenberg-aggressive", "gotenberg-guessed-tags", "weasyprint", "polydoc"]
TAG_KINDS = ["headings", "alts", "TH", "LI", "Link", "Table"]


def docker(*args, **kwargs):
    done = subprocess.run(["docker", *args], text=True, capture_output=True, **kwargs)
    if done.returncode:
        sys.exit(f"docker {args[0]}: exit {done.returncode}\n{done.stderr[-2000:]}")
    return done.stdout


def post(url, body, content_type, token=None):
    request = urllib.request.Request(url, data=body, method="POST")
    request.add_header("Content-Type", content_type)
    request.add_header("User-Agent", "pdfa-pdfua-benchmark")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.read(), response.headers
    except urllib.error.HTTPError as error:
        sys.exit(f"{url}: HTTP {error.code}: {error.read().decode(errors='replace')[:2000]}")


def page_facts(page):
    html = page.read_text("utf-8")
    title = re.search(r"<title>([^<]+)</title>", html)[1].replace("&nbsp;", " ")
    return html, title, re.search(r'<html lang="([^"]+)"', html)[1]


def run_puppeteer(out):
    (out / "pdf/puppeteer").mkdir(parents=True)
    (out / "text").mkdir()
    (out / "structure").mkdir()
    docker(
        "run", "--rm", "--init", "-u", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
        "-e", "PUPPETEER_CACHE_DIR=/home/pptruser/.cache/puppeteer",
        "-v", f"{ROOT / 'pages'}:/pages:ro", "-v", f"{out}:/out",
        "-v", f"{ROOT / 'scripts/puppeteer.cjs'}:/home/pptruser/run.cjs:ro",
        "-w", "/home/pptruser", PUPPETEER, "node", "run.cjs",
    )


def run_weasyprint(out):
    for target, variant in WEASYPRINT_VARIANTS.items():
        folder = out / "pdf/weasyprint" / target
        folder.mkdir(parents=True)
        # "If your document includes images, you must set the image-rendering:
        # crisp-edges property", says the PDF/A section of
        # https://doc.courtbouillon.org/weasyprint/stable/common_use_cases.html
        style = "-s /tool/pdfa.css " if target == "a" else ""
        log = docker(
            "run", "--rm", "-u", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
            "-v", f"{ROOT / 'pages'}:/pages:ro", "-v", f"{folder}:/out",
            "-v", f"{ROOT / 'tools/weasyprint'}:/tool:ro", WEASYPRINT, "sh", "-c",
            'for page in /pages/*.html; do echo "$page"; '
            f'weasyprint {style}--pdf-variant {variant} "$page" "/out/$(basename "$page" .html).pdf" 2>&1; done',
        )
        # Its warnings quote whole data URIs.
        (folder / "log.txt").write_text("".join(f"{line[:300]}\n" for line in log.splitlines()))


def gotenberg(page, target, tool):
    html, title, language = page_facts(page)
    stage = {"op": "remediate", "profile": GOTENBERG_PROFILES[target], "title": title, "language": language}
    if tool == "gotenberg-aggressive":
        stage["aggressive"] = True
    fields = {
        "paperSize": "A4",
        "preferCssPageSize": "true",
        "printBackground": "true",
        # Without Chromium's tags, remediate guesses them from the layout.
        "nativeTaggedPdf": "false" if tool == "gotenberg-guessed-tags" else "true",
        "stages": json.dumps([stage]),
    }
    boundary = uuid.uuid4().hex
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in fields.items()]
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="index.html"\r\n'
        f"Content-Type: text/html\r\n\r\n{html}\r\n--{boundary}--\r\n"
    )
    pdf, headers = post(
        f"{GOTENBERG_URL}/forms/chromium/convert/html",
        "".join(parts).encode(),
        f"multipart/form-data; boundary={boundary}",
    )
    return pdf, {k: v for k, v in headers.items() if k.lower().startswith("gotenberg-")}


def run_gotenberg(out, jobs, tool):
    container = docker("run", "-d", "--rm", "-p", "127.0.0.1:13123:3000", GOTENBERG).strip()
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(f"{GOTENBERG_URL}/health", timeout=2)
                break
            except OSError:
                time.sleep(0.5)
        answers = {}
        for page, target in jobs:
            pdf, headers = gotenberg(page, target, tool)
            path = out / "pdf" / tool / target / f"{page.stem}.pdf"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(pdf)
            answers[f"{target}/{page.stem}"] = headers
        if answers:
            (out / "pdf" / tool / "headers.json").write_text(json.dumps(answers, indent=2) + "\n")
    finally:
        docker("stop", container)


def run_polydoc(out):
    token = Path(os.environ["POLYDOC_API_KEY_FILE"]).expanduser().read_text().strip()
    for page in PAGES:
        for target, options in POLYDOC_OPTIONS.items():
            body = {
                "source": page.read_text("utf-8"),
                "layout": {"preferCSSPageSize": True, "printBackground": True},
                "pdf": options,
            }
            pdf, _ = post(POLYDOC_URL, json.dumps(body).encode(), "application/json", token)
            path = out / "pdf/polydoc" / target / f"{page.stem}.pdf"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(pdf)


def verapdf(out, tool):
    """Writes report/<tool>/.../<page>.<flavour>.xml for every PDF of the tool."""
    jobs = []
    for pdf in sorted((out / "pdf" / tool).rglob("*.pdf")):
        target = pdf.parent.name if pdf.parent.name in TARGETS else "both"
        for flavour in TARGETS[target]:
            report = out / "report" / pdf.relative_to(out / "pdf").with_suffix(f".{flavour}.xml")
            report.parent.mkdir(parents=True, exist_ok=True)
            jobs.append(f"{flavour} /run/{pdf.relative_to(out)} /run/{report.relative_to(out)}")
    if not jobs:
        return
    # Exit code 1 means that a file failed, so only other codes are errors.
    docker(
        "run", "--rm", "-i", "-u", f"{os.getuid()}:{os.getgid()}", "-v", f"{out}:/run", "--entrypoint", "sh", VERAPDF,
        "-c", "xargs -P 8 -n 3 sh -c '/opt/verapdf/verapdf --flavour $0 --format xml $1 > $2; [ $? -le 1 ] || exit 255'",
        input="\n".join(jobs) + "\n",
    )


def verdict(report):
    result = ET.parse(report).find(".//validationReport")
    rules = [
        {
            "rule": f"{rule.get('clause')}-{rule.get('testNumber')}",
            "checks": int(rule.get("failedChecks")),
            "description": rule.findtext("description"),
        }
        for rule in result.iter("rule")
        if rule.get("status") == "failed"
    ]
    passed = result.get("isCompliant") == "true"
    assert passed == (not rules), report
    return {"passed": passed, "failed_rules": rules}


def characters(text):
    return Counter(c for c in unicodedata.normalize("NFKC", text) if unicodedata.category(c)[0] in "LNPS")


def text_check(out):
    """Characters of the page that are not in the PDF. Order and line breaks don't count."""
    pdfs = sorted((out / "pdf").rglob("*.pdf"))
    script = 'while read -r f; do pdftotext -enc UTF-8 "/run/$f" - | tr "\\n\\f" "  "; echo; done'
    texts = docker(
        "run", "--rm", "-i", "-v", f"{out}:/run:ro", WEASYPRINT, "sh", "-c", script,
        input="".join(f"{pdf.relative_to(out)}\n" for pdf in pdfs),
    ).split("\n")
    missing = {}
    for pdf, text in zip(pdfs, texts):
        page = characters((out / "text" / f"{pdf.stem}.txt").read_text("utf-8"))
        missing[pdf.relative_to(out / "pdf").as_posix()] = {
            "characters": page.total(),
            "missing": (page - characters(text)).total(),
        }
    return missing


def tag_check(out):
    """How many headings (with their level), alternative texts, header cells, list items,
    links and tables of the page have a tag in the PDF."""
    found = json.loads(docker(
        "run", "--rm", "-v", f"{out}:/run:ro", "-v", f"{ROOT / 'scripts'}:/scripts:ro", WEASYPRINT,
        "python", "/scripts/tags.py",
    ))
    kept = {}
    for name, tags in found.items():
        page = json.loads((out / "structure" / f"{Path(name).stem}.json").read_text("utf-8"))
        kept[name] = {}
        for kind in TAG_KINDS:
            expected, actual = page[kind], tags.get(kind, 0)
            if isinstance(expected, list):
                count = (Counter(expected) & Counter(actual)).total()
                kept[name][kind] = {"page": len(expected), "kept": count, "in_pdf": len(actual)}
            else:
                kept[name][kind] = {"page": expected, "kept": min(expected, actual), "in_pdf": actual}
    return kept


def results(out):
    texts = text_check(out)
    tags = tag_check(out)
    data = {}
    for tool in RUN_TOOLS:
        data[tool] = {}
        for page in PAGES:
            entry = data[tool][page.stem] = {}
            for target, flavours in TARGETS.items():
                folder = tool if tool == "puppeteer" else f"{tool}/{target}"
                if not (out / "pdf" / folder / f"{page.stem}.pdf").exists():
                    continue
                checks = {f: verdict(out / "report" / folder / f"{page.stem}.{f}.xml") for f in flavours}
                entry[target] = {
                    "passed": all(check["passed"] for check in checks.values()),
                    "checks": checks,
                    "text": texts[f"{folder}/{page.stem}.pdf"],
                    "tags": tags[f"{folder}/{page.stem}.pdf"],
                }
    (out / "results.json").write_text(json.dumps(data, indent=1) + "\n")

    def cell(entry):
        if entry is None:
            return ""
        rules = [r["rule"] for check in entry["checks"].values() for r in check["failed_rules"]]
        text = "pass" if entry["passed"] else f"fail: {', '.join(rules)}"
        lost = entry["text"]["missing"]
        return text + (f" ({lost} of {entry['text']['characters']} characters missing)" if lost else "")

    names = {"ua": "PDF/UA-1", "a": "PDF/A-2b", "both": "PDF/UA-1 and PDF/A-2b in one file"}
    lines = [
        f"# Results of {out.name}", "",
        "Made by `run.py`. Files that pass veraPDF, of ten: three showcase pages that PolyDoc had already",
        "fixed for itself, and seven new ones. A pass says nothing about lost text or tags: see below.", "",
        "| Tool | " + " | ".join(f"{names[t]}: all | showcase | new" for t in names) + " |",
        "|---" * (3 * len(names) + 1) + "|",
    ]
    for tool in RUN_TOOLS:
        row = []
        for target in names:
            entries = [data[tool][page.stem].get(target) for page in PAGES]
            # Aggressive runs only where the normal run failed.
            if tool == "gotenberg-aggressive":
                entries = [e or data["gotenberg"][p.stem][target] for e, p in zip(entries, PAGES)]
            if None in entries:
                row += ["", "", ""]
                continue
            passed = [entry["passed"] for entry in entries]
            row += [f"{sum(part)} of {len(part)}" for part in (passed, passed[:SHOWCASE], passed[SHOWCASE:])]
        lines.append(f"| {tool} | " + " | ".join(row) + " |")
    lines += [
        "", "An empty cell means that the tool has no such option, or that the mode was not run.",
        "A failed cell below names the rules that veraPDF reported.", "",
    ]
    for target, name in names.items():
        lines += [f"## {name}", "", "| Page | " + " | ".join(RUN_TOOLS) + " |", "|---" * (len(RUN_TOOLS) + 1) + "|"]
        for page in PAGES:
            cells = []
            for tool in RUN_TOOLS:
                entry = data[tool][page.stem].get(target)
                cells.append(cell(entry))
            lines.append(f"| {page.stem} | " + " | ".join(cells) + " |")
        lines.append("")
    lines += [
        "## What the PDF/UA-1 files keep of the page's structure", "",
        "Elements of all ten pages that have the right tag in the PDF. A heading counts when its level is",
        "right, a picture when its alternative text is there. veraPDF does not check this.", "",
        "| Tool | headings | alternative texts | header cells | list items | links | tables |",
        "|---|---|---|---|---|---|---|",
    ]
    for tool in RUN_TOOLS:
        entries = [e.get("ua") or e.get("both") for e in data[tool].values()]
        if None in entries:
            continue
        sums = [[sum(e["tags"][kind][key] for e in entries) for key in ("kept", "page")] for kind in TAG_KINDS]
        lines.append(f"| {tool} | " + " | ".join(f"{kept} of {total}" for kept, total in sums) + " |")
    (out / "results.md").write_text("\n".join(lines) + "\n")
    return data


def main():
    only_results = "--only-results" in sys.argv
    out = ROOT / "runs" / sys.argv[-1]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", out.name):
        sys.exit(__doc__)
    if not only_results:
        if out.exists():
            sys.exit(f"{out} exists")
        out.mkdir(parents=True)
        for name, step in (
            ("puppeteer", lambda: run_puppeteer(out)),
            ("weasyprint", lambda: run_weasyprint(out)),
            ("gotenberg", lambda: run_gotenberg(out, [(p, t) for p in PAGES for t in TARGETS], "gotenberg")),
            ("polydoc", lambda: run_polydoc(out)),
        ):
            start = time.time()
            step()
            verapdf(out, name)
            print(f"{name}: {time.time() - start:.0f} s", flush=True)
        failed = [
            (p, t)
            for p in PAGES
            for t, flavours in TARGETS.items()
            if not all(verdict(out / f"report/gotenberg/{t}/{p.stem}.{f}.xml")["passed"] for f in flavours)
        ]
        run_gotenberg(out, failed, "gotenberg-aggressive")
        verapdf(out, "gotenberg-aggressive")
        run_gotenberg(out, [(p, t) for p in PAGES for t in ("ua", "both")], "gotenberg-guessed-tags")
        verapdf(out, "gotenberg-guessed-tags")
    results(out)
    print((out / "results.md").read_text())


main()
