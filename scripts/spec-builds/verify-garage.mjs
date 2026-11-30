// Render each original car twice and compare its actual preview. Check repeat openings in a single browser tab.
import { chromium, webkit } from "playwright-core";
import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import sharp from "sharp";
const [base = "http://127.0.0.1:8791", out = ".local/friends-garage", engine = "chrome"] =
  process.argv.slice(2);
if (!["127.0.0.1", "localhost", "[::1]"].includes(new URL(base).hostname))
  throw new Error("Use a local friends server.");
await mkdir(out, { recursive: true });
const browser =
  engine === "webkit"
    ? await webkit.launch()
    : await chromium.launch({ channel: "chrome", args: [...(process.platform === "darwin" ? ["--use-angle=metal"] : []), "--ignore-gpu-blocklist"] });
const results = [];
try {
  for (const car of ["lc26", "lc25", "amg-gt3", "lc-lmdh"]) {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, serviceWorkers: "block" });
    const page = await ctx.newPage();
    try {
      await page.addInitScript(({ economy, noFloat }) => {
        localStorage.setItem("bugesera.onboarded", "1");
        if (economy) localStorage.setItem("bugesera.settings.v1", JSON.stringify({graphics:{profile:"chromebook",quality:"low",fpsCap:30}}));
        if (noFloat) {
          const get = WebGL2RenderingContext.prototype.getExtension;
          WebGL2RenderingContext.prototype.getExtension = function(key) {
            return ["EXT_color_buffer_float", "EXT_color_buffer_half_float"].includes(key) ? null : get.call(this, key);
          };
        }
        window.previewContexts = { created: 0, lost: 0 };
        const seen = new WeakSet(),
          original = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function (...args) {
          const result = original.apply(this, args);
          if (result && args[0] === "webgl2" && !seen.has(this)) {
            seen.add(this);
            window.previewContexts.created++;
            this.addEventListener("webglcontextlost", () => window.previewContexts.lost++);
          }
          return result;
        };
      }, {economy: process.argv.includes("--chromebook"), noFloat: process.argv.includes("--no-float")});
      const errors = [];
      page.on("pageerror", (e) => errors.push(String(e)));
      page.on("console", (msg) => {
        if (/invalid_framebuffer_operation|framebuffer.+(?:incomplete|unsupported)/i.test(msg.text())) errors.push(msg.text());
      });
      await page.goto(new URL("/play?track=kuwait_motor_town&car=" + car, base).href, {
        waitUntil: "domcontentloaded",
      });
      await page.waitForFunction(() => document.body.innerText.includes("Ready. Press any key"), undefined, {
        timeout: 100000,
      });
      await page.keyboard.press("Enter");
      await page
        .getByRole("button", { name: /^Garage\b/i })
        .first()
        .click();
      const open = page.getByRole("button", { name: "Livery studio" }),
        modal = page.getByRole("dialog", { name: "Livery studio" });
      await open.click();
      await modal.getByLabel("primary", { exact: true }).fill("#f02b3e");
      await page.waitForTimeout(1400);
      const shot = async () =>
        sharp(await modal.locator(".sp-preview").screenshot())
          .removeAlpha()
          .raw()
          .toBuffer();
      const red = await shot();
      await modal.getByLabel("primary", { exact: true }).fill("#05e7cd");
      await page.waitForTimeout(1100);
      const green = await shot();
      let changed = 0;
      for (let i = 0; i < red.length; i += 3) {
        if (
          Math.abs(red[i] - green[i]) +
            Math.abs(red[i + 1] - green[i + 1]) +
            Math.abs(red[i + 2] - green[i + 2]) >
          80
        )
          changed++;
      }
      const percent = (100 * changed) / (red.length / 3);
      assert.ok(percent > 0.2, car + " did not visibly repaint (" + percent + "%)");
      await modal.getByLabel("Design name").fill("Night sprint");
      await modal.getByRole("button", { name: "Save and equip" }).click();
      await modal.getByText("Saved and equipped.").waitFor();
      if (car === "amg-gt3" || car === "lc-lmdh")
        await modal.locator(".sp-preview").screenshot({ path: out + "/" + car + "-" + engine + ".png" });
      await modal.getByRole("button", { name: "Close livery studio" }).click();
      let heap = [];
      if (engine === "chrome" && car === "lc26") {
        const cdp = await ctx.newCDPSession(page);
        await cdp.send("Performance.enable");
        for (let i = 0; i < 6; i++) {
          await open.click();
          await modal.getByLabel("Design name").waitFor();
          await page.waitForTimeout(650);
          await modal.getByRole("button", { name: "Close livery studio" }).click();
          await page.waitForTimeout(120);
          await cdp.send("HeapProfiler.collectGarbage");
          const { metrics } = await cdp.send("Performance.getMetrics");
          heap.push(metrics.find((m) => m.name === "JSHeapUsedSize").value);
        }
      }
      await page.waitForTimeout(150);
      const contexts = await page.evaluate(() => window.previewContexts);
      assert.ok(contexts.created - contexts.lost <= 1, "live preview contexts after close");
      assert.deepEqual(errors, []);
      results.push({ car, changedPercent: percent, contexts, heap, errors });
      console.log(car, percent.toFixed(2) + "% changed", contexts);
      await writeFile(out + "/" + engine + ".json", JSON.stringify(results, null, 2));
    } finally {
      await ctx.close();
    }
  }
} finally {
  await browser.close();
}
