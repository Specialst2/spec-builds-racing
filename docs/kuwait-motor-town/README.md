# Kuwait Motor Town Grand Prix circuit

Kuwait Motor Town is Spec Builds Racing’s first original circuit. The simulator is an independent fork of [LibreCorsa](https://librecorsa.org) by Alp Yalay and contributors. Select **Kuwait Motor Town → Grand Prix circuit** or open the circuit directly.

![In-engine view of the main grandstand, garages, control building and grid](../../public/tracks/kuwait_motor_town/hero-1600.webp)

## Drive locally

From the repository root, run the following command. The development server binds to the loopback interface on Windows and macOS.

```shell
npm run dev -- --hostname 127.0.0.1 --port 3100
```

[Open Kuwait Motor Town](http://127.0.0.1:3100/play?track=kuwait_motor_town)

Dependencies are installed in this checkout. A fresh checkout needs Node.js and `npm ci`. **Drive** opens practice. **Race** opens the race setup. **Time Trials** at this circuit starts a flying lap in the LC26 with a fixed baseline setup. The simulator records local human laps and excludes autopilot laps from competitive results. **Conditions** selects the time, weather and grip. **F8** selects trackside TV and **T** opens the replay. **Multiplayer → More ways to connect → Connect local tab** hosts a private race with another tab.

## Circuit and references

The original anticlockwise lap opened in 2018. Tilke specifies 5,609 m and 20 corners. The 2022 timekeeper lists 5,608 m for that event. The 2023 GP Carousel event map shows a shorter configuration. The selected 2020 mapped loop follows the original northern complex and the four successive right-hand apexes at turns 12–15. [Tilke portfolio, p. 26](https://tilke.de/wp-content/uploads/2024/12/2024-Portfolio.pdf#page=26) · [2022 timekeeping](https://resultscdn.getraceresults.com/2022/24H%20Series/1st%20Hankook%2012H%20KUWAIT%202022/24H%20SERIES%20powered%20by%20Hankook%20-%20Qualifying%203%20-%20Laps%20and%20Sectortimes.pdf) · [2023 organizer map](https://www.24hseries.com/gfx/circuits/Circuit%20layouts/KMT_MAIN_CIRCUIT_LAYOUTS_GP_CAROUSEL_2023_with_turns.pdf) · [original mapped loop](https://www.openstreetmap.org/way/807928916)

| Feature | Evidence and implementation |
| --- | --- |
| Plan geometry | The 142-node OSM way supplies the footprint. Coordinates were projected into local metres, interpolated with a periodic cubic and supported on long tangents. Uniform scale of 0.9988262 takes the 5,615.59 m spline to a nominal 5,609 m. Summing straight chords between the 1,122 runtime samples gives 5,608.41 m. |
| Turns 1–2 | CREVENTIC reports a 1,075 m straight. The model measures 1,126 m between the two mapped apexes and approximately 1,026 m on the near-straight portion at curvature below 0.0004 per metre. The published measurement endpoints are unknown. |
| Road profile | The estimated width is 12 m around most of the lap and 15 m on the grid. Smoothed one-arc-second SRTM gives a 38.52–55.57 m altitude range and a peak longitudinal grade of about 4.8%. Drainage crossfall and up to 3.5% corner banking are design estimates. SRTM predates circuit grading. |
| Pits and timing | The OSM pit ways place the entry before turn 20 and merge beyond turn 1. Total simulated approach, lane and merge measure 1,408 m. A 426 m controlled section serves 32 stalls at an assumed 60 km/h. Split gates at 1,550 and 3,444 m are inferred from unchanged sections of the organizer diagram. Twenty staggered starting slots share the game's start/finish reference. The real start and timing lines are separate. |
| Architecture | Mapped footprints fix the position and axis of the approximately 238 × 36 m grandstand/pit building and adjacent race control. As-built photographs informed the yellow, orange and red terraces, track-facing gallery, cantilevered canopy, folded fascia, 32 garage portals and night lighting. Heights, structural spacing, furniture, signs and 6,936 rendered seat shells are approximations. |
| Surroundings | Mapped service roads, drag strip, drift venue, paddock hardstanding, karting and dirt-course alignments sit around the GP loop. Infield landscaping, palms, national-colour beds, original Arabic lettering, wedge-pattern runoff and a planted bank opposite the pits follow visual references. Ancillary facilities are scenery. |
| Light and weather | The sun uses 28.929° N, 48.141° E and geographic north along scene −Z. Dawn, golden hour and dusk use local solar elevations. The engine uses a fixed +12° solar declination and its own weather model. Seventy-one floodlights, their light pools and the wet road use the upstream renderer. |

CREVENTIC’s photographs show the placement of the pit lane, the diagonal canopy, fan-shaped paint, verge and landscaped headlands, including the Arabic planting alongside the long straight. They also establish the garage count, controlled lane length and four-apex sequence. The general manager describes the paddock and neighboring facilities. Tilke’s 2019 photograph provided the as-built seating and roof reference. Only public preview frames of the organizer-linked night onboard were available for the driver-height lighting check. The designer’s conceptual tower was omitted. [Race organizer and photographs](https://www.24hseries.com/news/2022-hankook-12h-kuwait-announcement) · [Venue manager interview](https://www.24hseries.com/news/interview-kuwait-motor-town-mohammed-al-abdalrazzaq-hankook-12h-kuwait) · [Tilke 2019, p. 22](https://tilke.de/wp-content/uploads/2019/05/1904-TILKE-Portfolio-Mail.pdf#page=22) · [Organizer-linked onboard](https://www.24hseries.com/news/2022-hankook-12h-kuwait-willi-motorsport-ebimotors)

The venue and designer provide additional project context. The direct TFD project page was unavailable during research. The project portfolio was used for cross-reference. [KMT Grand Prix venue](https://www.kmt.kw/experience/grand-prix/) · [TFD project](https://tfd-me.com/projects/kuwait-motor-town) · [TFD portfolio](https://tfd-me.com/wp-content/uploads/2024/12/2024_TFD-Portfolio-compressed.pdf)

## Runtime and asset pipeline

The base is LibreCorsa commit `e2430c333ce34eb9ebe765a93811765e779df6e6`. Next.js and React own the static site, selection menus and HUD. Three.js draws the scene with WebGL2. The driving session supplies inputs to fixed 2 ms physics steps, normally in a worker. The tyre and suspension model probes tagged triangle surfaces. The lap sampler supplies timing, the AI line, replays, starting grid and network positions. The optional server and launcher are separate from the local game. [Upstream architecture guide](../ARCHITECTURE.md) · [Base revision](https://github.com/librecorsa/librecorsa/commit/e2430c333ce34eb9ebe765a93811765e779df6e6)

The Kuwait generator follows the upstream conventions for tagged roads, walls, kerbs, scenery instances, track JSON and verification. The AC importer reads KN5, track configuration and fast-lane files. Import would require a circuit model with rights covering this use. An existing conversion was found without a verified redistribution grant. Building from the licensed map and geographic heights keeps road, markings, camera stations and wheel-contact meshes in a single coordinate frame. Python writes glTF directly. Browser execution needs neither Python nor Blender. [AC importer](../../scripts/tracks/port_ac_track.py) · [Original circuit generator](../../scripts/tracks/kuwait-motor-town/)

The main model uses meshoptimizer compression, grouped materials, embedded WebP images and separate tag-preserving collision geometry. The compressor verified 15 physics or shape-critical meshes bit for bit. The seat scenery uses GPU instances, distance culling and the engine's quality-based density. Colored terraces preserve the grandstand silhouette at distance. The floodlight installation uses instanced masts and the venue light map. Paint, kerbs and pit surfaces share the race geometry. Sixteen TV camera ranges cover the lap, including replay. Formula and GT racing lines were optimized independently and driven again after serialization. The wet AI speed reserve was calibrated with multi-car rain runs. It changes the AI's planned pace as water builds. The dry plan and physical tyre grip use the existing simulation.

## Rebuild or verify

The shipped runtime files are ready to load. Rebuilding the geometry needs Python 3.14, NumPy, SciPy and Pillow. The versions used here were NumPy 2.4.3, SciPy 1.18.1 and Pillow 13.0.0. The checked-in source subset includes the geographic coordinates and elevation grid.

```shell
python3 -m venv .local/kmt-venv
.local/kmt-venv/bin/python -m pip install numpy==2.4.3 scipy==1.18.1 Pillow==13.0.0
.local/kmt-venv/bin/python scripts/tracks/kuwait-motor-town/build.py --keep-lines
npm run venue-heroes -- kuwait_motor_town
npm run verify -- kuwait-motor-town
npm run race:headless -- --track kuwait_motor_town --car lc26 --cars 6 --laps 3 --skill 90 --no-learn
```

On Windows the virtual environment executable is `.local\kmt-venv\Scripts\python.exe`. After road-geometry changes, run the builder with `--lines` to regenerate and test both racing lines. `--keep-lines` preserves the checked lines during scenery edits. The original source extractor accepts an OSM API map XML file and the N28E048 SRTM HGT gzip file. [OSM map area](https://www.openstreetmap.org/#map=15/28.929/48.141) · [SRTM tile](https://s3.amazonaws.com/elevation-tiles-prod/skadi/N28/N28E048.hgt.gz)

## Asset permissions

| Material | Source and terms |
| --- | --- |
| Code | LibreCorsa source is AGPL-3.0-or-later. Prior MIT contributions retain their notice. Builder and integration source follow the repository code licence. [Code licence](../../LICENSE) · [Upstream notices](../../CREDITS.md) |
| Geographic features | © OpenStreetMap contributors, ODbL 1.0. The attributed source subset and its extracted coordinates are included alongside the scene. [Source data](../../public/tracks/kuwait_motor_town/site.json) · [OSM attribution and terms](https://www.openstreetmap.org/copyright) |
| Terrain | NASA/USGS SRTM, public domain, distributed through Mapzen/Tilezen on AWS. [Tilezen attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) · [Terrain data sources](https://github.com/tilezen/joerd/blob/master/docs/data-sources.md) |
| Ground scans | CC0 Asphalt Track and Asphalt Pit Lane by Dimitrios Savva, and Gravel Floor 02 by Dimitrios Savva and Jenelle van Heerden. The builder uses the [resized and toned copies](../../scripts/tracks/surfaces/) from [LibreCorsa](https://librecorsa.org). [CC0 terms](https://creativecommons.org/publicdomain/zero/1.0/) · [Asphalt](https://polyhaven.com/a/asphalt_track) · [Pit paving](https://polyhaven.com/a/asphalt_pit_lane) · [Aggregate](https://polyhaven.com/a/gravel_floor_02) |
| Sign lettering | The original sign atlas rasterizes Pillow’s embedded Aileron Regular by Sora Sagano. Dot Colon permits use and redistribution. [Foundry terms](https://dotcolon.net/fonts/aileron/) |
| KMT scene and visual references | Spec Builds authored the buildings, furniture, lettering, surrounding meshes, markings and procedural textures. Their public release licence remains for Spec Builds to decide. Designer illustrations, organizer photographs, commercial game geometry, onboard frames and existing AC mod assets are excluded from the shipped files. [Circuit notice](../../public/tracks/kuwait_motor_town/NOTICE.txt) · [Existing third-party mod listing](https://www.patreon.com/nukedrop/posts/kuwait-motor-feb-76076160) |
| Existing simulator assets | The bundled LC26 body by Qvist Designs, LC25 body by shunqi and steering wheel by DeX are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tyre art, sound and hosted assets have separate grants, including non-commercial and author-specific terms. The screenshots show the existing LC26 by Qvist Designs with the upstream vehicle materials. Upstream trademark terms apply to any future branded release. [Asset-by-asset credits](../../CREDITS.md) · [Trademark terms](../../TRADEMARK.md) |

[Driving screenshots, measurements and test results](validation.md)
