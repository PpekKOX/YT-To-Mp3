import re
import subprocess
from pathlib import Path

AUDIO_FORMATS = ("mp3", "wav")
DOWNLOAD_DIR = Path.home() / "Downloads"
VIDEO_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{11}")


def build_command(video_id, audio_format):
	if not VIDEO_ID_PATTERN.fullmatch(video_id):
		raise ValueError("Invalid video ID.")
	if audio_format not in AUDIO_FORMATS:
		raise ValueError("Unsupported audio format.")

	return [
		"yt-dlp",
		"--ignore-config",
		"--quiet",
		"--no-warnings",
		"--progress",
		"--newline",
		"--encoding", "utf-8",
		"--js-runtimes", "node",
		"--extract-audio",
		"--audio-format", audio_format,
		"--audio-quality", "0",
		"--paths", str(DOWNLOAD_DIR),
		"--progress-template", "download:progress %(progress._percent|0)s",
		"--print", "after_move:file %(filepath)s",
		"--",
		video_id,
	]


def parse_line(line):
	kind, _, value = line.strip().partition(" ")
	if kind == "progress":
		return {"status": "downloading", "percent": float(value)}
	if kind == "file":
		return {"status": "done", "file": Path(value).name}
	if kind == "ERROR:":
		return {"status": "error", "message": value}
	return None


def download(video_id, audio_format):
	process = subprocess.Popen(
		build_command(video_id, audio_format),
		stdin=subprocess.DEVNULL,
		stdout=subprocess.PIPE,
		stderr=subprocess.STDOUT,
		encoding="utf-8",
		errors="replace",
	)
	with process:
		yield from filter(None, map(parse_line, process.stdout))
