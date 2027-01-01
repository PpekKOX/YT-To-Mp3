import { lookUp } from "./host.js";
import { getDuration } from "./player.js";
import { getPlaylist } from "./playlist.js";
import { getSection, showSection } from "./section.js";
import { getFeedVideoUrl } from "./tiktok.js";
import { getSelection, showMessage, showVideos } from "./video-list.js";
import { getPageUrl, getPlaylistId, getVideoId } from "./youtube-url.js";

const title = document.querySelector("#title");
const pageStatus = document.querySelector("#page-status");
const buttons = document.querySelectorAll(".formats button");
const progress = document.querySelector("#progress");
const status = document.querySelector("#status");
const section = document.querySelector("#section");
const quality = document.querySelector("#quality");
const playlistOption = document.querySelector("#playlist-option");
const playlist = document.querySelector("#playlist");
const cancel = document.querySelector("#cancel");
const videoList = document.querySelector("#videos");

const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
const videoId = getVideoId(tab.url);
const playlistId = getPlaylistId(tab.url);
const pageUrl = (await getFeedVideoUrl(tab)) ?? getPageUrl(tab.url);
const playlistKey = `playlist:${playlistId}`;
const sectionKey = videoId ?? pageUrl;

let isDownloading = false;
let loadedPlaylist = null;
let pageInfo = null;
let excluded = [];

function getDownloadingText(percent) {
	if (percent >= 100) return "Converting…";
	return percent ? `Downloading… ${Math.round(percent)}%` : "Downloading…";
}

function getPositionText({ index, count }) {
	return count ? `Video ${index} of ${count}: ` : "";
}

function getSavedVideosText({ saved, failed }) {
	const text = `Saved ${saved} ${saved === 1 ? "video" : "videos"} to Downloads.`;
	return failed ? `${text} ${failed} could not be downloaded.` : text;
}

function getProgress({ percent, index, count }) {
	return count ? ((index - 1) * 100 + percent) / count : percent;
}

const statusTexts = {
	downloading: (job) => getPositionText(job) + getDownloadingText(job.percent),
	done: (job) => (job.file ? `Saved to Downloads: ${job.file}` : getSavedVideosText(job)),
	error: ({ message }) => `Error: ${message}`,
	cancelled: () => "Download cancelled.",
};

function canDownload(button) {
	if (playlist.checked) return Boolean(loadedPlaylist) && getSelection().items.length > 0;
	if (pageUrl) return Boolean(pageInfo) && (pageInfo.video || !("video" in button.dataset));
	return Boolean(videoId);
}

function renderButtons() {
	buttons.forEach((button) => (button.disabled = isDownloading || !canDownload(button)));
}

function render(job) {
	isDownloading = job?.status === "downloading";
	const value = isDownloading && getProgress(job);

	renderButtons();
	progress.hidden = !isDownloading;
	cancel.hidden = !isDownloading;
	if (value) progress.value = value;
	else progress.removeAttribute("value");
	status.textContent = job ? statusTexts[job.status](job) : "";
}

function getRequest(format) {
	const request = { format, height: Number(quality.value) };
	if (!playlist.checked) {
		const target = videoId ? { videoId } : { url: pageUrl };
		return { ...request, ...target, ...getSection() };
	}

	const { title, videos } = loadedPlaylist;
	return { ...request, title, videos: videos.map(({ id }) => id), items: getSelection().items };
}

async function loadPlaylist() {
	showMessage("Loading videos…");
	try {
		loadedPlaylist = await getPlaylist(tab.id, playlistId);
		showVideos(loadedPlaylist.videos, excluded);
	} catch (error) {
		showMessage(`Error: ${error.message}`);
	}
	renderButtons();
}

async function showStoredSection(duration) {
	const stored = await chrome.storage.session.get(sectionKey);
	showSection(duration, stored[sectionKey]);
}

async function loadPageInfo() {
	pageStatus.hidden = false;
	pageStatus.textContent = "Checking this page…";
	try {
		pageInfo = await lookUp(`page:${pageUrl}`, { url: pageUrl });
		pageStatus.hidden = pageInfo.video;
		pageStatus.textContent = "This page has no video, only audio.";
		if (pageInfo.duration) showStoredSection(pageInfo.duration);
	} catch (error) {
		pageStatus.textContent = `Error: ${error.message}`;
	}
	renderButtons();
}

function savePlaylistState() {
	chrome.storage.session.set({ [playlistKey]: { checked: playlist.checked, excluded } });
	renderButtons();
}

buttons.forEach((button) =>
	button.addEventListener("click", () =>
		chrome.runtime.sendMessage({ action: "download", request: getRequest(button.dataset.format) }),
	),
);

cancel.addEventListener("click", () => chrome.runtime.sendMessage({ action: "cancel" }));

quality.addEventListener("change", () =>
	chrome.storage.local.set({ height: quality.value }),
);

section.addEventListener("input", () =>
	chrome.storage.session.set({ [sectionKey]: getSection() }),
);

playlist.addEventListener("change", () => {
	if (playlist.checked && !loadedPlaylist) loadPlaylist();
	savePlaylistState();
});

videoList.addEventListener("change", () => {
	excluded = getSelection().excluded;
	savePlaylistState();
});

chrome.storage.session.onChanged.addListener(({ job }) => job && render(job.newValue));

title.textContent = videoId || playlistId || pageUrl ? tab.title : "Open a page with a video to download it.";
const isPlaylistPage = Boolean(playlistId && !videoId);
const playlistState = playlistId && (await chrome.storage.session.get(playlistKey))[playlistKey];
excluded = playlistState?.excluded ?? [];
playlistOption.hidden = !playlistId;
playlist.checked = isPlaylistPage || Boolean(playlistState?.checked);
playlist.disabled = isPlaylistPage;
quality.value = (await chrome.storage.local.get("height")).height ?? quality.value;
render((await chrome.storage.session.get("job")).job);
if (playlist.checked) loadPlaylist();
if (pageUrl) loadPageInfo();

const duration = videoId && (await getDuration(tab.id, videoId));
if (duration) showStoredSection(duration);
