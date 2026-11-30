import { writeFile } from "node:fs/promises";
import { join } from "node:path";
import sharp from "sharp";

const directory = "public/spec-builds";
const mark = join(directory, "mark.svg");
const png = (size) => sharp(mark, { density: 512 }).resize(size, size).png().toBuffer();
for (const [filename, size] of [
  ["favicon-16", 16], ["favicon-32", 32], ["apple-touch-icon", 180],
  ["icon-192", 192], ["icon-512", 512], ["icon-maskable-192", 192], ["icon-maskable-512", 512],
]) {
  await writeFile(join(directory, filename + ".png"), await png(size));
}

const sizes = [16, 32, 48];
const frames = await Promise.all(sizes.map(png));
const header = Buffer.alloc(6 + 16 * frames.length);
header.writeUInt16LE(1, 2);
header.writeUInt16LE(frames.length, 4);
let offset = header.length;
for (const [i, frame] of frames.entries()) {
  const entry = 6 + i * 16;
  header[entry] = header[entry + 1] = sizes[i];
  header.writeUInt16LE(1, entry + 4);
  header.writeUInt16LE(32, entry + 6);
  header.writeUInt32LE(frame.length, entry + 8);
  header.writeUInt32LE(offset, entry + 12);
  offset += frame.length;
}
await writeFile("public/favicon.ico", Buffer.concat([header, ...frames]));
const venue = await sharp("public/tracks/kuwait_motor_town/hero-1600.webp").resize(1200, 630).jpeg({ quality: 87 }).toBuffer();
for (const channel of ["opengraph", "twitter"]) {
  await writeFile(`src/app/${channel}-image.jpg`, venue);
  await writeFile(`src/app/${channel}-image.alt.txt`, "The grandstand and grid at Kuwait Motor Town in Spec Builds Racing\n");
}
