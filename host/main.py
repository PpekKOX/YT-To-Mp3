import sys

from downloader import download
from messaging import read_message, write_message


def main():
	request = read_message(sys.stdin.buffer)
	try:
		statuses = download(
			request["videoId"],
			request["format"],
			request.get("start", 0),
			request.get("end"),
			request.get("height", 1080),
		)
		for status in statuses:
			write_message(sys.stdout.buffer, status)
	except FileNotFoundError:
		send_error("yt-dlp was not found. Install it and restart the browser.")
	except ValueError as error:
		send_error(str(error))


def send_error(message):
	write_message(sys.stdout.buffer, {"status": "error", "message": message})


if __name__ == "__main__":
	main()
