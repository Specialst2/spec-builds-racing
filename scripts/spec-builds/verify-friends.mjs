// Exercises the actual garage and private WebRTC room in isolated browser profiles.
import { chromium } from "playwright-core";
import assert from "node:assert/strict";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { fitTestWheel } from "./test-wheel.mjs";
const hostFirst = process.argv.includes("--host-first");
const fullRace = hostFirst || process.argv.includes("--finish");
const base = process.argv[2] ?? "http://127.0.0.1:8791",
  out = process.argv[3] ?? ".local/friends-test";
if (!["127.0.0.1", "localhost", "[::1]"].includes(new URL(base).hostname))
  throw new Error("Use a local friends server.");
await mkdir(out, { recursive: true });
const b = await chromium.launch({
  channel: "chrome",
  headless: true,
  args: [
    ...(process.platform === "darwin" ? ["--use-angle=metal"] : []),
    "--ignore-gpu-blocklist",
    "--disable-renderer-backgrounding",
    "--disable-background-timer-throttling",
    "--autoplay-policy=no-user-gesture-required",
  ],
});
const clients = [],
  errors = [];
async function player(name, car) {
  const ctx = await b.newContext({
    viewport: { width: 1360, height: 870 },
    deviceScaleFactor: 1,
    serviceWorkers: "block",
  });
  await ctx.addInitScript(({name, crossProfile}) => {
    localStorage.setItem("bugesera.onboarded", "1");
    const key = "bugesera.settings.v1",
      settings = JSON.parse(localStorage.getItem(key) ?? "{}");
    if (crossProfile) settings.graphics = name === "Falcon"
      ? {profile:"high", quality:"high", fpsCap:60}
      : {profile:"chromebook", quality:"low", fpsCap:30};
    settings.profile = { name, code: name.slice(0, 3).toUpperCase(), color: "#9ac4a5" };
    localStorage.setItem(key, JSON.stringify(settings));
    window.trace = {
      pcs: [],
      messages: [],
      local: 0,
      maxSpeed: 0,
      stateBytes: 0,
      controlBytes: 0,
      started: performance.now(),
    };
    const textEncoder = new TextEncoder();
    const trace = window.trace,
      Real = window.RTCPeerConnection;
    function watch(channel) {
      channel.addEventListener("message", ({ data }) => {
        if (typeof data === "string") {
          try {
            const m = JSON.parse(data);
            if (m.ctl) trace.messages.push(m.ctl);
          } catch {}
        }
      });
    }
    window.RTCPeerConnection = class extends Real {
      constructor(...args) {
        super(...args);
        trace.pcs.push(this);
        this.addEventListener("datachannel", (e) => watch(e.channel));
      }
      createDataChannel(...args) {
        const ch = super.createDataChannel(...args);
        watch(ch);
        return ch;
      }
    };
    const send = RTCDataChannel.prototype.send;
    RTCDataChannel.prototype.send = function (data) {
      if (typeof data === "string") {
        trace.controlBytes += textEncoder.encode(data).byteLength;
      } else {
        trace.stateBytes += data.byteLength ?? 0;
        if (data instanceof ArrayBuffer && data.byteLength >= 60) {
          const v = new DataView(data);
          trace.maxSpeed = Math.max(
            trace.maxSpeed,
            3.6 * Math.hypot(v.getFloat16(32, true), v.getFloat16(34, true), v.getFloat16(36, true)),
          );
        }
      }
      return send.call(this, data);
    };
    const tap = new BroadcastChannel("kigali_f1_sim_net_v1");
    tap.onmessage = () => trace.local++;
  }, {name, crossProfile: process.argv.includes("--cross-profile")});
  if (fullRace) {
    const track = JSON.parse(await readFile("public/tracks/kuwait_motor_town/track_data.json", "utf8"));
    await ctx.addInitScript(fitTestWheel, {
      length: track.metadata.lengthMeters,
      side: name === "Falcon" ? -1.8 : 1.8,
      cruisingSpeed: hostFirst && name === "Oryx" ? 26 : 34,
      points: track.samples.map(({ p, t, v }) => [p[0], p[2], t[0], t[2], v]),
    });
  }
  const p = await ctx.newPage();
  p.on("pageerror", (e) => errors.push(name + ": " + e));
  clients.push(p);
  await p.goto(new URL("/play?track=kuwait_motor_town&car=" + car, base).href, {
    waitUntil: "domcontentloaded",
  });
  await p.waitForFunction(() => document.body.innerText.includes("Ready. Press any key"), undefined, {
    timeout: 120000,
  });
  await p.keyboard.press("Enter");
  await p
    .getByRole("button", { name: /^Multiplayer\b/i })
    .first()
    .click({ timeout: 40000 });
  return p;
}
const btn = (p, n) => p.getByRole("button", { name: n }).first();
const waitText = (p, re) => p.getByText(re).first().waitFor({ timeout: 35000 });
const snap = (p, name) => p.screenshot({ path: out + "/" + name + ".png" });
async function reconnect(host, guest) {
  const count = await guest.evaluate(() => window.trace.pcs.length);
  await host.evaluate(() => {
    window.trace.pcs.filter((pc) => pc.connectionState === "connected").forEach((pc) => pc.close());
  });
  await guest.waitForFunction(
    (before) =>
      window.trace.pcs.length > before && window.trace.pcs.some((pc) => pc.connectionState === "connected"),
    count,
    { timeout: 65000 },
  );
}
try {
  const host = await player("Falcon", "lc26"),
    guest = await player("Oryx", "amg-gt3");
  const profiles = await Promise.all([host, guest].map((page) =>
    page.evaluate(() => JSON.parse(localStorage.getItem("bugesera.settings.v1") ?? "{}").graphics?.profile ?? null)));
  if (process.argv.includes("--cross-profile")) assert.deepEqual(profiles, ["high", "chromebook"]);
  await host.getByLabel("Room password").fill("club-27");
  await btn(host, /host.*room/i).click();
  const codeLabel = host
    .locator("span[aria-label]")
    .filter({ hasText: /^[A-Z2-9]{6}$/ })
    .first();
  await codeLabel.waitFor();
  const code = (await codeLabel.innerText()).trim();
  assert.match(code, /^[A-Z2-9]{6}$/);
  await host
    .context()
    .grantPermissions(["clipboard-read", "clipboard-write"], { origin: new URL(base).origin });
  await btn(host, /copy invite link/i).click();
  const invite = new URL(await host.evaluate(() => navigator.clipboard.readText()));
  assert.equal(invite.origin, new URL(base).origin);
  assert.equal(invite.searchParams.get("room"), "LC-" + code);
  assert.deepEqual([...invite.searchParams.keys()], ["room"]);
  console.log("Created local protected room");
  if (!fullRace) {
    await guest.goto(invite.href, { waitUntil: "domcontentloaded" });
    await guest.waitForFunction(() => document.body.innerText.includes("Ready. Press any key"), undefined, {
      timeout: 120000,
    });
    await guest.keyboard.press("Enter");
    await guest.locator("#lc-room-code").waitFor();
    assert.equal(await guest.locator("#lc-room-code").inputValue(), code);
  } else {
    await guest.locator("#lc-room-code").fill(code);
  }
  await guest.getByLabel("Room password").fill("wrong");
  await btn(guest, /^Join( room)?$/i).click();
  await waitText(guest, /Incorrect room password/);
  await guest.getByLabel("Room password").fill("club-27");
  await guest.locator("#lc-room-code").fill(code);
  await btn(guest, /^Join( room)?$/i).click();
  await guest.waitForFunction(
    () => window.trace.messages.some((m) => m.type === "lobby" && m.lobby.players.length === 2),
    undefined,
    { timeout: 40000 },
  );
  console.log("Correct password admitted two browsers; wrong password refused");
  await btn(guest, /Ready up/i).click();
  await host.waitForFunction(() => window.trace.messages.some((m) => m.type === "ready" && m.ready));
  await btn(host, /^Livery studio$/).click();
  const studio = host.getByRole("dialog", { name: "Livery studio" });
  await studio.getByLabel("Design name").fill("Kuwait club entry");
  await studio.getByLabel("Team name").fill("Sabah Racing");
  await studio.getByLabel("Driver name").fill("Falcon");
  await studio.getByLabel("Race number").fill("73");
  await studio.getByLabel("Template").selectOption("Endurance");
  await studio
    .getByLabel(/Custom artwork/)
    .setInputFiles({ name: "invalid.txt", mimeType: "text/plain", buffer: Buffer.from("Not a texture") });
  await waitText(host, /Use a static PNG/);
  const image = await host.evaluate(() => {
    const c = document.createElement("canvas");
    c.width = 96;
    c.height = 96;
    const g = c.getContext("2d");
    g.fillStyle = "#ffe589";
    g.beginPath();
    g.moveTo(45, 5);
    g.lineTo(90, 80);
    g.lineTo(5, 80);
    g.closePath();
    g.fill();
    return c.toDataURL().split(",")[1];
  });
  await studio
    .getByLabel(/Custom artwork/)
    .setInputFiles({ name: "club.png", mimeType: "image/png", buffer: Buffer.from(image, "base64") });
  await studio.getByRole("button", { name: "Remove artwork" }).waitFor();
  await studio.getByRole("button", { name: "Save and equip" }).click();
  await waitText(host, /Saved and equipped/);
  await guest.waitForFunction(() =>
    window.trace.messages.some((m) => m.type === "appearance" && m.design?.number === "73" && m.design.artwork),
  );
  await host.waitForTimeout(850);
  await snap(host, "01-livery-studio");
  const download = host.waitForEvent("download");
  await studio.getByRole("button", { name: "Export design" }).click();
  const saved = JSON.parse(await readFile(await (await download).path(), "utf8"));
  assert.equal(saved.number, "73");
  await studio.getByLabel("Import design").setInputFiles({
    name: "copy.json",
    mimeType: "application/json",
    buffer: Buffer.from(JSON.stringify(saved)),
  });
  await waitText(host, /Imported/);
  await studio.getByLabel("Design name").fill("Temporary entry");
  await studio.getByRole("button", { name: "Save and equip" }).click();
  await waitText(host, /Saved and equipped/);
  await studio.getByRole("button", { name: "Delete design" }).click();
  await studio.getByRole("button", { name: "Confirm delete" }).click();
  await studio.getByLabel("Saved liveries").selectOption(saved.id);
  await studio.getByRole("button", { name: "Save and equip" }).click();
  await waitText(host, /Saved and equipped/);
  await studio.getByRole("button", { name: "Close livery studio" }).click();
  await btn(host, /Remove .* from room/).scrollIntoViewIfNeeded();
  await snap(host, "02-private-room");
  const before = await guest.evaluate(() => window.trace.local);
  await host.waitForTimeout(550);
  assert.equal(await guest.evaluate(() => window.trace.local), before);
  console.log(
    "Artwork validation, 3D editor, equip, import, export, delete, reliable livery sync and room isolation passed",
  );
  await reconnect(host, guest);
  console.log("Private room reconnected after peer connection loss");
  // Driver readiness may be reset when a connection is rebuilt.
  if (await btn(guest, /^Ready up$/i).isVisible()) await btn(guest, /^Ready up$/i).click();
  if (fullRace) {
    const laps = host.locator('input[type="range"][min="1"][max="50"]').first();
    await laps.focus();
    await laps.press("Home");
    await guest.waitForFunction(() =>
      window.trace.messages.some((m) => m.type === "lobby" && m.lobby.settings.laps === 1),
    );
  }
  if (hostFirst) {
    await guest.getByLabel("Your car").selectOption("lc25");
    await host.waitForFunction(() =>
      window.trace.messages.some((m) => m.type === "hello" && m.vehicle === "lc25"),
    );
    await guest.getByLabel("Your car").selectOption("amg-gt3");
    await btn(guest, /Drive open practice/i).click();
    await guest.keyboard.press("Escape");
    await guest.getByRole("tab", { name: /multiplayer/i }).click();
    await guest.getByText(code, { exact: true }).first().waitFor();
    await btn(host, /^Weather\b/i).click();
    await host
      .getByRole("option", { name: /overcast/i })
      .first()
      .click();
    await btn(host, /^Time of day\b/i).click();
    await host
      .getByRole("option", { name: /golden hour/i })
      .first()
      .click();
    await host.getByRole("radio", { name: "3 min", exact: true }).click();
    await guest.waitForFunction(() =>
      window.trace.messages.some(
        (m) =>
          m.type === "lobby" &&
          m.lobby.settings.weather === "overcast" &&
          m.lobby.settings.timeOfDay === "golden_hour" &&
          m.lobby.settings.qualifyingMinutes === 3,
      ),
    );
    if (await btn(guest, /^Ready up$/i).isVisible()) await btn(guest, /^Ready up$/i).click();
    await btn(host, /Start 3 min qualifying/i).click();
    await guest.waitForFunction(() =>
      window.trace.messages.some((m) => m.type === "lobby" && m.lobby.session?.phase === "qualifying"),
    );
    await host.keyboard.press("Escape");
    await host.getByRole("tab", { name: /multiplayer/i }).click();
    await btn(host, /^Start race now$/i).click();
    console.log("Lobby car changes, open practice, shared weather and qualifying session passed");
  } else {
    await btn(host, /^Start race$/i).click();
  }
  await guest.waitForFunction(() => window.trace.messages.some((m) => m.type === "start"), undefined, {
    timeout: 35000,
  });
  await host.waitForTimeout(7500);
  await host.keyboard.down("KeyW");
  await guest.keyboard.down("KeyW");
  for (const p of [host, guest])
    await p.waitForFunction(() => window.trace.maxSpeed > 45, undefined, { timeout: 45000 });
  await host.keyboard.up("KeyW");
  await guest.keyboard.up("KeyW");
  await snap(guest, "03-private-race");
  console.log("Two clients started and drove the same race");
  let classification;
  if (fullRace) {
    for (const p of [host, guest])
      await p.evaluate(() => {
        window.driveTest = true;
      });
    if (hostFirst) {
      await btn(host, /Back to lobby/i).waitFor({ timeout: 310000 });
      assert.ok(await guest.evaluate(() => !window.trace.messages.some((m) => m.type === "result" && m.final)));
      await btn(host, /Back to lobby/i).click();
      await host.getByText(code, { exact: true }).first().waitFor();
      assert.ok(await btn(host, /race in progress/i).isDisabled());
      console.log("Host returned to the room while the guest was still racing");
    }
    await guest.waitForFunction(
      () => window.trace.messages.some((m) => m.type === "result" && m.final),
      undefined,
      { timeout: 320000 },
    );
    for (const p of [host, guest]) {
      if (p === guest || !hostFirst) await btn(p, /Back to lobby/i).waitFor();
      await p.evaluate(() => {
        window.driveTest = false;
      });
    }
    classification = await guest.evaluate(() => {
      const rows = window.trace.messages.find((m) => m.type === "result" && m.final).rows;
      const players = window.trace.messages.findLast((m) => m.type === "lobby").lobby.players;
      return rows.map(({ peer, position, laps, timeS, dnf }) => ({
        driver: players.find((p) => p.peerId === peer)?.name,
        position,
        laps,
        timeS,
        dnf,
      }));
    });
    assert.equal(classification.length, 2);
    assert.ok(classification.every((row) => row.laps === 1 && row.timeS > 0 && !row.dnf));
    await snap(hostFirst ? guest : host, "04-results");
    if (!hostFirst) {
      await btn(host, /Back to lobby/i).click();
      await host.getByText(code, { exact: true }).first().waitFor();
    }
    // The guest receives the room reset and can still dismiss the results independently.
    await guest.waitForFunction(() => window.trace.messages.some((m) => m.type === "abort"));
    await btn(guest, /Back to lobby/i).click();
    await guest.getByText(code, { exact: true }).first().waitFor();
    await btn(host, hostFirst ? /Start 3 min qualifying/i : /^Start race$/i).waitFor();
    console.log("Both drivers finished and independently returned to the same room", classification);
  } else {
    const raceId = await guest.evaluate(
      () => window.trace.messages.findLast((m) => m.type === "start").start.id,
    );
    const previousMessages = await guest.evaluate(() => window.trace.messages.length);
    await reconnect(host, guest);
    await guest.waitForFunction(
      ({ id, after }) =>
        window.trace.messages
          .slice(after)
          .some((m) => m.type === "lobby" && m.lobby.race?.id === id && m.lobby.players.length === 2),
      { id: raceId, after: previousMessages },
    );
    console.log("Both drivers reconnected to the same race after an on-track interruption");
    await host.keyboard.press("Escape");
    await host.getByRole("tab", { name: /multiplayer/i }).click();
    await btn(host, /End race for everyone/i).click();
    await host
      .getByRole("alertdialog")
      .getByRole("button", { name: /^end race$/i })
      .click();
  }
  const remove = btn(host, /Remove .* from room/);
  await remove.click();
  await guest
    .getByText(/host removed you/i)
    .first()
    .waitFor({ timeout: 1800 })
    .catch(async () => {
      await guest.keyboard.press("Escape");
      await guest.getByRole("tab", { name: /multiplayer/i }).click();
      await waitText(guest, /host removed you/i);
    });
  const counts = await guest.evaluate(() => ({
    observedSeconds: (performance.now() - window.trace.started) / 1000,
    peakKmh: window.trace.maxSpeed,
    bytes: window.trace.stateBytes,
    control: window.trace.controlBytes,
    paint: window.trace.messages.filter((m) => m.type === "appearance").length,
  }));
  assert.ok(counts.bytes > 0);
  assert.deepEqual(errors, []);
  await writeFile(
    out + "/session.json",
    JSON.stringify(
      {
        profiles,
        codeTested: true,
        joinedThroughInvite: !fullRace || undefined,
        reconnected: true,
        reconnectedOnTrack: !fullRace || undefined,
        returnedToSameLobby: fullRace || undefined,
        hostReturnedBeforeGuestFinished: hostFirst || undefined,
        classification,
        counts,
        errors,
      },
      null,
      2,
    ),
  );
  console.log("Host removal and post-session transport", counts);
} catch (e) {
  console.error(e);
  for (const [i, p] of clients.entries()) {
    console.error(i, (await p.locator("body").innerText()).slice(-2800));
    console.error(
      await p.evaluate(() => ({
        peers: window.trace?.pcs.map((p) => p.connectionState),
        messages: window.trace?.messages.slice(-4).map((m) => m.type),
      })),
    );
    await snap(p, "debug-" + i);
  }
  console.error(errors);
  process.exitCode = 1;
} finally {
  await b.close();
}
