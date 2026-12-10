# The Spec Circuit

The Spec Circuit is a fictional Grand Prix venue in Beltein, Portugal. The playable layout follows the hand-drawn sketch through all ten numbered turns, going counterclockwise from the main straight into T1. The generated aerial guided the placement and character of the grounds. Road width, elevation, banking, pit connections and safety margins are engineered design estimates.

![The Spec Circuit plan with ten turns, sector boundaries and elevation profile](layout-preview.png)

## Drive locally

Run the following from the repository root, then select **The Spec Circuit → Grand Prix circuit** in the circuit browser. Practice can start on the grid or from a marked pit box. The pit-box start sets up an out-lap.

```sh
npm run dev -- --hostname 127.0.0.1 --port 3126
```

[Open The Spec Circuit](http://127.0.0.1:3126/play?track=the_spec_circuit)

Use **Drive from pits** for the assigned box or **Drive** for the grid. Use **Multiplayer → More ways to connect → Connect local tab** for a two-tab private race. To run the local private-room service, build with `npm run build:friends`, run `npm run friends`, and open the production build. Each client loads the same track package and minimap. [Local private-room build](http://127.0.0.1:8791/play?track=the_spec_circuit)

## Layout

| Measurement | Value |
| --- | ---: |
| Length in plan | 5,400 m |
| Length along profiled centreline | 5,404 m |
| Main straight | 845 m |
| Racing surface width | 12–15 m, widening to 16 m on the main straight |
| Elevation relief | 72 m |
| Steepest climb and descent | 8.5% up, 7.5% down |
| Maximum crossfall | 4% |
| Sector starts | 0 m, 1,910 m, 3,650 m |

The T4 return and the left tip of T5 needed short fillets within the drawn corridor so the full-width pavement could form a continuous ribbon. The tightest local radius is about 12 m. The bends inside the T4, T5 and T6 complexes retain their changes of direction. The start/finish and pit lane sit on the long straight. The garage lane has 28 authored boxes and a 60 km/h limit. The southern grandstand, race control and paddock overlook the main straight.

| Numbered corner | Lap station | Approximate plan radius |
| --- | ---: | ---: |
| T1 | 411 m | 31 m |
| T2 | 1,198 m | 55 m |
| T3 | 1,664 m | 175 m |
| T4 | 2,312 m | 21 m |
| T5 | 2,823 m | 16 m |
| T6 | 3,485 m | 32 m |
| T7 | 3,811 m | 29 m |
| T8 | 3,983 m | 44 m |
| T9 | 4,065 m | 56 m |
| T10 | 4,694 m | 295 m |

These radii use three plan points across a 40 m window centred on each marker. The generator also reports narrower local radii and individual bends inside the numbered complexes.

## Venue

The terraced paddock and garage apron follow the existing pit-box elevations. The track has red-and-white kerbs, asphalt and gravel runoff, tyre stacks, safety fencing and distance boards. Woodland, grass hills, service roads and two ponds fill the surrounding site. The start gantry uses the simulator’s live race lights.

![In-game view of the main straight, start gantry, grandstand and graded paddock](../../public/tracks/the_spec_circuit/hero-1600.webp)

## Rebuild and edit

Change the ordered pixel control points in `planSegments` to edit an individual corner. Move its `turnReferencePx` and `bendReferencePx` markers with it. The first point sets start/finish. The two straight reference endpoints wrap across that point in driving order. Width and height profiles use metre stations and repeat their initial values at 5,400 m. Review the pit joins and timing stations after plan edits. [Editable sketch trace](../../scripts/tracks/the-spec-circuit/layout.json)

The builder smooths the digitised plan, holds the main straight on its traced axis and scales the whole curve uniformly to 5,400 m. It samples the resulting spline in local metres with +X east, +Y up and +Z south. The same frames generate the road, kerbs, terrain seam, limits, sector gates, grid, pit poses, replay cameras and map. The track package is a meshopt-compressed GLB and LibreCorsa `track_data.json` served from `public/tracks/the_spec_circuit/`. [Blueprint](../../scripts/tracks/the-spec-circuit/build_blueprint.py) · [Asset builder](../../scripts/tracks/the-spec-circuit/build.py) · [Data exporter](../../scripts/tracks/the-spec-circuit/track_data.py)

Use Python 3.14 with the existing track requirements. The checkout’s Kuwait Motor Town environment already contains the needed packages. Run from the repository root. [Track requirements](../../scripts/tracks/requirements.txt)

```sh
mkdir -p .local/the-spec-circuit
.local/kmt-venv/bin/python -B scripts/tracks/the-spec-circuit/build_blueprint.py \
  --preview .local/the-spec-circuit/layout.svg \
  --samples .local/the-spec-circuit/blueprint-samples.json
.local/kmt-venv/bin/python -B scripts/tracks/the-spec-circuit/build.py
npm run venue-heroes -- the_spec_circuit
```

Use `--prototype` for the physical road, pits and terrain without the venue structures. Use `--keep-lines` for scenery-only changes to retain checked AI lines. A road geometry change requires regenerating and checking the lines against the new mesh. [Line optimiser](../../scripts/ai/optimize-lines.ts) · [Line verifier](../../scripts/ai/check-lines.ts)

```sh
node --import tsx scripts/ai/optimize-lines.ts --track the_spec_circuit --line f1 --strict --no-mintime --iters 0 --write
node --import tsx scripts/ai/optimize-lines.ts --track the_spec_circuit --line gt3 --strict --no-mintime --iters 0 --write
node --import tsx scripts/ai/check-lines.ts --track the_spec_circuit --cars lc26,f12026-car,amg-gt3,liana --ceiling 1 --write
npm run verify -- the-spec-circuit
npm run verify -- course-checkpoints
npm run verify -- pit-lanes --dir public/tracks the_spec_circuit
```

The simulator uses ordinary three-sector timing, with this circuit opting into forward checkpoint crossings. Leaving the track or missing a gate invalidates lap timing. The pit lane runs past the timing line before the merge, so a pit start retains its out-lap on the pit-lane crossing. [Checkpoint tracking](../../src/lib/sim/course-limits.ts) · [Pit stop logic](../../src/lib/sim/pit/pit-stop.ts)

## Driving verification

An assisted LC26 practice lap in Chrome covered every 100 m interval on the map and recorded 2:07.896 with zero track-limit warnings. The in-game reset returned the car to the grid. The pit-start action also moved the player from an actual garage box under throttle in both main-thread and worker driving. A separate GT3 physics run drove the pit exit and kept the out-lap active through start/finish.

Two tabs joined a local private race, started from a two-slot grid and displayed both moving cars and the circuit minimap. A second run used the production private-room service with isolated browser profiles on the same machine. It reconnected after a deliberate peer close and exchanged live car states over WebRTC after the green flag. In the headless race harness, all six GT3 cars completed two laps without a wall strike, off-track incident or spin. The LC26 also completed a six-car, two-lap race.

| Car | Clean flying lap on checked line | Barrier hits | Off-track frames |
| --- | ---: | ---: | ---: |
| LC26 | 1:53.675 | 0 | 0 |
| F1 2026 | 1:52.583 | 0 | 0 |
| AMG GT3 | 2:17.200 | 0 | 0 |
| Liana road car | 3:28.242 | 0 | 0 |

The line checks used a grip factor of 0.95. All four also passed at a grip factor of 1.0. The final compressed mesh passed 41,437 contact probes at 1 m intervals with all sampled surfaces correctly classified. The reusable verifier also checked 2,101 barrier positions, 776 pit-path positions, 20 grid slots and 28 boxes. Contact height differed from the track data by at most 0.53 mm on the racing surface and 0.06 mm in the pit lane. [Circuit verifier](../../scripts/verify/verify-the-spec-circuit.ts) · [Headless race harness](../../scripts/physics/race-headless.ts)

## Asset budget

The final model occupies 2,358,124 bytes. With track data, the circuit package transfers 2.83 MB before HTTP compression. The 4,601 trees use GPU instances across 16 batches. Distant hills render outside the drivable terrain bounds. An independent rebuild reproduced the compressed model byte for byte, and all 16 protected physics and kept-shape meshes retained their world-space triangle coordinates and winding through compression.

| Production solo run | Average FPS | 95th-percentile frame interval | Median draw calls | 95th-percentile GPU time |
| --- | ---: | ---: | ---: | ---: |
| The Spec Circuit · Chromebook preset | 30.0 | 33.4 ms | 103 | 9.83 ms |
| Kuwait Motor Town · Chromebook preset | 30.0 | 33.4 ms | 101 | 7.77 ms |
| The Spec Circuit · High preset | 60.0 | 16.8 ms | 283 | 21.32 ms |

These dry rolling LC26 runs used Chrome 158 on an Apple M5 at 1280 × 720. The Chromebook-preset runs used 75% render scale and a 30 FPS cap for 12 seconds. The High run used native scale and a 60 FPS cap for 10 seconds. All three logged zero frames over 50 ms, page errors or WebGL context losses. The measurements cover solo rendering on the Mac. [Browser benchmark](../../scripts/spec-builds/benchmark.mjs)

## Shared progress

| Work | Status |
| --- | --- |
| Sketch and geometry | Original traced and compared to the drawing. All ten numbered turns, the compound bends and the closing seam are present. The dense plan check found zero centreline or pavement-edge crossings. |
| Playable prototype | Circuit picker, minimap, grid, pit starts, track limits and ordered timing verified. |
| Environment | Completed scenery, graded the paddock, removed terrain overlaps and rendered the menu preview in-game. |
| Optimisation and QA | Formula, GT3 and road-car laps verified. Production export, local multiplayer and graphics benchmarks passed. |
