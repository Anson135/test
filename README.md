# GameBlock v0.1

A voluntary, local-first game-restriction starter project.

## Project structure
- `browser-extension/` — Chromium and Firefox-compatible extension source.
- `desktop-app/` — Windows/macOS Tkinter companion.

## Browser extension: Chrome, Edge, Brave
1. Open `chrome://extensions` (or `edge://extensions`, `brave://extensions`).
2. Enable Developer mode.
3. Choose **Load unpacked**.
4. Select `browser-extension/` (it contains a ready-to-load Chromium `manifest.json`).

## Browser extension: Firefox
1. Make a copy of the `browser-extension/` folder.
2. In that copy, replace `manifest.json` with `manifest.firefox.json` (rename it to `manifest.json`).
3. Open `about:debugging#/runtime/this-firefox`.
4. Choose **Load Temporary Add-on** and select the copied folder's `manifest.json`.

## Desktop companion
See `desktop-app/README.md`, then run:
```bash
python gameblock_desktop.py
```

## v0.1 scope and limitations
- The browser extension activates its built-in and custom domain rules only during a browser commitment.
- The browser blocklist is curated, not exhaustive. It cannot identify every game embedded on unrelated websites.
- Browser and desktop commitments are currently separate; they are not synchronized.
- The desktop companion records selected process activity but does not block app launches yet.
- Safari packaging, cross-device sync, stronger OS-level app controls, signed installers, and admin-managed deployment are not included yet.

## Product principles
- Voluntary activation.
- Transparent restrictions and settings.
- Local-first storage.
- Clear emergency override.
- No hidden persistence or anti-uninstall tricks.
