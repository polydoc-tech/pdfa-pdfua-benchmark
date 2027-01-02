# HTML to PDF/A and PDF/UA: a benchmark

Ten HTML pages, printed with four tools and checked with [veraPDF](https://verapdf.org/). This repo
has the pages, the PDFs, the raw veraPDF reports and the scripts.

**[PolyDoc](https://polydoc.tech) runs this benchmark and is one of the four tools.** Its failures are
published as measured. If a tool is used in a way that puts it at a disadvantage, please open an issue.

## Result of 2 January 2027

Files that pass veraPDF, out of ten:

| Tool | PDF/UA-1 | PDF/A-2b | Both in one file |
|---|---|---|---|
| Puppeteer 26.3.0, no further step | 0 | 0 | 0 |
| Gotenberg 9.19.1, tags from the HTML | 4 | 10 | 4 |
| The same with `aggressive=true` | 5 | 10 | 5 |
| Gotenberg 9.19.1, tags guessed from the layout | 9 | not run | 9 |
| WeasyPrint 70.0 | 5 | 10 | no option |
| PolyDoc API on 2 January 2027 | 10 | 10 | 10 |
| PolyDoc API on 1 January 2027, before the fixes | 6 | 9 | 6 |

**PolyDoc knew the test.** After the first run we fixed what it showed, and then ran the same ten pages
again. So 10 of 10 says that these faults are gone. It doesn't say that every page passes on PolyDoc. The
other tools ran in the same versions as on 1 January, and every pass and every failed rule is the same.

**A pass is not the whole story.** veraPDF cannot see these:

- The files with guessed tags pass most often and keep the least. None of the 19 tables has a table tag,
  none of the 44 list items has a list tag, and all 16 alternative texts are gone. Of 59 headings, 20 have
  the right tag, and 42 heading tags sit on other text or have another level. The pictures on two
  pages have texts such as "Image: X6" instead.
- With `aggressive=true`, page 05 passes because each `<figure>` gets the text "Figure".
- WeasyPrint runs no JavaScript. The chart on page 10 is missing, and the file passes. The amounts on page 03
  have no thousands separators, because a script adds them.
- On page 06, PolyDoc puts the icons "!" and "i" into the headings beside them, so one heading reads "iPlanned
  work on 20 December". In the HTML the icons belong to the box around the heading. In the first run these
  icons had no tag, and the page failed.
- In the first run, the bold Japanese text in PolyDoc's two PDF/A files of page 9 showed other characters.
  veraPDF reported the font, but not that the text was wrong, and the character count below did not see it
  either: the right characters were still stored behind the wrong shapes. Since the fix, the page looks right.
- On page 9 the Arabic text looks right in all files. Copied out of WeasyPrint's file, it has wrong
  letters. Gotenberg's file loses three characters.

Every page, every rule and the tag counts: [2 January 2027](runs/2027-01-02/results.md),
[1 January 2027](runs/2027-01-01/results.md).

## The pages

| Page | What it tests |
|---|---|
| [01 council minutes](pages/01-council-minutes.html), [02 fee statement](pages/02-fee-statement.html), [03 project report](pages/03-project-report.html) | PolyDoc's own examples, reworked earlier until they passed on PolyDoc |
| [04 article](pages/04-article.html) | Bold, italics, nested lists, links, in-page anchors |
| [05 blog post](pages/05-blog-post.html) | `<figure>`, a decorative image with `alt=""`, `<q>` |
| [06 cards](pages/06-cards.html) | Coloured `<div>` boxes, shadows, `::before` icons |
| [07 long table](pages/07-long-table.html) | A `<thead>` background, merged and empty cells, several pages |
| [08 images](pages/08-images.html) | Transparent PNG, opacity, a gradient, a labelled SVG |
| [09 languages](pages/09-languages.html) | German, Arabic and Japanese, with bold Japanese and only a regular font |
| [10 script chart](pages/10-script-chart.html) | A chart drawn by JavaScript, with a text alternative |

On the three examples PolyDoc has a head start, so `results.md` also counts the seven new pages alone.
In the first run PolyDoc passed PDF/UA-1 there on 3, Gotenberg on 3, 4 or 6 depending on the mode, and
WeasyPrint on 4. In the second run PolyDoc passed on all 7, and the others did not change.

The pages were committed before the first run and have not changed since. We chose patterns that are
common in HTML, and knew from earlier tests that PolyDoc failed on some of them. All pages are valid HTML
according to the [Nu Html Checker](https://validator.github.io/validator/).

Fonts and pictures are inside each file. Two details still depend on the machine: the company name on
pages 01 and 03 asks for Open Sans Condensed, and so looks different in PolyDoc's files, and the labels
inside two SVG pictures use a font of the machine.

## The settings

Each tool gets the page as one HTML file, the page size from its CSS, and the settings its own
documentation names.

- **Puppeteer**: `page.pdf()` with its defaults, which include tags. This is the baseline: no step for
  PDF/A or PDF/UA.
- **Gotenberg**: the Chromium route with the
  [`remediate`](https://gotenberg.dev/docs/pdf/remediate) stage, title and language. Its documentation
  recommends `nativeTaggedPdf=true`, so that the tags follow the HTML. A second mode adds
  `aggressive=true`. A third mode leaves `nativeTaggedPdf` off, and `remediate` then guesses
  the tags.
- **WeasyPrint**: `--pdf-variant pdf/ua-1` and `--pdf-variant pdf/a-2b`. For PDF/A, a style sheet sets
  `image-rendering: crisp-edges`, as its
  [documentation](https://doc.courtbouillon.org/weasyprint/stable/common_use_cases.html) asks. No variant
  is both. We tried to add the PDF/UA mark with `--xmp-metadata`, but it lands in a second metadata
  block, and veraPDF does not count it.
- **PolyDoc**: the public API with `pdf.pdfua` and `pdf.pdfa`, without `verify`, so that a file that
  fails comes back too.

veraPDF 1.30.4 checks every file. PolyDoc also uses veraPDF for its own check, in another version, and
that verdict is not used here.

Two more checks compare each PDF with its page. One counts the characters that are missing. The other
compares the tags: the text and level of each heading, the alternative texts, and the number of header
cells, list items, links and tables.

## Run it yourself

You need Docker, Python 3 and a PolyDoc API key. A run takes about five minutes and uses 30 conversions.

```bash
docker build -t pdf-benchmark-weasyprint tools/weasyprint
POLYDOC_API_KEY_FILE=path/to/key ./run.py "$(date +%F)"
```

`./run.py --only-results 2027-01-01` counts the files of a run again, without printing anything.

The date is the name of the folder in `runs/`. Each run keeps its own PDFs and reports, and old runs are
not changed. The exact versions are in `run.py` and `tools/weasyprint/requirements.txt`. The public API
has no version to choose, so PolyDoc's result belongs to the day of the run.

## Licence

The pages and scripts are under the [MIT licence](LICENSE). The fonts are under the SIL Open Font
License, see `src/fonts/licenses/`.
