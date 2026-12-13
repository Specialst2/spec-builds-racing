# Desktop and Android apps

The [Spec Builds Racing web edition](https://corsa.uptimelabs.dev/play) is available now. This guide describes the optional native wrappers in this repository. See the [app build instructions](apps.md).

- **The desktop app** for Windows, macOS, and Linux. It runs a lightweight local server on `127.0.0.1` that mirrors `corsa.uptimelabs.dev` while caching every page, car, and circuit it loads, so you play the live game when online and your cached copy when offline. It opens the game in a dedicated Chromium app window (so WebHID wheels, pedals, and DualSense controllers work out of the box), loads mod packages from `Documents/SpecBuildsRacing/mods/`, converts circuits and cars from other games inside the in-game Mods panel, and updates itself from signed releases.
- **The Android app**, which opens the live site full-screen as a Trusted Web Activity (TWA) once site verification is configured (requires Android 7 or later and Chrome).

## Installing and running

- **Windows:** Download `SpecBuildsRacing-<version>-win-x64.zip`, extract the `SpecBuildsRacing/` folder somewhere writable (for example inside your user folder), and open `SpecBuildsRacing.exe`.
- **macOS:** Download `SpecBuildsRacing-<version>-mac-arm64.dmg` (Apple Silicon) or `mac-x64.dmg` (Intel) and drag `SpecBuildsRacing.app` into **Applications** (or another writable folder) before launching.
- **Linux:** Download `SpecBuildsRacing-<version>-linux-x64.tar.gz`, unpack it, and run `./SpecBuildsRacing/spec-builds-racing`. On first start it adds an application menu entry (`dev.uptimelabs.specbuildsracing.desktop`) for itself.
- **Android:** Download and install `SpecBuildsRacing-<version>-android.apk` (see [Verifying the Android signing certificate](#verifying-the-android-signing-certificate)).

When opened, the desktop app looks for **Chrome**, **Edge**, **Brave**, or **Chromium** and launches the game in its own `--app` window (no tabs or address bar) using an isolated browser profile. Closing the game window shuts the launcher down automatically (it waits for any active mod conversion, download, or update to finish first). Launching the app again while it is already running simply opens the game in the running instance.

## Where the desktop app stores its files

### Your mods and import folders (`Documents/SpecBuildsRacing`)

On first launch, the desktop app creates two folders in your system **Documents** folder (following Windows' Known Folder / OneDrive path, Linux's `XDG_DOCUMENTS_DIR`, or `~/Documents`), both openable directly via **Open folder** in the in-game **Mods** panel:

- **`Documents/SpecBuildsRacing/mods/`**: Drop unpacked mod packages here, one `<author>.<name>` folder with its `mod.json` inside (reload the game after adding or editing a package). See [Making mods](modding.md).
- **`Documents/SpecBuildsRacing/mods/_catalogue/`**: Optional local catalogue folder holding `catalogue.json`, `.zip` mod packages, and `.webp` / `.png` / `.jpg` previews for one-click installation from the Mods panel.
- **`Documents/SpecBuildsRacing/import/`**: Copy unzipped circuit or car folders from other games here to convert them into Spec Builds Racing mod packages from the Mods panel.

### App data, cache, and logs

Everything else lives in your per-user application data folder:

| Platform | App data folder |
| :-- | :-- |
| **macOS** | `~/Library/Application Support/SpecBuildsRacing/` |
| **Windows** | `%LocalAppData%\SpecBuildsRacing\` |
| **Linux** | `~/.config/SpecBuildsRacing/` |

Inside that folder:

- **`browser/`**: Dedicated Chromium profile storing your local saves (personal bests, settings, setups, career saves, and driver identity key). If Linux uses a Snap or Flatpak Chromium browser, the profile lives inside that browser's sandbox directory instead (`~/snap/<name>/common/SpecBuildsRacing` or `~/.var/app/<id>/config/SpecBuildsRacing`).
- **`site/`**: Cached mirror of pages, cars, and circuits fetched from `corsa.uptimelabs.dev`. Deleting this folder frees disk space without touching your saves; files simply re-download when loaded again.
- **`toolchain/`**: Isolated `uv`, Node.js, and Python 3.14 tools downloaded on first use of the mod converter (about `770 MB` unpacked on macOS). Deleting this folder removes the converter toolchain cleanly.
- **`update/`**: Staged self-updates waiting to be installed on restart.
- **`launcher.log`**: Diagnostic log written by the desktop app (rotates to `launcher.log.1` past `1 MB`).

## Playing offline

- **Online mirroring with offline fallback:** Every page, car, and circuit served from `corsa.uptimelabs.dev` is streamed to the browser and cached atomically in `site/`. When you are offline, or if `corsa.uptimelabs.dev` fails to respond within 6 seconds, the desktop app seamlessly serves cached copies (or the bundled static export beside the app for files never fetched).
- **Force offline mode:** Run the launcher from a terminal with `--offline` to skip all network checks immediately.

## Built-in mod importer and converter

You can convert circuits and cars from other games directly inside the desktop app's **Mods** panel without installing Python or Node yourself:

1. Unzip the source circuit or car into a folder inside `Documents/SpecBuildsRacing/import/`.
2. Open the in-game **Mods** panel; Spec Builds Racing detects each folder's format automatically:

| Format | Recognised by |
| :-- | :-- |
| **Assetto Corsa car (`ac-car`)** | A `.kn5` model plus `data.acd` or `data/car.ini` |
| **Assetto Corsa track (`ac-track`)** | A `.kn5` or `models*.ini` plus `ui/ui_track.json` (or `ui/<layout>/ui_track.json`) |
| **Speed Dreams track (`sd-track`)** | An `.xml` file with `type="trackdef"` |
| **Speed Dreams car (`sd-car`)** | An `.xml` file with `<section name="Car">` plus an `.acc` or `.ac` model |
| **Blender track (`blender-track`)** | A `.glb` model beside a `.json` settings file of the same name |

3. Click **Convert**. The first time you convert a mod, the panel lists the exact downloads and sizes (`uv`, Node.js, and Python 3.14 plus converter packages) and waits for your confirmation. `uv` and Node.js are downloaded over HTTPS, verified against pinned SHA-256 hashes (re-verified before every run), and installed strictly inside `toolchain/` without modifying your system `PATH` or registry.
4. Converted packages are validated automatically and placed in `Documents/SpecBuildsRacing/mods/`; restart when prompted to load them. See [Importing mods from other games](importing-mods.md) for format details and licensing rules.

## Troubleshooting the desktop app

- **Port `47826` already in use:** The desktop app always serves on `http://127.0.0.1:47826` because browser saves are tied to the exact origin and port. If another program is holding port `47826`, the app reports an error instead of silently moving to a new empty save origin. You can start it on a different port with `--port <number>` (note that a different port uses a separate save origin).
- **No Chromium browser found:** If none of Chrome, Edge, Brave, or Chromium is installed, the launcher falls back to your system's default browser. The game runs normally, but WebHID steering wheel force feedback and DualSense adaptive triggers require a Chromium-based browser.
- **Self-update shows a download link instead of updating:** The app can only replace itself in a writable folder (such as `/Applications` as an administrator on macOS, or an extracted user folder on Windows/Linux). Running `SpecBuildsRacing.app` straight from a mounted `.dmg` or quarantine location disables in-place updates and shows a release link instead.
- **Windows force-feedback bridge:** Wheels that need the local Windows FFB bridge (`scripts/ffb-bridge`) still run the bridge separately alongside the desktop app (see [Controls, controllers, and wheels](CONTROLS.md)).
- **Inspecting logs and CLI flags:** Check `launcher.log` in your app data folder if the launcher fails to start. Useful command-line flags include `--offline`, `--no-browser` (serve only and print a one-time session URL), `--no-update`, `--port <n>`, and `--version`.

## Official sources

Use [this project’s releases](https://github.com/Specialst2/spec-builds-racing/releases) when checking for native builds. [LibreCorsa](https://librecorsa.org) has separate downloads and signing keys.

## App IDs

| Platform | Identifier |
| :-- | :-- |
| macOS | `dev.uptimelabs.specbuildsracing.launcher` (`SpecBuildsRacing.app`) |
| Windows | `SpecBuildsRacing.exe`, product name Spec Builds Racing in its version information |
| Linux | `dev.uptimelabs.specbuildsracing.desktop` (the app menu entry the app adds for itself) |
| Android | `dev.uptimelabs.specbuildsracing` |
| Browser install (PWA) | `https://corsa.uptimelabs.dev/play` (web app manifest `id`) |

## Verifying file checksums

Every asset on a GitHub release lists its SHA-256 checksum alongside the download. Compare it against your local file:

```sh
# macOS and Linux
shasum -a 256 SpecBuildsRacing-<version>-mac-arm64.dmg
shasum -a 256 SpecBuildsRacing-<version>-linux-x64.tar.gz
shasum -a 256 SpecBuildsRacing-<version>-android.apk
```

```powershell
# Windows (PowerShell)
Get-FileHash .\SpecBuildsRacing-<version>-win-x64.zip
```

Where provided, a signed build provenance attestation offers a record of the workflow and tag that built it. Check one with the [GitHub CLI](https://cli.github.com/):

```sh
gh attestation verify SpecBuildsRacing-<version>-win-x64.zip -R Specialst2/spec-builds-racing
```

## How the desktop app updates itself

A signed desktop release carries `launcher-latest.json`, which lists the release's version and, for each platform, its archive (`SpecBuildsRacing-<version>-win-x64.zip`, `-mac-arm64.zip`, `-mac-x64.zip`, `-linux-x64.tar.gz`) with its size and SHA-256, and `launcher-latest.json.sig`, the list's Ed25519 signature. The app fetches both from the latest release when it starts and every few hours, and installs an update only when:

- the signature matches the public key built into the app;
- the version is newer than its own (never a downgrade);
- the archive comes from this repository's releases over HTTPS, with the size and SHA-256 the list gives.

It unpacks the update into a staging folder, checks that the new version runs, and puts it in place at the next start, or when you press **Restart to update** on the title screen. If anything fails, it keeps the version it has.

## Verifying the Android signing certificate

Check the certificate from `apksigner verify --print-certs` against the fingerprint in the [site associations](https://corsa.uptimelabs.dev/.well-known/assetlinks.json). The fork has no published signing fingerprint yet.

Until a fork-specific certificate is registered, Chrome may display an address bar. The upstream certificate does not apply to this package.
