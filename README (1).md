# GameBlock Desktop Companion v0.1

## Requirements
- Windows 10/11 or macOS 12+
- Python 3.10+
- Tkinter (included with most standard Python installers)

## Run
```bash
python gameblock_desktop.py
```

## Current capabilities
- Local commitment timer (1, 7, 30, 60, or 90 days)
- 24-hour cancellation reflection period
- User-configurable list of process names to observe
- Local activity log stored in `~/.gameblock/gameblock.sqlite3`

## Important limitations
This is a starter companion, not an OS-level enforcement agent. It observes process names and records activity; it does not terminate apps, change firewall settings, install privileged services, or prevent an app from launching. Strong application restrictions require separate, platform-specific implementation and clear user consent. The browser extension is a separate component and has its own commitment state.
