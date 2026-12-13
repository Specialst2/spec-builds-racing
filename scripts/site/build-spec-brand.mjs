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

// ICO stores a 256-pixel dimension as a zero byte.
async function ico(sizes) {
  const frames = await Promise.all(sizes.map(png));
  const header = Buffer.alloc(6 + 16 * frames.length);
  header.writeUInt16LE(1, 2);
  header.writeUInt16LE(frames.length, 4);
  let offset = header.length;
  for (const [i, frame] of frames.entries()) {
    const entry = 6 + i * 16;
    header[entry] = header[entry + 1] = sizes[i] & 0xff;
    header.writeUInt16LE(1, entry + 4);
    header.writeUInt16LE(32, entry + 6);
    header.writeUInt32LE(frame.length, entry + 8);
    header.writeUInt32LE(offset, entry + 12);
    offset += frame.length;
  }
  return Buffer.concat([header, ...frames]);
}

await writeFile("public/favicon.ico", await ico([16, 32, 48]));
await writeFile("launcher/icons/icon.ico", await ico([16, 24, 32, 48, 64, 128, 256]));
await writeFile("launcher/icons/icon.png", await png(1024));

// Each macOS icon entry contains a PNG prefixed with its four-character type and length.
function icnsChunk(type, data) {
  const header = Buffer.alloc(8);
  header.write(type);
  header.writeUInt32BE(data.length + header.length, 4);
  return Buffer.concat([header, data]);
}
const macSizes = { icp4: 16, icp5: 32, icp6: 64, ic07: 128, ic08: 256, ic09: 512, ic10: 1024,
  ic11: 32, ic12: 64, ic13: 256, ic14: 512 };
const macIcons = await Promise.all(Object.entries(macSizes).map(async ([type, size]) => icnsChunk(type, await png(size))));
await writeFile("launcher/icons/icon.icns", icnsChunk("icns", Buffer.concat(macIcons)));

await writeFile("android/store_icon.png", await png(512));
const res = "android/app/src/main/res";
for (const [density, scale] of Object.entries({ mdpi: 1, hdpi: 1.5, xhdpi: 2, xxhdpi: 3, xxxhdpi: 4 })) {
  await writeFile(join(res, "mipmap-" + density, "ic_launcher.png"), await png(48 * scale));
  await writeFile(join(res, "mipmap-" + density, "ic_maskable.png"), await png(82 * scale));
  await writeFile(join(res, "drawable-" + density, "splash.png"), await png(300 * scale));
}

const venue = await sharp("public/tracks/kuwait_motor_town/hero-1600.webp").resize(1200, 630).jpeg({ quality: 87 }).toBuffer();
for (const channel of ["opengraph", "twitter"]) {
  await writeFile(`src/app/${channel}-image.jpg`, venue);
  await writeFile(`src/app/${channel}-image.alt.txt`, "The grandstand and grid at Kuwait Motor Town in Spec Builds Racing\n");
}
