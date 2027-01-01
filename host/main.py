import os
import sys
import threading

from downloader import (
	build_command,
	build_info_command,
	build_list_command,
	build_page_command,
	build_playlist_command,
	build_playlist_info,
	read_statuses,
	start,
	stop,
	summarize_info,
	summarize_list,
	summarize_playlist,
)
from messaging import read_message, write_message


def main():
	request = read_message(sys.stdin.buffer)
	try:
		command, data, summarize = prepare(request)
		process = start(command, data)
	except FileNotFoundError:
		return send_error("yt-dlp was not found. Install it and restart the browser.")
	except ValueError as error:
		return send_error(str(error))

	threading.Thread(target=stop_when_disconnected, args=(process,), daemon=True).start()
	for status in summarize(read_statuses(process)):
		write_message(sys.stdout.buffer, status)


def prepare(request):
	if "playlistId" in request:
		return build_list_command(request["playlistId"]), None, summarize_list
	if "format" not in request:
		return build_info_command(request["url"]), None, summarize_info
	if "videos" in request:
		command = build_playlist_command(
			request["videos"],
			request["items"],
			request["format"],
			request.get("height", 1080),
		)
		return command, build_playlist_info(request["title"], request["videos"]), summarize_playlist
	build, target = (build_page_command, request["url"]) if "url" in request else (build_command, request["videoId"])
	command = build(
		target,
		request["format"],
		request.get("start", 0),
		request.get("end"),
		request.get("height", 1080),
	)
	return command, None, iter


def stop_when_disconnected(process):
	while os.read(sys.stdin.fileno(), 4096):
		pass
	stop(process)
	os._exit(0)


def send_error(message):
	write_message(sys.stdout.buffer, {"status": "error", "message": message})


if __name__ == "__main__":
	main()
