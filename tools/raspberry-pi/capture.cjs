const { createRequire } = require('node:module');
const { readFileSync, readdirSync } = require('node:fs');
const { resolve } = require('node:path');
const studio = resolve(__dirname, '../../../MakersHubStudio');
const { chromium } = createRequire(resolve(studio, 'package.json'))('playwright');

(async () => {
  const browser = await chromium.launch({ args: ["--disable-webgl"] });
  try {
    const page = await browser.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 2 });
    await page.route("**/api/me", route => route.fulfill({ json: { id: "local", role: "personal", fullName: "Yerel önizleme" } }));

    const index = JSON.parse(readFileSync(resolve(__dirname, '../../assets/raspberry-pi/index.json')));
    const minimum = Number(process.argv[2] || 1);
    for (const { id, t, n } of index.projects) {
      if (n < minimum) continue;
      const document = JSON.parse(readFileSync(resolve(__dirname, 'circuits', id + '.json')));
      const url = '**/api/projects/' + id;
      await page.route(url, route => route.fulfill({ json: { kind: 'arduino', title: t, document, isOwner: true } }));
      await page.goto('http://127.0.0.1:8736/arduino/desktop.html?project=' + id);

      const canvas = page.locator('svg[aria-label="Devre editörü"]');
      const board = canvas.getByText('Raspberry Pi 4/5 · GPIO', { exact: true });
      try {
        await board.waitFor({ timeout: 8000 });
      } catch {
        await page.reload();
        await board.waitFor({ timeout: 12000 }).catch(error => {
          throw new Error(`${id}: Raspberry Pi devre görünümü açılmadı`, { cause: error });
        });
      }

      if (document.circuit.components.some(part => part.type === "mcp3008")) {
        await canvas.getByText("MCP3008", { exact: true }).waitFor({ timeout: 8000 });
      }

      await page.getByTitle('Sığdır').click();
      await canvas.screenshot({ path: resolve(__dirname, '../../assets/raspberry-pi', id + '.png') });
      await page.unroute(url);
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
