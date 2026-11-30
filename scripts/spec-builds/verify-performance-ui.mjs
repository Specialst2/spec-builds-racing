// Tests the ChromeOS recommendation, keyboard driving and JSON download on the real browser entry point.
import assert from "node:assert/strict";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { chromium, webkit } from "playwright-core";

const [base = "http://127.0.0.1:8791", out = ".local/performance-ui", ...flags] = process.argv.slice(2);
assert.ok(["localhost","127.0.0.1","[::1]"].includes(new URL(base).hostname));
await mkdir(out, { recursive: true });
const browser = flags.includes("--webkit") ? await webkit.launch() : await chromium.launch({ channel: "chrome" });
try {
  const page = await browser.newPage({
    viewport: { width: 1920, height: 1200 },
    userAgent: "Mozilla/5.0 (X11; CrOS x86_64 16000.0.0) AppleWebKit/537.36 Chrome/158.0.0.0 Safari/537.36",
    serviceWorkers: flags.includes("--offline") ? "allow" : "block",
  });
  const errors = [];
  const high = flags.includes("--high");
  const resolution = high ? "1920×1200" : "1152×720";
  const models = new Set();
  const graphicsErrors = new Set();
  page.on("console", (message) => {
    if (/(?:framebuffer.+(?:incomplete|unsupported)|invalid_framebuffer_operation)/i.test(message.text())) graphicsErrors.add(message.text().slice(0,200));
  });
  page.on("pageerror", (err) => errors.push(err.message));
  page.on("response", (res) => {
    const path = new URL(res.url()).pathname;
    if (path.endsWith(".glb") && res.ok()) models.add(path);
  });
  const fallback = flags.includes("--fallback");
  if (fallback) await page.route("**/spec-builds/compact/*.glb", (route) => route.abort());
  await page.addInitScript(({missingExtensions, high}) => {
    localStorage.setItem("bugesera.onboarded", "1");
    if (high) localStorage.setItem("bugesera.settings.v1", JSON.stringify({graphics:{profile:"high",quality:"high",fpsCap:60}}));
    Object.defineProperty(navigator, "deviceMemory", {get: () => 4});
    Object.defineProperty(navigator, "hardwareConcurrency", {get: () => 4});
    if (missingExtensions) {
      const get = WebGL2RenderingContext.prototype.getExtension;
      WebGL2RenderingContext.prototype.getExtension = function(key) {
        return ["EXT_disjoint_timer_query_webgl2", "EXT_color_buffer_float", "EXT_color_buffer_half_float"].includes(key) ? null : get.call(this, key);
      };
    }
    const meter = new BroadcastChannel("kigali_f1_sim_net_v1");
    window.topSpeed = 0;
    meter.onmessage = ({data}) => {
      if (data.linVel) window.topSpeed = Math.max(window.topSpeed, Math.hypot(...data.linVel) * 3.6);
    };
  }, {missingExtensions:fallback, high});
  await page.goto(new URL("/play?track=kuwait_motor_town&car=amg-gt3&perf=overlay",base).href);
  await page.getByText(/Ready\. Press any key/).first().waitFor({timeout:120000});
  await page.keyboard.press("Enter");
  await page.getByRole("button", {name:/^Drive\b/i}).first().click();
  await page.keyboard.down("KeyW");
  await page.waitForFunction(() => window.topSpeed > 25, undefined, {timeout:30000});
  await page.keyboard.up("KeyW");
  await page.waitForFunction(() => window.__lcPerfReport?.lines.length && window.__lcPerfReport.data("test").overlay?.drawCalls, undefined, {timeout:45000});
  const label = await page.locator('[aria-label="Developer performance"]').innerText();
  assert.ok(label.includes(resolution));
  assert.match(label, /1% low/);
  await page.screenshot({path:out+"/driving.png"});
  await page.keyboard.press("Escape");
  const download = page.waitForEvent("download");
  await page.getByRole("button", {name:"JSON",exact:true}).click();
  const file = await download;
  await file.saveAs(out + "/session.json");
  const report = JSON.parse(await readFile(out + "/session.json", "utf8"));
  assert.match(report.settings, high ? /^High/ : /^Chromebook/);
  assert.equal(report.overlay.resolution, resolution);
  assert.ok(report.rows.some(row => row.onePercentLowFps > 0));
  assert.ok([...models].some(path => path.endsWith(fallback || high ? "/kuwait_motor_town.glb" : "/compact/kuwait-gp.glb")));
  assert.ok([...models].some(path => path.endsWith(fallback || high ? "/amg-gt3-evo.glb" : "/compact/amg-gt3.glb")));
  if (fallback) assert.equal(report.overlay.gpuMs, null);
  const keyboardKmh = await page.evaluate(() => window.topSpeed);
  let offlineKmh;
  if (flags.includes("--offline")) {
    // One normal revisit lets the active worker keep models loaded before the first installation finished.
    await page.waitForFunction(() => !!navigator.serviceWorker.controller);
    await page.reload({waitUntil:"domcontentloaded"});
    await page.getByText(/Ready\. Press any key/).first().waitFor({timeout:120000});
    await page.waitForFunction(async () => {
      const models = await caches.open("librecorsa-files-v1");
      const complete = await caches.match("/__librecorsa-shell-complete");
      return !!complete && !!await models.match("/spec-builds/compact/kuwait-gp.glb")
        && !!await models.match("/spec-builds/compact/amg-gt3.glb");
    }, undefined, {timeout:120000});
    await page.context().setOffline(true);
    await page.reload({waitUntil:"domcontentloaded"});
    await page.getByText(/Ready\. Press any key/).first().waitFor({timeout:120000});
    await page.keyboard.press("Enter");
    await page.getByRole("button",{name:/^Drive\b/i}).first().click();
    await page.keyboard.down("KeyW");
    await page.waitForFunction(() => window.topSpeed > 25, undefined, {timeout:30000});
    await page.keyboard.up("KeyW");
    offlineKmh = await page.evaluate(() => window.topSpeed);
  }
  assert.deepEqual(errors, []);
  assert.deepEqual([...graphicsErrors], []);
  const result = {fallback, resolution:report.overlay.resolution, keyboardKmh, offlineKmh, models:[...models], errors};
  await writeFile(out + "/check.json", JSON.stringify(result,null,2)+"\n");
  console.log(result);
} finally {
  await browser.close();
}
