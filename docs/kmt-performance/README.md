# Spec Builds performance on Kuwait and RISE

30 November 2026 · Local friends edition · Three.js r187

## Driving measurements

The M5 MacBook Pro had 24 GB of physical memory and ran macOS 27.2.1, native ARM64 Node 26.13 and Chrome 158.0.8127.88. The two reference builds were an untouched upstream checkout at `e2430c3` and an archived copy of the customized friends edition before this work at working-tree base `fa33fe4`. Kuwait exists only in the fork. RISE and the LC26 provide the common comparison against stock LibreCorsa. [Per-run measurements and build identifiers](results.json)

| Circuit and build | Profile and drawing buffer | Average / 1% low FPS | Median draws | Sampled GPU p50 | Cold / warm ready | Sampled peak JS heap |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Kuwait, fork before | High, 1440 × 900 | 60.0 / 59.5 | 559 | 11.58 ms | 951 / 691 ms | 149 MiB |
| Kuwait, fork after | High, 1440 × 900 | 60.0 / 59.5 | 551 | 11.88 ms | 1002 / 677 ms | 146 MiB |
| Kuwait, fork before | Low, 1280 × 720, cap 30 | 30.0 / 29.9 | 328 | 7.20 ms | 951 / 680 ms | 139 MiB |
| Kuwait, fork after | Low, 1280 × 720, cap 30 | 30.0 / 29.9 | 328 | 7.46 ms | 883 / 607 ms | 140 MiB |
| Kuwait, fork after | Chromebook, 1280 × 720, cap 30 | 30.0 / 29.9 | 289 | 6.35 ms | 1220 / 958 ms | 139 MiB |
| RISE, stock upstream | Low, 1280 × 720, cap 30 | 30.0 / 29.9 | 199 | 5.98 ms | 1229 / 919 ms | 269 MiB |
| RISE, optimized fork | Low, 1280 × 720, cap 30 | 30.0 / 29.9 | 199 | 6.42 ms | 1168 / 923 ms | 240 MiB |
| RISE, optimized fork | Chromebook, 1280 × 720, cap 30 | 30.0 / 29.9 | 186 | 6.23 ms | 1491 / 1266 ms | 239 MiB |

**Kuwait.** Each 31-second driving sample used six LC26-class cars, the same circuit and starting sequence. The final 720p comparison brought median draws down 11.9% and sampled median GPU time down 14.9% when switching from current Low to Chromebook. It added 337 ms to cold ready and 351 ms to warm ready. The gentle loading path schedules smaller batches. A repeat on the subsequent build measured 329 → 287 draws, 6.35 → 5.55 ms of GPU time, and 932 → 1276 ms cold ready. Warm ready went from 607 to 1031 ms. Across both pairs, the Chromebook profile cut sampled GPU work by 12.5–14.9% and added about a third of a second to cold startup. High delivered the same FPS and its GPU sample was slightly slower in the matched pair. A follow-up High drive measured 60.0 / 59.5 FPS, 534 median draws and a 10.36 ms GPU median. Repeat High runs varied, including one 43.7 FPS baseline run. A universal High-preset speedup would need stronger evidence. Renderer-main task duty measured 24.1% before and 23.6% after on High. On the optimized build, Low measured 18.0% and Chromebook 17.0%. High ended with 875 live WebGL buffer handles versus 919 before. Handle counts do not measure their byte sizes.

**RISE.** The solo LC26 reached 281 km/h in each configuration. Same-origin encoded resource bodies totalled 29.34 MB in stock Low, 24.64 MB in fork Low and 20.83 MB in the compact profile. The pre-existing friends-edition compression of the LC26 accounts for much of the stock-to-fork difference at identical Low settings. The current compact tier accounts for the additional 3.81 MB. The RISE samples were taken after the compact assets landed and before the final Kuwait seat asset was packaged. A peak JS heap observation covers the page's JS heap only. GPU time on RISE was similar and stock Low had the lowest median.

