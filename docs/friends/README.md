# Spec Builds friends edition

## Run the local game

The local build was tested with Node.js 26.13.0. Its bundled Wrangler requires Node.js 22.12 or later. In the repository root, run the following commands.

```sh
npm ci
npm run build:friends
npm run friends
```

Open [the simulator](http://127.0.0.1:8791/play). The build stages the game under `build/friends`. Subsequent launches only need `npm run friends`. The launcher runs a loopback-only local Workers runtime with static assets and a room-signalling Durable Object. It uses local storage for its room state. No cloud account is required for this mode. The [local credits](http://127.0.0.1:8791/credits) and [source download](http://127.0.0.1:8791/source) are served by the same installation.

## Race with friends

Open **Multiplayer**, enter an optional room password, then select **Host a room**. **Copy invite link** includes the room code. Share the password separately. A friend opens the link, enters the password if applicable and selects **Join**. The driver’s **Edit** action opens their saved profile. Under **Drivers**, each person can choose an eligible car, open the livery studio and set their ready state. The host can select the venue and layout, vehicle restrictions, weather, time of day, race distance and qualifying. **Drive open practice** takes an individual driver onto the room’s circuit while others prepare. Use the Multiplayer tab in the pause menu to return to the room controls.

The private race runs peer to peer. The host publishes settings, the grid, synchronized start and results. **Back to lobby** on the classification screen returns to the room. A temporary peer failure triggers a bounded reconnection attempt. The host can remove a driver. An intentional departure or removal ends reconnection. AI fields run in **Race AI**. The multiplayer room supports human opponents.

To invite friends online, create the room on the [hosted game](https://corsa.uptimelabs.dev/play) and send its invite link. The site's Worker handles `/api/config` and WebSocket connections at `/api/rooms/<code>`. Each room uses its own SQLite-backed Durable Object for membership and session settings. The drivers exchange their race data over WebRTC. Some network combinations need a TURN relay. The advanced connection panel accepts your own TURN settings.

An invite created on localhost points to the computer running that installation. Friends using a private local build can connect through an already-authorized SSH tunnel such as `ssh -N -L 8791:127.0.0.1:8791 user@host` and open the same localhost link.

## Create a livery

Open **Livery studio** from Garage, from the car browser or from a private lobby. Pick a template and three colours, add the team, driver and number, and drag the car to inspect the design. Left and right arrow keys rotate the focused preview. **Save and equip** applies the design to that car and puts it in the browser’s garage. Select a saved design to edit, export or delete it. **Use factory livery** restores the ordinary picker. Clearing browser storage removes saved designs. Export JSON files for backup or to move designs between computers.

Artwork accepts PNG, JPEG or WebP up to 4 MiB and 2048 pixels per side. The importer decodes, resizes and re-encodes the artwork to at most 384 pixels and 15 KiB. Imports validate the file signature, image dimensions, fields and car. An imported design receives its own identity. The garage holds 24 designs. Shared livery recipes and their embedded artwork travel on the reliable control channel when they change or a peer joins. The normal high-frequency pose packets retain their compact binary format. Participants receive a copy of the artwork. Use images you have permission to share.

## Circuits and verification

The [circuit inventory](../friends-circuits.md) lists Kuwait Motor Town and the independent Spec Builds reconstructions, with source and permission details.

The evidence files are extracts from the local tests on 30 November 2026. Recorded package sizes, hashes and timings refer to that build. The [browser lap at Kuwait Motor Town](evidence/browser-laps.json) covered all twelve route segments and crossed the timing line in the LC26. The displayed lap was **1:48.056**. A separate [two-lap physics race](evidence/headless-races.txt) used two AMG GT3s at Kuwait.

In a separate one-lap private race, Falcon’s LC26 finished in 3:23.622 and Oryx’s AMG in 3:26.512. Both participants returned independently to the original room. [Browser lap evidence](evidence/browser-laps.json) · [Private classification](evidence/private-classification.json)

```sh
npm run typecheck
VERIFY_JOBS=2 npm run verify
npm run verify:laps
node scripts/spec-builds/verify-circuit-laps.mjs http://127.0.0.1:8791 .local/friends-laps
node scripts/spec-builds/verify-friends.mjs http://127.0.0.1:8791 .local/friends-room
node scripts/spec-builds/verify-friends.mjs http://127.0.0.1:8791 .local/friends-classification --finish
node scripts/spec-builds/verify-friends.mjs http://127.0.0.1:8791 .local/friends-host-first --host-first
node scripts/spec-builds/verify-garage.mjs http://127.0.0.1:8791 .local/friends-garage chrome
```

The browser checks use installed Google Chrome. The garage check also accepts `webkit` with a compatible Playwright WebKit installation. In PowerShell, set `$env:VERIFY_JOBS = "2"` before running `npm run verify`.

These sessions ran on the M5. A physical Windows PC and a multi-household connection remain untested. New studio controls and room status messages are in English. Kuwait’s banking, widths and building dimensions retain the estimates recorded in the [reconstruction notes](../kuwait-motor-town/README.md).

The full private race test steers two independent gamepads through a complete Kuwait lap, waits for the official results and returns each driver to the same room. The host-first variant exercises the result book when the host returns before a guest crosses the line. [Performance audit and benchmark data](performance.md)

The original verification run took 698.9 seconds with two workers. The [timing extract](evidence/verification.json) retains 205 passing suites. Both production builds and TypeScript passed. The Assetto Corsa importer fixtures also passed with an isolated Python 3.14 environment. Checks requiring unshipped hosted models or a creator’s original mod directory skipped those files. The invitation test followed the copied link and recovered the same race after interrupting WebRTC on track. [Invite and reconnection evidence](evidence/private-room.json) · [Host-first results](evidence/host-first.json)

## Screenshot gallery

[LC26 livery studio](screenshots/01-livery-studio.png) · [Private room](screenshots/02-private-room.png) · [LC26 classification](screenshots/04-results.png)

[Two-car race from the AMG](screenshots/03-private-race.png) and [guest results from the AMG](screenshots/05-guest-results.png) show the [Mercedes-AMG GT3 by Vecarz](https://sketchfab.com/3d-models/mercedes-amg-gt3-wwwvecarzcom-6a3f7e3455064721b74b7f0b66427a07), with paint adaptations by toddeppe and VTX. [LibreCorsa](https://librecorsa.org) adapted the model for the simulator. Spec Builds rendered both screenshots and shares them under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Credit the creators, indicate changes, use the images only for non-commercial purposes and share adaptations under the same licence.

The LC26 uses the body by Qvist Designs and the steering wheel by DeX, both under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [AMG model and livery sources](../../public/cars/amg-gt3-evo/model/NOTICE.txt) and [full asset credits](../../CREDITS.md).
