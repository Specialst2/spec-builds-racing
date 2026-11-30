import files from "./compact-models.json";
import { loadPlayerSettings } from "@/lib/settings/player-settings";

/** External cars and user imports keep their original loader and URL. Read the preference only when selecting a model. */
export function compactModelUrl(url: string): string | undefined {
  if (!Object.hasOwn(files, url) || typeof window === "undefined") return undefined;
  if (loadPlayerSettings().graphics.detail?.textures !== "economy") return undefined;
  return "/spec-builds/compact/" + files[url as keyof typeof files] + ".glb";
}

export async function loadModelVariant<T>(original: string, compact: string | undefined, load: (path: string) => Promise<T>): Promise<T> {
  if (compact) {
    try { return await load(compact); }
    catch { /* A development server or older offline install may only have the original. */ }
  }
  return load(original);
}
