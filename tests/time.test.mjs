import assert from "node:assert/strict";
import test from "node:test";

import { formatTime, parseTime } from "../extension/time.js";

const times = [
	[0, "0:00"],
	[9, "0:09"],
	[65, "1:05"],
	[3599, "59:59"],
	[3600, "1:00:00"],
	[36065, "10:01:05"],
];

for (const [seconds, text] of times) {
	test(`formats ${seconds} seconds as ${text}`, () => assert.equal(formatTime(seconds), text));
}

for (const [seconds, text] of times) {
	test(`parses ${text} as ${seconds} seconds`, () => assert.equal(parseTime(text), seconds));
}

test("parses plain seconds", () => assert.equal(parseTime(" 90 "), 90));
test("parses more than 59 minutes", () => assert.equal(parseTime("90:00"), 5400));

for (const text of ["", "abc", "1:", ":30", "1:60", "1:2:3:4", "-5", "1.5"]) {
	test(`rejects "${text}"`, () => assert.equal(parseTime(text), null));
}
