// Runs inside the Puppeteer image. Prints every page with page.pdf() and saves the
// text and the structure of the page, which the checks compare with each PDF.
const { readdirSync, readFileSync, writeFileSync } = require("node:fs");
const puppeteer = require("puppeteer");

(async () => {
  const browser = await puppeteer.launch({ args: ["--no-sandbox"] });
  for (const file of readdirSync("/pages").sort()) {
    const name = file.replace(/\.html$/, "");
    const page = await browser.newPage();
    await page.emulateMediaType("print");
    await page.setContent(readFileSync(`/pages/${file}`, "utf8"), { waitUntil: "load" });
    writeFileSync(`/out/text/${name}.txt`, await page.evaluate(() => document.body.innerText));
    const structure = await page.evaluate(() => {
      const all = (selector) => [...document.body.querySelectorAll(selector)];
      return {
        headings: all("h1, h2, h3, h4, h5, h6").map((heading) => [heading.tagName, heading.innerText]),
        alts: [
          ...all("img").map((image) => image.alt),
          ...all("svg[role=img]").map((image) => image.getAttribute("aria-label")),
        ].filter(Boolean),
        TH: all("th").length,
        LI: all("li").length,
        Link: all("a[href]").length,
        Table: all("table").length,
      };
    });
    writeFileSync(`/out/structure/${name}.json`, `${JSON.stringify(structure, null, 1)}\n`);
    await page.pdf({
      path: `/out/pdf/puppeteer/${name}.pdf`,
      preferCSSPageSize: true,
      printBackground: true,
    });
    await page.close();
  }
  writeFileSync("/out/chrome-version.txt", `${await browser.version()}\n`);
  await browser.close();
})();
