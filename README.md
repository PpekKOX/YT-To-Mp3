# YTMP3

Open-source browser extension that saves videos and playlists from YouTube, and videos from over a thousand other sites, as MP3, WAV, MP4 or MOV files.

Works in Chrome, Brave and Edge on Windows.

## Installation

1. Download `YTMP3-Setup.exe` from [Releases](https://github.com/PpekKOX/YT-To-Mp3/releases) and run it. It downloads about 200 MB and does not need administrator rights.
2. Open `chrome://extensions` and turn on **Developer mode**.
3. Drag the `extension` folder from the YTMP3 folder onto that page, or click **Load unpacked** and select `%LOCALAPPDATA%\Programs\YTMP3\extension`.

The installer is not signed, so Windows may show a warning. Uninstall YTMP3 from the Windows settings and remove the extension from the browser.

## Manual installation

Use this to run YTMP3 directly from the repository.

1. Install [Python 3](https://www.python.org/downloads/) with the `py` launcher, [Node.js 22+](https://nodejs.org/), yt-dlp and ffmpeg:

	```powershell
	winget install yt-dlp.yt-dlp
	winget install Gyan.FFmpeg
	```

2. Register the native host from the repository folder:

	```powershell
	powershell -ExecutionPolicy Bypass -File host\install.ps1
	```

3. Close all browser windows and open the browser again, so it picks up the newly installed tools.
4. Open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and select the `extension` folder.

Run step 2 again if you move the repository.

## Usage

Open a YouTube video, click the YTMP3 icon and choose **MP3** or **WAV** for audio, or **MP4** or **MOV** for video. Choose the video quality (1080p, 720p or 360p) below the buttons; your choice is remembered. The file is saved to your Downloads folder. You can close the popup while the download is running, and click **Cancel** to stop it.

To download only a part of the video, drag the ends of the slider before choosing a format. For exact times, type them in the fields below the slider, for example `12:30` or `1:02:15`. The selection is remembered for each video until you close the browser, and the selected times are added to the file name. The slider is not available for live streams.

To download a playlist, open the playlist, or a video from it and check **Whole playlist**. All videos in the list are selected; clear the ones you do not want, then choose a format. The videos are saved to a folder named after the playlist in Downloads and numbered by their position in the playlist. Unavailable videos are skipped. Downloading the same playlist again skips the files you already have, so you can finish an interrupted download.

For a YouTube Mix, the list contains the videos shown in the mix panel next to the video. Mixes on YouTube Music, Watch later, Liked videos and private playlists are not supported.

### Other sites

YTMP3 also works on the [sites supported by yt-dlp](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md), for example Dailymotion, TikTok, Twitch, SoundCloud and Bandcamp. Open the page of a single video, or scroll the TikTok feed to it, and click the YTMP3 icon. The page is checked for a few seconds first; then choose a format as on YouTube. **MP4** and **MOV** are disabled on pages with audio only. Sites that require signing in, such as Vimeo or Reddit, and playlists outside YouTube are not supported yet.

## Troubleshooting

| Message | Solution |
| --- | --- |
| `Specified native messaging host not found.` | Run `YTMP3-Setup.exe` again, or `host\install.ps1` for a manual installation. |
| `yt-dlp was not found.` | Run `YTMP3-Setup.exe` again, or install yt-dlp and restart the browser. |
| `ffmpeg not found` | Run `YTMP3-Setup.exe` again, or install ffmpeg and restart the browser. |
| `This page is not supported.` | Open the page of a single video. If the site is listed as supported by yt-dlp, run **Update YTMP3** from the Start menu. |
| Downloads that used to work now fail | Run **Update YTMP3** from the Start menu, or `winget upgrade yt-dlp.yt-dlp` for a manual installation. |

## Development

```powershell
py -3 -m unittest discover tests
node --test "tests/*.test.mjs"
```

To build `dist\YTMP3-Setup.exe`, install [Inno Setup 6.7+](https://jrsoftware.org/isinfo.php) and run:

```powershell
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" installer\ytmp3.iss
```

See [docs.md](docs.md) for how the project works.

## Legal

Only download videos you own or have permission to download. YouTube's Terms of Service do not allow downloading without permission.

## License

[MIT](LICENSE)
