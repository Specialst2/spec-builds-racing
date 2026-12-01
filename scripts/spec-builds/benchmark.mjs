// Run against a static local build. Use the same browser, viewport, preset and race for both runs.
import { chromium } from "playwright-core";
import { writeFile } from "node:fs/promises";
const [base, output, ...args] = process.argv.slice(2);
const flags = new URLSearchParams(args.map((arg) => arg.replace(/^--/, "")).join("&"));
const scenario = flags.get("scenario") ?? "race";
const track = flags.get("track") ?? "kuwait_motor_town";
const car = flags.get("car") ?? "lc26";
const preset = flags.get("preset") ?? "high";
const width = Number(flags.get("width") ?? 1440), height = Number(flags.get("height") ?? 900);
const seconds = Number(flags.get("seconds") ?? 31);
if (!["solo", "race", "menu"].includes(scenario) || !["low","medium","high","chromebook","competitive","battery","ultra"].includes(preset)
    || ![width,height,seconds].every((n) => Number.isInteger(n) && n > 0)) throw new Error("Invalid benchmark scenario, preset, viewport or duration");
if (!base || !output)
  throw new Error("Usage: node scripts/spec-builds/benchmark.mjs <local URL> <output.json>");
const browser = await chromium.launch({
  channel: "chrome",
  headless: !flags.has("headed"),
  args: [
    ...(process.platform === "darwin" ? ["--use-angle=metal"] : []),
    "--enable-gpu",
    ...(flags.has("force-gpu") ? ["--ignore-gpu-blocklist"] : []),
    "--disable-renderer-backgrounding",
  ],
});
try {
  const page = await browser.newPage({
    viewport: { width, height },
    deviceScaleFactor: Number(flags.get("dpr") ?? 1),
    serviceWorkers: "block",
  });
  const pageErrors = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));
  const cdp = await page.context().newCDPSession(page);
  const cpuSlowdown = Number(flags.get("cpu-slowdown") ?? 1);
  if (!Number.isFinite(cpuSlowdown) || cpuSlowdown < 1 || cpuSlowdown > 20) throw new Error("CPU slowdown must be between 1 and 20");
  if (cpuSlowdown > 1) await cdp.send("Emulation.setCPUThrottlingRate", { rate: cpuSlowdown });
  await cdp.send("Performance.enable");
  const metrics = async () =>
    Object.fromEntries((await cdp.send("Performance.getMetrics")).metrics.map((m) => [m.name, m.value]));
  await page.addInitScript(({ preset, cap, adaptive, scale, track, liveOverlay, chromeOS, cockpit }) => {
    // Exercise ChromeOS profile selection on the host GPU. CPU and GPU performance remain host measurements.
    if (chromeOS) Object.defineProperty(navigator, "userAgentData", {value: {platform: "Chrome OS"}});
    localStorage.setItem("bugesera.onboarded", "1");
    const baseTier = { chromebook: "low", competitive: "medium", battery: "low", ultra: "high" }[preset] ?? preset;
    // Advanced profiles are resolved by the game. Explicit cap/scale make cross-build comparisons reproducible.
    const graphics = { quality: baseTier, profile: preset, renderScale: scale, autoQuality: adaptive, fpsCap: cap };
    localStorage.setItem("bugesera.settings.v1", JSON.stringify({ graphics, ...(cockpit ? {camera: "cockpit"} : {}) }));
    let topKmh = 0, poses = 0, lostContexts = 0;
    document.addEventListener("webglcontextlost", () => lostContexts++, true);
    const meter = new BroadcastChannel("kigali_f1_sim_net_v1");
    meter.onmessage = ({data}) => {
      if (data.trackId === track && data.linVel) {
        topKmh = Math.max(topKmh, 3.6 * Math.hypot(...data.linVel));
        poses++;
      }
    };
    const frames = [],
      draws = [],
      resources = {};
    // Measure renderer GPU work only when the browser offers disjoint timer queries.
    let activeGL, timerExtension, activeQuery;
    const queued = [],
      gpuTimes = [], heapSamples = [];
    let nextHeapMs = 0;
    let previous = 0,
      calls = 0, canvasUploadPixels = 0;
    const gl = WebGL2RenderingContext.prototype;
    for (const key of ["texImage2D", "texSubImage2D"]) {
      const original = gl[key];
      gl[key] = function (...args) {
        const source = args.at(-1);
        if (measuring && source instanceof HTMLCanvasElement) canvasUploadPixels += source.width * source.height;
        return original.apply(this, args);
      };
    }
    for (const key of ["drawArrays", "drawElements", "drawArraysInstanced", "drawElementsInstanced"]) {
      const original = gl[key];
      gl[key] = function (...args) {
        calls++;
        // The live overlay owns its own query. A second timer can stall or perturb the measurement.
        if (measuring && !liveOverlay && frames.length % 20 === 0 && !activeQuery) {
          if (activeGL !== this) {
            activeGL = this;
            timerExtension = this.getExtension("EXT_disjoint_timer_query_webgl2");
          }
          if (timerExtension && !this.getQuery(timerExtension.TIME_ELAPSED_EXT, this.CURRENT_QUERY)) {
            activeQuery = this.createQuery();
            this.beginQuery(timerExtension.TIME_ELAPSED_EXT, activeQuery);
          }
        }
        return original.apply(this, args);
      };
    }
    for (const kind of ["Texture", "Buffer", "Program"]) {
      resources[kind] = 0;
      for (const [operation, increment] of [
        ["create", 1],
        ["delete", -1],
      ]) {
        const key = operation + kind,
          original = gl[key];
        gl[key] = function (...args) {
          const result = original.apply(this, args);
          if (operation === "create" ? result : args[0]) resources[kind] += increment;
          return result;
        };
      }
    }
    let measuring = false;
    window.specBench = {
      frames,
      draws,
      resources,
      gpuTimes,
      heapSamples,
      motion: () => ({ topKmh, poses }),
      contextLosses: () => lostContexts,
      canvasUploadPixels: () => canvasUploadPixels,
      get gpuSupported() {
        return Boolean(timerExtension);
      },
      start() {
        measuring = true;
        previous = 0;
      },
    };
    const nextFrame = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (callback) =>
      nextFrame((t) => {
        try {
          callback(t);
        } finally {
          if (activeQuery) {
            activeGL.endQuery(timerExtension.TIME_ELAPSED_EXT);
            queued.push(activeQuery);
            activeQuery = null;
          }
        }
      });
    function frame(t) {
      if (measuring && t >= nextHeapMs && performance.memory) {
        heapSamples.push(performance.memory.usedJSHeapSize);
        nextHeapMs = t + 1000;
      }
      while (queued.length && activeGL.getQueryParameter(queued[0], activeGL.QUERY_RESULT_AVAILABLE)) {
        const q = queued.shift();
        if (!activeGL.getParameter(timerExtension.GPU_DISJOINT_EXT))
          gpuTimes.push(activeGL.getQueryParameter(q, activeGL.QUERY_RESULT) / 1e6);
        activeGL.deleteQuery(q);
      }
      if (measuring && previous && calls > 0) {
        frames.push(t - previous);
        draws.push(calls);
      }
      if (calls > 0) previous = t;
      calls = 0;
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }, { preset, track, chromeOS: flags.has("chromeos"), cockpit: flags.has("cockpit"), liveOverlay: flags.has("overlay"), adaptive: flags.has("adaptive"), scale: Number(flags.get("scale") ?? 1),
    cap: flags.has("cap") ? Number(flags.get("cap")) : undefined });
  const start = Date.now();
  await page.goto(new URL(`/play?${new URLSearchParams({ track, car, perf: flags.has("overlay") ? "overlay" : "1" })}`, base).href, {
    waitUntil: "domcontentloaded",
  });
  await page.waitForFunction(() => document.body.innerText.includes("Ready. Press any key"), undefined, {
    timeout: 120000,
  });
  const readyMs = Date.now() - start;
  await page.keyboard.press("Enter");
  const menuReady = Date.now();
  if (scenario === "race") {
    await page.getByRole("button", { name: /^Race\b/i }).first().click();
    await page.getByRole("button", { name: /^Start race$/i }).click();
  } else if (scenario === "solo") {
    await page.getByRole("button", { name: /^Drive\b/i }).first().click();
  }
  await page.waitForTimeout(1400);
  if (scenario !== "menu") await page.keyboard.press("KeyP");
  const sceneStartMs = Date.now() - menuReady;
  if (flags.has("rolling")) await page.waitForFunction(() => window.specBench.motion().topKmh >= 100, undefined, {timeout: 45000});
  const cpuBefore = await metrics();
  await page.evaluate(() => window.specBench.start());
  await page.waitForTimeout(seconds * 1000);
  const cpuAfter = await metrics();
  const rendererMainPercent =
    (100 * (cpuAfter.TaskDuration - cpuBefore.TaskDuration)) / (cpuAfter.Timestamp - cpuBefore.Timestamp);
  const sample = await page.evaluate(() => {
    const quantile = (a, q) => a.slice().sort((x, y) => x - y)[Math.floor((a.length - 1) * q)];
    const { frames, draws, resources } = window.specBench,
      entries = performance.getEntriesByType("resource");
    if (frames.length < 2) throw new Error("No rendered driving frames captured");
    const slowest = [...frames].sort((a,b) => b-a).slice(0, Math.ceil(frames.length / 100));
    return {
      motion: window.specBench.motion(),
      contextLosses: window.specBench.contextLosses(),
      onePercentLowFps: 1000 * slowest.length / slowest.reduce((a,b) => a+b,0),
      frames: frames.length,
      fps: (1000 * frames.length) / frames.reduce((a, b) => a + b, 0),
      frameP50: quantile(frames, 0.5),
      frameP95: quantile(frames, 0.95),
      frameP99: quantile(frames, 0.99),
      over50ms: frames.filter((t) => t > 50).length,
      drawP50: quantile(draws, 0.5),
      drawP95: quantile(draws, 0.95),
      drawCallsPerSecond: 1000 * draws.reduce((a,b) => a+b,0) / frames.reduce((a,b) => a+b,0),
      canvasUploadPixels: window.specBench.canvasUploadPixels(),
      resources,
      gpuTimerAvailable: window.specBench.gpuSupported,
      gpuSamples: window.specBench.gpuTimes.length,
      gpuP50Ms: quantile(window.specBench.gpuTimes, 0.5) ?? null,
      gpuP95Ms: quantile(window.specBench.gpuTimes, 0.95) ?? null,
      heapBytes: performance.memory?.usedJSHeapSize,
      peakSampledHeapBytes: window.specBench.heapSamples.length ? Math.max(...window.specBench.heapSamples) : null,
      heapSamples: window.specBench.heapSamples,
      sessionRows: window.__lcPerfReport?.lines,
      overlay: window.__lcPerfReport?.data?.("benchmark").overlay,
      overlayVisible: !!document.querySelector('[aria-label="Developer performance"]')?.textContent,
      sampledGpu: window.__lcPerfReport?.data?.("benchmark").device,
      assetCompletionsMs: entries.filter((e) => e.name.startsWith(location.origin) && /(?:\.glb|track_data\.json)(?:$|\?)/.test(e.name))
        .map((e) => ({path: new URL(e.name).pathname, finishMs: Math.round(e.responseEnd), durationMs: Math.round(e.duration)})),
      sameOriginBytes: entries
        .filter((e) => e.name.startsWith(location.origin))
        .reduce((a, e) => a + e.encodedBodySize, 0),
      urls: entries
        .filter((e) => e.name.startsWith(location.origin) && e.encodedBodySize > 100000)
        .map((e) => [new URL(e.name).pathname, e.encodedBodySize]),
      report: window.__lcPerfReport.report("Spec Builds local benchmark"),
    };
  });
  if (scenario !== "menu" && sample.motion.poses && seconds >= 25 && sample.motion.topKmh < 40) throw new Error("Car did not reach driving speed");
  if (flags.get("screenshot")) await page.screenshot({path: flags.get("screenshot")});
  const warmStart = Date.now();
  await page.reload({ waitUntil: "domcontentloaded" });
  await page.waitForFunction(() => document.body.innerText.includes("Ready. Press any key"), undefined, {
    timeout: 120000,
  });
  const warmReadyMs = Date.now() - warmStart;
  const warm = await page.evaluate(() => {
    const resources = performance
      .getEntriesByType("resource")
      .filter((r) => r.name.startsWith(location.origin));
    return {
      responses: resources.length,
      transferBytes: resources.reduce((sum, r) => sum + r.transferSize, 0),
      cached: resources.filter((r) => r.transferSize === 0 && r.decodedBodySize > 0).length,
    };
  });
  await writeFile(
    output,
    JSON.stringify({ scenario, track, car, preset, width, height, seconds, options: Object.fromEntries(flags), browser: browser.version(), sceneStartMs, readyMs, warmReadyMs, warm, pageErrors, rendererMainPercent, ...sample }, null, 2) + "\n",
  );
  console.log(output, readyMs, sample.fps.toFixed(1), sample.drawP50);
} finally {
  await browser.close();
}
