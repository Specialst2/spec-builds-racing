# Spec Builds Racing

[Drive Kuwait Motor Town](https://corsa.uptimelabs.dev)

Spec Builds Racing is an independent browser racing simulator based on [LibreCorsa](https://librecorsa.org) by Alp Yalay and contributors. The garage offers twelve cars across fourteen circuit layouts, including Kuwait Motor Town and thirteen independently reconstructed layouts. Use a keyboard, gamepad or supported steering wheel.

![Main grandstand and pit lane at Kuwait Motor Town](public/tracks/kuwait_motor_town/hero-960.webp)

## Run locally

```sh
npm ci
npm run dev -- --hostname 127.0.0.1 --port 3100
```

[Drive locally](http://127.0.0.1:3100/play?track=kuwait_motor_town) · [Circuit construction, sources and permissions](docs/kuwait-motor-town/README.md) · [Driving gallery and performance](docs/kuwait-motor-town/validation.md)

## Local friends edition

Build once with `npm run build:friends`, then run `npm run friends`. Open [the local simulator](http://127.0.0.1:8791/play). This serves the game, original source and room signalling from this Mac. The garage and multiplayer room both open the livery studio. See the [friends edition guide](docs/friends/README.md) and [circuit permission inventory](docs/friends-circuits.md).

## Wheels and force feedback

The simulator accepts supported wheels and the Windows DirectInput bridge. See the [controls guide](docs/CONTROLS.md) and [bridge commands](docs/TELEMETRY.md).

## Web release

From a clean checkout, build the browser edition with `npm run build:spec`. It writes the public files to `build/spec-builds`. The source link in that build identifies its exact Git revision. The first visit opens Kuwait Motor Town. Returning drivers can resume their last circuit.

A maintainer with Cloudflare Workers access to `uptimelabs.dev` can run `npm run deploy:spec` to build and publish the site. The release configuration binds only `corsa.uptimelabs.dev`. It serves race sessions, time trials, replay and the livery studio. A SQLite-backed Durable Object connects members of each private room. Drivers can share an invite link, protect it with a password and race over WebRTC. Personal lap times and setups are stored in the browser. See the [graphics settings and performance measurements](docs/kmt-performance/README.md).

The Formula cars use LibreCorsa’s synthesized V6. The GT3 and LC-LMDH each have eight liveries and their own Spec Builds V8 sound bank. The LC-LMDH also models the sound of its hybrid motor. [Car roster and asset permissions](docs/car-roster.md)

## Licensing and credits

Spec Builds Racing is strictly non-commercial. The game has no advertising, paid features, fundraising or sponsorships. This policy leaves the AGPL-3.0-or-later code licence, earlier MIT notices and individual asset licences intact.

The [Mercedes-AMG GT3 Evo by Vecarz, toddeppe and VTX](public/cars/amg-gt3-evo/model/NOTICE.txt), its adaptations, and Cxjovich’s rain-tyre data are [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The Formula models and [LC-LMDH](public/cars/lc-lmdh/model/NOTICE.txt) are CC BY 4.0. Speed Dreams conversions retain the Free Art License and their component-specific terms. The Kuwait geographic data is ODbL, its NASA/USGS terrain is public domain, and its Poly Haven surface scans are CC0. Original Spec Builds artwork retains its separate notice. The credits page links to the public source, model creators and licence texts.

[Code licence](LICENSE) · [Authors and asset permissions](CREDITS.md) · [Kuwait asset notice](public/tracks/kuwait_motor_town/NOTICE.txt) · [HUD notices](THIRD_PARTY_NOTICES.md) · [Runtime notices](THIRD_PARTY_RUNTIME.txt) · [Upstream trademark policy](TRADEMARK.md) · [Upstream guide and credits](UPSTREAM-README.md)

Upstream contributors include [dardalo-si](https://github.com/dardalo-si) for the tyre gas law ([#17](https://github.com/librecorsa/librecorsa/pull/17)), [Ravi Giri](https://github.com/Ravigiri2022) for the verification runner ([#130](https://github.com/librecorsa/librecorsa/pull/130)) and [adamikoo](https://github.com/adamikoo) for HUD, control and rendering work ([#162](https://github.com/librecorsa/librecorsa/pull/162), [#182](https://github.com/librecorsa/librecorsa/pull/182), [#192](https://github.com/librecorsa/librecorsa/pull/192)).
