import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import catalogue from "../../src/lib/spec-builds/expansion.json";
import type { Lc26AudioManifest } from "../../src/lib/sim/lc26-audio";

async function verify() {
  // The public release must take precedence even when a developer has upstream hosted content enabled.
  process.env.NEXT_PUBLIC_SPEC_BUILDS_RELEASE = "1";
  process.env.NEXT_PUBLIC_HOSTED_CONTENT = "1";
  const { CARS, carById, carThumbUrl, carSkinThumbUrl, registerModCars, resolveCarId } = await import("../../src/lib/cars/car-registry");
  const root = process.argv[2] ?? "public";
  const read = (url: string) => readFileSync(join(root, url));
  registerModCars([]);
  assert.deepEqual(CARS.map((c) => c.id), ["lc26", "lc25", "amg-gt3", "lc-lmdh", ...catalogue.cars]);
  for (const car of CARS) {
    assert.equal(resolveCarId(car.id), car.id);
    if (car.id === "lc25" || car.id === "lc26") assert.equal(car.sound.assetDir, "/cars/lc25/audio/");
    if (catalogue.cars.includes(car.id)) {
      assert.ok(car.simProfile && car.modelUrl);
      const model = read(car.modelUrl);
      assert.equal(model.toString("ascii", 0, 4), "glTF");
      assert.equal(model.length, model.readUInt32LE(8));
      const folder = car.modelUrl.replace(/[^/]+$/, "");
      const conversion = read(folder + "CONVERSION.md").toString();
      assert.ok(conversion.includes(car.credit.url), car.id);
      assert.equal(read(folder + "source.zip").toString("ascii", 0, 2), "PK");
      for (const file of ["LICENSE-FAL-1.3.txt", "LICENSE-GPL-2.0-or-later.txt"]) assert.ok(read(folder + file).length);
      const bank: Lc26AudioManifest = JSON.parse(read(car.sound.assetDir + "manifest.json").toString());
      for (const view of [bank.engine.int, bank.engine.ext]) {
        for (const layer of ["on", "off"]) {
          const loops = view.filter((clip) => clip.layer === layer);
          assert.ok(loops.length >= 2 && loops.at(-1)!.rpm >= car.sound.limiterRpm - 50, car.id);
        }
        for (const clip of [...view, ...bank.oneshots]) assert.equal(read(car.sound.assetDir + clip.file).toString("ascii", 0, 4), "OggS");
      }
    }
    assert.equal(read(carThumbUrl(car.id)).toString("ascii", 8, 12), "WEBP");
  }
  for (const [id, license] of [["amg-gt3", "CC-BY-NC-SA-4.0"], ["lc-lmdh", "CC-BY-4.0"]] as const) {
    const car = carById(id);
    assert.equal(car.physics, id);
    assert.equal(car.tyreCredit, undefined);
    assert.ok(car.modelUrl);
    const glb = read(car.modelUrl);
    assert.equal(glb.toString("ascii", 0, 4), "glTF");
    assert.equal(glb.length, glb.readUInt32LE(8));
    const model = JSON.parse(glb.toString("utf8", 20, 20 + glb.readUInt32LE(12)));
    const notice = read(car.modelUrl.replace(/[^/]+$/, "NOTICE.txt")).toString();
    assert.ok(model.asset.extras.license.startsWith(license + " "));
    assert.ok(notice.includes(model.asset.extras.source));
    assert.ok(notice.includes(createHash("sha256").update(glb).digest("hex")));
    assert.equal(car.skins?.length, 8);
    for (const skin of car.skins ?? []) {
      assert.equal(read(carSkinThumbUrl(id, skin.id)).toString("ascii", 8, 12), "WEBP");
    }
    const dir = car.sound.assetDir;
    assert.equal(dir, `/spec-builds/engines/${id}/`);
    const sound: Lc26AudioManifest = JSON.parse(read(dir + "manifest.json").toString());
    assert.equal(Boolean(sound.mgu), id === "lc-lmdh");
    for (const view of ["ext", "int"] as const) {
      for (const layer of ["on", "off"]) {
        const entries = sound.engine[view].filter((e) => e.layer === layer);
        assert.ok(entries.length >= 2 && entries[0].rpm <= 2100 && entries.at(-1)!.rpm >= car.sound.limiterRpm - 1);
      }
    }
    const clips = [...sound.engine.ext, ...sound.engine.int, ...sound.transmission, ...sound.turbo, ...sound.oneshots];
    for (const { file } of [...clips, ...(sound.mgu ? [sound.mgu] : [])]) {
      assert.equal(read(dir + file).toString("ascii", 0, 4), "OggS");
    }
  }
  if (process.argv[2]) {
    for (const path of ["cars/f12026/audio", "lc26/audio", "cars/bmw-m4-gt3", "cars/liana", "cars/shared/tyres", "cars/lc-lmdh/audio", "gt3/audio"])
      assert.equal(existsSync(join(root, path)), false, path);
  }
  console.log(`Verified all selectable cars, licensed models, 16 livery previews and audio banks in ${root}.`);
}

void verify().catch((error) => { console.error(error); process.exitCode = 1; });
