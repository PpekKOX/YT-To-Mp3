import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "host"))

from messaging import read_message, write_message


class MessagingTest(unittest.TestCase):
	def test_round_trip_keeps_unicode(self):
		stream = io.BytesIO()
		message = {"status": "done", "file": "Zażółć 日本.mp3"}

		write_message(stream, message)
		stream.seek(0)

		self.assertEqual(read_message(stream), message)

	def test_message_starts_with_its_length(self):
		stream = io.BytesIO()

		write_message(stream, {})

		self.assertEqual(stream.getvalue(), b"\x02\x00\x00\x00{}")


if __name__ == "__main__":
	unittest.main()
