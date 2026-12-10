import expansion from "./spec-builds/expansion.json";

/** Host only assets packaged for this edition. */
export const SPEC_BUILDS_RELEASE = process.env.NEXT_PUBLIC_SPEC_BUILDS_RELEASE === "1";
export const HOSTED_CONTENT = !SPEC_BUILDS_RELEASE && process.env.NEXT_PUBLIC_HOSTED_CONTENT === "1";

/** Cars with models, paints and audio available in this checkout. */
export const REPO_CAR_IDS: ReadonlySet<string> = new Set(["lc26", "lc25", "amg-gt3", "lc-lmdh", ...expansion.cars]);

/** The circuits in the repository */
export const REPO_TRACK_IDS: ReadonlySet<string> = new Set(["rwanda_official_short", "rwanda_official", "kuwait_motor_town", "the_spec_circuit", ...expansion.tracks]);

/** Whether this copy lists a car */
export const carListed = (id: string): boolean => HOSTED_CONTENT || REPO_CAR_IDS.has(id);

/** Whether this copy lists a circuit */
export const trackListed = (id: string): boolean => HOSTED_CONTENT || REPO_TRACK_IDS.has(id);
