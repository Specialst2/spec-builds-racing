/** Public address of the hosted game, for canonical URLs, the sitemap and share cards */
export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL || "https://corsa.uptimelabs.dev").replace(/\/+$/, "");

export const SITE_NAME = "Spec Builds Racing";
export const SITE_TITLE = "Spec Builds Racing | Kuwait Motor Town";
export const SITE_DESCRIPTION =
  "Drive the original Kuwait Motor Town Grand Prix circuit in your browser. Race Formula cars, run time trials and join friends in an independent simulator based on LibreCorsa.";
export const UPSTREAM_REPO_URL = "https://github.com/librecorsa/librecorsa";
export const REPO_URL = "https://github.com/Specialst2/spec-builds-racing";
/** Where a rights holder asks for an asset to be credited, corrected or removed */
export const TAKEDOWN_URL = `${REPO_URL}/issues/new?template=takedown-request.yml`;
/** Porting guides, app IDs and how the physics work (docs-site/, built from docs/) */
export const DOCS_URL = "https://docs.librecorsa.org";
/** The docs pages players look for most (docs-site/pages.mjs slugs), linked from the home page */
export const DOCS_FAQ_URL = `${DOCS_URL}/faq/`;
export const DOCS_CONTROLS_URL = `${DOCS_URL}/playing/controls/`;
/** Private vulnerability reports (SECURITY.md, /.well-known/security.txt) */
export const SECURITY_REPORT_URL = `${REPO_URL}/blob/main/SECURITY.md#reporting`;
/**
 * A GitHub issue reporting a board lap (.github/ISSUE_TEMPLATE/lap-report.yml), titled "[Lap Issue] driver · circuit ·
 * car · time" with the lap's details filled in
 */
export function lapReportUrl(lap: { driver: string; circuit: string; car: string; lapTime: string; lapId: string }): string {
  const what = `${lap.circuit} · ${lap.car} · ${lap.lapTime}`;
  const q = new URLSearchParams({
    template: "lap-report.yml",
    title: `[Lap Issue] ${lap.driver} · ${what}`,
    driver: lap.driver,
    lap: what,
    "lap-id": lap.lapId,
  });
  return `${REPO_URL}/issues/new?${q.toString()}`;
}
