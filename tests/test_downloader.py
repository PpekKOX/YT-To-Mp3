import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "host"))

from downloader import build_command, parse_line

VIDEO_ID = "jNQXAC9IVRw"


class BuildCommandTest(unittest.TestCase):
	def test_uses_requested_format(self):
		for audio_format in ("mp3", "wav"):
			command = build_command(VIDEO_ID, audio_format)
			self.assertEqual(command[command.index("--audio-format") + 1], audio_format)

	def test_passes_video_id_after_option_separator(self):
		self.assertEqual(build_command(VIDEO_ID, "mp3")[-2:], ["--", VIDEO_ID])

	def test_rejects_invalid_video_id(self):
		for video_id in ("", "short", "--exec=calc", f"{VIDEO_ID}\n", "https://example.com"):
			with self.subTest(video_id), self.assertRaises(ValueError):
				build_command(video_id, "mp3")

	def test_rejects_unsupported_format(self):
		with self.assertRaises(ValueError):
			build_command(VIDEO_ID, "exe")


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

	def test_rejects_invalid_section(self):
		for start, end in ((-1, 5), (5, 5), (10, 5), (1.5, 5), ("5 -f null", 9), (0, "9 -y"), (None, 5)):
			with self.subTest(start=start, end=end), self.assertRaises(ValueError):
				build_command(VIDEO_ID, "mp3", start, end)


class ParseLineTest(unittest.TestCase):
	def test_progress(self):
		self.assertEqual(
			parse_line("progress 12.5\n"), {"status": "downloading", "percent": 12.5}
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


if __name__ == "__main__":
	unittest.main()
