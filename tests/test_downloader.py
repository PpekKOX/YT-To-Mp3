import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "host"))

from downloader import (
	build_command,
	build_info_command,
	build_list_command,
	build_page_command,
	build_playlist_command,
	build_playlist_info,
	get_folder_name,
	parse_line,
	read_statuses,
	start,
	stop,
	summarize_info,
	summarize_list,
	summarize_playlist,
)

VIDEO_ID = "jNQXAC9IVRw"
OTHER_VIDEO_ID = "GT9UPBwV3uM"
PLAYLIST_ID = "PLPPomK5QKeyWV7PYC9s-PxrDhVIDpt4Oe"
PAGE_URL = "https://www.dailymotion.com/video/x5kesuj"
INVALID_URLS = (
	"",
	"example.com",
	"ftp://example.com/video",
	"javascript:alert(1)",
	"https://",
	"--exec=calc",
	f"{PAGE_URL}\n--exec=calc",
	"https://example.com/a b",
	"https://example.com/" + "a" * 2048,
	None,
	5,
)
VIDEOS = [VIDEO_ID, OTHER_VIDEO_ID, "C15XiNY9Qig"]


class BuildCommandTest(unittest.TestCase):
	def test_uses_requested_audio_format(self):
		for audio_format in ("mp3", "wav"):
			command = build_command(VIDEO_ID, audio_format)
			self.assertEqual(command[command.index("--audio-format") + 1], audio_format)

	def test_uses_requested_video_format(self):
		for video_format in ("mp4", "mov"):
			command = build_command(VIDEO_ID, video_format)
			self.assertEqual(command[command.index("--merge-output-format") + 1], video_format)
			self.assertEqual(command[command.index("--remux-video") + 1], video_format)
			self.assertNotIn("--extract-audio", command)

	def test_prefers_h264_up_to_the_selected_resolution(self):
		command = build_command(VIDEO_ID, "mp4", height=720)

		self.assertEqual(command[command.index("--format") + 1], "bv*+ba/b")
		self.assertEqual(command[command.index("--format-sort") + 1], "vcodec:h264,res:720,acodec:aac")
		self.assertIn("%(title)s [%(id)s] (%(height)sp).%(ext)s", command)

	def test_rejects_unsupported_video_height(self):
		for height in (0, 480, 2160, "720", None):
			with self.subTest(height), self.assertRaises(ValueError):
				build_command(VIDEO_ID, "mp4", height=height)

	def test_passes_video_id_after_option_separator(self):
		command = build_command(VIDEO_ID, "mp3")

		self.assertEqual(command[-2:], ["--", VIDEO_ID])
		self.assertIn("--no-playlist", command)

	def test_rejects_invalid_video_id(self):
		for video_id in ("", "short", "--exec=calc", f"{VIDEO_ID}\n", "https://example.com"):
			with self.subTest(video_id), self.assertRaises(ValueError):
				build_command(video_id, "mp3")

	def test_rejects_unsupported_format(self):
		with self.assertRaises(ValueError):
			build_command(VIDEO_ID, "exe")


class PageCommandTest(unittest.TestCase):
	def test_passes_page_url_after_option_separator(self):
		command = build_page_command(PAGE_URL, "mp4", 65, 150, 720)

		self.assertEqual(command[-3:], ["--no-playlist", "--", PAGE_URL])
		self.assertIn("*65-150", command)
		self.assertIn("vcodec:h264,res:720,acodec:aac", command)

	def test_rejects_invalid_page_url(self):
		for url in INVALID_URLS:
			with self.subTest(url=url), self.assertRaises(ValueError):
				build_page_command(url, "mp3")


class InfoCommandTest(unittest.TestCase):
	def test_checks_the_page_without_downloading(self):
		command = build_info_command(PAGE_URL)

		self.assertIn("--simulate", command)
		self.assertIn("--no-playlist", command)
		self.assertEqual(command[-2:], ["--", PAGE_URL])

	def test_rejects_invalid_page_url(self):
		for url in INVALID_URLS:
			with self.subTest(url=url), self.assertRaises(ValueError):
				build_info_command(url)


