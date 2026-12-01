/** Edition profiles select existing renderer tiers. None of these values enter the simulation or network protocol. */
export const GRAPHICS_PROFILES = ["chromebook", "low", "medium", "high", "ultra", "competitive", "battery"] as const;
export type GraphicsProfile = (typeof GRAPHICS_PROFILES)[number];
export type RenderTier = "low" | "medium" | "high";
export const DETAIL_KEYS = ["textures", "shadows", "reflections", "antialias", "environment", "distance", "particles", "post", "mirrors"] as const;
export type DetailKey = (typeof DETAIL_KEYS)[number];
export type DetailSettings = Partial<Record<DetailKey, "auto" | "economy">>;

export const PROFILE_TIER: Record<GraphicsProfile, RenderTier> = {
  chromebook: "low", low: "low", medium: "medium", high: "high", ultra: "high", competitive: "medium", battery: "low",
};

const economy: DetailSettings = {
  textures: "economy", shadows: "economy", reflections: "economy", antialias: "economy",
  environment: "economy", distance: "economy", particles: "economy", post: "economy", mirrors: "economy",
};

type BrowserHardware = { userAgent: string; deviceMemory?: number; hardwareConcurrency?: number; userAgentData?: { platform: string } };

function isChromeOS(nav: BrowserHardware | undefined): boolean {
  return !!nav && (/\bCrOS\b/i.test(nav.userAgent) || nav.userAgentData?.platform === "Chrome OS");
}

const currentBrowser = () => typeof navigator === "undefined" ? undefined : navigator;

export function isEconomyProfile(profile: GraphicsProfile | undefined): boolean {
  return profile === "chromebook" || profile === "battery";
}

export function isChromebookMedium(profile: GraphicsProfile | undefined, nav: BrowserHardware | undefined = currentBrowser()): boolean {
  return profile === "medium" && isChromeOS(nav);
}

export function profileDetail(profile: GraphicsProfile, nav: BrowserHardware | undefined = currentBrowser()): DetailSettings {
  if (isEconomyProfile(profile)) return { ...economy };
  if (isChromebookMedium(profile, nav)) {
    return { shadows: "economy", reflections: "economy", antialias: "economy", mirrors: "economy" };
  }
  if (profile === "competitive") return { shadows: "economy", reflections: "economy", particles: "economy", post: "economy" };
  return {};
}

export function recommendedProfile(nav: BrowserHardware, mobile: boolean): GraphicsProfile {
  const chromeOS = isChromeOS(nav);
  if (chromeOS && ((nav.deviceMemory ?? 0) <= 4 || (nav.hardwareConcurrency ?? Infinity) <= 4)) return "chromebook";
  return mobile || chromeOS ? "medium" : "high";
}

/** Manual resolution scales from these drawing-buffer budgets, in lines of pixels. */
export function profilePixelRatio(profile: GraphicsProfile | undefined, height: number, nav: BrowserHardware | undefined = currentBrowser()): number | undefined {
  if (isChromebookMedium(profile, nav)) return Math.min(1.5, 720 / Math.max(1, height));
  if (isEconomyProfile(profile)) {
    const lines = profile === "battery" ? 600 : 720;
    return Math.min(1, lines / Math.max(1, height));
  }
  return profile === "ultra" ? 2 : undefined;
}
