# Architecture

A browser extension cannot reliably download or convert YouTube audio and video on its own, so YTMP3 has two parts:

- `extension/` is the user interface.
- `host/` is a local Python program that runs yt-dlp and ffmpeg.

`installer/` packages both for users who do not have the required tools.

They communicate through [Native Messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging).

```
popup.js -> background.js -> host/main.py -> yt-dlp -> ffmpeg
popup.js <- storage.session <- background.js <- host/main.py
playlist.js <-> host/main.py -> yt-dlp
```

## Extension

| File | Responsibility |
| --- | --- |
| `youtube-url.js` | Extracts the video and playlist IDs from a YouTube URL. |
| `popup.js` | Starts downloads and renders the current job. |
| `player.js` | Reads the video length from the YouTube player. |
| `section.js` | Controls the slider that selects a part of the video. |
| `time.js` | Converts between seconds and text. |
| `playlist.js` | Loads the title and videos of a playlist or mix. |
| `video-list.js` | Controls the list that selects videos of a playlist. |
| `background.js` | Connects to the host, stores the current job and cancels it. |
| `host.js` | Names the native host. |

The background worker owns the connection, so a download continues after the popup is closed. The job is kept in `chrome.storage.session`, which lets a reopened popup show the current state. Only one download runs at a time. **Cancel** closes the connection, which makes the host stop the download.

Only the connection of the running download may change the job. A finished host can disconnect a moment after its last message, and that late event must not turn the next download into an error.

The `key` in `manifest.json` gives the extension the same ID on every computer. The host accepts connections only from that ID, listed in `allowed_origins` in `com.ytmp3.host.json`. Changing the key requires updating both files.

### Selecting a section

The slider consists of two overlapping range inputs. Only their thumbs react to the mouse, and `start` is placed on top in the right half, so neither thumb can get stuck under the other.

The times below the slider can also be typed. Typing a start after the current end moves the end to the end of the video, which makes it easy to select a later section. Text that is not a valid time is ignored.

The selection is kept in `chrome.storage.session` under the video ID, so each video remembers its own section until the browser is closed.

The length comes from the player response instead of the `video` element, because that element reports the length of the ad while an ad is playing. Reading it requires the `scripting` permission. If the length is unknown, the slider stays hidden and the whole video is downloaded.

### Playlists

The **Whole playlist** checkbox appears when the URL contains a `list` parameter. On a playlist page it is always checked. While it is checked, the slider is replaced by a list of the playlist's videos. All videos are selected by default, except those without a title, which are no longer available.

The host lists a playlist with yt-dlp. Listing a long playlist takes a few seconds, so the result is kept in `chrome.storage.session` under `videos:<playlist ID>`.

A mix (ID starting with `RD`) is chosen for the signed-in user and has no end, so yt-dlp would list hundreds of different videos. Its videos are therefore read from the mix panel on the page, like the video length, and only the videos YouTube has loaded into the panel are listed. YouTube Music builds its queue differently, so mixes are only offered on `www.youtube.com/watch`.

The personal lists Watch later (`WL`), Liked videos (`LL`) and Liked music (`LM`) are not offered. They require signing in, which the host cannot do; yt-dlp reports them as not existing.

The checkbox and the deselected videos are kept in `chrome.storage.session` under `playlist:<playlist ID>` until the browser is closed. Deselected rather than selected videos are stored, so videos that a mix loads later are selected.

The request contains the playlist title, the IDs of all listed videos and the positions of the selected ones.

During a playlist download the popup shows which video is being downloaded, and the progress bar shows the progress of the whole playlist.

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

The host accepts only 11-character video IDs, a playlist ID of 2 to 64 letters, digits, `-` and `_`, a format from `AUDIO_FORMATS` or `VIDEO_FORMATS` and a height from `VIDEO_HEIGHTS`. The video ID, or the playlist URL built from the playlist ID, is passed to yt-dlp after `--`, so it is never treated as an option. `start` and `end` must be whole numbers, because they become part of the ffmpeg arguments.

An audio section is cut by ffmpeg during conversion, after the whole audio track is downloaded. yt-dlp's own `--download-sections` is not used for audio, because it can start several seconds too early.

A video section is downloaded with `--download-sections`, which fetches only that part. The video is not re-encoded, so the file starts at the keyframe before the section and contains an edit list that tells players to start at the exact second. Most players follow it; some editing apps may show up to a few seconds of extra video at the start. yt-dlp reports no progress for these downloads, so the popup shows a progress bar without a percentage.

