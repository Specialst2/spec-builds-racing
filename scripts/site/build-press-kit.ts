/** Rebuild the fork’s press kit with its circuit attribution included. */
import { execFileSync } from "node:child_process";
import { mkdtempSync, renameSync, rmSync } from "node:fs";
import { join } from "node:path";
import { PRESS_ASSETS, PRESS_KIT_ZIP } from "../../src/lib/press";

const root = join(process.cwd(), "public");
const stage = mkdtempSync(join(root, "press", ".staging-"));
try {
  const archive = join(stage, "press.zip");
  execFileSync("zip", ["-X", "-q", archive, ...PRESS_ASSETS], { cwd: root });
  renameSync(archive, join(root, PRESS_KIT_ZIP));
} finally {
  rmSync(stage, { recursive: true, force: true });
}
