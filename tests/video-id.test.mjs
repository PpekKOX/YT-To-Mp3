import assert from "node:assert/strict";
import test from "node:test";

import { getVideoId } from "../extension/video-id.js";

const VIDEO_ID = "jNQXAC9IVRw";

const supportedUrls = [
	`https://www.youtube.com/watch?v=${VIDEO_ID}`,
	`https://www.youtube.com/watch?list=PL123&v=${VIDEO_ID}&t=5s`,
	`https://music.youtube.com/watch?v=${VIDEO_ID}`,
	`https://www.youtube.com/shorts/${VIDEO_ID}`,
	`https://www.youtube.com/live/${VIDEO_ID}?feature=share`,
];

const unsupportedUrls = [
	undefined,
	"chrome://extensions",
	"https://www.youtube.com/",
	"https://www.youtube.com/watch",
	`https://notyoutube.com/watch?v=${VIDEO_ID}`,
	`https://youtube.com.example.com/watch?v=${VIDEO_ID}`,
];

for (const url of supportedUrls) {
	test(`finds the video ID in ${url}`, () => assert.equal(getVideoId(url), VIDEO_ID));
}

for (const url of unsupportedUrls) {
	test(`finds no video ID in ${url}`, () => assert.equal(getVideoId(url), null));
}
