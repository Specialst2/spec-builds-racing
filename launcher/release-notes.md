Spec Builds Racing is a non-commercial fork of [LibreCorsa](https://librecorsa.org). The game runs from this computer, with no network needed, opens in its own window, and converts circuits and cars from other games into mods. Built by GitHub Actions from this tag's source (`.github/workflows/release-launcher.yml`).

## Downloads
- **macOS (Apple Silicon):** `SpecBuildsRacing-*-mac-arm64.dmg` (or the `.zip`)
- **macOS (Intel):** `SpecBuildsRacing-*-mac-x64.dmg` (or the `.zip`)
- **Windows (x64):** `SpecBuildsRacing-*-win-x64.zip`
- **Linux (x64):** `SpecBuildsRacing-*-linux-x64.tar.gz`

`launcher-latest.json` and its `.sig` are for the app itself: it checks for a newer release, and installs one only when its signature matches the key built into the app.

## Installing
- **macOS:** open the `.dmg` and drag SpecBuildsRacing.app to Applications. The app isn't notarised yet (no Apple Developer ID), so the first time macOS says it can't check it: open **System Settings > Privacy & Security**, scroll down, and click **Open Anyway** next to Spec Builds Racing (on macOS 14 and older, right-click the app and choose **Open**). macOS then asks once to let Spec Builds Racing use Documents, where your mods go.
- **Windows:** unzip the folder anywhere you can write to (not Program Files), and run `SpecBuildsRacing.exe`. If SmartScreen stops it, click **More info**, then **Run anyway**.
- **Linux:** unpack the folder anywhere and run `spec-builds-racing`; it adds Spec Builds Racing to your app menu.

The game opens in Chrome, Edge, Brave or Chromium when one is installed (wheels, pedals and pads need one), else in your default browser. Closing the game's window quits the app.

## Your files
Mods and the circuits and cars to convert are in **Documents/SpecBuildsRacing** (`mods/`, `import/`); the Mods panel's **Open folder** buttons take you there. Saves live in the app's own browser profile and stay through updates.

## Updates
The app checks this repository's releases every few hours when online, downloads a newer one in the background, and offers **Restart to update** on the title screen (or installs it the next time it starts). If an update can't be installed, the app keeps its version.

## Source and notices
[Source code](https://github.com/Specialst2/spec-builds-racing) · [Credits and licenses](https://corsa.uptimelabs.dev/credits)
