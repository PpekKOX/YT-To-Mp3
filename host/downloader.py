import re
import subprocess
from pathlib import Path

AUDIO_FORMATS = ("mp3", "wav")
DOWNLOAD_DIR = Path.home() / "Downloads"
VIDEO_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{11}")


def build_command(video_id, audio_format, start=0, end=None):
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
		*build_section_options(start, end),
		"--",
		video_id,
	]


def build_section_options(start, end):
	if start == 0 and end is None:
		return []
	if not is_valid_section(start, end):
		raise ValueError("Invalid section.")

	cut = f"-ss {start}" if end is None else f"-ss {start} -to {end}"
	name = f"{format_time(start)}-{'end' if end is None else format_time(end)}"
	return [
		"--postprocessor-args", f"ExtractAudio:{cut}",
		"--output", f"%(title)s [%(id)s] ({name}).%(ext)s",
	]


def is_valid_section(start, end):
	if type(start) is not int or start < 0:
		return False
	return end is None or (type(end) is int and end > start)


def format_time(seconds):
	return f"{seconds // 60}m{seconds % 60:02}s"


def parse_line(line):
	kind, _, value = line.strip().partition(" ")
	if kind == "progress":
		return {"status": "downloading", "percent": float(value)}
	if kind == "file":
		return {"status": "done", "file": Path(value).name}
	if kind == "ERROR:":
		return {"status": "error", "message": value}
	return None


def download(video_id, audio_format, start=0, end=None):
	process = subprocess.Popen(
		build_command(video_id, audio_format, start, end),
		stdin=subprocess.DEVNULL,
		stdout=subprocess.PIPE,
		stderr=subprocess.STDOUT,
		encoding="utf-8",
		errors="replace",
	)
	with process:
		yield from filter(None, map(parse_line, process.stdout))
