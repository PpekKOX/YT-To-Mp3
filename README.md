# YTMP3

Open-source browser extension that saves the current YouTube video as an MP3 or WAV file.

Works in Chrome, Brave and Edge on Windows.

## Installation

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

Open a YouTube video, click the YTMP3 icon and choose **MP3** or **WAV**. The file is saved to your Downloads folder. You can close the popup while the download is running.

## Troubleshooting

| Message | Solution |
| --- | --- |
| `Specified native messaging host not found.` | Run `host\install.ps1`. |
| `yt-dlp was not found.` | Install yt-dlp and restart the browser. |
| `ffmpeg not found` | Install ffmpeg and restart the browser. |
| Downloads that used to work now fail | Run `winget upgrade yt-dlp.yt-dlp`. |

## Development

```powershell
py -3 -m unittest discover tests
node --test "tests/*.test.mjs"
```

See [docs.md](docs.md) for how the project works.

## Legal

Only download videos you own or have permission to download. YouTube's Terms of Service do not allow downloading without permission.
