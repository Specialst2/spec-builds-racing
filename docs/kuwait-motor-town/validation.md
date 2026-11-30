# Kuwait GP driving report

Local tests on 30 November 2026 used an Apple M5 MacBook with 24 GiB unified memory, macOS 27.2.1 and Node.js 26.13.0. The browser tests loaded the production static export over loopback. External requests were blocked. The eight screenshots below are captures of the running simulator.

## Driving gallery

| Capture | What to look for |
| --- | --- |
| <a href="screenshots/01-pit-straight.png"><img src="screenshots/01-pit-straight.png" width="280" alt="Pit straight from the LC26" /></a><br>Pit straight from the LC26 | At 191 km/h the LC26 approaches the green start lights, with the garage fronts and overhanging grandstand on the right. |
| <a href="screenshots/02-north-complex.png"><img src="screenshots/02-north-complex.png" width="280" alt="Northern complex" /></a><br>Northern complex | Turn 2 braking, a raised kerb, stepped guardrail and catch fence, with the first split recorded. |
| <a href="screenshots/03-four-apex.png"><img src="screenshots/03-four-apex.png" width="280" alt="Four-apex sequence" /></a><br>Four-apex sequence | A live broadcast camera follows the car through turn 12. Its last position fix before the exposure was 3,529 m into the lap. |
| <a href="screenshots/04-replay.png"><img src="screenshots/04-replay.png" width="280" alt="Replay" /></a><br>Replay | The recorded lap viewed through a trackside camera with seek, speed and pause controls visible. |
| <a href="screenshots/05-sunset.png"><img src="screenshots/05-sunset.png" width="280" alt="Sunset on the pit straight" /></a><br>Sunset on the pit straight | Low sun and the track-facing grandstand at the venue's dusk preset. |
| <a href="screenshots/06-floodlit-rain.png"><img src="screenshots/06-floodlit-rain.png" width="280" alt="Floodlit wet session" /></a><br>Floodlit wet session | Pit straight under floodlights, with the night and light-rain conditions active. |
| <a href="screenshots/07-private-grid.png"><img src="screenshots/07-private-grid.png" width="280" alt="Two-driver private grid" /></a><br>Two-driver private grid | The guest's cockpit before lights out in the two-tab race. |
| <a href="screenshots/08-race.png"><img src="screenshots/08-race.png" width="280" alt="Six-car race" /></a><br>Six-car race | The normal race session with five AI opponents and a live classification. |

