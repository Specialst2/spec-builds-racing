/** Verify the private GP layout against the shipped model through the simulator's own physics and registry. */
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { loadGlbGeometry } from '../lib/glb-geometry';
import { REPO_TRACK_IDS } from '../../src/lib/hosted-content';
import { createGroundHit, TrackColliderQuery } from '../../src/lib/sim/f12026-car/TrackColliderQuery';
import { resolveSurfaceTable } from '../../src/lib/sim/track-surfaces';
import { DEFAULT_SESSION_CONDITIONS, WeatherState, type SolarSite } from '../../src/lib/sim/weather';
import { DEFAULT_TRACK_ID, getActiveTrackData, setActiveTrack, type RawTrackJson } from '../../src/lib/track-data';
import { TRACKS } from '../../src/lib/track-registry';

const id = 'kuwait_motor_town';
const dir = `public/tracks/${id}`;
const raw = JSON.parse(readFileSync(`${dir}/track_data.json`, 'utf8')) as RawTrackJson;
const meta = raw.metadata as typeof raw.metadata & { solarSite: SolarSite };
const length = meta.lengthMeters;
assert.equal(TRACKS.find(t => t.id === id)?.lengthM, 5609);
assert(REPO_TRACK_IDS.has(id));
assert.equal(DEFAULT_TRACK_ID, id);
assert.equal(TRACKS[0].id, DEFAULT_TRACK_ID);
assert.deepEqual(raw.turns.map(t => t.number), Array.from({length: 20}, (_, i) => i + 1));
assert(raw.turns.every((turn, i) => i === 0 || turn.sApprox > raw.turns[i - 1].sApprox));
assert.equal(length, 5609);
assert.deepEqual(raw.sectors.map(s => [s.startS, s.endS]), [[0, 1550], [1550, 3444], [3444, length]]);
assert.equal(raw.spawnGrid.length, 20);
assert(raw.spawnGrid.every((slot, i) => slot.slot === i + 1 && (i === 0 || raw.spawnGrid[i - 1].s - slot.s === 8)));
assert.equal(raw.pitLane.boxes.length, 32);
assert(Math.abs(raw.pitLane.limitEndM - raw.pitLane.limitStartM - 426) < .001);
assert(raw.cameras.length >= 12 && raw.cameras[0].inPoint === 0 && raw.cameras.at(-1)!.outPoint === 1);
assert(raw.cameras.every((c, i) => i === 0 || c.inPoint === raw.cameras[i - 1].outPoint));
for (const size of [960, 1600]) assert(existsSync(`${dir}/hero-${size}.webp`));
for (const scenery of meta.mesh.scenery) assert(existsSync(`public${scenery}`));

const root = loadGlbGeometry(`public${meta.mesh.url}`);
for (const name of [...meta.mesh.colliders, ...meta.mesh.startLights]) assert(root.getObjectByName(name), name);
const surfaces = resolveSurfaceTable();
const ground = TrackColliderQuery.fromTrackRoot(root, surfaces);
const hit = createGroundHit();
let horizontalLength = 0;
let area = 0;
let heightError = 0;
let probes = 0;
let kerbs = 0;
let aprons = 0;
for (const [i, s] of raw.samples.entries()) {
  const [x, y, z] = s.p;
  const next = raw.samples[(i + 1) % raw.samples.length].p;
  const distance = Math.hypot(next[0] - x, next[2] - z);
  assert(distance > 4.85 && distance < 5.05, `centreline discontinuity at ${s.s} m`);
  horizontalLength += distance;
  area += next[0] * z - x * next[2];
  const norm = Math.hypot(s.t[0], s.t[2]);
  const rx = -s.t[2] / norm, rz = s.t[0] / norm;
  function surfaceAt(lateral: number) {
    assert(ground.query(x + rx * lateral, z + rz * lateral, y + 3, hit), `no ground at ${s.s}, ${lateral}`);
    return hit.surface;
  }
  for (const [lateral, profile] of [[-5, 2], [0, 4], [5, 6]]) {
    assert.equal(surfaceAt(lateral), 'road', `road at ${s.s}, ${lateral}`);
    heightError = Math.max(heightError, Math.abs(hit.height - s.yProf[profile]));
    probes++;
  }
  for (const side of [-1, 1]) {
    const edge = s.w / 2;
    // Probe well inside the raised strip, including the tapered ends.
    if (side < 0 ? s.kL : s.kR) {
      assert.equal(surfaceAt(side * (edge + .4)), 'kerb', `kerb at ${s.s}, side ${side}`);
      kerbs++;
    }
    if ((side < 0 ? s.rL : s.rR) > 5 && s.s > 1650 && s.s < 5150) {
      assert.equal(surfaceAt(side * (edge + 3.5)), 'runoff', `apron at ${s.s}, side ${side}`);
      aprons++;
    }
  }
}
assert(area > 0 && Math.abs(horizontalLength - length) < 2 && heightError < .02);
assert(kerbs > 300 && aprons > 350);
assert(surfaces.road.validTrack && !surfaces.runoff.validTrack && !surfaces.gravel.validTrack);
setActiveTrack(id, raw);
const track = getActiveTrackData(1200);
assert.equal(track.totalLengthM, length);
assert.equal(track.getSampleAtDistance(1600).sector, 2);
assert.equal(track.getSampleAtDistance(3500).sector, 3);
const noon = new WeatherState(length, {...DEFAULT_SESSION_CONDITIONS, timeOfDay: 'noon'}, track.solarSite);
const dusk = new WeatherState(length, {...DEFAULT_SESSION_CONDITIONS, timeOfDay: 'dusk'}, track.solarSite);
assert(noon.sun.elevationDeg > 70 && noon.sun.elevationDeg < 75);
assert(Math.abs(dusk.sun.elevationDeg) < 1 && dusk.sun.azimuthDeg > 250 && dusk.sun.azimuthDeg < 300);
console.log(`Kuwait GP: ${horizontalLength.toFixed(2)} m sampled, anticlockwise, ${probes} road probes, max vertical mismatch ${(heightError * 1000).toFixed(1)} mm, ${kerbs} kerb and ${aprons} runoff probes.`);
