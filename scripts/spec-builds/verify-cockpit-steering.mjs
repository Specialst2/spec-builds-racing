// Drive the LC26 on Low and compare the visible rim to the sim worker's pose on each drawn frame.
import assert from "node:assert/strict";
import { chromium } from "playwright-core";

const [base, rate = "30"] = process.argv.slice(2);
const browser = await chromium.launch({channel: "chrome", args: ["--enable-gpu"]});
try {
  const page = await browser.newPage({viewport: {width: 1280, height: 720}, serviceWorkers: "block"});
  await page.addInitScript((fpsCap) => {
    localStorage.setItem("bugesera.onboarded", "1");
    localStorage.setItem("bugesera.settings.v1", JSON.stringify({
      camera: "cockpit", graphics: {profile: "low", quality: "low", fpsCap},
    }));
    let pose, telemetry, wheel, scene;
    window.steeringSamples = [];
    window.Worker = class extends Worker {
      constructor(url, options) {
        super(url, options);
        if (options?.name === "librecorsa-sim") this.addEventListener("message", ({data}) => {
          if (data.type !== "state") return;
          pose = data.state.steerAngleNorm;
          if (data.telemetry) telemetry = data.telemetry.steering;
        });
      }
    };
    window.__THREE_DEVTOOLS__ = new EventTarget();
    window.__THREE_DEVTOOLS__.addEventListener("observe", ({detail: candidate}) => {
      if (!candidate.isScene) return;
      const original = candidate.onBeforeRender;
      candidate.onBeforeRender = function (...args) {
        original.apply(this, args);
        if (!window.recordSteering || (scene && this !== scene)) return;
        wheel ??= this.getObjectByName("STEER_BASE");
        if (!wheel || pose === undefined) return;
        scene = this;
        // The LC26 has 270 degrees of steering-wheel travel in each direction.
        const sample = {pose, telemetry, rim: wheel.rotation.z / (1.5 * Math.PI)};
        if (window.steeringSamples.at(-1)?.pose !== pose) window.steeringSamples.push(sample);
      };
    });
  }, Number(rate));
  await page.goto(new URL("/play?track=kuwait_motor_town&car=lc26", base).href);
  await page.getByText("Ready. Press any key", {exact: false}).first().waitFor({timeout: 120000});
  await page.keyboard.press("Enter");
  await page.getByRole("button", {name: /^Drive\b/i}).first().click();
  await page.waitForTimeout(1500);
  await page.evaluate(() => { window.recordSteering = true; });
  await page.keyboard.down("KeyW");
  for (const key of ["KeyA", "KeyD", "KeyA", "KeyD"]) {
    await page.keyboard.down(key);
    await page.waitForTimeout(650);
    await page.keyboard.up(key);
  }
  await page.keyboard.up("KeyW");
  const samples = await page.evaluate(() => window.steeringSamples);
  assert.ok(samples.some(s => s.pose < -0.05) && samples.some(s => s.pose > 0.05), "Wheel must turn both ways");
  const betweenPackets = samples.filter(s => Math.abs(s.telemetry - s.pose) > 1e-5);
  assert.ok(betweenPackets.length > 0, "Must draw steering changes between full telemetry packets");
  const errors = samples.filter(s => Math.abs(s.rim - s.pose) > 1e-5);
  console.log({fpsCap: rate, distinctPoses: samples.length, betweenPackets: betweenPackets.length, staleRim: errors.length});
  assert.equal(errors.length, 0, "The drawn rim must follow the latest simulated steering");
} finally {
  await browser.close();
}
