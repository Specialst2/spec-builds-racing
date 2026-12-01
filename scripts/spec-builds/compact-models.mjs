// Build small-texture editions from the staged, licensed models. Geometry and animations retain their exact bytes.
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import sharp from "sharp";
import models from "../../src/lib/spec-builds/compact-models.json" with { type: "json" };
import { parseGlb, replaceImages, viewBytes, writeGlb } from "../lib/ktx2-textures.mjs";

const stage = process.argv[2];
if (!stage) throw new Error("Usage: node scripts/spec-builds/compact-models.mjs <asset directory>");
const folder = join(stage, "spec-builds", "compact");
await mkdir(folder, { recursive: true });
for (const [url, name] of Object.entries(models)) {
  const source = await readFile(join(stage, url));
  const glb = parseGlb(source, url);
  const replacements = new Map();
  // Keep the near-field bonnet livery readable. Glass, wheels and other maps keep the smaller budget.
  const paintImages = new Set();
  if (url.startsWith("/spec-builds/gt/")) {
    for (const material of glb.json.materials ?? []) {
      const texture = material.pbrMetallicRoughness?.baseColorTexture;
      if (texture && material.name?.startsWith("paint_")) paintImages.add(glb.json.textures[texture.index].source);
    }
  }
  let originalTexels = 0, compactTexels = 0;
  for (const [index, image] of (glb.json.images ?? []).entries()) {
    if (image.bufferView === undefined) continue;
    const input = viewBytes(glb, image.bufferView);
    const codec = sharp(input);
    const { width, height } = await codec.metadata();
    originalTexels += width * height;
    // Legible distance boards and the original Kuwait directional-sign atlas are race cues.
    const wayfinding = /^(board_\d+|original wayfinding)$/i.test(image.name ?? "");
    const edge = wayfinding ? Infinity : paintImages.has(index) ? 512 : 256;
    if (Math.max(width, height) <= edge) {
      compactTexels += width * height;
      continue;
    }
    // Keep the authored image format, alpha, texture indices, UVs and material colour-space interpretation.
    const resized = codec.resize({ width: edge, height: edge, fit: "inside", withoutEnlargement: true });
    const { data, info } = await resized.toBuffer({ resolveWithObject: true });
    compactTexels += info.width * info.height;
    replacements.set(index, data);
  }
  const rebuilt = replaceImages(glb, replacements);
  const output = writeGlb(rebuilt.json, rebuilt.bin);
  // Check every original geometry/animation view, including the raw compressed meshopt streams.
  for (const [i, view] of glb.json.bufferViews.entries()) {
    const next = rebuilt.json.bufferViews[i];
    const ext = view.extensions?.EXT_meshopt_compression;
    if (ext) {
      const n = next.extensions.EXT_meshopt_compression;
      if (!glb.bin.subarray(ext.byteOffset ?? 0, (ext.byteOffset ?? 0) + ext.byteLength)
        .equals(rebuilt.bin.subarray(n.byteOffset ?? 0, (n.byteOffset ?? 0) + n.byteLength))) throw new Error(`Changed meshopt data in ${name}`);
    } else if (view.buffer === 0 && !glb.json.images?.some((image, idx) => image.bufferView === i && replacements.has(idx))
      && !viewBytes(glb,i).equals(viewBytes(rebuilt,i))) throw new Error(`Changed model data in ${name}`);
  }
  await writeFile(join(folder, name + ".glb"), output);
  console.log(`${name}: ${source.length} -> ${output.length} bytes, ${replacements.size} textures resized, ${originalTexels} -> ${compactTexels} source texels`);
}
