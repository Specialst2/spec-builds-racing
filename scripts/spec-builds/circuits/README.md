# Rebuilding the Spec Builds circuit editions

Each JSON file in `data/` contains a closed racing route, its main pit way, mapped building and land-cover outlines, local roads, geographic origin and a cropped elevation grid. These are the inputs to the original scenes and the preview maps. The accompanying runtime `site.json` files publish the same editable databases under ODbL. See each circuit’s NOTICE.txt for terrain providers.

Install the packages in `scripts/tracks/requirements.txt` in a Python 3.14 environment and install the repository’s Node dependencies. Run these commands from the repository root.

```sh
python scripts/spec-builds/circuits/build.py .local/circuit-scenes
for scene in .local/circuit-scenes/sb_*.glb; do
  id=$(basename "$scene" .glb)
  python -P scripts/tracks/build_blender_track.py "$id" --glb "$scene" --no-register --light-lines
done
python scripts/spec-builds/circuits/register.py
```

The first stage builds road ribbons, kerbs, barriers, pits, scenery, start-line geometry and static previews. The shared LibreCorsa converter produces the colliders, starting grid, timing gates and replay cameras, compresses the model and runs its F1 and GT3 line optimisers. Registration copies the editable map and its notice, sets the venue’s solar coordinates and updates the circuit picker.

Widths, kerb placement, pit connections and grid and sector positions are approximate. Elevation is smoothed regional terrain. The render uses grouped meshes, compact ground geometry and factory colours. Tree locations are sampled within mapped woodland, with additional approximate scrub around Barbagallo. Built-up sites use mapped footprints with estimated rooflines and facade detail. No venue imagery or proprietary track mesh is required to regenerate these circuits.

For a newer geographic input, inspect and reselect the closed OSM way chain and pit way in `extract.py`. It reads the named OSM XML extracts and corresponding gzipped Skadi HGT tiles from the specified input directory. Keep attribution, map versions, route closure and driving direction with the updated data.

To repeat the original 40-lap release check, run the following command after registration.

```sh
node --import tsx scripts/tracks/verify-tracks.ts sb_barbagallo,sb_chang,sb_grobnik,sb_istanbul_park,sb_jeddah,sb_okayama,sb_oschersleben,sb_sachsenring,sb_spielberg,sb_watkins_glen 0.9 --factory-cars
```

To check the three December layouts with both Formula models, the AMG GT3 and all three new GTs, run the following command.

```sh
node --import tsx scripts/tracks/verify-tracks.ts sb_barbagallo_short,sb_watkins_glen_short,sb_willow_springs 0.9 --factory-cars=sb-sector-p4,sb-boxer-ts,sb-taipan-ltsr
```

The 256-pixel Asphalt Track colour scan by Dimitrios Savva is bundled in each new circuit. Terrain colour variation is baked into the mesh. Both use the existing road and terrain draws. [Scan source and CC0 terms](https://polyhaven.com/a/asphalt_track)
