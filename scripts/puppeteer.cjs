// Runs inside the Puppeteer image. Prints every page with page.pdf() and saves the
// text a reader sees, which the text check compares with each PDF.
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
