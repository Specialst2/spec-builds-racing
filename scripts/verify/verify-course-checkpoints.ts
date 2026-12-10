import assert from "node:assert/strict";
import { CourseCheckpointWatch } from "../../src/lib/sim/course-limits";

const gate = (s: number) => ({ s, left: [s, 0, -6], right: [s, 0, 6], normal: [1, 0, 0] });
const watch = new CourseCheckpointWatch([gate(100), gate(200)]);

watch.place(95, 0);
watch.update(104, 0, 104, false);
watch.update(195, 7, 195, false);
watch.update(204, 7, 204, false);
assert.equal(watch.finishLap(), true, "ordered forward crossings include the kerb");
assert.equal(watch.finishLap(), false, "the next lap must cross its own checkpoints");

watch.place(95, 9);
watch.update(105, 9, 105, false);
watch.update(195, 0, 195, false);
watch.update(205, 0, 205, false);
assert.equal(watch.finishLap(), false, "passing beyond the gate cannot be followed by a later gate");

watch.place(205, 0);
watch.update(195, 0, 195, false);
watch.update(105, 0, 105, false);
watch.update(95, 0, 95, false);
assert.equal(watch.finishLap(), false, "wrong-way crossings do not count");

watch.place(95, 0);
watch.update(105, 0, 105, true);
watch.update(195, 0, 195, false);
watch.update(205, 0, 205, false);
assert.equal(watch.finishLap(), false, "a position hop cannot cross a checkpoint");

watch.place(95, 0);
watch.update(105, 0, 105, false);
watch.place(195, 0);
watch.update(205, 0, 205, false);
assert.equal(watch.finishLap(), false, "a vehicle reset clears the checkpoint sequence");

console.log("Ordered course checkpoints passed forward, kerb, skipped, wrong-way, hop and reset checks.");
