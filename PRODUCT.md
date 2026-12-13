# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Two groups, both first-class (confirmed 13 Nov 2026):

- **Newcomers.** Someone who opened a link and drives on a keyboard, a gamepad or a phone. They want to be on track in seconds and change a few obvious things (car, circuit, assists, HUD).
- **Sim racers.** People with a wheel and pedals who expect every option a PC sim has: force feedback, calibration, bindings, car setup, telemetry out.

Settings serve both through a Simple / Advanced switch: Simple shows the short list, Advanced shows everything.

## Product Purpose

Spec Builds Racing is a non-commercial browser racing simulator based on [LibreCorsa](https://librecorsa.org) by Alp Yalay and contributors. Its car and circuit catalogues are documented in the [car roster](docs/car-roster.md) and [circuit inventory](docs/friends-circuits.md).

## Positioning

A real simulator (500 Hz physics, force feedback, car setup) that starts from a link. The code remains AGPL-3.0-or-later. The project operates strictly non-commercially and preserves the individual asset licences.

## Operating Context

- Played with a keyboard, gamepad, touch screen or force-feedback wheel. Every screen works with all of them and shows the prompts of the input last used.
- The UI sits over a live 3D scene: title menu, pause menu and HUD float on it.
- Window sizes run from a landscape phone to a 32:9 monitor, triple-monitor setups and WebXR headsets.
- The web release includes the game, privacy policy, source and credits.

## Capabilities and Constraints

- Next.js 16, React 19, Tailwind 4, three.js. No component library.
- The game must stay controllable by pad and keyboard alone; Esc is the pause key in a session.
- Settings (decided 13 Nov 2026): one Settings screen shared by the title menu and pause, with six categories (Driving, Controls, Force feedback, Display, Audio, Profile and data) and tabs inside them. Race rules stay under Race, weather under Conditions, car setup under Garage (one name on both sides).
- Built with it: master volume and saved mute, units, UI scale, colour-blind palettes, reset all settings, clear saved data, run first-time setup again, and a visible per-car force feedback gain.

## Brand Commitments

- Use **Spec Builds Racing** for the fork. Credit LibreCorsa as the upstream project and follow its [trademark policy](TRADEMARK.md).
- Use `public/spec-builds/mark.svg` and run `npm run brand` to regenerate the app icons.
- To be remade as one family: icons, badges and chips, racing symbols (flags, tyre compounds, car classes, penalties, track types) and controller prompts. The logo's renditions are brought into line with the one design.
- Voice: first person singular, plain, no em dashes.
- No small label lines above titles or blocks that only name them.

## Evidence on Hand

- `docs/DESIGN.md`: the documented visual system.
- Audit reports of 13 Nov 2026 (brand, symbols, settings inventory, tokens, HUD, pages), kept outside the repo.

## Product Principles

1. The track is the hero: UI never replaces the scene with a flat page.
2. Every input, always.
3. One way to draw each thing: one icon per concept, one badge system, one control per setting.
4. A setting lives in one place, under a name that says what it changes, reachable from the title menu and from pause when it applies live.
5. Short by default, complete on request.

## Accessibility & Inclusion

- Colour never carries meaning alone.
- Colour-blind palettes (documented in `docs/DESIGN.md`) are built into Settings > Display > Interface and swap semantic HUD and UI tokens live.
- Touch targets of at least 44 px on phones; HUD text of at least 9 px, menu labels of at least 11 px.
