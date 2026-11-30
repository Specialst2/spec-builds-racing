import { execFileSync } from "node:child_process";
import { cp, mkdir, readFile, readdir, rm, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../../", import.meta.url));
process.chdir(root);
const revision = execFileSync("git", ["rev-parse", "HEAD"], { encoding: "utf8" }).trim();
const source = `https://github.com/Specialst2/spec-builds-racing/tree/${revision}`;
const stage = join(root, "build", "spec-builds");
const run = (script, args, env = process.env) =>
  execFileSync(process.execPath, [script, ...args], { env, stdio: "inherit" });

run("node_modules/next/dist/bin/next", ["build"], {
  ...process.env,
  NEXT_TELEMETRY_DISABLED: "1",
  NEXT_PUBLIC_SPEC_BUILDS_RELEASE: "1",
  NEXT_PUBLIC_SITE_URL: "https://corsa.uptimelabs.dev",
  NEXT_PUBLIC_HOSTED_CONTENT: "0",
  NEXT_PUBLIC_ONLINE_API: "",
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
  "_next/static", "_headers", "index.html", "index.txt", "play", "play.html", "play.txt", "build.json",
  "manifest.webmanifest", "sw.js", "favicon.ico", "opengraph-image.jpg", "twitter-image.jpg",
  "spec-builds", "sky", "basis", "ai", "audio", "cars/f12026/model", "cars/lc25",
  "lc26/thumb.webp", "lc26/thumbs",
  ...["amg-gt3-evo", "lc-lmdh"].flatMap((folder) =>
    ["model", "thumb.webp", "thumbs"].map((asset) => `cars/${folder}/${asset}`)),
  ...(await readdir("out")).filter((name) => name.startsWith("__next.") && name.endsWith(".txt")),
];
const circuits = ["kuwait_motor_town", "rwanda_official", "rwanda_official_short"];
for (const file of [...files, ...circuits.map((id) => "tracks/" + id)]) await copy(join("out", file), file);
const index = JSON.parse(await readFile("public/tracks/index.json", "utf8")).filter((track) => circuits.includes(track.id));
if (index.length !== circuits.length) throw new Error("The public circuit catalogue is incomplete.");
await writeFile(join(stage, "tracks/index.json"), JSON.stringify(index) + "\n");
for (const file of ["LICENSE", "CREDITS.md", "THIRD_PARTY_NOTICES.md", "TRADEMARK.md"])
  await copy(file, "notices/" + file.replace(/\.md$/, "") + ".txt");
await copy("docs/car-roster.md", "notices/CAR_ROSTER.txt");
for (const file of await readdir("src/app/fonts"))
  if (/ofl|license/i.test(file)) await copy(join("src/app/fonts", file), "notices/fonts/" + file);

function page(title, contents) {
  return `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${title} | Spec Builds Racing</title><link rel="icon" href="/spec-builds/mark.svg"><style>html{color-scheme:dark;background:#10151d;color:#eee9df;font:17px/1.6 system-ui,sans-serif}body{max-width:46rem;margin:0 auto;padding:clamp(1.4rem,5vw,4rem)}header{display:flex;align-items:center;gap:.7rem;font-weight:700}header img{width:2rem}h1,h2{line-height:1.15}h1{margin:3rem 0 1.3rem}h2{margin-top:2rem;font-size:1.25rem}a{color:#f4b67f;text-underline-offset:.2em}footer{margin-top:3rem}</style><header><img alt="" src="/spec-builds/mark.svg">Spec Builds Racing</header><main>${contents}</main><footer><a href="/play">Drive the simulator</a> · <a href="/credits">Credits</a> · <a href="/privacy">Privacy</a></footer></html>\n`;
}
for (const [name, title] of [["credits", "Credits and source"], ["privacy", "Privacy"]]) {
  const content = await readFile(`scripts/site/spec-builds/${name}.html`, "utf8");
  await writeFile(join(stage, name + ".html"), page(title, content));
}
await writeFile(join(stage, "404.html"), page("Page not found", "<h1>Page not found</h1>"));
await writeFile(join(stage, "_redirects"), `/source ${source} 302\n`);
await writeFile(join(stage, "robots.txt"), "User-agent: *\nAllow: /\n");
run("scripts/site/build-offline-manifest.mjs", [stage]);
