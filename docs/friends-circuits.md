# Circuit permissions for the friends edition

The official machine-readable catalogue listed 39 layouts across 24 venues on 30 November 2026. Las Vegas and Jeddah are marked unlisted and remain reachable by direct ID upstream. This inventory includes them. Kuwait Motor Town is an additional Spec Builds circuit. [Official circuit index](https://librecorsa.org/tracks/index.json) · [Upstream credits](https://github.com/librecorsa/librecorsa/blob/main/CREDITS.md)

## Local assets

| Circuit and layout | Length | Corners | Grid slots | Sectors | Replay cameras |
|---|---:|---:|---:|---:|---:|
| RISE Motordrome · Short layout | 5.340 km | 14 | 20 | 3 | 11 |
| RISE Motordrome · Grand Prix layout | 5.895 km | 17 | 20 | 3 | 12 |
| Kuwait Motor Town · Grand Prix circuit | 5.609 km | 20 | 20 | 3 | 16 |

Both RISE layouts share one venue model, foliage, and venue photograph rendered by the upstream simulator. Their own track data retain centerline samples, road limits, pit boxes, grid transforms, checkpoints, sectors, and replay positions. The fork now includes the upstream mobile texture conversion on the same origin. Its embedded source SHA-256 matches the bundled desktop mesh. Desktop SHA-256 `afdb3df31ce06556395d7863c6fac27b97681f8c49de2ad1136fc1c3145a7ec5`. Mobile SHA-256 `de092d00b299c3946ed1337a9617631e5c31799ba2f0551ef2b689f16f752563`.

RISE Motordrome by Alp Yalay (LibreCorsa) permits noncommercial sharing and adaptation under CC BY-NC-SA 4.0. Its tree models retain their individual CC BY 4.0 credits and its Poly Haven surface scans are CC0. See the [asset licence](../public/tracks/rwanda_official/LICENSE.md) and [foliage credits](../public/tracks/rwanda_official/scenery/credits.json). Kuwait uses independently generated venue geometry and credited OpenStreetMap geographic data. See the [Kuwait asset notice](../public/tracks/kuwait_motor_town/NOTICE.txt).

## Spec Builds reconstructions

The independent editions cover Barbagallo Long and Short, Chang GP, Grobnik Full, Istanbul Park GP, Jeddah Corniche GP, Okayama GP, Oschersleben GP, Sachsenring GP, Red Bull Ring GP, Big Willow at Willow Springs and two Watkins Glen layouts. Both Watkins Glen layouts run through the Inner Loop. The Grand Prix course also includes the Boot.

Each layout includes its own preview, physical road and barrier geometry, track limits, grid, pit lane, three sectors, replay cameras and vehicle-class racing lines. Route coordinates and site footprints are from OpenStreetMap contributors under ODbL 1.0. Terrain is a smoothed regional elevation grid. Width, kerbs, bank, buildings without mapped heights, sectors and pit joins are estimated. Each track directory contains the derived editable geographic database and terrain attribution in site.json and NOTICE.txt. [Source data and reconstruction tools](../scripts/spec-builds/circuits)

### Driving and Chromebook verification

At 90% of the driving guide, the headless simulator completed 40 full laps across the ten circuits. Each circuit was driven by the LC26, the other Formula physics model, the AMG GT3 and one of the five new GT cars. All 40 completed without a spin or exceeding the verifier’s one-metre track-edge allowance. The checks load the same compressed collision geometry used by the browser. At Sachsenring the collision openings beside the pits were matched to the visible gaps to keep a barrier off a neighbouring section of track.

Ten Chrome driving sessions using the Chromebook preset loaded the respective circuit, fetched the compact car body and recorded acceleration. In a two-client private race at Chang, the drivers selected the Newcastle Fury and Morley R900. Each client loaded the other car’s body. The high-detail client loaded the full models and the Chromebook client fetched the compact models.

| 30-second scenario | Average FPS | 95th percentile frame time | Median draw calls | 95th percentile GPU time |
| --- | ---: | ---: | ---: | ---: |
| Chang solo · Boxer 96 LS-RSR | 30.0 | 33.4 ms | 48 | 4.0 ms |
| Jeddah AI race · Vortex GT | 30.0 | 33.4 ms | 309 | 5.7 ms |

The benchmarks used Chrome 158 on the development Mac, a 1280 × 720 viewport, 0.75 render scale, the Chromebook preset, a 30 FPS cap and Chrome DevTools 4× CPU throttling. The Mac GPU rendered both runs. Physical ChromeOS hardware and school-network download times remain unmeasured. The ten complete circuit models range from about 0.71 to 1.59 MB, before HTTP compression. Each selected layout and car loads on demand.

### December additions

Barbagallo Short (1.774 km), Watkins Glen Short (3.935 km) and Big Willow (3.944 km) use a tiled 256-pixel asphalt photograph and baked terrain colours. The three circuit meshes range from 0.60 to 1.06 MB. The Chromebook versions of the Sector P4, Boxer MTS and Taipan LTS-R total 0.85 MB, compared with 8.57 MB for their full-detail bodies.

Both Formula models, the AMG GT3 and each new GT completed a lap on every new layout at 90% guide pace. All 18 laps finished without a spin or crossing the verifier’s one-metre track-edge allowance. A further 50 laps across the ten earlier reconstructions passed with both Formula models, the AMG GT3, the Sector P4 and the Boxer MTS.

| 30-second drive | Preset | Average FPS | 95th percentile frame time | 95th percentile GPU time |
| --- | --- | ---: | ---: | ---: |
| Sector P4 at Barbagallo Short, solo | Chromebook | 30.0 | 33.4 ms | 5.3 ms |
| Boxer MTS at Watkins Glen Short, AI race | Chromebook | 30.0 | 33.4 ms | 6.8 ms |
| Taipan LTS-R at Big Willow, AI race | Chromebook | 30.0 | 33.4 ms | 7.3 ms |
| Taipan LTS-R at Big Willow, AI race | High | 30.0 | 33.4 ms | 22.5 ms |

Chrome 158 rendered these runs on an Apple M5 with a ChromeOS platform hint, 4× CPU throttling, a 1920 × 1200 viewport, adaptive quality and a 30 FPS cap. The Chromebook preset started at 1152 × 720 with sharpening. Every run reached driving speed without a page error or WebGL context loss. GPU times measure rendering work on the Mac. Battery draw and sustained frame rate on the Lenovo 500e Yoga Chromebook Gen 4 still require an on-device test.

## Other official entries

The following 36 layouts credit permission to LibreCorsa. The releases and upstream credits reviewed do not document redistribution rights for Spec Builds. Dunsfold carries a conversion credit only. Those 37 original asset packages are excluded. This edition offers independent reconstructions of several layouts listed below.

| Venue | Official layouts | Credited creator and release | Upstream evidence |
|---|---|---|---|
| Chang International Circuit | Grand Prix layout (`chang`) | [Mitja Bonca](https://www.overtake.gg/downloads/chang-international-circuit.20997/) | Used with permission |
| Okayama International Circuit | Grand Prix layout (`okayama`), Piper course (`okayama_piper`), Formula Drift layout (`okayama_drift`) | [Mitja Bonca](https://www.overtake.gg/downloads/okayama-international-circuit.15846/) | Used with permission |
| Red Bull Ring | Grand Prix layout (`spielberg`), South course (`spielberg_south`), Inner skill course (`spielberg_inner`) | [Mitja Bonca](https://www.overtake.gg/downloads/spielberg.6437/) | Used with permission |
| Circuit de Monaco | Grand Prix layout (`monaco`) | [Mitja Bonca](https://www.overtake.gg/downloads/monaco.3340/) | Used with permission |
| Dunsfold Aerodrome | Full lap (`dunsfold`) | [ACU](https://assettocorsa.club/) | AC conversion v1.01, 2015 |
| Istanbul Park | Grand Prix layout (`istanbul_park`) | [Enver Bozkaya (SRTR)](http://www.simracerstr.net/forum/viewtopic.php?t=903) | Used with permission |
| Motorsport Arena Oschersleben | Grand Prix layout (`oschersleben`) | [Mitja Bonca](https://www.overtake.gg/downloads/oschersleben.4549/) | Used with permission |
| Automotodrom Grobnik | Full circuit (`grobnik`) | [Mitja Bonca](https://www.overtake.gg/downloads/automotodrom-grobnik.4835/) | Used with permission |
| Barbagallo Raceway | Long circuit (`barbagallo`) | [dazzyb2k3](https://www.overtake.gg/downloads/barbagallo-raceway.4407/) | Used with permission |
| Virginia International Raceway | Full course (`vir`), North course (`vir_north`), South course (`vir_south`), Grand East course (`vir_grand_east`), Grand West course (`vir_grand_west`), Patriot course (`vir_patriot`), Patriot course reversed (`vir_patriot_reverse`) | [dazzyb2k3](https://www.overtake.gg/downloads/virginia-international-raceway.11892/) | Used with permission |
| Circuit de la Sarthe 1982 | Full circuit (`le_mans_82`) | [gunnar333](https://www.overtake.gg/downloads/le-mans-1982.52192/) | Used with permission |
| Sachsenring | Grand Prix layout (`sachsenring`), Short course (`sachsenring_short`) | [gunnar333](https://www.overtake.gg/downloads/sachsenring-2022.41511/) | Used with permission |
| Norisring | Street circuit (`norisring`) | [gunnar333](https://www.overtake.gg/downloads/norisring-2009.27646/) | Used with permission |
| Borgloh | Osnabrück hill climb (`borgloh`) | [gunnar333](https://www.overtake.gg/downloads/borgloh-2024.18393/) | Used with permission |
| Goodwood | Festival of Speed hill climb (`goodwood`) | [gunnar333](https://www.overtake.gg/downloads/goodwood-festival-of-speed-2017.26839/) | Used with permission |
| Bridgehampton Race Circuit | Full circuit (`bridgehampton`) | [LilSki](https://www.overtake.gg/downloads/bridgehampton-race-circuit.6604/) | Used with permission |
| SpeedVegas | Full circuit (`speedvegas`) | [Gogol](https://www.overtake.gg/downloads/speedvegas-2025.86996/) | Used with permission |
| Riverside International Raceway | Long course (`riverside`), Short course (`riverside_short`), NASCAR course (`riverside_nascar`) | [LilSki](https://www.overtake.gg/downloads/riverside-international-raceway.9492/) | Used with permission |
| Watkins Glen International | Grand Prix course (`watkins_glen`), Short course (`watkins_glen_short`) | [LilSki](https://www.overtake.gg/downloads/watkins-glen-international.20204/) | Used with permission |
| Willow Springs International Raceway | Big Willow (`willow_springs`) | [Nukedrop](https://www.overtake.gg/downloads/willow-springs-big-willow.32338/) | Used with permission |
| Qiddiya Speed Park | Grand Prix layout (`qiddiya`) | [Maxim555 (circuit) & Zhenix (scenery)](https://www.overtake.gg/members/maxim555king.1524527/) | Used with permission |
| Las Vegas Strip Circuit | Grand Prix layout (`las_vegas`) | [Nukedrop](https://www.patreon.com/cw/nukedrop/) | Used with permission |
| Jeddah Corniche Circuit | Grand Prix layout (`jeddah`) | [Nukedrop](https://www.patreon.com/cw/nukedrop/) | Used with permission |
