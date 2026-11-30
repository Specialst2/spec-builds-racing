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

export function profileDetail(profile: GraphicsProfile): DetailSettings {
  if (profile === "chromebook" || profile === "battery") return { ...economy };
  if (profile === "competitive") return { shadows: "economy", reflections: "economy", particles: "economy", post: "economy" };
  return {};
}

export function recommendedProfile(nav: { userAgent: string; deviceMemory?: number; hardwareConcurrency?: number; userAgentData?: { platform: string } }, mobile: boolean): GraphicsProfile {
  const chromeOS = /\bCrOS\b/i.test(nav.userAgent) || nav.userAgentData?.platform === "Chrome OS";
  if (chromeOS && ((nav.deviceMemory ?? 0) <= 4 || (nav.hardwareConcurrency ?? Infinity) <= 4)) return "chromebook";
  return mobile || chromeOS ? "medium" : "high";
}

/** Fit a 720-line budget on a high-density Chromebook. Manual render scale is relative to this baseline. */
export function profilePixelRatio(profile: GraphicsProfile | undefined, height: number): number | undefined {
  if (profile === "chromebook" || profile === "battery") return Math.min(1, 720 / Math.max(1, height));
  return profile === "ultra" ? 2 : undefined;
}
