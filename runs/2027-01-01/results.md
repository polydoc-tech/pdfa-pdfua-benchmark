# Results of 2027-01-01

Made by `run.py`. Files that pass veraPDF, of ten: three showcase pages that PolyDoc had already
fixed for itself, and seven new ones. A pass says nothing about lost text or tags: see below.

| Tool | PDF/UA-1: all | showcase | new | PDF/A-2b: all | showcase | new | PDF/UA-1 and PDF/A-2b in one file: all | showcase | new |
|---|---|---|---|---|---|---|---|---|---|
| puppeteer | 0 of 10 | 0 of 3 | 0 of 7 | 0 of 10 | 0 of 3 | 0 of 7 | 0 of 10 | 0 of 3 | 0 of 7 |
| gotenberg | 4 of 10 | 1 of 3 | 3 of 7 | 10 of 10 | 3 of 3 | 7 of 7 | 4 of 10 | 1 of 3 | 3 of 7 |
| gotenberg-aggressive | 5 of 10 | 1 of 3 | 4 of 7 | 10 of 10 | 3 of 3 | 7 of 7 | 5 of 10 | 1 of 3 | 4 of 7 |
| gotenberg-guessed-tags | 9 of 10 | 3 of 3 | 6 of 7 |  |  |  | 9 of 10 | 3 of 3 | 6 of 7 |
| weasyprint | 5 of 10 | 1 of 3 | 4 of 7 | 10 of 10 | 3 of 3 | 7 of 7 |  |  |  |
| polydoc | 6 of 10 | 3 of 3 | 3 of 7 | 9 of 10 | 3 of 3 | 6 of 7 | 6 of 10 | 3 of 3 | 3 of 7 |

WeasyPrint has no option for both in one file. Guessed tags were not run for PDF/A-2b, which needs none.
A failed cell below names the rules that veraPDF reported.

## PDF/UA-1

| Page | puppeteer | gotenberg | gotenberg-aggressive | gotenberg-guessed-tags | weasyprint | polydoc |
|---|---|---|---|---|---|---|
| 01-council-minutes | fail: 7.18.5-2, 7.1-8, 7.1-5, 7.18.1-2, 7.1-3 | fail: 7.1-5 | fail: 7.1-5 | pass | pass | pass |
| 02-fee-statement | fail: 7.1-5, 7.1-3, 7.1-8 | fail: 7.1-5 | fail: 7.1-5 | pass | fail: 7.3-1 | pass |
| 03-project-report | fail: 7.1-3, 7.1-8 | pass | pass | pass | fail: 7.3-1 (37 of 4016 characters missing) | pass |
| 04-article | fail: 7.18.5-2, 7.18.1-2, 7.1-8, 7.2-20, 7.1-5 | fail: 7.1-5 | fail: 7.1-5 | pass | fail: 7.18.5-1 | pass |
| 05-blog-post | fail: 7.3-1, 7.1-8, 7.1-3 | fail: 7.3-1 | pass | pass | fail: 7.3-1 | fail: 7.1-3, 7.3-1 |
| 06-cards | fail: 7.1-3, 7.1-8 | pass | pass | pass | pass | fail: 7.1-3 |
| 07-long-table | fail: 7.1-8, 7.1-3, 7.2-43 | fail: 7.2-43 | fail: 7.2-43 | pass | pass | fail: 7.1-3, 7.2-43 |
| 08-images | fail: 7.1-8 | pass | pass | pass | fail: 7.3-1, 7.1-3 | pass |
| 09-languages | fail: 7.1-5, 7.1-8, 7.21.7-2 | fail: 7.1-5, 7.21.7-1 (3 of 588 characters missing) | fail: 7.21.7-1, 7.1-5 (3 of 588 characters missing) | fail: 7.1-3, 7.21.7-1 (3 of 588 characters missing) | pass (31 of 588 characters missing) | fail: 7.21.7-2 |
| 10-script-chart | fail: 7.1-8 | pass | pass | pass | pass (120 of 398 characters missing) | pass |

## PDF/A-2b

| Page | puppeteer | gotenberg | gotenberg-aggressive | gotenberg-guessed-tags | weasyprint | polydoc |
|---|---|---|---|---|---|---|
| 01-council-minutes | fail: 6.6.2.1-1, 6.2.4.3-2, 6.1.3-1 | pass | pass |  | pass | pass |
| 02-fee-statement | fail: 6.1.3-1, 6.2.4.3-2, 6.6.2.1-1 | pass | pass |  | pass | pass |
| 03-project-report | fail: 6.2.10-2, 6.1.3-1, 6.2.4.3-2, 6.6.2.1-1 | pass | pass |  | pass (37 of 4016 characters missing) | pass |
| 04-article | fail: 6.1.3-1, 6.6.2.1-1, 6.2.4.3-2 | pass | pass |  | pass | pass |
| 05-blog-post | fail: 6.1.3-1, 6.2.10-2, 6.2.4.3-2, 6.6.2.1-1 | pass | pass |  | pass | pass |
| 06-cards | fail: 6.2.4.3-2, 6.2.10-2, 6.6.2.1-1, 6.1.3-1 | pass | pass |  | pass | pass |
| 07-long-table | fail: 6.1.3-1, 6.6.2.1-1, 6.2.4.3-2 | pass | pass |  | pass | pass |
| 08-images | fail: 6.6.2.1-1, 6.2.10-2, 6.1.3-1, 6.2.4.3-2 | pass | pass |  | pass | pass |
| 09-languages | fail: 6.6.2.1-1, 6.2.4.3-2, 6.1.3-1 | pass | pass |  | pass (31 of 588 characters missing) | fail: 6.2.11.5-1, 6.2.11.2-3, 6.2.11.8-1, 6.2.11.4.1-2 |
| 10-script-chart | fail: 6.1.3-1, 6.6.2.1-1, 6.2.4.3-2 | pass | pass |  | pass (120 of 398 characters missing) | pass |