The section and, for videos, the actual height are added to the file name, so files do not collide.

### Video formats

YouTube provides H.264 only up to 1080p; higher resolutions use VP9 or AV1, which QuickTime and many editing apps cannot open. The host therefore downloads the best H.264 video up to the selected height with AAC audio and merges them without re-encoding. If a video has no separate streams, the single MP4 file is used. `--remux-video` makes sure the result is always in the requested container.

Video and audio are downloaded one after another. Only the progress of the video stream is reported, so the progress bar does not restart for the much smaller audio stream.

### Playlists

A playlist is listed with `--flat-playlist`, which reads only the playlist page. Each video and the title are printed as JSON, so no title can break the output.

Playlists and mixes are downloaded the same way. The host describes all listed videos as a playlist in yt-dlp's info JSON format and passes it on standard input with `--load-info-json -`. `--playlist-items` selects the chosen positions, so the files keep their position in the playlist, and `playlist_autonumber` and `n_entries` count only the selected videos. `--no-clean-info-json` is required, because yt-dlp otherwise removes the entries from the loaded JSON.

Files are saved to `Downloads\<playlist title>\<position> - <title> [<id>].<ext>`. The position is padded with zeros to the number of digits of the playlist length, so the files sort in playlist order. yt-dlp's own padding uses the last selected position instead, which would give the same video a different name when another selection is downloaded.

The title comes from the page, so `get_folder_name` makes it safe as a folder name. yt-dlp replaces slashes, but would accept `..`, which leaves the Downloads folder, as well as trailing dots and spaces and reserved Windows names such as `CON`.

yt-dlp continues with the next video when one fails, for example because it is private or was removed. Files that already exist are not downloaded again but are still reported, so downloading the same playlist again finishes an interrupted download.

The progress template always contains `playlist_autonumber` and `n_entries`, which are empty for a single video. The host counts the saved and failed videos and sends one status at the end. If nothing was saved, it sends the last error instead, for example when the playlist does not exist.

### Cancelling

Chrome does not stop the host's child processes when the connection is closed. They would only fail the next time they write output, so ffmpeg could still finish a file. The host therefore waits in a separate thread for its input to close and then ends the whole yt-dlp process tree with `taskkill /T`. This also happens when the browser is closed during a download.

Partly downloaded `.part` files, and for videos the separate video and audio streams that were not merged yet, stay in Downloads. yt-dlp continues or reuses them the next time the same video is downloaded.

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

The selected videos of a playlist are requested with `title`, `videos` and `items`, the 1-based positions of the selected videos:

```json
{ "title": "Mix - Royalty Free Music", "videos": ["GT9UPBwV3uM", "_NqAll0okBU", "GJJ-7H1QXac"], "items": [1, 3], "format": "mp3" }
```

A request with only `playlistId` lists the playlist and is answered with a single `list` status. Videos that are no longer available have no title:

```json
{ "playlistId": "OLAK5uy_kYmESWnKdgJaNrLmT9ThH3CeRwLxyq1qM" }
{ "status": "list", "title": "Album - Royalty Free Music - NCS", "videos": [{ "id": "GT9UPBwV3uM", "title": "Royalty Free Music" }, { "id": "hKtr4KXoEBw" }] }
```

Messages are UTF-8 JSON. Chrome accepts at most 1 MB from the host. A list of 1000 videos takes about 80 KB, so even a playlist with the maximum of 5000 videos fits unless most titles are very long.

Statuses:

```json
{ "status": "downloading", "percent": 51.6 }
{ "status": "done", "file": "Me at the zoo [jNQXAC9IVRw].mp3" }
{ "status": "error", "message": "Invalid video ID." }
```

For a playlist, `downloading` also contains the position of the current video, and `done` the number of saved and failed videos:

```json
{ "status": "downloading", "percent": 51.6, "index": 3, "count": 25 }
{ "status": "done", "saved": 23, "failed": 2 }
```

After **Cancel**, the background worker stores `{ "status": "cancelled" }` itself, because the host is no longer connected.

## Adding a format

Add the format to `AUDIO_FORMATS` or `VIDEO_FORMATS` in `downloader.py` and a button with a matching `data-format` to `popup.html`. yt-dlp must support an audio format in `--audio-format` and a video format in `--merge-output-format` and `--remux-video`.

## Audio quality

YouTube only provides lossy audio. WAV files are much larger but do not sound better than the source, so they are mainly useful for editing.
