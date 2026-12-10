import { execFileSync } from "node:child_process";
import { cp, mkdir, readFile, readdir, rm, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../../", import.meta.url));
process.chdir(root);
const revision = execFileSync("git", ["rev-parse", "HEAD"], { encoding: "utf8" }).trim();
const source = `https://github.com/Specialst2/spec-builds-racing/tree/${revision}`;
const localFriends = process.argv.includes("--friends");
const stage = join(root, "build", localFriends ? "friends" : "spec-builds");
const run = (script, args, env = process.env) =>
  execFileSync(process.execPath, [script, ...args], { env, stdio: "inherit" });

run("node_modules/next/dist/bin/next", ["build"], {
  ...process.env,
  NEXT_TELEMETRY_DISABLED: "1",
  NEXT_PUBLIC_SPEC_BUILDS_RELEASE: "1",
  NEXT_PUBLIC_SITE_URL: localFriends ? "http://127.0.0.1:8791" : "https://corsa.uptimelabs.dev",
  NEXT_PUBLIC_HOSTED_CONTENT: "0",
  NEXT_PUBLIC_SPEC_BUILDS_FRIENDS: "1",
  NEXT_PUBLIC_ONLINE_API: "/api",
  NEXT_PUBLIC_BASE_PATH: "",
  NEXT_PUBLIC_BUILD: revision,
});

await rm(stage, { force: true, recursive: true });
await mkdir(stage, { recursive: true });
async function copy(from, to) {
  const dest = join(stage, to);
  await mkdir(dirname(dest), { recursive: true });
  await cp(from, dest, { recursive: true });
}

// Only the browser game and assets with redistribution terms for this edition go to the host.
const files = [
  "_next/static", ".well-known/security.txt", "_headers", "index.html", "index.txt", "play", "play.html", "play.txt", "build.json",
  "manifest.webmanifest", "sw.js", "favicon.ico", "opengraph-image.jpg", "twitter-image.jpg",
  // Rebuild the edition variants below from the packaged originals. A dev folder can still contain older models.
  ...(await readdir("out/spec-builds")).filter((name) => name !== "compact").map((name) => "spec-builds/" + name),
  "sky", "basis", "ai", "audio", "cars/f12026/model", "cars/lc25",
  "lc26/thumb.webp", "lc26/thumbs",
  ...["amg-gt3-evo", "lc-lmdh"].flatMap((folder) =>
    ["model", "thumb.webp", "thumbs"].map((asset) => `cars/${folder}/${asset}`)),
  ...(await readdir("out")).filter((name) => name.startsWith("__next.") && name.endsWith(".txt")),
];
const expansion = JSON.parse(await readFile("src/lib/spec-builds/expansion.json", "utf8"));
const circuits = ["kuwait_motor_town", "the_spec_circuit", "rwanda_official", "rwanda_official_short", ...expansion.tracks];
for (const file of [...files, ...circuits.map((id) => "tracks/" + id)]) await copy(join("out", file), file);
run("scripts/cars/compress-car-glb.mjs", [join(stage,"cars/f12026/model/f12026.glb")]);
run("scripts/spec-builds/compact-models.mjs", [stage]);
const index = JSON.parse(await readFile("public/tracks/index.json", "utf8")).filter((track) => circuits.includes(track.id));
if (index.length !== circuits.length) throw new Error("The public circuit catalogue is incomplete.");
await writeFile(join(stage, "tracks/index.json"), JSON.stringify(index) + "\n");
for (const file of ["LICENSE", "CREDITS.md", "THIRD_PARTY_NOTICES.md", "TRADEMARK.md"])
  await copy(file, "notices/" + file.replace(/\.md$/, "") + ".txt");
await copy("docs/friends-circuits.md","notices/CIRCUITS.txt");
await copy("docs/car-roster.md", "notices/CAR_ROSTER.txt");
for (const file of await readdir("src/app/fonts"))
  if (/ofl|license/i.test(file)) await copy(join("src/app/fonts", file), "notices/fonts/" + file);

function page(title, contents) {
  return `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${title} | Spec Builds Racing</title><link rel="icon" href="/spec-builds/mark.svg"><style>html{color-scheme:dark;background:#10151d;color:#eee9df;font:17px/1.6 system-ui,sans-serif}body{max-width:46rem;margin:0 auto;padding:clamp(1.4rem,5vw,4rem)}header{display:flex;align-items:center;gap:.7rem;font-weight:700}header img{width:2rem}h1,h2{line-height:1.15}h1{margin:3rem 0 1.3rem}h2{margin-top:2rem;font-size:1.25rem}a{color:#f4b67f;text-underline-offset:.2em}footer{margin-top:3rem}</style><header><img alt="" src="/spec-builds/mark.svg">Spec Builds Racing</header><main>${contents}</main><footer><a href="/play">Drive the simulator</a> · <a href="/credits">Credits</a> · <a href="/privacy">Privacy</a></footer></html>\n`;
}
for (const [name, title] of [["credits", "Credits and source"], ["privacy", "Privacy"]]) {
  const content = localFriends && name === "privacy"
    ? "<h1>Privacy</h1><p>Settings, names and saved liveries live in your browser. Joining a room shares your identity, car and equipped livery, including its artwork, with the other drivers. They exchange driving data over WebRTC.</p><p>The local room service pairs drivers, stores the room’s password verifier and manages membership. It runs on the computer serving this build. Internet connections may contact STUN servers for network discovery or a TURN relay you configure.</p>"
    : await readFile(`scripts/site/spec-builds/${name}.html`, "utf8");
  await writeFile(join(stage, name + ".html"), page(title, content));
}
await writeFile(join(stage, "404.html"), page("Page not found", "<h1>Page not found</h1>"));
if (localFriends) {
  // Source for this working copy, including local edits. Base assets and the additional RISE conversion are linked separately.
  const archive = "notices/friends-source.tar.gz";
  const sourcePaths = [
    "src", "scripts", "cloudflare", "docs/friends", "docs/friends-circuits.md", "docs/car-roster.md",
    ".gitignore", "next.config.ts", "tsconfig.json", "package.json", "package-lock.json", "postcss.config.mjs",
    "public/sw.js", "public/tracks/kuwait_motor_town/scenery/grandstand.glb", "public/tracks/the_spec_circuit",
    "docs/kmt-performance", "docs/the-spec-circuit",
    "wrangler.friends-local.jsonc", "README.md", "LICENSE", "CREDITS.md", "THIRD_PARTY_NOTICES.md", "TRADEMARK.md",
    // This HTTP receipt contains the hash of the finished archive.
    ":(exclude)docs/friends/evidence/local-http.json",
  ];
  const sourceFiles = execFileSync("git", ["ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", ...sourcePaths]);
  // macOS otherwise adds AppleDouble sidecars to a source archive intended for every platform.
  const tarOptions = process.platform === "darwin" ? ["--no-mac-metadata"] : [];
  execFileSync("tar", [...tarOptions, "-czf", join(stage, archive), "--null", "-T", "-"], { input: sourceFiles });
  const instructions = `<h1>Source for this build</h1><p>Check out the <a href="${source}">base revision and original assets</a>. Extract the <a href="/${archive}">friends edition source archive</a> over that checkout. It includes the local changes, build scripts, package manifests, user guide and verification evidence.</p><p>Save the <a href="/tracks/rwanda_official/rwanda_official.ktx2.de092d00.glb">RISE mobile model</a> in <code>public/tracks/rwanda_official/</code>. Run <code>npm ci</code>, <code>npm run build:friends</code> and <code>npm run friends</code> from the project root.</p><p><a href="/notices/CIRCUITS.txt">Circuit permissions</a></p>`;
  await writeFile(join(stage, "source.html"), page("Source for this build", instructions));
} else {
  await writeFile(join(stage, "_redirects"), `/source ${source} 302\n`);
}
await writeFile(join(stage, "robots.txt"), "User-agent: *\nAllow: /\n");
run("scripts/site/build-offline-manifest.mjs", [stage]);
