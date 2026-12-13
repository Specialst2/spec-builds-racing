import type { CarDefinition } from "@/lib/cars/car-registry";
import { supportOf, type SupportLink } from "@/lib/modder-support";
import type { TrackInfo } from "@/lib/track-registry";

/**
 * Where a car's or circuit's 3D model comes from, as its Source chip shows it (CREDITS.md has the full notes), in the
 * order the panel shows it: the modder's support page, then their circuit or car, then everything else.
 */
export interface ModelSource {
  /** The modder's work: the mod, circuit or car they made */
  title: string;
  author: string;
  /** The work's page */
  url: string;
  /** The author's own page */
  authorUrl?: string;
  license: string;
  licenseUrl?: string;
  note?: string;
  /** The modder's support page (modder-support.ts), first in the panel */
  support?: SupportLink;
  /** Where the 3D model itself comes from, when the modder's work is something else (the Liana's physics) */
  model?: { title: string; author: string; url: string; license: string; licenseUrl?: string };
  /** Separate sound credit when the car's engine sound is by another author */
  sound?: { title?: string; author: string; url: string };
}

/** A car's source: the credited modder's work first, and the model's own origin after it when that is someone else's */
export const carModelSource = (car: Pick<CarDefinition, "credit" | "modelSource" | "soundCredit">): ModelSource => {
  const { title, author, authorUrl, url, license, licenseUrl } = car.credit;
  const model = car.modelSource;
  const sc = car.soundCredit;
  return {
    title,
    author,
    authorUrl,
    url,
    license,
    licenseUrl,
    note: model?.note ?? car.credit.note,
    support: supportOf(author),
    model: model ? { title: model.title, author: model.author, url: model.url, license: model.license, licenseUrl: model.licenseUrl } : undefined,
    sound: sc ? { title: sc.engineSound, author: sc.author, url: sc.url } : undefined,
  };
};

/** A circuit's model source; null if the circuit has no credit */
export const trackModelSource = (track: Pick<TrackInfo, "credit" | "quality">): ModelSource | null => {
  if (!track.credit) return null;
  const { title, author, authorUrl, url, license, licenseUrl, note } = track.credit;
  return { title, author, authorUrl, url, license, licenseUrl, note, support: supportOf(author) };
};