## PDF/UA-1 and PDF/A-2b in one file

| Page | puppeteer | gotenberg | gotenberg-aggressive | gotenberg-guessed-tags | weasyprint | polydoc |
|---|---|---|---|---|---|---|
| 01-council-minutes | fail: 7.18.5-2, 7.1-8, 7.1-5, 7.18.1-2, 7.1-3, 6.6.2.1-1, 6.2.4.3-2, 6.1.3-1 | fail: 7.1-5 | fail: 7.1-5 | pass |  | pass |
| 02-fee-statement | fail: 7.1-5, 7.1-3, 7.1-8, 6.1.3-1, 6.2.4.3-2, 6.6.2.1-1 | fail: 7.1-5 | fail: 7.1-5 | pass |  | pass |
| 03-project-report | fail: 7.1-3, 7.1-8, 6.2.10-2, 6.1.3-1, 6.2.4.3-2, 6.6.2.1-1 | pass | pass | pass |  | pass |
| 04-article | fail: 7.18.5-2, 7.18.1-2, 7.1-8, 7.2-20, 7.1-5, 6.1.3-1, 6.6.2.1-1, 6.2.4.3-2 | fail: 7.1-5 | fail: 7.1-5 | pass |  | pass |
| 05-blog-post | fail: 7.3-1, 7.1-8, 7.1-3, 6.1.3-1, 6.2.10-2, 6.2.4.3-2, 6.6.2.1-1 | fail: 7.3-1 | pass | pass |  | fail: 7.3-1, 7.1-3 |
| 06-cards | fail: 7.1-3, 7.1-8, 6.2.4.3-2, 6.2.10-2, 6.6.2.1-1, 6.1.3-1 | pass | pass | pass |  | fail: 7.1-3 |
| 07-long-table | fail: 7.1-8, 7.1-3, 7.2-43, 6.1.3-1, 6.6.2.1-1, 6.2.4.3-2 | fail: 7.2-43 | fail: 7.2-43 | pass |  | fail: 7.1-3, 7.2-43 |
| 08-images | fail: 7.1-8, 6.6.2.1-1, 6.2.10-2, 6.1.3-1, 6.2.4.3-2 | pass | pass | pass |  | pass |
| 09-languages | fail: 7.1-5, 7.1-8, 7.21.7-2, 6.6.2.1-1, 6.2.4.3-2, 6.1.3-1 | fail: 7.21.7-1, 7.1-5 (3 of 588 characters missing) | fail: 7.21.7-1, 7.1-5 (3 of 588 characters missing) | fail: 7.1-3, 7.21.7-1 (3 of 588 characters missing) |  | fail: 7.21.7-2, 7.21.8-1, 7.21.5-1, 7.21.4.1-2, 6.2.11.8-1, 6.2.11.2-3, 6.2.11.5-1, 6.2.11.4.1-2 |
| 10-script-chart | fail: 7.1-8, 6.1.3-1, 6.6.2.1-1, 6.2.4.3-2 | pass | pass | pass |  | pass |

## What the PDF/UA-1 files keep of the page's structure

All ten pages together. A heading counts when the PDF has one with the same level and text, a
picture when its alternative text is there. For the others only the numbers are compared, so these
are upper limits. veraPDF does not check any of this.

| Tool | headings | other heading tags | alternative texts | header cells | list items | links | tables |
|---|---|---|---|---|---|---|---|
| puppeteer | 59 of 59 | 0 | 16 of 16 | 216 of 216 | 44 of 44 | 11 of 11 | 19 of 19 |
| gotenberg | 59 of 59 | 0 | 16 of 16 | 216 of 216 | 44 of 44 | 11 of 11 | 19 of 19 |
| gotenberg-aggressive | 59 of 59 | 0 | 16 of 16 | 216 of 216 | 44 of 44 | 11 of 11 | 19 of 19 |
| gotenberg-guessed-tags | 20 of 59 | 42 | 0 of 16 | 0 of 216 | 0 of 44 | 11 of 11 | 0 of 19 |
| weasyprint | 50 of 59 | 18 | 12 of 16 | 216 of 216 | 44 of 44 | 11 of 11 | 19 of 19 |
| polydoc | 59 of 59 | 0 | 16 of 16 | 216 of 216 | 44 of 44 | 11 of 11 | 19 of 19 |
