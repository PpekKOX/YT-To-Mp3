import assert from "node:assert/strict";
import test from "node:test";

import { isTikTokFeed } from "../extension/tiktok.js";

const feedUrls = [
	"https://www.tiktok.com/",
	"https://www.tiktok.com/foryou?lang=de-DE",
	"https://www.tiktok.com/following",
];

const otherUrls = [
	undefined,
	"chrome://extensions",
	"https://www.tiktok.com/@tiktok/video/7724423686693932319",
	"https://www.tiktok.com/@/video/7724423686693932319",
	"https://www.dailymotion.com/video/x5kesuj",
	"https://tiktok.com.example.com/foryou",
];

for (const url of feedUrls) {
	test(`treats ${url} as the TikTok feed`, () => assert.equal(isTikTokFeed(url), true));
}

for (const url of otherUrls) {
	test(`does not treat ${url} as the TikTok feed`, () => assert.equal(isTikTokFeed(url), false));
}
