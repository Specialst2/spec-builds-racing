/**
 * What a copy of the game can list. This checkout carries RISE Motordrome, Kuwait Motor Town and four cars. Other cars and circuits live on librecorsa.org
 * only, in the librecorsa-assets R2 bucket, which `cloudflare/worker.js` serves from the same paths. So a clone lists
 * just what it has, and the deploy (`.github/workflows/deploy-pages.yml`) sets `NEXT_PUBLIC_HOSTED_CONTENT=1` to list
 * everything. Set it in `.env.local` too if you have the hosted files in `public/` (they are gitignored).
 */
export const SPEC_BUILDS_RELEASE = process.env.NEXT_PUBLIC_SPEC_BUILDS_RELEASE === "1";
export const HOSTED_CONTENT = !SPEC_BUILDS_RELEASE && process.env.NEXT_PUBLIC_HOSTED_CONTENT === "1";

/** Cars with models, paints and audio available in this checkout. */
export const REPO_CAR_IDS: ReadonlySet<string> = new Set(["lc26", "lc25", "amg-gt3", "lc-lmdh"]);

/** The circuits in the repository */
export const REPO_TRACK_IDS: ReadonlySet<string> = new Set(["rwanda_official_short", "rwanda_official", "kuwait_motor_town"]);

/** Whether this copy lists a car */
export const carListed = (id: string): boolean => HOSTED_CONTENT || REPO_CAR_IDS.has(id);

/** Whether this copy lists a circuit */
export const trackListed = (id: string): boolean => HOSTED_CONTENT || REPO_TRACK_IDS.has(id);
