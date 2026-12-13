/** Check the installable wrappers and web assets together, including files the static export doesn't serve. */
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import manifest from "../../src/app/manifest";
import { SITE_NAME } from "../../src/lib/site";
import twa from "../../android/twa-manifest.json";

const read = (file: string) => readFileSync(file, "utf8");
const android = "android/app/src/main";
const appId = "dev.uptimelabs.specbuildsracing";
const site = "https://corsa.uptimelabs.dev";
assert.equal(twa.packageId, appId);
assert.equal(twa.name, SITE_NAME);
assert.equal(twa.launcherName, SITE_NAME);
assert.equal(twa.host, new URL(site).host);
assert.equal(twa.webManifestUrl, site + "/manifest.webmanifest");
assert.equal(read("android/manifest-checksum.txt").trim(), createHash("sha1").update(read("android/twa-manifest.json")).digest("hex"));

const gradle = read("android/app/build.gradle");
assert.ok(gradle.includes("applicationId: '" + appId + "'"));
assert.match(gradle, /namespace twaManifest\.applicationId/);
assert.match(gradle, /applicationId twaManifest\.applicationId/);
assert.ok(gradle.includes("hostName: '" + twa.host + "'"));
assert.ok(read(android + "/AndroidManifest.xml").includes('package="' + appId + '"'));
assert.ok(read("src/lib/store-mode.ts").includes("android-app://" + appId));
for (const name of ["Application", "DelegationService", "LauncherActivity"]) {
  const source = join(android, "java", ...appId.split("."), name + ".java");
  assert.ok(read(source).includes("package " + appId + ";"), source);
}
const shortcuts = read(android + "/res/xml/shortcuts.xml");
assert.equal(shortcuts.match(/<intent /g)?.length, twa.shortcuts.length);
for (const shortcut of twa.shortcuts) {
  assert.equal(new URL(shortcut.url).origin, site);
  assert.ok(shortcuts.includes("android:targetClass='" + appId + ".LauncherActivity'"));
  assert.ok(shortcuts.includes("android:data='" + shortcut.url + "'"));
}

// No site delegation is needed until this fork has a signing certificate.
for (const { target } of JSON.parse(read("public/.well-known/assetlinks.json"))) {
  if (target.namespace === "android_app") {
    assert.equal(target.package_name, appId);
    assert.ok(target.sha256_cert_fingerprints.length > 0);
  }
}
const embedded = JSON.parse(read(android + "/res/raw/web_app_manifest.json"));
if (!process.env.NEXT_PUBLIC_BASE_PATH) assert.deepEqual(embedded, manifest());
for (const icon of embedded.icons) {
  assert.ok(icon.src.startsWith("/spec-builds/") && existsSync("public" + icon.src), icon.src);
}
assert.deepEqual(readFileSync("android/store_icon.png"), readFileSync("public/spec-builds/icon-512.png"));
assert.ok(read("docs-site/scripts/sync-docs.mjs").includes("public/spec-builds/mark.svg"));
assert.ok(read("launcher/build.mjs").includes("SpecBuildsRacing.exe"));
assert.ok(read("launcher/mirror.go").includes('defaultSite = "' + site + '"'));
const oldAssets = join("public", "branding");
if (existsSync(oldAssets)) assert.equal(readdirSync(oldAssets, { recursive: true, withFileTypes: true }).filter((f) => f.isFile()).length, 0);
console.log("PASS  Android, desktop and documentation assets use the Spec Builds Racing identity.");
