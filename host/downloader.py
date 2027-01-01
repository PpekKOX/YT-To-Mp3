import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlparse

AUDIO_FORMATS = ("mp3", "wav")
VIDEO_FORMATS = ("mp4", "mov")
VIDEO_HEIGHTS = (360, 720, 1080)
DOWNLOAD_DIR = Path.home() / "Downloads"
VIDEO_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{11}")
PLAYLIST_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{2,64}")
PLAYLIST_URL = "https://www.youtube.com/playlist?list="
MAX_PLAYLIST_LENGTH = 5000
MAX_URL_LENGTH = 2048
RESERVED_NAME_PATTERN = re.compile(r"(CON|PRN|AUX|NUL|COM\d|LPT\d)(\..*)?", re.IGNORECASE)
PROGRESS = "%(progress._percent|0)s %(info.playlist_autonumber|)s %(info.n_entries|)s"
YT_DLP = [
	"yt-dlp",
	"--ignore-config",
	"--quiet",
	"--no-warnings",
	"--encoding", "utf-8",
	"--js-runtimes", "node",
]


def build_command(video_id, file_format, start=0, end=None, height=1080):
	if not VIDEO_ID_PATTERN.fullmatch(video_id):
		raise ValueError("Invalid video ID.")

	return build_single_command(video_id, file_format, start, end, height)


def build_page_command(url, file_format, start=0, end=None, height=1080):
	if not is_valid_url(url):
		raise ValueError("Invalid page URL.")

	return build_single_command(url, file_format, start, end, height)


def build_single_command(target, file_format, start, end, height):
	options = build_format_options(file_format, get_section(start, end), height)
	return build_download_command(options, ["--no-playlist", "--", target])


def build_info_command(url):
	if not is_valid_url(url):
		raise ValueError("Invalid page URL.")

	return [
		*YT_DLP,
		"--simulate",
		"--no-playlist",
		"--flat-playlist",
		"--format", "bv*/b",
		"--print", "video %(.{duration,vcodec})j",
		"--print", "playlist:playlist %(title)j",
		"--",
		url,
	]


def build_list_command(playlist_id):
	if not PLAYLIST_ID_PATTERN.fullmatch(playlist_id):
		raise ValueError("Invalid playlist ID.")

	return [
		*YT_DLP,
		"--flat-playlist",
		"--print", "video %(.{id,title})j",
		"--print", "playlist:playlist %(title)j",
		"--",
		PLAYLIST_URL + playlist_id,
	]


def build_playlist_command(videos, items, file_format, height=1080):
	if not is_valid_playlist(videos, items):
		raise ValueError("Invalid playlist.")

	output_prefix = f"%(playlist_title)s/%(playlist_index)0{len(str(len(videos)))}d - "
	options = build_format_options(file_format, None, height, output_prefix)
	selection = ["--no-clean-info-json", "--playlist-items", ",".join(map(str, items))]
	return build_download_command(options + selection, ["--load-info-json", "-"])


def build_download_command(options, source):
	return [
		*YT_DLP,
		"--progress",
		"--newline",
		"--paths", str(DOWNLOAD_DIR),
		"--print", "after_move:file %(filepath)s",
		*options,
		*source,
	]


def is_valid_url(url):
	if type(url) is not str or len(url) > MAX_URL_LENGTH or not url.isprintable() or " " in url:
		return False
	parsed = urlparse(url)
	return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def is_valid_playlist(videos, items):
	if type(videos) is not list or not 0 < len(videos) <= MAX_PLAYLIST_LENGTH:
		return False
	if not all(type(video) is str and VIDEO_ID_PATTERN.fullmatch(video) for video in videos):
		return False
	if type(items) is not list or not items or len(set(items)) != len(items):
		return False
	return all(type(item) is int and 0 < item <= len(videos) for item in items)


def build_playlist_info(title, videos):
	return json.dumps({
		"_type": "playlist",
		"title": get_folder_name(title),
		"extractor": "youtube:tab",
		"extractor_key": "YoutubeTab",
		"entries": [
			{"_type": "url", "ie_key": "Youtube", "id": video, "url": video}
			for video in videos
		],
	})


