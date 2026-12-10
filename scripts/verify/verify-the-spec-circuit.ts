/** Probe the packaged circuit with the same ground, barriers and pit model the simulator uses. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { loadGlbGeometry } from '../lib/glb-geometry';
import { createGroundHit, TrackColliderQuery } from '../../src/lib/sim/f12026-car/TrackColliderQuery';
import { trackColliders } from '../../src/lib/sim/track-colliders';
import { getActiveSurfaceTable, getActiveTrackData, setActiveTrack, type RawTrackJson } from '../../src/lib/track-data';
import { TRACKS } from '../../src/lib/track-registry';
import type { TrackSurfaceKind } from '../../src/lib/sim/track-surfaces';

const id = 'the_spec_circuit';
const directory = process.argv[2] ?? `public/tracks/${id}`;
const raw = JSON.parse(readFileSync(join(directory, 'track_data.json'), 'utf8')) as RawTrackJson;
const root = loadGlbGeometry(join(directory, `${id}.glb`));
for (const name of raw.metadata.mesh.colliders) assert(root.getObjectByName(name), name);
assert.equal(TRACKS.find(track => track.id === id)?.lengthM, raw.metadata.lengthMeters);
setActiveTrack(id, raw);
const track = getActiveTrackData(1200);
const { ground, walls } = trackColliders(root);
assert(ground);
const lane = track.pitLane;
assert(lane?.realBoxes);
const surfaces = getActiveSurfaceTable();
const terrain = root.getObjectByName('Terrain_SpecCountryside');
assert(terrain, 'drivable terrain missing');
const terrainOnly = new TrackColliderQuery([{ object: terrain }], surfaces);

const hit = createGroundHit();
const terrainHit = createGroundHit();
const near = new Int32Array(24);
const probes: Record<string, number> = {};
let roadError = 0;
let pitError = 0;
let coveredByTerrain = 0;
let wallProbes = 0;

function surfaceAt(x: number, z: number, y: number, context: string): TrackSurfaceKind {
  assert(ground!.query(x, z, y + 3, hit), `no collision surface at ${context}`);
  assert(hit.ny > 0, `downward contact normal at ${context}`);
  const surface = hit.surface;
  probes[surface] = (probes[surface] ?? 0) + 1;
  return surface;
}

for (const sample of raw.samples) {
  const [x, y, z] = sample.p;
  const [tx, , tz] = sample.t;
  const norm = Math.hypot(tx, tz);
  const rx = -tz / norm, rz = tx / norm;
  const half = sample.w / 2;
  const surfaceAcross = (lateral: number) => surfaceAt(x + rx * lateral, z + rz * lateral, y, `s=${sample.s} m, offset=${lateral.toFixed(2)} m`);
  for (const lateral of [-half + .3, -3, 0, 3, half - .3]) {
    assert.equal(surfaceAcross(lateral), 'road', `running surface at s=${sample.s} m, offset=${lateral} m`);
    const expected = y - Math.tan(sample.b) * lateral;
    roadError = Math.max(roadError, Math.abs(hit.height - expected));
    const px = x + rx * lateral, pz = z + rz * lateral;
    assert.equal(walls.near(px, pz, .85, near), 0, `barrier intrudes onto road at s=${sample.s} m`);
    if (terrainOnly.query(px, pz, expected + 100, terrainHit) && terrainHit.height >= hit.height + .01) coveredByTerrain++;
  }
  for (const side of [-1, 1]) {
    const left = side === -1;
    const apron = left ? sample.rL : sample.rR;
    const gravel = left ? sample.gL : sample.gR;
    const kerb = left ? sample.kL : sample.kR;
    const barrier = left ? sample.wL : sample.wR;
    if (kerb) assert.equal(surfaceAcross(side * (half + .10)), 'kerb', `kerb at s=${sample.s} m, side=${side}`);
    if (apron > 1.6) assert.equal(surfaceAcross(side * (half + apron - .25)), 'runoff', `runoff at s=${sample.s} m, side=${side}`);
    if (gravel > .5) assert.equal(surfaceAcross(side * (half + apron + gravel / 2)), 'gravel', `gravel at s=${sample.s} m, side=${side}`);
    // The pit mouth uses a wide clearance value rather than an authored roadside barrier.
    if (barrier > 40) continue;
    assert(walls.near(x + side * rx * barrier, z + side * rz * barrier, .8, near) > 0, `missing barrier at s=${sample.s} m, side=${side}`);
    wallProbes++;
    // Behind the ordinary armco, outside the racing and pit surfaces.
    if (left || !lane.besideLap(sample.s)) assert.equal(surfaceAcross(side * (barrier + .4)), 'grass', `verge at s=${sample.s} m, side=${side}`);
  }
}

assert.equal(coveredByTerrain, 0, 'terrain obstructs the racing surface');
assert(roadError < .02, `vertical mismatch between road mesh and track samples: ${roadError.toFixed(3)} m`);
assert(probes.kerb > 0 && probes.runoff > 0 && probes.gravel > 0 && probes.grass > 0, 'expected all four off-centre surfaces');
assert(surfaces.road.validTrack && surfaces.kerb.validTrack && !surfaces.runoff.validTrack && !surfaces.gravel.validTrack && !surfaces.grass.validTrack);

assert.equal(raw.spawnGrid.length, 20);
assert.equal(lane.boxes.length, 28);
assert.equal(lane.limitKmh, 60);
assert(0 < lane.leaveM && lane.leaveM < lane.limitStartM && lane.limitStartM < lane.limitEndM && lane.limitEndM < lane.rejoinM && lane.rejoinM < lane.lengthM);
for (const slot of raw.spawnGrid) {
  const [x, y, z] = slot.position;
  assert.equal(surfaceAt(x, z, y, `grid slot ${slot.slot}`), 'road');
  assert(Math.abs(hit.height - y) < .02, `grid slot ${slot.slot} is off the road in Y`);
  assert.equal(walls.near(x, z, 1.25, near), 0, `barrier blocks grid slot ${slot.slot}`);
}
for (const box of lane.boxes) {
  assert.equal(surfaceAt(box.x, box.z, box.y, `pit box ${box.index + 1}`), 'pitlane');
  assert(Math.abs(hit.height - box.y) < .02, `pit box ${box.index + 1} is off the road in Y`);
  assert.equal(walls.near(box.x, box.z, 1.25, near), 0, `barrier blocks pit box ${box.index + 1}`);
  const { s, lateralOffset, sample } = track.projectWorldToTrack(box.x, box.z);
  assert(lane.locate(box.x, box.z, Math.abs(lateralOffset) - sample.width / 2)?.inLimitZone, `pit box at s=${s.toFixed(1)} m is outside the limiter`);
}

let laneProbes = 0;
for (let m = 0; m <= lane.lengthM; m += 1) {
  const point = lane.pointAt(m);
  const surface = surfaceAt(point.x, point.z, point.y, `pit centreline ${m} m`);
  assert(surface === 'pitlane' || surface === 'road', `pit centreline is ${surface} at ${m} m`);
  pitError = Math.max(pitError, Math.abs(hit.height - point.y));
  assert.equal(walls.near(point.x, point.z, 1.25, near), 0, `barrier blocks pit centreline at ${m} m`);
  laneProbes++;
}
assert(pitError < .02, `vertical mismatch between pit mesh and centreline: ${pitError.toFixed(3)} m`);

console.log(`The Spec Circuit: ${Object.entries(probes).map(([kind, count]) => `${count} ${kind}`).join(', ')} contact probes.`);
console.log(`Tested ${wallProbes} roadside barrier positions, ${laneProbes} pit path positions, 20 grid slots and 28 boxes at 60 km/h.`);
console.log(`Worst vertical errors ${(roadError * 1000).toFixed(2)} mm on road and ${(pitError * 1000).toFixed(2)} mm in pit lane.`);