**Sustained Kuwait race.** A separate 180-second run used Chromebook at 1280 × 720, automatic scaling on, native GPU-blocklist behaviour and no live overlay. It averaged 29.97 FPS, with a 27.12 FPS 1% low, a 33.4 ms p95 interval and three intervals over 50 ms. The car reached 316 km/h. The governor held its initial resolution for all recorded rows. The highest one-second heap sample was 143 MiB and the ending sample was 116 MiB.

**Ten-minute Kuwait solo drive.** With Chromebook settings and automatic scaling on, the M5 rendered 17,992 measured intervals at 29.99 FPS. The 1% low was 28.48 FPS, the p95 interval was 33.4 ms, and one interval exceeded 50 ms. The car reached 316 km/h. The page reported zero context losses and zero uncaught errors. The governor stayed at 1280 × 720 throughout. Page heap peaked at 132.7 MiB and ended at 110.7 MiB. The first and last minute samples had medians of 113.6 and 110.5 MiB. Other functional checks and CPU tests ran during part of this endurance run. It supports the memory and stability assessment. The short dedicated runs provide the rendering comparisons.

**Physics and networking.** Every full contact record in the five-point test produced the same SHA-256 before and after, across 5,610 tyre footprints on road, kerb and runoff. Median time for 67,320 five-point queries moved from 34.22 to 33.72 ms. The clearly repeatable gain is the removed index memory. Precomputed per-triangle bounds used an additional 1.04 MiB per collider for a small timing change, and a height-only shortcut had inconsistent timings. Both trials were removed. Six deterministic network scenarios, including 1% loss, 600 ms stalls and a low-rate sender, returned byte-identical metric files before and after. At 50 ms one-way delay the synthetic link averaged 92.8 bytes per packet and 60.0 packets/s per sender, or 5.57 kB/s of state payload. A periodic 600 ms stall still produced visible corrections in the fixture. [Contact and link results](results.json)

**Private race.** A High/60 host and a Chromebook/30 guest ran in separate Chrome contexts on this Mac. Both drove a full Kuwait lap through the normal private WebRTC room, finished in 203.54 s and 206.45 s, and returned to the same lobby. The fixture also checked admission, a forced peer connection loss and recovery before the start, livery exchange and host removal. During the guest's 233.97-second observation it sent 1,266,203 bytes of binary state and 21,561 bytes of text controls, including setup and lobby time. That is 5.41 kB/s of outgoing state averaged over the whole interval. Network protocol overhead and other drivers' traffic are outside the count.

**Garage and keyboard.** All four cars visibly repainted in both Chrome and WebKit. Six repeat LC26 preview cycles in Chrome left one live driving context after closing seven preview contexts. Post-GC page heap went from 34.3 to 35.7 MiB over the six samples. The finite run gives a useful baseline for retesting longer-term memory growth. Chrome and the installed WebKit engine both exercised keyboard driving and downloaded JSON. Chrome with simulated 4 GB ChromeOS hints selected Chromebook on first use at 1920 × 1200, drew at 1152 × 720, accelerated the AMG beyond 28 km/h using W, and exported session JSON. Blocking the compact models loaded both original assets successfully. Masking float render targets and timer queries reproduced incomplete framebuffer errors in the earlier build. After the repair, both Chromebook and manually selected High drove without those errors, all four low-capability garage previews displayed paint changes, and the GPU time field correctly showed an unavailable reading.

### Reading the numbers

Cold ready measures navigation through the game's ready prompt. Warm ready follows an immediate reload. The benchmark separately records the completion of model downloads when available. The 1% low is 1000 divided by the mean of the slowest 1% of rendered intervals. The GL harness counts actual draws across passes, including mirrors and shadows. It excludes animation callbacks that deliberately skip drawing. GPU values come from asynchronous disjoint timer queries on supported drivers. CDP main-thread duty is time spent running renderer-main tasks divided by elapsed time. It excludes simulation-worker, browser and GPU-process CPU. Network resource body size excludes headers. JS heap samples exclude VRAM, worker heaps and native allocations.

