import assert from "node:assert/strict";
import test from "node:test";

import { getPageUrl, getPlaylistId, getVideoId, isMix } from "../extension/youtube-url.js";

const VIDEO_ID = "jNQXAC9IVRw";
const PLAYLIST_ID = "PLPPomK5QKeyWV7PYC9s-PxrDhVIDpt4Oe";
const MIX_ID = `RD${VIDEO_ID}`;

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
	`https://www.youtube.com/playlist?list=${PLAYLIST_ID}`,
	`https://notyoutube.com/watch?v=${VIDEO_ID}`,
	`https://youtube.com.example.com/watch?v=${VIDEO_ID}`,
];

const playlistUrls = [
	[`https://www.youtube.com/playlist?list=${PLAYLIST_ID}`, PLAYLIST_ID],
	[`https://www.youtube.com/watch?v=${VIDEO_ID}&list=${PLAYLIST_ID}&index=3`, PLAYLIST_ID],
	[`https://music.youtube.com/playlist?list=${PLAYLIST_ID}`, PLAYLIST_ID],
	[`https://www.youtube.com/watch?v=${VIDEO_ID}&list=${MIX_ID}&index=7`, MIX_ID],
];

const urlsWithoutPlaylist = [
	undefined,
	`https://www.youtube.com/watch?v=${VIDEO_ID}`,
	`https://www.youtube.com/playlist?list=${MIX_ID}`,
	`https://music.youtube.com/watch?v=${VIDEO_ID}&list=RDAMVM${VIDEO_ID}`,
	`https://www.youtube.com/watch?v=${VIDEO_ID}&list=WL`,
	"https://www.youtube.com/playlist?list=LL",
	"https://music.youtube.com/playlist?list=LM",
	`https://www.youtube.com/shorts/${VIDEO_ID}?list=${PLAYLIST_ID}`,
	`https://notyoutube.com/playlist?list=${PLAYLIST_ID}`,
];

for (const url of supportedUrls) {
	test(`finds the video ID in ${url}`, () => assert.equal(getVideoId(url), VIDEO_ID));
}

for (const url of unsupportedUrls) {
	test(`finds no video ID in ${url}`, () => assert.equal(getVideoId(url), null));
}

for (const [url, playlistId] of playlistUrls) {
	test(`finds the playlist ID in ${url}`, () => assert.equal(getPlaylistId(url), playlistId));
}

for (const url of urlsWithoutPlaylist) {
	test(`finds no playlist ID in ${url}`, () => assert.equal(getPlaylistId(url), null));
}

test("recognizes mixes", () => {
	assert.equal(isMix(MIX_ID), true);
	assert.equal(isMix(PLAYLIST_ID), false);
});

const pageUrls = [
	"https://www.dailymotion.com/video/x5kesuj",
	"http://example.com/watch?v=1",
	"https://www.tiktok.com/@tiktok/video/7724423686693932319",
];

const urlsWithoutPage = [
	undefined,
	"chrome://extensions",
	"file:///C:/video.mp4",
	"https://www.youtube.com/",
	`https://www.youtube.com/watch?v=${VIDEO_ID}`,
	`https://music.youtube.com/playlist?list=${PLAYLIST_ID}`,
];

for (const url of pageUrls) {
	test(`treats ${url} as a page`, () => assert.equal(getPageUrl(url), url));
}

for (const url of urlsWithoutPage) {
	test(`does not treat ${url} as a page`, () => assert.equal(getPageUrl(url), null));
}
