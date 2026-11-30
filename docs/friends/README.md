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

The local installation includes Kuwait Motor Town Grand Prix, RISE Motordrome Grand Prix and RISE Motordrome Short. The circuit selector draws each layout from its own samples and shares the venue photographs across related layouts. The circuit inventory gives the geometry counts, permits and release links for every official entry. [Circuit permissions](../friends-circuits.md)

The browser lap test follows the original physics, checks coverage of all twelve route segments, observes the crossing of the timing line and records the simulator’s displayed lap. The separate physics race check ran two cars for two laps on each layout. The player-style driver suite covered every assist preset. [Race timing sheets](evidence/headless-races.txt) · [Player laps](evidence/player-laps.txt)

| Local layout | Browser lap | Car | Screenshot |
|---|---:|---|---|
| RISE Motordrome Grand Prix | 2:06.256 | LC26 | [Grand Prix](screenshots/rwanda_official.png) |
| RISE Motordrome Short | 1:49.112 | LC26 | [Short](screenshots/rwanda_official_short.png) |
| Kuwait Motor Town Grand Prix | 1:48.056 | LC26 | [Kuwait](screenshots/kuwait_motor_town.png) |

The two RISE layouts share the venue mesh. The Grand Prix run exercised the GPU-texture conversion and the Short run exercised the desktop model. In a separate one-lap private race, Falcon’s LC26 finished in 3:23.622 and Oryx’s AMG in 3:26.512. Both participants returned independently to the original room. [Browser lap evidence](evidence/browser-laps.json) · [Private classification](evidence/private-classification.json)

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

All 206 standard verification suites passed with two workers in 698.9 seconds. The separate driver suite completed nine clean laps. Both production builds and TypeScript passed. The Assetto Corsa importer fixtures also passed with an isolated Python 3.14 environment. Checks requiring unshipped hosted models or a creator’s original mod directory skipped those files. The invitation test followed the copied link and recovered the same race after interrupting WebRTC on track. [Suite timings](evidence/verification.json) · [Invite and reconnection evidence](evidence/private-room.json) · [Host-first results](evidence/host-first.json)

[Studio screenshot](screenshots/01-livery-studio.png) · [Room screenshot](screenshots/02-private-room.png) · [Two-car race](screenshots/03-private-race.png) · [Classification](screenshots/04-results.png)
