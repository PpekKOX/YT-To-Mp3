import re
import subprocess
from pathlib import Path

AUDIO_FORMATS = ("mp3", "wav")
VIDEO_FORMATS = ("mp4", "mov")
VIDEO_HEIGHTS = (360, 720, 1080)
DOWNLOAD_DIR = Path.home() / "Downloads"
VIDEO_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{11}")


def build_command(video_id, file_format, start=0, end=None, height=1080):
	if not VIDEO_ID_PATTERN.fullmatch(video_id):
		raise ValueError("Invalid video ID.")

	return [
		"yt-dlp",
		"--ignore-config",
		"--quiet",
		"--no-warnings",
		"--progress",
		"--newline",
		"--encoding", "utf-8",
		"--js-runtimes", "node",
		"--paths", str(DOWNLOAD_DIR),
		"--print", "after_move:file %(filepath)s",
		*build_format_options(file_format, get_section(start, end), height),
		"--",
		video_id,
	]


def get_section(start, end):
	if start == 0 and end is None:
		return None
	if not is_valid_section(start, end):
		raise ValueError("Invalid section.")
	return start, end


def is_valid_section(start, end):
	if type(start) is not int or start < 0:
		return False
	return end is None or (type(end) is int and end > start)


def build_format_options(file_format, section, height):
	if file_format in AUDIO_FORMATS:
		return build_audio_options(file_format, section)
	if file_format in VIDEO_FORMATS:
		return build_video_options(file_format, section, height)
	raise ValueError("Unsupported format.")


def build_audio_options(audio_format, section):
	options = [
		"--extract-audio",
		"--audio-format", audio_format,
		"--audio-quality", "0",
		"--progress-template", "download:progress %(progress._percent|0)s",
	]
	labels = []
	if section:
		start, end = section
		cut = f"-ss {start}" if end is None else f"-ss {start} -to {end}"
		options += ["--postprocessor-args", f"ExtractAudio:{cut}"]
		labels.append(format_section(section))
	return options + ["--output", build_output_template(labels)]


def build_video_options(video_format, section, height):
	if height not in VIDEO_HEIGHTS:
		raise ValueError("Unsupported video quality.")

	limit = f"[height<={height}]"
	options = [
		"--format", f"bv*[vcodec^=avc1]{limit}+ba[acodec^=mp4a]/b[ext=mp4]{limit}",
		"--merge-output-format", video_format,
		"--remux-video", video_format,
		"--progress-template", "download:%(info.height&progress|audio)s %(progress._percent|0)s",
	]
	labels = ["%(height)sp"]
	if section:
		start, end = section
		options += ["--download-sections", f"*{start}-{'inf' if end is None else end}"]
		labels.insert(0, format_section(section))
	return options + ["--output", build_output_template(labels)]


def format_section(section):
	start, end = section
	return f"{format_time(start)}-{'end' if end is None else format_time(end)}"


def format_time(seconds):
	return f"{seconds // 60}m{seconds % 60:02}s"


def build_output_template(labels):
	suffix = f" ({', '.join(labels)})" if labels else ""
	return f"%(title)s [%(id)s]{suffix}.%(ext)s"


def parse_line(line):
	kind, _, value = line.strip().partition(" ")
	if kind == "progress":
		return {"status": "downloading", "percent": float(value)}
	if kind == "file":
		return {"status": "done", "file": Path(value).name}
	if kind == "ERROR:":
		return {"status": "error", "message": value}
	return None


def download(video_id, file_format, start=0, end=None, height=1080):
	process = subprocess.Popen(
		build_command(video_id, file_format, start, end, height),
		stdin=subprocess.DEVNULL,
		stdout=subprocess.PIPE,
		stderr=subprocess.STDOUT,
		encoding="utf-8",
		errors="replace",
	)
	with process:
		yield from filter(None, map(parse_line, process.stdout))