class SummarizeInfoTest(unittest.TestCase):
	def test_describes_a_video(self):
		statuses = [{"status": "video", "video": {"duration": 187.6, "vcodec": "avc1.640028"}}]

		self.assertEqual(
			list(summarize_info(statuses)), [{"status": "info", "duration": 187, "video": True}]
		)

	def test_recognizes_audio_only_pages(self):
		statuses = [{"status": "video", "video": {"duration": 9.8, "vcodec": "none"}}]

		self.assertFalse(list(summarize_info(statuses))[0]["video"])

	def test_treats_an_unknown_codec_as_video(self):
		self.assertEqual(
			list(summarize_info([{"status": "video", "video": {}}])),
			[{"status": "info", "duration": None, "video": True}],
		)

	def test_rejects_playlists(self):
		statuses = [{"status": "video", "video": {}}, {"status": "playlist", "title": "EP"}]

		self.assertEqual(
			list(summarize_info(statuses)),
			[{"status": "error", "message": "Only YouTube playlists are supported."}],
		)

	def test_explains_unsupported_pages(self):
		error = {"status": "error", "message": "Unsupported URL: https://example.com/"}

		self.assertEqual(
			list(summarize_info([error])), [{"status": "error", "message": "This page is not supported."}]
		)

	def test_passes_other_errors(self):
		error = {"status": "error", "message": "[vimeo] 1: The web client only works when logged-in."}

		self.assertEqual(list(summarize_info([error])), [error])


class ListCommandTest(unittest.TestCase):
	def test_lists_the_playlist_url_after_option_separator(self):
		command = build_list_command(PLAYLIST_ID)

		self.assertIn("--flat-playlist", command)
		self.assertEqual(command[-2:], ["--", f"https://www.youtube.com/playlist?list={PLAYLIST_ID}"])

	def test_rejects_invalid_playlist_id(self):
		for playlist_id in ("", "P", "PL1&v=x", "--exec=calc", f"{PLAYLIST_ID}\n", "x" * 65):
			with self.subTest(playlist_id), self.assertRaises(ValueError):
				build_list_command(playlist_id)


class PlaylistCommandTest(unittest.TestCase):
	def test_reads_the_playlist_from_input(self):
		command = build_playlist_command(VIDEOS, [1, 3], "mp3")

		self.assertEqual(command[-2:], ["--load-info-json", "-"])
		self.assertEqual(command[command.index("--playlist-items") + 1], "1,3")
		self.assertNotIn("--", command)

	def test_saves_numbered_files_in_a_playlist_folder(self):
		self.assertIn(
			"%(playlist_title)s/%(playlist_index)01d - %(title)s [%(id)s].%(ext)s",
			build_playlist_command(VIDEOS, [1], "wav"),
		)
		self.assertIn(
			"%(playlist_title)s/%(playlist_index)01d - %(title)s [%(id)s] (%(height)sp).%(ext)s",
			build_playlist_command(VIDEOS, [1], "mp4", 720),
		)

	def test_pads_positions_to_the_length_of_the_playlist(self):
		for count, width in ((9, 1), (10, 2), (25, 2), (100, 3), (5000, 4)):
			with self.subTest(count):
				command = build_playlist_command([VIDEO_ID] * count, [1], "mp3")
				self.assertIn(f"%(playlist_index)0{width}d - ", command[command.index("--output") + 1])

	def test_rejects_invalid_videos(self):
		for videos in ([], [VIDEO_ID] * 5001, ["--exec=calc"], [f"{VIDEO_ID}\n"], [11], VIDEO_ID, None):
			with self.subTest(videos=videos), self.assertRaises(ValueError):
				build_playlist_command(videos, [1], "mp3")

	def test_rejects_invalid_items(self):
		for items in ([], [0], [4], [1, 1], ["1"], [1.0], [True], "1", None):
			with self.subTest(items=items), self.assertRaises(ValueError):
				build_playlist_command(VIDEOS, items, "mp3")

	def test_rejects_unsupported_format_and_height(self):
		with self.assertRaises(ValueError):
			build_playlist_command(VIDEOS, [1], "exe")
		with self.assertRaises(ValueError):
			build_playlist_command(VIDEOS, [1], "mov", 2160)

	def test_describes_the_videos_as_a_playlist(self):
		info = json.loads(build_playlist_info("My mix", VIDEOS))

		self.assertEqual(info["_type"], "playlist")
		self.assertEqual(info["title"], "My mix")
		self.assertEqual([entry["url"] for entry in info["entries"]], VIDEOS)
		self.assertEqual({entry["ie_key"] for entry in info["entries"]}, {"Youtube"})


