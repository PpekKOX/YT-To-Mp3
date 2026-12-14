# Architecture

A browser extension cannot reliably download or convert YouTube audio on its own, so YTMP3 has two parts:

- `extension/` is the user interface.
- `host/` is a local Python program that runs yt-dlp and ffmpeg.

`installer/` packages both for users who do not have the required tools.

They communicate through [Native Messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging).

```
popup.js -> background.js -> host/main.py -> yt-dlp -> ffmpeg
popup.js <- storage.session <- background.js <- host/main.py
```

## Extension

| File | Responsibility |
| --- | --- |
| `video-id.js` | Extracts the video ID from a YouTube URL. |
| `popup.js` | Starts downloads and renders the current job. |
| `background.js` | Connects to the host and stores the current job. |

The background worker owns the connection, so a download continues after the popup is closed. The job is kept in `chrome.storage.session`, which lets a reopened popup show the current state. Only one download runs at a time.

The `key` in `manifest.json` gives the extension the same ID on every computer. The host accepts connections only from that ID, listed in `allowed_origins` in `com.ytmp3.host.json`. Changing the key requires updating both files.

## Icon

`assets/icon.svg` is the source. After changing it, export it to `extension/icons/` as 16, 32, 48 and 128 px PNG files and to `installer/icon.ico`.

## Host

| File | Responsibility |
| --- | --- |
| `messaging.py` | Reads and writes Native Messaging frames: a 4-byte length followed by JSON. |
| `downloader.py` | Builds the yt-dlp command and translates its output into statuses. |
| `main.py` | Handles one request and reports errors. |
| `host.bat` | Entry point started by the browser. |
| `install.ps1` | Registers the host in the Windows registry for the current user. |

The browser starts a new host process for each download. Brave and Edge also read Chrome's registry key, so one registration covers all three.

The host accepts only an 11-character video ID and a format from `AUDIO_FORMATS`. The ID is passed to yt-dlp after `--`, so it is never treated as an option.

## Installer

`installer/ytmp3.iss` installs the extension and the host to `%LOCALAPPDATA%\Programs\YTMP3` and registers the host in the same registry key as `install.ps1`.

The setup file contains only this project's code. Python, Deno, ffmpeg and yt-dlp are downloaded from their official sources during installation. Python, Deno and ffmpeg have a pinned version and SHA-256 hash. yt-dlp is always the latest release, because older versions stop working when YouTube changes.

`installer/host.bat` replaces `host/host.bat` in the installed copy. It uses the bundled tools, so nothing has to be on the system `PATH`. The Python files sit next to `python.exe`, because the embeddable Python only imports modules from its own folder.

To update a pinned tool, change its URL, `Hash` and `ExternalSize`. For a new release, update the version in both `ytmp3.iss` and `manifest.json`.

## Messages

Request:

```json
{ "videoId": "jNQXAC9IVRw", "format": "mp3" }
```

Statuses:

```json
{ "status": "downloading", "percent": 51.6 }
{ "status": "done", "file": "Me at the zoo [jNQXAC9IVRw].mp3" }
{ "status": "error", "message": "Invalid video ID." }
```

## Adding a format

Add the format to `AUDIO_FORMATS` in `downloader.py` and a button with a matching `data-format` to `popup.html`. yt-dlp must support it in `--audio-format`.

## Audio quality

YouTube only provides lossy audio. WAV files are much larger but do not sound better than the source, so they are mainly useful for editing.