The organizer’s aerial shows the canopy over the garages, the lane parallel to the pit straight, triangular paint fans beyond the opposite edge and narrow planted ground beside them. After the first drive, the model gained shutter detailing and glazing, folded roof ends, a raised planted verge, finer catch fencing and improved TV camera positions. A final check from the track corrected the orientation of the garage numbering and building signs. The pit entry and exit have speed boards and painted control lines. The hills and service areas remain more generalized than the road. [2022 venue photographs](https://www.24hseries.com/news/2022-hankook-12h-kuwait-announcement)

## Driving and physics

| Exercise | Result |
| --- | --- |
| Model-to-physics agreement | The sampled horizontal loop measured 5,608.41 m. The game’s triangle query returned asphalt at all 3,366 probes across the road. Maximum surface-to-height-table discrepancy was 2.0 mm. All 1,043 checks on marked kerbs and 790 runoff probes returned their expected surfaces. This measures internal consistency only. |
| Timing and limits | All 20 turns, three sector intervals, 20 grid positions, 32 boxes and 16 contiguous camera intervals passed the circuit verifier. A full Chromium time-trial lap crossed the timing line at 245 km/h. Separate browser runs triggered a deleted lap after leaving the track. |
| Dry race | All six LC26 cars completed three laps. The winner finished in 4:47.108 and the fastest lap was 1:34.658. The result sheet recorded car-to-car contact and one spin. All six stayed on course and clear of the walls. |
| Wet races | Three LC26s finished two laps in light rain and three finished in heavy rain. Three LC25s finished three light-rain laps. These retests recorded zero departures, spins and wall hits. The original high-pace three-car light-rain run had three retirements. The calibrated wet AI reserve is 0.22 at full wetness. |
| GT physics | Three GT3 physics cars completed a two-lap dry race. Fastest lap was 1:52.783, with zero wall hits, spins or excursions. |
| Independent guide-following driver | At the stock 0.9 pace setting, both Formula physics implementations and GT3 finished without a spin. The final times were 109.66, 110.10 and 135.47 seconds. The turn 11 target moved 0.65 m out from the inside kerb after the first validation. The separate optimizer read-back at grips 0.95 and 1.00 also returned zero off-track frames and wall hits for both classes. |
| Pit operation | Five LC26 drivers each stopped once over four laps. The test also restored a session during a stop and rewound a car leaving it. Measured lane times were 62–65 seconds. The controlled section is 426 m. Traversal time includes the mapped approaches, box visit and long merge. |
| Replay and weather | Instant replay displayed the recorded car under the trackside camera timeline. Afternoon, dusk, floodlit night and light rain were exercised through the session menu. Both live time and surface wetness changed. |
| Local multiplayer | Two independent tabs joined the private BroadcastChannel lobby, synchronized the same two-slot grid and entered a five-lap race. Both peers received both moving cars. Their transmitted speeds reached 280 and 278 km/h under keyboard throttle. |
| Browser engines | Chromium 158 ran a full lap, replay, a six-car field and both local multiplayer clients. Playwright WebKit 27.2 loaded the same circuit, entered its time trial and produced a moving car and live HUD at 1280 × 720. No page exceptions were observed during either single-browser drive. |
| Existing content | Both RISE layout suites passed, 58 checks for GP and 55 for Short. Race control passed 233 checks, including corner cuts and kerb hops. Race sessions, start lights, replay/flashback, surface behavior, physical sky, weather and netcode suites passed. TypeScript, the static export and the offline manifest also built. |

### Performance

The Chrome runs used ANGLE Metal, a 60 Hz test display cadence and worker physics. High used 100% resolution. The reported p50 and p95 measure intervals between drawn frames. The CPU work column measures work on the main thread. It excludes worker time and GPU time.

| Production drive | Measured result |
| --- | --- |
| LC26 time trial, High, 1440 × 900 | After the opening window, 59–60 fps across nine 10-second windows. Frame p50 was 16.7 ms and p95 was 16.7–16.8 ms. Two windows included individual 100 ms and 167 ms stalls during the capture session. |
| Six cars, High, 1440 × 900 | 60 fps across four warmed 10-second windows. Frame p50 was 16.7 ms and p95 was 16.7–16.8 ms. Main-thread work p95 was 3.0–3.3 ms. The initial window, including race setup, averaged 53 fps and peaked at 250 ms. |
| Six cars, Low, 1280 × 720 viewport | 75% render scale produced a 960 × 540 drawing buffer. Four warmed windows each averaged 60 fps, with a frame p95 of 16.7–16.8 ms. |
| Floodlit light rain, High, 1440 × 900 | Four settled 10-second driving windows averaged 60 fps, with 16.7 ms frame p95 and 2.5–2.7 ms main-thread work p95. The conditions transition included a 533 ms frame. |

The original validation build’s main GLB is 2,798,208 bytes and holds 264,566 triangles including collision, decals and scenery. Fourteen embedded WebP textures share materials across the venue. The 215,404-byte grandstand file supplies 16 instanced seat groups. Both files together are 2.87 MiB. A later performance pass retained the 6,936 seat centres and colours in four batches and reduced the grandstand to 172,096 bytes. [Performance measurements](../kmt-performance/README.md)

The 1,122-sample track description is about 487 KiB. Browser startup also loads the vehicle and the simulator's shared assets. [Recorded performance windows](performance.txt)

## Limits of validation

Windows GPU drivers and an Internet or cross-machine WebRTC race still need hardware testing. The private two-tab test covers same-browser transport. The hosted GT3 artwork is outside this checkout. The headless GT3 drive uses the shipped vehicle physics. All lap times are simulation results. The reference data supports the original plan and broad relief. Surveyed road edges, pavement roughness, drainage, banking, kerb profiles, precise timing lines and as-built building elevations remain unavailable.

[Reconstruction method, launch instructions and asset permissions](README.md)
