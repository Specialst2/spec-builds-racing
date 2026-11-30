// Drive each local layout through the normal browser time-trial entry point and follow the simulator's own position reports.
import { chromium } from "playwright-core";
import { readFile, mkdir, writeFile } from "node:fs/promises";
import assert from "node:assert/strict";
const [base = "http://127.0.0.1:8791", out = ".local/friends-laps", ...selected] = process.argv.slice(2);
if (!["127.0.0.1", "localhost", "[::1]"].includes(new URL(base).hostname))
  throw new Error("Choose a local simulator.");
await mkdir(out, { recursive: true });
const index = JSON.parse(await readFile("public/tracks/index.json", "utf8"));
const ids = selected.length ? selected : ["rwanda_official", "rwanda_official_short", "kuwait_motor_town"];
const browser = await chromium.launch({
  channel: "chrome",
  headless: true,
  args: [
    ...(process.platform === "darwin" ? ["--use-angle=metal"] : []),
    "--ignore-gpu-blocklist",
    "--disable-renderer-backgrounding",
    "--disable-background-timer-throttling",
  ],
});
const prior=await readFile(out+"/laps.json","utf8").then(JSON.parse).catch(()=>[]);
const report=prior.filter(row=>!ids.includes(row.id));
try {
  for (const id of ids) {
    const length = index.find((t) => t.id === id).lengthM;
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, serviceWorkers: "block" });
    try {
      const assets = new Set(),
        errors = [];
      page.on("pageerror", (e) => errors.push(String(e)));
      page.on("response", (r) => {
        const u = new URL(r.url());
        if (u.pathname.startsWith("/tracks/") && r.ok()) assets.add(u.href);
      });
      await page.addInitScript(
        ({ id, length }) => {
          localStorage.setItem("bugesera.onboarded", "1");
          const run = (window.runLap = {
            last: null,
            travel: 0,
            crossings: 0,
            topKmh: 0,
            s: 0,
            complete: false,
            stations: new Set(),
          });
          const tap = new BroadcastChannel("kigali_f1_sim_net_v1");
          tap.onmessage = ({ data }) => {
            if (data.trackId !== id || !data.pos || !Number.isFinite(data.trackS)) return;
            const s = ((data.trackS % length) + length) % length,
              speed = Math.hypot(...data.linVel) * 3.6;
            if (speed > 10) run.stations.add(Math.floor((12 * s) / length));
            run.topKmh = Math.max(run.topKmh, speed);
            run.s = s;
            if (run.last !== null) {
              let delta = s - run.last;
              if (delta < -length / 2) delta += length;
              if (delta > 0 && delta < 120) run.travel += delta;
              if (run.last > 0.91 * length && s < 0.05 * length && speed > 10) {
                run.crossings++;
                if (run.travel > length * 0.95 && run.stations.size >= 12) run.complete = true;
              }
            }
            run.last = s;
          };
        },
        { id, length },
      );
      const force = id === "rwanda_official" ? "&ktx2=on" : "";
      await page.goto(new URL("/play?track=" + id + "&car=lc26" + force, base).href, {
        waitUntil: "domcontentloaded",
      });
      await page.waitForFunction(() => document.body.innerText.includes("Ready. Press any key"), undefined, {
        timeout: 90000,
      });
      await page.keyboard.press("Enter");
      await page
        .getByRole("button", { name: /^Drive\b/i })
        .first()
        .click();
      await page.keyboard.down("KeyW");
      await page.waitForTimeout(1600);
      await page.keyboard.up("KeyW");
      await page.keyboard.press("KeyP");
      await page.keyboard.press("KeyR");
      await page.waitForFunction((l) => window.runLap.travel > l * 0.36 && window.runLap.topKmh > 120, length, {
        timeout: 170000,
      });
      await page.keyboard.press("F8");
      await page.waitForTimeout(450);
      await page.screenshot({ path: out + "/" + id + ".png" });
      await page.waitForFunction(() => window.runLap.complete, undefined, { timeout: 200000 });
      const lap = await page.evaluate(() => ({
        ...window.runLap,
        stations: window.runLap.stations.size,
        hud: document.body.innerText.slice(-900),
      }));
      const urls = [...assets];
      const path="/tracks/"+id+"/track_data.json", fetched=urls.some(u=>new URL(u).pathname===path);
      if(!fetched){
        // The default Short layout is imported into the application bundle.
        assert.equal(id,"rwanda_official_short");
        const res=await page.request.get(new URL(path,base).href);assert.ok(res.ok());
        const data=await res.json();assert.equal(data.turns.length,index.find(t=>t.id===id).turns);
      }
      assert.ok(urls.every((u) => new URL(u).origin === new URL(base).origin));
      if (force)
        assert.ok(
          urls.some((u) => u.endsWith(".ktx2.de092d00.glb")),
          "RISE KTX2 request",
        );
      assert.deepEqual(errors, []);
      report.push({ id, ...lap, metadataDelivery:fetched?"HTTP":"embedded; HTTP copy verified", urls, errors });
      await writeFile(out + "/laps.json", JSON.stringify(report, null, 2));
      console.log(
        id,
        lap.travel.toFixed(0) + " m",
        lap.topKmh.toFixed(0) + " km/h",
        lap.stations + " route segments",
      );
    } catch (e) {
      console.error((await page.locator("body").innerText()).slice(-1800));
      console.error(
        id,
        await page.evaluate(() => ({ ...window.runLap, stations: window.runLap?.stations.size })),
      );
      throw e;
    } finally {
      await page.close();
    }
  }
} finally {
  await browser.close();
}
