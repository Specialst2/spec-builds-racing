// A compact recipe. This same parser is used for files, local storage and reliable room messages.
export const studioCars = ["lc26", "lc25", "amg-gt3", "lc-lmdh"] as const;
export type StudioCar = (typeof studioCars)[number];
export const isStudioCar = (v: unknown): v is StudioCar => studioCars.some((car) => car === v);
export const templates = ["Sprint", "Endurance", "Two-tone"] as const;
export type Paint = {
  version: 1;
  id: string;
  car: StudioCar;
  title: string;
  team: string;
  driver: string;
  number: string;
  template: (typeof templates)[number];
  primary: string;
  secondary: string;
  accent: string;
  artwork: string;
};
export const MAX_ART_BYTES = 15_360;
export const MAX_DESIGN_FILE = 26_000;
export function blankPaint(car: StudioCar): Paint {
  return {
    version: 1,
    id: crypto.randomUUID(),
    car,
    title: "Club sprint",
    team: "Spec Builds",
    driver: "",
    number: "27",
    template: "Sprint",
    primary: "#114f57",
    secondary: "#12212b",
    accent: "#ffb54f",
    artwork: "",
  };
}
export function rasterInfo(a: Uint8Array): { mime: string; width: number; height: number } | null {
  if (a.length < 30) return null;
  const d = new DataView(a.buffer, a.byteOffset, a.byteLength);
  const tag = (i: number) => String.fromCharCode(...a.subarray(i, i + 4));
  if (d.getUint32(0) === 0x89504e47 && d.getUint32(4) === 0x0d0a1a0a && tag(12) === "IHDR") {
    if (d.getUint32(8) !== 13) return null;
    let pixels = false;
    for (let offset = 8; offset + 12 <= a.length;) {
      const size = d.getUint32(offset),
        kind = tag(offset + 4);
      if (size > a.length - offset - 12 || kind === "acTL") return null;
      if (kind === "IDAT") pixels = true;
      if (kind === "IEND")
        return pixels && size === 0
          ? { mime: "image/png", width: d.getUint32(16), height: d.getUint32(20) }
          : null;
      offset += 12 + size;
    }
    return null;
  }
  if (tag(0) === "RIFF" && tag(8) === "WEBP" && d.getUint32(4, true) + 8 === a.length) {
    const kind = tag(12);
    if (kind === "VP8 " && a[23] === 157 && a[24] === 1 && a[25] === 42)
      return {
        mime: "image/webp",
        width: d.getUint16(26, true) & 16383,
        height: d.getUint16(28, true) & 16383,
      };
    if (kind === "VP8L" && a[20] === 47) {
      const bits = d.getUint32(21, true);
      return { mime: "image/webp", width: (bits & 16383) + 1, height: ((bits >>> 14) & 16383) + 1 };
    }
    if (kind === "VP8X" && !(a[20] & 2))
      return {
        mime: "image/webp",
        width: 1 + (d.getUint32(23, true) >>> 8),
        height: 1 + (d.getUint32(26, true) >>> 8),
      };
  }
  if (d.getUint16(0) === 0xffd8) {
    let i = 2;
    while (i + 9 < a.length && a[i] === 255) {
      if (a[i + 1] === 255) {
        i++;
        continue;
      }
      const marker = a[i + 1],
        len = d.getUint16(i + 2);
      if (len < 2 || i + 2 + len > a.length || marker === 218) break;
      if ([192, 193, 194].includes(marker))
        return { mime: "image/jpeg", width: d.getUint16(i + 7), height: d.getUint16(i + 5) };
      i += 2 + len;
    }
  }
  return null;
}
export function validArtwork(v: unknown): v is string {
  if (v === "") return true;
  if (
    typeof v !== "string" ||
    v.length > (MAX_ART_BYTES * 4) / 3 + 30 ||
    !/^data:image\/(webp|png);base64,[A-Za-z0-9+/]+=*$/u.test(v)
  )
    return false;
  try {
    const bytes = Uint8Array.from(atob(v.slice(v.indexOf(",") + 1)), (s) => s.charCodeAt(0));
    const h = rasterInfo(bytes);
    return (
      !!h &&
      v.startsWith("data:" + h.mime + ";") &&
      bytes.length <= MAX_ART_BYTES &&
      h.width > 0 &&
      h.height > 0 &&
      Math.max(h.width, h.height) <= 384
    );
  } catch {
    return false;
  }
}
const label = (v: unknown, max: number): v is string =>
  typeof v === "string" && v.length <= max && !/[\u0000-\u001f\u007f]/u.test(v);
export function parsePaint(input: unknown): Paint | null {
  if (!input || typeof input !== "object") return null;
  const p = input as Partial<Paint>;
  if (
    p.version !== 1 ||
    !isStudioCar(p.car) ||
    typeof p.id !== "string" ||
    !/^[a-zA-Z0-9-]{1,48}$/.test(p.id) ||
    !label(p.title, 40) ||
    !p.title.trim() ||
    !label(p.driver, 24) ||
    !label(p.team, 32) ||
    typeof p.number !== "string" ||
    !/^\d{1,3}$/.test(p.number) ||
    !templates.includes(p.template!) ||
    ![p.primary, p.secondary, p.accent].every((c) => typeof c === "string" && /^#[\da-fA-F]{6}$/.test(c)) ||
    !validArtwork(p.artwork)
  )
    return null;
  return {
    version: 1,
    id: p.id,
    car: p.car,
    title: p.title,
    team: p.team,
    driver: p.driver,
    number: p.number,
    template: p.template!,
    primary: p.primary!,
    secondary: p.secondary!,
    accent: p.accent!,
    artwork: p.artwork,
  };
}
