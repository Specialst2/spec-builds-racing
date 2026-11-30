import assert from "node:assert/strict";
import { BoxGeometry, Group, Mesh, Vector3 } from "three";
import { GRAPHICS_PROFILES, profilePixelRatio, recommendedProfile } from "../../src/lib/render/graphics-profiles";
import { pixelRatioCap, presetPlan } from "../../src/lib/render/adaptive-quality";
import { graphicsForProfile, parsePlayerSettings } from "../../src/lib/settings/player-settings";
import { kuwaitDetail } from "../../src/lib/spec-builds/kuwait-detail";

for (const profile of GRAPHICS_PROFILES) {
  const graphics = graphicsForProfile(profile);
  assert.deepEqual(parsePlayerSettings({graphics}).graphics, graphics);
}
assert.equal(recommendedProfile({userAgent: "CrOS", deviceMemory: 4}, true), "chromebook");
assert.equal(recommendedProfile({userAgent: "", userAgentData: {platform: "Chrome OS"}, hardwareConcurrency: 4}, false), "chromebook");
assert.equal(recommendedProfile({userAgent: "Macintosh"}, false), "high");
assert.equal(recommendedProfile({userAgent: "iPhone"}, true), "medium");
assert.equal(parsePlayerSettings({graphics: {quality:"medium",renderScale:0.8}}).graphics.renderScale, 0.8);
assert.equal(parsePlayerSettings({graphics: {quality:"medium"}}).graphics.profile, "medium");
const low = graphicsForProfile("chromebook");
assert.equal(low.fpsCap, 30);
assert.equal(low.autoQuality, true);
const plan = presetPlan(low.quality, 1, {detail: low.detail, pixelRatioLimit: profilePixelRatio("chromebook",1200)});
assert.equal(pixelRatioCap(plan)*1200, 720);
assert.equal(plan.bloom || plan.reflections || plan.msaa, false);
assert.equal(plan.shadows, "off");
assert.equal(profilePixelRatio("ultra",1200), 2);

const root = new Group();
const seat = new Mesh(new BoxGeometry());
const marker = new Mesh(seat.geometry);
seat.name = "Seats_0_0";
marker.name = "Brake_100";
root.add(seat,marker);
const cull = kuwaitDetail(root);
const far = new Vector3(800,0,0);
cull(far,0,true);
assert.equal(seat.visible,false);
assert.equal(marker.visible,true);
cull(far,5,true,true);
assert.equal(seat.visible,true);
cull(new Vector3(),140,true);
assert.equal(seat.visible,true);
console.log("Seven profiles, saved settings, hardware selection, 720-line budget, safety markers and VR restoration passed.");
