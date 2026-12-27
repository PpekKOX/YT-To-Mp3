import json
import struct


def read_message(stream):
	(length,) = struct.unpack("=I", stream.read(4))
	return json.loads(stream.read(length))


def write_message(stream, message):
	payload = json.dumps(message, ensure_ascii=False).encode("utf-8")
	stream.write(struct.pack("=I", len(payload)) + payload)
	stream.flush()
