import type { AiPlanCheck, RawTrackJson, TrackMetaExtras } from '../../src/lib/track-data';

/** Exercise checked-plan behavior on circuits without authored checks. Keep genuine checks and source data intact. */
export function withCheckedPlan(raw: RawTrackJson, vehicle: string, physicsLapS: number): RawTrackJson {
  const existing = (raw.metadata as TrackMetaExtras).aiPlans;
  if (existing?.[vehicle]) return raw;
  const check: AiPlanCheck = {
    ok: true, physicsLapS, planLapS: physicsLapS - 1, maxGrip: 1.04,
    wallHits: 0, offTrackFrames: 0, maxErrM: 1, checked: '2026-12-13',
  };
  const metadata = { ...raw.metadata, aiPlans: { ...existing, [vehicle]: check } };
  return { ...raw, metadata };
}