class FolderNameTest(unittest.TestCase):
	def test_keeps_a_normal_title(self):
		self.assertEqual(get_folder_name("Mix - Royalty Free Music"), "Mix - Royalty Free Music")

	def test_never_leaves_the_downloads_folder(self):
		for title in ("..", ".", "", "   ", " . . "):
			with self.subTest(title):
				self.assertEqual(get_folder_name(title), "Playlist")

	def test_removes_trailing_dots_and_spaces(self):
		self.assertEqual(get_folder_name(" My list. "), "My list")

	def test_avoids_reserved_windows_names(self):
		for title in ("CON", "nul", "COM1", "lpt9.txt"):
			with self.subTest(title):
				self.assertEqual(get_folder_name(title), f"_{title}")

	def test_shortens_long_titles(self):
		self.assertEqual(len(get_folder_name("x" * 300)), 100)

	def test_rejects_a_title_that_is_not_text(self):
		for title in (None, 5, ["a"]):
			with self.subTest(title), self.assertRaises(ValueError):
				get_folder_name(title)


class SectionTest(unittest.TestCase):
	def test_whole_video_is_not_cut(self):
		command = build_command(VIDEO_ID, "mp3", 0, None)

		self.assertEqual(command, build_command(VIDEO_ID, "mp3"))
		self.assertNotIn("--postprocessor-args", command)

	def test_cuts_between_start_and_end(self):
		command = build_command(VIDEO_ID, "mp3", 65, 150)

		self.assertIn("ExtractAudio:-ss 65 -to 150", command)
		self.assertIn("%(title)s [%(id)s] (1m05s-2m30s).%(ext)s", command)

	def test_cuts_from_start_to_the_end_of_the_video(self):
		command = build_command(VIDEO_ID, "mp3", 65, None)

		self.assertIn("ExtractAudio:-ss 65", command)
		self.assertIn("%(title)s [%(id)s] (1m05s-end).%(ext)s", command)

	def test_downloads_only_the_section_of_a_video(self):
		command = build_command(VIDEO_ID, "mov", 65, 150)

		self.assertIn("*65-150", command)
		self.assertNotIn("--postprocessor-args", command)
		self.assertIn("%(title)s [%(id)s] (1m05s-2m30s, %(height)sp).%(ext)s", command)

	def test_downloads_a_video_section_to_the_end(self):
		self.assertIn("*65-inf", build_command(VIDEO_ID, "mp4", 65, None))

	def test_rejects_invalid_section(self):
		for start, end in ((-1, 5), (5, 5), (10, 5), (1.5, 5), ("5 -f null", 9), (0, "9 -y"), (None, 5)):
			with self.subTest(start=start, end=end), self.assertRaises(ValueError):
				build_command(VIDEO_ID, "mp3", start, end)


