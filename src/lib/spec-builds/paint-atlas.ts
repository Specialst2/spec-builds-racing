import { loadPlayerSettings } from "@/lib/settings/player-settings";
import type { SimCarRig, PortedSkin } from "@/lib/car-builder-2026";
import { F1_PROJECTION, PORTED_PROJECTION } from "@/lib/render/livery-projection";
import type { LiveryConfig } from "@/types/f1";
import { MAX_ART_BYTES, rasterInfo, type Paint } from "./paint";

export async function normalizeArtwork(file: File): Promise<string> {
  if (file.size > 4 * 1024 * 1024) throw new Error("Choose an image up to 4 MB.");
  const info = rasterInfo(new Uint8Array(await file.arrayBuffer()));
  if (!info || !info.width || !info.height || Math.max(info.width, info.height) > 2048)
    throw new Error("Use a static PNG, JPEG or WebP image up to 2048 × 2048.");
  const image = await createImageBitmap(file);
  try {
    if (Math.max(image.width, image.height) > 2048) throw new Error("Choose an image up to 2048 × 2048.");
    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d")!;
    for (const edge of [384, 256, 160, 96, 64]) {
      const scale = Math.min(1, edge / Math.max(image.width, image.height));
      canvas.width = Math.max(1, Math.round(image.width * scale));
      canvas.height = Math.max(1, Math.round(image.height * scale));
      ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
      const url = canvas.toDataURL("image/webp", 0.82);
      if ((url.length - url.indexOf(",") - 1) * 0.75 <= MAX_ART_BYTES) return url;
    }
    throw new Error("This artwork exceeds the room transfer budget.");
  } finally {
    image.close();
  }
}
const fullAtlases = new WeakMap<Paint, Promise<string>>();
const smallAtlases = new WeakMap<Paint, Promise<string>>();
function atlas(p: Paint) {
  const small = loadPlayerSettings().graphics.detail?.textures === "economy";
  const atlases = small ? smallAtlases : fullAtlases;
  let pending = atlases.get(p);
  if (!pending) {
    pending = draw(p, small ? 512 : 1024);
    atlases.set(p, pending);
  }
  return pending;
}
async function draw(p: Paint, size: number) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext("2d")!;
  let img: HTMLImageElement | undefined;
  if (p.artwork) {
    img = new Image();
    img.src = p.artwork;
    await img.decode();
  }
  const panels = (p.car === "lc25" || p.car === "lc26" ? F1_PROJECTION : PORTED_PROJECTION).panels;
  ctx.scale(size / 2048, size / 2048);
  for (const [face, { x, y, w, h }] of Object.entries(panels)) {
    ctx.save();
    ctx.translate(x, y);
    ctx.beginPath();
    ctx.rect(0, 0, w, h);
    ctx.clip();
    ctx.fillStyle = p.primary;
    ctx.fillRect(0, 0, w, h);
    const band = (a: number, b: number, slope: number, color: string) => {
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.moveTo(0, h * a);
      ctx.lineTo(w, h * (a + slope));
      ctx.lineTo(w, h * (b + slope));
      ctx.lineTo(0, h * b);
      ctx.closePath();
      ctx.fill();
    };
    const top = face === "top",
      reverse = face === "right";
    if (p.template === "Endurance") {
      band(0.35, 0.65, 0, p.secondary);
      band(0.3, 0.33, 0, p.accent);
      band(0.67, 0.7, 0, p.accent);
    } else if (p.template === "Two-tone") {
      band(0.48, 1.5, 0, p.secondary);
      band(0.46, 0.5, 0, p.accent);
    } else {
      const offset = reverse ? -0.42 : 0.42;
      const start = reverse ? 0.68 : 0.26;
      band(start, 1.6, offset, p.secondary);
      band(start - 0.09, start - 0.035, offset, p.accent);
    }
    const text = (value: string, cx: number, cy: number, size: number, width: number) => {
      ctx.font = "italic 800 " + size + "px Arial, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.lineWidth = Math.max(2, size * 0.085);
      ctx.lineJoin = "round";
      ctx.strokeStyle = "#101619";
      ctx.strokeText(value, cx, cy, width);
      ctx.fillStyle = "#ffffff";
      ctx.fillText(value, cx, cy, width);
    };
    if (face === "left" || face === "right") {
      text(p.number, w * 0.5, h * 0.57, h * 0.32, w * 0.16);
      text(p.team.toUpperCase(), w * (reverse ? 0.32 : 0.68), h * 0.59, h * 0.105, w * 0.23);
      text(p.driver.toUpperCase(), w * 0.53, h * 0.34, h * 0.065, w * 0.24);
    } else if (top) {
      ctx.save();
      ctx.translate(w * 0.78, h * 0.5);
      ctx.rotate(Math.PI / 2);
      text(p.number, 0, 0, h * 0.23, h * 0.44);
      ctx.restore();
    } else {
      text(face === "rear" ? p.team.toUpperCase() : p.number, w * 0.5, h * 0.52, h * 0.29, w * 0.78);
    }
    if (img && (top || face === "right" || face === "left")) {
      const limit = top ? h * 0.28 : h * 0.22,
        scale = limit / Math.max(img.width, img.height);
      const iw = img.width * scale,
        ih = img.height * scale;
      ctx.drawImage(img, w * (top ? 0.63 : reverse ? 0.66 : 0.34) - iw / 2, h * 0.5 - ih / 2, iw, ih);
    }
    ctx.restore();
  }
  return canvas.toDataURL("image/png");
}
const revision = new WeakMap<SimCarRig, number>();
export async function paintRig(
  rig: SimCarRig,
  p: Paint | null,
  base: LiveryConfig,
  skin: PortedSkin | null = null,
) {
  const next = (revision.get(rig) ?? 0) + 1;
  revision.set(rig, next);
  if (!p) {
    rig.setLivery(base);
    await rig.setSkin?.(skin);
    return;
  }
  const url = await atlas(p);
  if (revision.get(rig) !== next) return;
  if (p.car === "lc25" || p.car === "lc26")
    rig.setLivery({
      ...base,
      id: "custom",
      name: p.title,
      team: p.team,
      number: p.number,
      primary: p.primary,
      secondary: p.secondary,
      accent: p.accent,
      atlas: { [p.car]: url },
    });
  else await rig.setSkin?.({ baseUrl: "", atlas: url });
}
export function cancelPaint(rig: SimCarRig) {
  revision.set(rig, (revision.get(rig) ?? 0) + 1);
}
