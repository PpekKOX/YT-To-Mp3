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