Chrome reported GPU timers and heap bytes on the M5. WebKit left those fields empty and supplied the available rendering and timing counters. The in-game overlay samples GPU work periodically, sums draws and triangles across passes, shows a rolling frame-time graph, main-thread and on-page physics time, resolution and the latest available peer latency and throughput. Its JSON export adds ten-second rows with simulation-worker busy time. Unique visible objects, total process memory, system CPU/GPU utilization, energy use and thermals are outside these measurements. Normal driving skips the diagnostic timer queries, graph and WebRTC statistics polling. The benchmark suspends its independent GPU query when the live overlay is selected. A 31-second 1080p Competitive race measured 60.0 / 59.5 FPS average / 1% low both with the live overlay and with the quiet recorder. Both had a 16.8 ms p95 interval. An earlier 16-second experiment using two GPU profilers simultaneously measured 34.1 FPS. It is preserved in the data as an instrumented trial.

## What changed

| Area | Change and scope |
| --- | --- |
| Drawing resolution | Seven profiles share the existing renderer. At 100% scale, Chromebook starts at 720 lines and 30 FPS, Battery Saver at 600 lines and 30 FPS, and ChromeOS Medium at 720 lines and 45 FPS. The renderer uses the chosen size and MSAA setting before creating its first post-processing targets. Ultra allows 2× device pixel ratio. |
| Scene rendering | Kuwait's 6,936 seat shells now use one instanced draw per spatial section, four batches in total. The previous model used 16. Every seat centre and linear RGB value matched. The largest difference across transformed vertices or normals was below 0.00000004. The file fell from 215,404 to 172,096 bytes. The pit building, canopy and four-colour risers stay visible. |
| Scenery and lighting | Only identified decorative Kuwait fixtures receive extra distance culling. The renderer checks their world-space bounds eight times a second with hysteresis. VR restores their full visibility. Reduced scenery uses one quarter of the full instance count and brings existing tile LOD transitions closer. Core track geometry, signs, timing signals, barriers and remote cars retain their existing visibility rules. |
| Effects | The economy profiles select the simpler sky, stagger shader warm-up and texture uploads, omit live reflection probes, MSAA, sun shadows and bloom, and retain tone mapping and weather cues. Reduced mirrors target 20 updates per second, independent of wheel and network updates. A separate particle budget controls smoke and spray. Capable hardware keeps the existing lighting and effects. |
| Cars and circuits | The edition builder generates small-texture GLBs for Kuwait, both RISE layouts through their shared model, and all four friends-edition cars. Geometry, UVs, skinning, animations and meshopt streams are reused byte-for-byte. The compact pipeline limits imagery to 256 pixels on its longest side, with exceptions for distance boards, Kuwait's wayfinding atlas and 512-pixel Speed Dreams paint textures. Full-size sources and the existing KTX2 path remain available. |
| Garage and cache | Reduced textures select a 512-square custom paint atlas and a 64-pixel preview environment. Full uses 1024 and 256 respectively. Local and remote cars use the same design data. A source model keeps one cached template variant and active rigs retain their own references. The existing service-worker asset cache admits compact models for repeat and offline visits. A Chrome session cached Kuwait and the AMG through a normal visit, went offline, reloaded the game and accelerated to 25.6 km/h. A failed compact load falls back to the normal file. |
| Simulation | Kuwait has 94,080 collision-grid cells and none requires further subdivision. Allocating the two subdivision tables only when needed saves exactly 470,400 bytes for each resident Kuwait collider representation. Dense RISE cells still subdivide. The 2 ms vehicle timestep, tyres, contacts, racing line, timing and simulation worker use the existing algorithms. |
| Multiplayer | Local tab state still uses structured clone. Binary poses are encoded when a writable recipient exists and host relay serialization is shared across eligible recipients. An unreliable channel with 2 KiB of queued pose data waits for a fresh pose. Reliable ready, start, result and paint messages use their original channel. Interpolation, identity checks, protocol version and simulation clocks remain compatible. |
| Frame pacing and diagnostics | Available caps are 30, 45, 60 and 120 FPS. Full follows the display. A deterministic display-clock test caught the 60-on-90 case dropping to 45 FPS. The corrected scheduler averages 60 in that case and 120 on 144, 165 and 240 Hz synthetic clocks. Triple-screen draw order is built when the view configuration changes. Opt-in diagnostics add live timing and JSON export. |