def get_folder_name(title):
	if type(title) is not str:
		raise ValueError("Invalid playlist title.")

	name = title[:100].strip(" .")
	if RESERVED_NAME_PATTERN.fullmatch(name):
		name = f"_{name}"
	return name or "Playlist"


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


def build_format_options(file_format, section, height, output_prefix=""):
	if file_format in AUDIO_FORMATS:
		return build_audio_options(file_format, section, output_prefix)
	if file_format in VIDEO_FORMATS:
		return build_video_options(file_format, section, height, output_prefix)
	raise ValueError("Unsupported format.")


def build_audio_options(audio_format, section, output_prefix):
	options = [
		"--extract-audio",
		"--audio-format", audio_format,
		"--audio-quality", "0",
		"--progress-template", f"download:progress {PROGRESS}",
	]
	labels = []
	if section:
		start, end = section
		cut = f"-ss {start}" if end is None else f"-ss {start} -to {end}"
		options += ["--postprocessor-args", f"ExtractAudio:{cut}"]
		labels.append(format_section(section))
	return options + ["--output", output_prefix + build_output_template(labels)]


def build_video_options(video_format, section, height, output_prefix):
	if height not in VIDEO_HEIGHTS:
		raise ValueError("Unsupported video quality.")

	options = [
		"--format", "bv*+ba/b",
		"--format-sort", f"vcodec:h264,res:{height},acodec:aac",
		"--merge-output-format", video_format,
		"--remux-video", video_format,
		"--progress-template", f"download:%(info.height&progress|audio)s {PROGRESS}",
	]
	labels = ["%(height)sp"]
	if section:
		start, end = section
		options += ["--download-sections", f"*{start}-{'inf' if end is None else end}"]
		labels.insert(0, format_section(section))
	return options + ["--output", output_prefix + build_output_template(labels)]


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
		return parse_progress(value)
	if kind == "file":
		return {"status": "done", "file": Path(value).name}
	if kind == "video":
		return {"status": "video", "video": json.loads(value)}
	if kind == "playlist":
		return {"status": "playlist", "title": json.loads(value)}
	if kind == "ERROR:":
		return {"status": "error", "message": value}
	return None


def parse_progress(value):
	percent, *position = value.split()
	status = {"status": "downloading", "percent": float(percent)}
	if position:
		status["index"], status["count"] = map(int, position)
	return status


def summarize_playlist(statuses):
	saved = failed = 0
	error = None
	for status in statuses:
		if status["status"] == "downloading":
			yield status
		elif status["status"] == "done":
			saved += 1
		elif status["status"] == "error":
			failed += 1
			error = status
	yield {"status": "done", "saved": saved, "failed": failed} if saved or not error else error


def summarize_info(statuses):
	videos = []
	is_playlist = False
	error = {"status": "error", "message": "The page could not be read."}
	for status in statuses:
		if status["status"] == "video":
			videos.append(status["video"])
		elif status["status"] == "playlist":
			is_playlist = True
		elif status["status"] == "error":
			error = status
	if is_playlist:
		yield {"status": "error", "message": "Only YouTube playlists are supported."}
	elif videos:
		yield build_info(videos[0])
	elif error["message"].startswith("Unsupported URL"):
		yield {"status": "error", "message": "This page is not supported."}
	else:
		yield error


def build_info(video):
	duration = video.get("duration")
	return {
		"status": "info",
		"duration": int(duration) if duration else None,
		"video": video.get("vcodec") != "none",
	}


def summarize_list(statuses):
	title = None
	videos = []
	error = {"status": "error", "message": "The playlist could not be read."}
	for status in statuses:
		if status["status"] == "playlist":
			title = status["title"]
		elif status["status"] == "video":
			videos.append(status["video"])
		elif status["status"] == "error":
			error = status
	yield error if title is None else {"status": "list", "title": title, "videos": videos}


def start(command, data=None):
	process = subprocess.Popen(
		command,
		stdin=subprocess.DEVNULL if data is None else subprocess.PIPE,
		stdout=subprocess.PIPE,
		stderr=subprocess.STDOUT,
		encoding="utf-8",
		errors="replace",
	)
	if data is not None:
		process.stdin.write(data)
		process.stdin.close()
	return process


def read_statuses(process):
	with process:
		yield from filter(None, map(parse_line, process.stdout))


def stop(process):
	if process.poll() is None:
		subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)