class ParseLineTest(unittest.TestCase):
	def test_progress(self):
		self.assertEqual(
			parse_line("progress 12.5  \n"), {"status": "downloading", "percent": 12.5}
		)

	def test_progress_in_a_playlist(self):
		self.assertEqual(
			parse_line("progress 12.5 3 25\n"),
			{"status": "downloading", "percent": 12.5, "index": 3, "count": 25},
		)

	def test_file(self):
		self.assertEqual(
			parse_line("file C:\\Music\\My song [id].mp3\n"),
			{"status": "done", "file": "My song [id].mp3"},
		)

	def test_error(self):
		self.assertEqual(
			parse_line("ERROR: Video unavailable\n"),
			{"status": "error", "message": "Video unavailable"},
		)

	def test_ignores_other_output(self):
		self.assertIsNone(parse_line("\n"))
		self.assertIsNone(parse_line("[youtube] Extracting URL\n"))

	def test_listed_video(self):
		self.assertEqual(
			parse_line('video {"id": "GT9UPBwV3uM", "title": "Royalty Free Music"}\n'),
			{"status": "video", "video": {"id": "GT9UPBwV3uM", "title": "Royalty Free Music"}},
		)

	def test_listed_playlist(self):
		self.assertEqual(
			parse_line('playlist "Album - NCS"\n'), {"status": "playlist", "title": "Album - NCS"}
		)

	def test_ignores_audio_progress_of_a_video(self):
		self.assertIsNone(parse_line("audio 50.0 1 2\n"))


class SummarizePlaylistTest(unittest.TestCase):
	def test_counts_saved_and_failed_videos(self):
		statuses = [
			{"status": "downloading", "percent": 50.0, "index": 1, "count": 3},
			{"status": "done", "file": "1 - A [a].mp3"},
			{"status": "error", "message": "Video unavailable"},
			{"status": "done", "file": "3 - C [c].mp3"},
		]

		self.assertEqual(
			list(summarize_playlist(statuses)),
			[statuses[0], {"status": "done", "saved": 2, "failed": 1}],
		)

	def test_reports_the_error_when_nothing_was_saved(self):
		error = {"status": "error", "message": "The playlist does not exist."}

		self.assertEqual(list(summarize_playlist([error])), [error])

	def test_empty_playlist(self):
		self.assertEqual(
			list(summarize_playlist([])), [{"status": "done", "saved": 0, "failed": 0}]
		)


class SummarizeListTest(unittest.TestCase):
	def test_collects_the_videos(self):
		statuses = [
			{"status": "video", "video": {"id": "a", "title": "A"}},
			{"status": "video", "video": {"id": "b"}},
			{"status": "playlist", "title": "List"},
		]

		self.assertEqual(
			list(summarize_list(statuses)),
			[{"status": "list", "title": "List", "videos": [{"id": "a", "title": "A"}, {"id": "b"}]}],
		)

	def test_reports_the_error_when_the_playlist_was_not_read(self):
		error = {"status": "error", "message": "The playlist does not exist."}

		self.assertEqual(list(summarize_list([error])), [error])
		self.assertEqual(list(summarize_list([]))[0]["status"], "error")


class ProcessTest(unittest.TestCase):
	def test_reads_statuses_of_a_process(self):
		process = start([sys.executable, "-c", "print('progress 50  '); print('file C:/a.mp3')"])

		self.assertEqual(
			list(read_statuses(process)),
			[{"status": "downloading", "percent": 50.0}, {"status": "done", "file": "a.mp3"}],
		)

	def test_passes_data_to_the_process(self):
		process = start([sys.executable, "-c", "import sys; print('file C:/' + sys.stdin.read())"], "b.mp3")

		self.assertEqual(list(read_statuses(process)), [{"status": "done", "file": "b.mp3"}])

	def test_stops_a_running_process(self):
		process = start([sys.executable, "-c", "import time; time.sleep(60)"])
		stop(process)

		self.assertIsNotNone(process.wait(timeout=5))
		process.stdout.close()


if __name__ == "__main__":
	unittest.main()