### Asset measurements

File sizes below are bytes from the built friends package. Source texels count embedded images, once per image. They quantify the texture workload before mipmaps, device compression and GPU allocation.

| Model | Full bytes | Compact bytes | Full texels | Compact texels |
| --- | ---: | ---: | ---: | ---: |
| Kuwait GP | 2,798,208 | 2,508,196 | 3,391,488 | 1,818,624 |
| RISE, shared by both layouts | 17,171,884 | 13,436,476 | 22,650,880 | 2,879,488 |
| LC26 | 2,039,876 | 1,961,800 | 266,240 | 69,632 |
| LC25 | 1,850,524 | 1,772,456 | 266,240 | 69,632 |
| AMG GT3 | 7,769,232 | 6,432,308 | 11,800,704 | 2,560,128 |
| LC-LMDH | 3,166,060 | 2,118,648 | 3,571,712 | 425,984 |
| **Total** | **34,795,784** | **28,229,884** | **41,947,264** | **7,823,488** |

These six alternatives add 28.23 MB to the local package. A driver requests the variants needed for the chosen circuit and cars. Build-time generation uses the existing Sharp dependency. The packager skips local development variants before rebuilding the six declared files from the staged full-size models. Source texel count falls 81.3% across this catalogue. Actual browser memory also includes geometry, framebuffers, audio, multiple processes and the circuit collider. RISE's high-resolution KTX2 variant is a separate option on compatible GPUs.

## Hardware and player settings

| Device | Starting settings | Verification |
| --- | --- | --- |
| Lenovo 500e Yoga Chromebook Gen 4, 4 GB | **Chromebook / Ultra Low**, 100% render resolution, Automatic quality on, 30 FPS. Try 60 in a separate run once a full grid holds 30. | Browser-native WebGL2. Lenovo lists Intel N100 or N200, four cores / four threads, Intel UHD shared graphics, soldered 4 or 8 GB LPDDR5 and a 1920 × 1200, 60 Hz panel. Physical device test pending. |
| M5 MacBook, 24 GB unified memory | **High**, 60 FPS for racing. Aim first for the verified 1440 × 900 drawing buffer. Around 67% render scale on a 1440 × 900 CSS viewport with High’s 1.5× DPR cap reaches that size. Check the overlay on other displays. **Battery Saver** at 30 is the unplugged starting point. | Native ARM64 toolchain. The measured Chrome context used ANGLE Metal. During the endurance run macOS reported AC power, Low Power Mode off and nominal thermal state at one spot check. Wattage, temperatures and fan speed were unmeasured. |
| Windows gaming PC | **Competitive**, 100%, 120 FPS with Windows and the display configured for at least 120 Hz. Try High or Ultra and Full with a fast dedicated GPU. | Same WebGL2 pipeline on NVIDIA, AMD and Intel. Actual refresh and graphics acceleration depend on the browser, display and driver. Physical Windows measurements pending. |

