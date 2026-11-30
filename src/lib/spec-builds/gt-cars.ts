import type { CarDefinition } from "@/lib/cars/car-registry";
import { modSimProfile } from "@/lib/mods/mod-physics";
import { AMG_GT3_SIM_PROFILE } from "@/lib/sim/gt3/AmgGt3Sim";
import { isExpansionCar } from "./expansion";
import entries from "./gt-entries.json";

export const expansionCars: CarDefinition[] = entries.map((car) => {
  if (!isExpansionCar(car.id)) throw new Error("Unknown factory car " + car.id);
  const bodyPlan = car.bodyPlan.map(([x, z]) => [x, z] as const);
  const profile = modSimProfile(AMG_GT3_SIM_PROFILE, car.physics, car.id, bodyPlan);
  if (!profile.ok) throw new Error(car.id + ": " + profile.errors.join(", "));
  const folder = "/spec-builds/gt/" + car.slug;
  return {
    id: car.id, title: car.title, sub: car.sub, badge: car.badge, year: car.year,
    classId: "gt3", quality: "own", physics: "amg-gt3", bodyPlan, simProfile: profile.profile,
    modelUrl: folder + "/body.glb", thumbUrl: folder + "/thumb.webp",
    credit: { ...car.credit, title: car.title, note: "Factory model, engine audio and vehicle specifications adapted from Speed Dreams." },
    sound: { id: car.id, assetDir: folder + "/audio/", limiterRpm: car.limiterRpm, noFallback: true },
  };
});
