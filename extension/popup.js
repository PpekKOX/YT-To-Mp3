import { getDuration } from "./player.js";
import { getSection, showSection } from "./section.js";
import { getVideoId } from "./video-id.js";

const title = document.querySelector("#title");
const buttons = document.querySelectorAll("button");
const progress = document.querySelector("#progress");
const status = document.querySelector("#status");
const section = document.querySelector("#section");

const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
const videoId = getVideoId(tab.url);

const statusTexts = {
	downloading: ({ percent }) =>
		percent < 100 ? `Downloading… ${Math.round(percent)}%` : "Converting…",
	done: ({ file }) => `Saved to Downloads: ${file}`,
	error: ({ message }) => `Error: ${message}`,
};

function render(job) {
	const isDownloading = job?.status === "downloading";

	buttons.forEach((button) => (button.disabled = !videoId || isDownloading));
	progress.hidden = !isDownloading;
	if (isDownloading) progress.value = job.percent;
	status.textContent = job ? statusTexts[job.status](job) : "";
}

buttons.forEach((button) =>
	button.addEventListener("click", () =>
		chrome.runtime.sendMessage({ videoId, format: button.dataset.format, ...getSection() }),
	),
);

section.addEventListener("input", () =>
	chrome.storage.session.set({ [videoId]: getSection() }),
);

chrome.storage.session.onChanged.addListener(({ job }) => job && render(job.newValue));

title.textContent = videoId ? tab.title : "Open a YouTube video to download it.";
render((await chrome.storage.session.get("job")).job);

const duration = videoId && (await getDuration(tab.id, videoId));
if (duration) {
	const stored = await chrome.storage.session.get(videoId);
	showSection(duration, stored[videoId]);
}
