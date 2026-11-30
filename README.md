# Spec Builds Racing

[Drive Kuwait Motor Town](https://corsa.uptimelabs.dev)

Spec Builds Racing is an independent browser racing simulator based on LibreCorsa. Drive the original Kuwait Motor Town Grand Prix circuit and both RISE Motordrome layouts in the LC26, LC25, Mercedes-AMG GT3 Evo or LC-LMDH. Use a keyboard, gamepad or supported steering wheel.

![Main grandstand and pit lane at Kuwait Motor Town](public/tracks/kuwait_motor_town/hero-960.webp)

## Run locally

```sh
npm ci
npm run dev -- --hostname 127.0.0.1 --port 3100
```

[Drive locally](http://127.0.0.1:3100/play?track=kuwait_motor_town) · [Circuit construction, sources and permissions](docs/kuwait-motor-town/README.md) · [Driving gallery and performance](docs/kuwait-motor-town/validation.md)

## Web release

From a clean checkout, build the browser edition with `npm run build:spec`. It writes the public files to `build/spec-builds`. The source link in that build identifies its exact Git revision. The first visit opens Kuwait Motor Town. Returning drivers can resume their last circuit.

A maintainer with Cloudflare Workers access to `uptimelabs.dev` can run `npm run deploy:spec` to build and publish the site. The release configuration binds only `corsa.uptimelabs.dev`. It serves race sessions, time trials, replay and peer-to-peer multiplayer. Lap times and setups are stored in the browser. Central accounts, global lap boards and scheduled online races require a separately configured backend.

The Formula cars use LibreCorsa’s synthesized V6. The GT3 and LC-LMDH each have eight liveries and their own Spec Builds V8 sound bank. The LC-LMDH also models the sound of its hybrid motor. [Car roster and asset permissions](docs/car-roster.md)

## Licensing and credits

The simulator code is AGPL-3.0-or-later. Earlier MIT notices and individual asset licences are preserved. RISE is CC BY-NC-SA 4.0. The Kuwait geographic data is ODbL, its NASA/USGS terrain is public domain, and its Poly Haven surface scans are CC0. Original Spec Builds artwork retains its separate notice. The credits page links to the public source, model creators and licence texts.

[Code licence](LICENSE) · [Authors and asset permissions](CREDITS.md) · [Kuwait asset notice](public/tracks/kuwait_motor_town/NOTICE.txt) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Upstream trademark policy](TRADEMARK.md) · [Original LibreCorsa README](UPSTREAM-README.md)
