import assert from "node:assert/strict";
import { REPO_TRACK_IDS } from "../../src/lib/hosted-content";
import { readFileSync } from "node:fs";
import { blankPaint, parsePaint, rasterInfo, studioCars, validArtwork } from "../../src/lib/spec-builds/paint";
import { sanitizeControl } from "../../src/lib/net/wire";
import { RoomServer } from "../../cloudflare/api/room";
import type { Env } from "../../cloudflare/api/types";
import { fakeState, FakeSocket } from "../lib/fake-cloudflare";

function mesh(file: string) {
  const bytes = readFileSync("public" + file);
  assert.equal(bytes.readUInt32LE(0), 0x46546c67);
  return JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)).toString("utf8"));
}
async function run() {
  const png = Buffer.from(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=",
    "base64",
  );
  assert.deepEqual(rasterInfo(png), { mime: "image/png", width: 1, height: 1 });
  assert.ok(validArtwork("data:image/png;base64," + png.toString("base64")));
  assert.equal(rasterInfo(png.subarray(0, 33)), null);
  for (const car of studioCars) {
    const design = blankPaint(car);
    assert.deepEqual(parsePaint(design), design);
    assert.deepEqual(sanitizeControl({ type: "appearance", car, skin: "", design }), {
      type: "appearance",
      car,
      skin: "",
      design,
    });
    for (const changes of [
      { id: 123 },
      { number: "9987" },
      { primary: "red" },
      { artwork: "https://example.invalid/a" },
      { template: "unrecognised" },
    ])
      assert.equal(parsePaint({ ...design, ...changes }), null);
    assert.equal(sanitizeControl({ type: "appearance", car: "bad", skin: "", design }), null);
  }
  const index = JSON.parse(readFileSync("public/tracks/index.json", "utf8"));
  for (const id of REPO_TRACK_IDS) {
    const entry = index.find((t: { id: string }) => t.id === id);
    assert.equal(entry.dataUrl, "/tracks/" + id + "/track_data.json");
    const data = JSON.parse(readFileSync("public" + entry.dataUrl, "utf8"));
    assert.equal(data.metadata.lengthMeters, entry.lengthM);
    for (const size of [960, 1600]) {
      const hero = readFileSync("public/tracks/" + id + "/hero-" + size + ".webp");
      assert.equal(hero.toString("ascii", 8, 12), "WEBP");
    }
    assert.ok(readFileSync("public/tracks/" + id + "/NOTICE.txt", "utf8").trim());
    assert.equal(data.turns.length, entry.turns);
    assert.equal(data.sectors.length, 3);
    assert.equal(data.spawnGrid.length, 20);
    assert.ok(Math.abs(data.samples.length * 5 - entry.lengthM) < 5 && data.checkpoints.length >= 20 && data.cameras.length >= 10);
    assert.ok(data.pitLane.centerline.length > 4 && data.metadata.pitboxes > 0);
    const model = data.metadata.mesh,
      g = mesh(model.url),
      nodes = new Set(g.nodes.map((n: { name?: string }) => n.name));
    for (const collider of model.colliders) assert.ok(nodes.has(collider), id + ": " + collider);
    if (id === "kuwait_motor_town") {
      assert.ok(nodes.has(model.road));
      assert.ok(data.pitLane.boxes.length > 0);
    } else {
      const materials = new Set(g.materials.map((m: { name: string }) => m.name));
      for (const name of model.roadMaterials) assert.ok(materials.has(name), id + ": " + name);
    }
    for (const url of model.scenery ?? []) mesh(url);
  }
  Object.assign(globalThis, { WebSocketRequestResponsePair: class {} });
  const state = fakeState(),
    room = new RoomServer(state, {} as Env, async () => []);
  const host = new FakeSocket(),
    guest = new FakeSocket(),
    token = "captain123456789",
    other = "driver1234567890";
  await room.connect("host", token, host, "private", "club-day");
  assert.equal(host.last()?.t, "welcome");
  for (const pass of ["", "incorrect"]) {
    const ws = new FakeSocket();
    await room.connect("guest", other, ws, "private", pass);
    assert.equal(ws.last()?.t, "password");
  }
  await room.connect("guest", other, guest, "private", "club-day");
  assert.equal(guest.last()?.t, "welcome");
  await room.webSocketMessage(guest, JSON.stringify({ t: "join", peerId: "peer_abcdefg", vehicle: "lc26" }));
  await room.webSocketMessage(host, JSON.stringify({ t: "kick", peerId: "peer_abcdefg" }));
  assert.ok(guest.closed);
  const back = new FakeSocket();
  await room.connect("guest", other, back, "private", "club-day");
  assert.equal(back.last()?.t, "kicked");
  const hostBack = new FakeSocket();
  await room.connect("host", token, hostBack);
  assert.equal(hostBack.last()?.t, "welcome");
  const outsider = new FakeSocket();
  await room.connect("guest", "another123456789", outsider);
  assert.equal(outsider.last()?.t, "password");
  console.log(
    "PASS " + REPO_TRACK_IDS.size + " track packages, " + studioCars.length + " paint schemas, wire validation, protected room admission, removal and host reconnect",
  );
}
run().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
