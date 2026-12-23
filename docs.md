# Architecture

A browser extension cannot reliably download or convert YouTube audio and video on its own, so YTMP3 has two parts:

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
| `player.js` | Reads the video length from the YouTube player. |
| `section.js` | Controls the slider that selects a part of the video. |
| `time.js` | Converts between seconds and text. |
| `background.js` | Connects to the host and stores the current job. |

The background worker owns the connection, so a download continues after the popup is closed. The job is kept in `chrome.storage.session`, which lets a reopened popup show the current state. Only one download runs at a time.

The `key` in `manifest.json` gives the extension the same ID on every computer. The host accepts connections only from that ID, listed in `allowed_origins` in `com.ytmp3.host.json`. Changing the key requires updating both files.

### Selecting a section

The slider consists of two overlapping range inputs. Only their thumbs react to the mouse, and `start` is placed on top in the right half, so neither thumb can get stuck under the other.

The times below the slider can also be typed. Typing a start after the current end moves the end to the end of the video, which makes it easy to select a later section. Text that is not a valid time is ignored.

The selection is kept in `chrome.storage.session` under the video ID, so each video remembers its own section until the browser is closed.

The length comes from the player response instead of the `video` element, because that element reports the length of the ad while an ad is playing. Reading it requires the `scripting` permission. If the length is unknown, the slider stays hidden and the whole video is downloaded.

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

The host accepts only an 11-character video ID, a format from `AUDIO_FORMATS` or `VIDEO_FORMATS` and a height from `VIDEO_HEIGHTS`. The ID is passed to yt-dlp after `--`, so it is never treated as an option. `start` and `end` must be whole numbers, because they become part of the ffmpeg arguments.

An audio section is cut by ffmpeg during conversion, after the whole audio track is downloaded. yt-dlp's own `--download-sections` is not used for audio, because it can start several seconds too early.

A video section is downloaded with `--download-sections`, which fetches only that part. The video is not re-encoded, so the file starts at the keyframe before the section and contains an edit list that tells players to start at the exact second. Most players follow it; some editing apps may show up to a few seconds of extra video at the start. yt-dlp reports no progress for these downloads, so the popup shows a progress bar without a percentage.

The section and, for videos, the actual height are added to the file name, so files do not collide.

### Video formats

YouTube provides H.264 only up to 1080p; higher resolutions use VP9 or AV1, which QuickTime and many editing apps cannot open. The host therefore downloads the best H.264 video up to the selected height with AAC audio and merges them without re-encoding. If a video has no separate streams, the single MP4 file is used. `--remux-video` makes sure the result is always in the requested container.

Video and audio are downloaded one after another. Only the progress of the video stream is reported, so the progress bar does not restart for the much smaller audio stream.

## Installer

`installer/ytmp3.iss` installs the extension and the host to `%LOCALAPPDATA%\Programs\YTMP3` and registers the host in the same registry key as `install.ps1`.

The setup file contains only this project's code. Python, Deno, ffmpeg and yt-dlp are downloaded from their official sources during installation. Python, Deno and ffmpeg have a pinned version and SHA-256 hash. yt-dlp is always the latest release, because older versions stop working when YouTube changes.

`installer/host.bat` replaces `host/host.bat` in the installed copy. It uses the bundled tools, so nothing has to be on the system `PATH`. The Python files sit next to `python.exe`, because the embeddable Python only imports modules from its own folder.

To update a pinned tool, change its URL, `Hash` and `ExternalSize`. For a new release, update the version in both `ytmp3.iss` and `manifest.json`.

## Messages

Request:

```json
{ "videoId": "jNQXAC9IVRw", "format": "mp4", "height": 720, "start": 5, "end": 12 }
```

`start` and `end` are in seconds. `end` is `null` when the section reaches the end of the video. `height` is used only for video formats and defaults to 1080. All three are optional.

Statuses:

```json
{ "status": "downloading", "percent": 51.6 }
{ "status": "done", "file": "Me at the zoo [jNQXAC9IVRw].mp3" }
{ "status": "error", "message": "Invalid video ID." }
```

## Adding a format

Add the format to `AUDIO_FORMATS` or `VIDEO_FORMATS` in `downloader.py` and a button with a matching `data-format` to `popup.html`. yt-dlp must support an audio format in `--audio-format` and a video format in `--merge-output-format` and `--remux-video`.

## Audio quality

YouTube only provides lossy audio. WAV files are much larger but do not sound better than the source, so they are mainly useful for editing.
