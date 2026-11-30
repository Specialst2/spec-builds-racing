/** Replays five-point tyre footprints across the shipped KMT road, kerbs and runoff. All passes visit identical probes. */
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { loadGlbGeometry } from "../lib/glb-geometry";
import { createGroundHit, TrackColliderQuery } from "../../src/lib/sim/f12026-car/TrackColliderQuery";
import type { RawTrackJson } from "../../src/lib/track-data";

const base = "public/tracks/kuwait_motor_town";
const track: RawTrackJson = JSON.parse(readFileSync(base + "/track_data.json", "utf8"));
const collider = TrackColliderQuery.fromTrackRoot(loadGlbGeometry(base + "/kuwait_motor_town.glb"));
const buffers = collider.toBuffers();
const splitTableBytes = buffers.cellSplit.byteLength + buffers.cellSplitK.byteLength;
const probes = track.samples.flatMap(({ p, t }) => [0, 3, -5.95, 6.05, 9].map((side) => {
  const x = p[0] - t[2] * side, z = p[2] + t[0] * side;
  return { xs: [x, x+.13, x-.13, x, x], zs: [z, z, z, z+.1, z-.1], y: p[1]+3 };
}));
const outs = Array.from({length:5}, () => createGroundHit());
const digest = createHash("sha256");
for (const {xs,zs,y} of probes) {
  const mask = collider.queryMany(xs,zs,5,y,outs);
  digest.update(JSON.stringify([mask, ...outs.map((out,i) => mask & (1<<i) ? out : null)]));
}
const times: number[] = [];
let checksum = 0;
for (let round=0; round<9; round++) {
  const start = performance.now();
  for (let pass=0; pass<12; pass++) for (const {xs,zs,y} of probes) {
    if (collider.queryMany(xs,zs,5,y,outs,1) & 1) checksum += outs[0].height;
  }
  if (round >= 2) times.push(performance.now()-start);
}
console.log(JSON.stringify({queriesPerRound: probes.length*12, triangles: collider.triangleCount, splitTableBytes, milliseconds: times,
  medianMs: [...times].sort((a,b)=>a-b)[3], checksum, contactHash: digest.digest("hex") },null,2));