The 720-line budget follows the viewport aspect ratio. A full 16:10 display at that budget draws 1152 × 720. A 16:9 viewport draws 1280 × 720. The HTML controls and HUD keep their CSS resolution. On a smaller viewport the economy profile avoids upscaling. The browser controls VSync. Full follows the display, and the frame cap limits drawing only. The game uses WebGL2. When both float render-target extensions are unavailable, the composer, mirrors and windscreen scene copy use 8-bit colour. The sky and garage retain direct lighting, and the unsupported HDR environment bakes and live probes stay off. A device without working WebGL2 presents the existing recovery screen. WebGPU would require porting the custom shaders, shadows and post-processing passes. [Lenovo specifications](https://psref.lenovo.com/syspool/Sys/PDF/Lenovo_500e_Yoga_Chromebook_Gen_4/Lenovo_500e_Yoga_Chromebook_Gen_4_Spec.pdf) · [Apple M5 specifications](https://support.apple.com/en-us/125405) · [Three.js renderer](https://threejs.org/docs/pages/WebGLRenderer) · [Chrome graphics API availability](https://developer.chrome.com/docs/web-platform/webgpu/overview)

At 2880 × 1800, Ultra on the M5 averaged 54.2 FPS in a six-car Kuwait race, with a 28.3 FPS 1% low and a 33.3 ms p95 interval. It exceeded the frame budget often enough to miss the 60 FPS target. High at a lower drawing resolution is the measured racing recommendation. On the tested M5, Competitive at 1920 × 1080 with a 120 FPS cap delivered 60.0 FPS and a 59.5 FPS 1% low on the headless 60 Hz clock. The synthetic 120 Hz tests verify scheduler behaviour. Qualifying 120 FPS on a real display still requires a high-refresh driver and monitor.

**Settings → Display → Graphics** selects the profile. Advanced settings expose texture quality, anti-aliasing, shadows, reflections, scenery density and distance, particles, mirrors and post-processing. Render scale runs from 50% to 150%. The existing automatic governor reduces effects or resolution down to the chosen floor during sustained slow driving. On first use, ChromeOS with a small or unavailable memory hint or four hardware threads receives the Chromebook profile. A saved choice takes precedence. Texture variants and the low-power context take effect on the next load. Reload after switching profiles for benchmark comparisons.

## Running and reproducing the tests

For the 45 FPS Kuwait test on a Chromebook, select **Medium**, **100% render resolution** and **45 FPS**. Existing saves retain the selected frame rate. Choose **Full** to measure uncapped throughput. At this scale ChromeOS Medium limits the drawing buffer to 720 lines. It retains Medium scenery and sun shadows, halves the shadow-map dimensions, uses sky reflections, skips MSAA and refreshes the mirrors at 20 Hz. Advanced detail controls still take precedence. Start with a dry six-car race in cockpit view and turn Automatic quality off to measure the preset at a fixed resolution.

Before adding the 45 FPS cap, the same production build ran that race in Chrome on the M5 for 45 seconds per configuration at 1280 × 720. Standard Medium and ChromeOS Medium both averaged 60.0 FPS with a 59.5 FPS 1% low. The ChromeOS settings reduced median draw calls from 392 to 355 and 95th-percentile calls from 581 to 521. Sampled median GPU time went from 5.74 to 6.21 ms and the 95th percentile went from 11.95 to 11.29 ms. The physical Chromebook still needs a sustained driving measurement. The `--chromeos` benchmark flag exercises the platform-specific settings on the host GPU.

A 90-second repeat with a 1920 × 1200 viewport, 1.5 device pixel ratio and 4× DevTools CPU throttling held a 1152 × 720 drawing buffer. It averaged 60.0 FPS with a 58.5 FPS 1% low and zero intervals over 50 ms on the M5.

For unplugged driving, **Battery Saver** uses a 960 × 600 drawing buffer on a full 16:10 screen and a 30 FPS cap. **Chromebook / Ultra Low** keeps its 720-line budget at 30 FPS. **Medium** targets 45 FPS on ChromeOS. At 45 FPS on a 60 Hz display, most frames stay on screen for one refresh and some stay for two. The wheel angle follows the simulated car at each drawn frame. Menus and paused backdrops on these profiles refresh at 15 FPS.

Two 35-second six-car cockpit runs per profile compared the previous and revised local builds on the M5 at the same 1920 × 1200 viewport. Medium went from 60 to 45 FPS and from 24,154 to 17,776 WebGL draw calls per second. Battery Saver held 30 FPS while the number of canvas pixels uploaded fell from 80.7 million to 20.0 million. Its median sampled GPU time went from 5.74 to 3.81 ms, and renderer main-thread duty went from 13.0% to 14.1%. A separate 12-second Medium title-screen comparison went from 13,880 to 3,473 draw calls per second. These counters measure rendering work. Battery runtime on the Lenovo requires an unplugged test at matched brightness and power settings.

From the repository root, build and launch the local friends edition.

```sh
npm run build:friends
npm run friends
```

Open [the local Kuwait session](http://127.0.0.1:8791/play?track=kuwait_motor_town&car=lc26). For the development server, run `npm run assets:compact` to generate the optional texture variants and then `npm run dev`. The production build generates its own from the staged assets.

### Automated desktop procedure

Run the following commands in a second terminal with a local Chrome installation. The output directory must already exist. Use identical flags on both builds. Each invocation creates a fresh browser profile, starts the simulation through the normal menu, drives with autopilot, records rendered frames and reloads once for the warm start.

```sh
node scripts/spec-builds/benchmark.mjs http://127.0.0.1:8791 kuwait-high.json --preset=high --cap=60 --width=1440 --height=900
node scripts/spec-builds/benchmark.mjs http://127.0.0.1:8791 retina.json --preset=ultra --cap=60 --width=1440 --height=900 --dpr=2
node scripts/spec-builds/benchmark.mjs http://127.0.0.1:8791 kuwait-720.json --preset=chromebook --cap=30 --width=1280 --height=720
node scripts/spec-builds/benchmark.mjs http://127.0.0.1:8791 kuwait-medium.json --preset=medium --chromeos --cockpit --width=1280 --height=720 --seconds=45
node scripts/spec-builds/verify-cockpit-steering.mjs http://127.0.0.1:8791
node scripts/spec-builds/benchmark.mjs http://127.0.0.1:8791 rise.json --scenario=solo --track=rwanda_official --preset=low --cap=30 --width=1280 --height=720
node scripts/spec-builds/benchmark.mjs http://127.0.0.1:8791 sustain.json --preset=chromebook --adaptive --cap=30 --width=1280 --height=720 --seconds=1200
node scripts/spec-builds/verify-performance-ui.mjs http://127.0.0.1:8791 .local/first-launch
node scripts/spec-builds/verify-performance-ui.mjs http://127.0.0.1:8791 .local/fallback --fallback
node scripts/spec-builds/verify-performance-ui.mjs http://127.0.0.1:8791 .local/offline --offline
node scripts/spec-builds/verify-garage.mjs http://127.0.0.1:8791 .local/garage-check chrome --chromebook
node scripts/spec-builds/verify-friends.mjs http://127.0.0.1:8791 .local/room-check --cross-profile --finish
node --disable-warning=THREE_CJS_DEPRECATED --import tsx scripts/spec-builds/bench-contact.ts
node --disable-warning=THREE_CJS_DEPRECATED --import tsx scripts/online/bench-netcode.ts --quick --json network.json
npm run verify
npm run verify:laps
```

Select `--headed` to use a real display, `--dpr=2` for a high-density viewport, `--scale=0.8` for manual scaling, `--rolling` to start timing after the car first reaches 100 km/h, and `--overlay` to exercise live diagnostics. Adaptive quality is held off for fixed-condition comparisons unless `--adaptive` is passed. The matched historical headless tests used `--force-gpu` on the known accelerated M5. Leave that diagnostic flag off during hardware qualification. Record adapter, browser build, power mode, refresh setting, room population and viewport for every result. Alternate versions and compare three or more runs before accepting a small timing difference.

### Regression coverage

Both local production package modes and the TypeScript check passed. All 207 verification suites passed in 333 seconds. The separate driver-lap suite also passed. The full run included the audio importer using a Vorbis-enabled FFmpeg isolated under the local test directory. The installed system FFmpeg lacks that optional encoder. The test runner reports individual skips for optional hosted tracks and mods absent from the checkout. The browser drives, WebKit and Chrome garage checks and cross-profile room exercise the packaged content listed above. On this checkout, the following command reuses the exact offline importer environment. On another development machine, `uv` and an FFmpeg build listing `libvorbis` under `ffmpeg -encoders` enable the same sound-bank check.

```sh
env PATH="$PWD/.local/kmt-verify-audio/bin:$PWD/.local/friends-verify-tools/bin:$PATH" \
    UV_CACHE_DIR="$PWD/.local/friends-uv-cache" UV_OFFLINE=1 VERIFY_JOBS=5 npm run verify
```

### Chromebook and Windows acceptance drive

1. Open the prepared build from an approved private HTTPS origin in normal Chrome or Edge. A developer can make the host available over an existing private connection. Localhost on the developer Mac is reachable only on that Mac. Chromebook players need a browser and keyboard. The procedure requires no developer mode, administrative access or local toolchain.
2. Open `/play?track=kuwait_motor_town&car=lc26&perf=overlay`. Select the recommended profile, reload and confirm the reported drawing-buffer size. Record the actual GPU and whether the browser reports hardware acceleration. Keep power mode and browser zoom consistent.
3. Drive with W/S and A/D or the arrow keys. Test steering, braking, pit entry, distance boards and mirrors among a six-car field. Repeat on RISE, then open and close each of the four garage previews. Repeat the circuit switch in the same tab. Run the last race for at least 20 minutes.
4. On the private test server, join a password-protected room with a second driver using a different profile. Start together, interrupt and restore one connection, finish a lap and compare the classification on both devices. Include a guest on another real network for the subsequent WAN test.
5. Pause, open **Session**, and select **JSON** in the performance report. Retain cold and warm runs separately. For the 30/60/120 FPS targets, use steady driving 1% lows of at least 27/54/108 FPS as proposed acceptance thresholds. Also record any context loss, tab reload, missing input, telemetry gap or illegible track cue. Use the physical display for high-refresh testing.

## Upstream maintenance and next priorities

Keep the vendor revision, unchanged baseline artefact and tested edition together with each comparison. For working-tree builds, record the package’s offline-manifest fingerprint alongside the Git commit or archive the local friends source bundle. Several locally compiled variants can report the same base Git commit. On an integration branch, bring in the new upstream revision, then check the boundaries where it reads settings, constructs post-processing and shaders, loads GLBs, hydrates collider buffers and serializes or relays state. Rebuild the licensed-tiers package, verify compact geometry streams, run the contact digest and the dense-cell tests, then drive Kuwait and RISE with two graphics profiles. Recreate a baseline when upstream changes an asset or physics version. A changed digest after an intentional handling update merits a line-by-line physics review before adopting new reference values.

Most of Kuwait is visible over long, open sightlines. Existing frustum tests, spatial batches and distance thresholds preserve the view while reducing submissions. A depth pre-pass or per-object GPU occlusion query would add work even when most objects are visible. Measure that tradeoff on an Intel UHD before adopting either approach. The simulation already runs fixed 2 ms steps in its existing worker where eligible. Additional workers or lower simulation rates for distant opponents would introduce synchronization and determinism costs without a measured saving here.

The undivided-grid allocation, high-refresh pacing, lazy network encoding and opt-in performance export are candidates for upstream. Keep the seat model, private edition catalogue, rendered paint atlases and profile-specific asset map in the fork. See the original simulator's [architecture](../ARCHITECTURE.md) and [renderer troubleshooting](../PERFORMANCE.md).

| Priority | Next engineering decision |
| --- | --- |
| 1 | Qualify a physical 4 GB N100/N200 with the acceptance drive. Record Chrome Task Manager process memory and context losses alongside exported frame times. RISE still has a large mesh transfer and eager collision construction. |
| 2 | Run a 120/144 Hz Windows display on a representative discrete GPU and an integrated GPU. Measure cockpit mirrors at night and in rain, triple-screen views and an eight-car pack before raising any default. |
| 3 | Capture a 20–30 minute unplugged Mac session and a Chromebook session. Separate warm shader cost, actual energy use, thermal throttling and growth across circuit switches. |
| 4 | Profile RISE's mesh decode, normal generation, audio and main-thread scene attachment. Consider staged nonessential scenery and compact native GPU textures where the measured memory or startup benefit justifies another asset tier. |
| 5 | Repeat private races across real NATs and on congested Wi-Fi. Measure per-peer RTT, throughput, reconnect time and host fan-out before changing the established interpolation or send rate. |
