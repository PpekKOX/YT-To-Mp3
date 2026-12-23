import { getDuration } from "./player.js";
import { getSection, showSection } from "./section.js";
import { getVideoId } from "./video-id.js";

const title = document.querySelector("#title");
const buttons = document.querySelectorAll("button");
const progress = document.querySelector("#progress");
const status = document.querySelector("#status");
const section = document.querySelector("#section");
const quality = document.querySelector("#quality");

const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
const videoId = getVideoId(tab.url);

function getDownloadingText(percent) {
	if (percent >= 100) return "Converting…";
	return percent ? `Downloading… ${Math.round(percent)}%` : "Downloading…";
}

const statusTexts = {
	downloading: ({ percent }) => getDownloadingText(percent),
	done: ({ file }) => `Saved to Downloads: ${file}`,
	error: ({ message }) => `Error: ${message}`,
};

function render(job) {
	const isDownloading = job?.status === "downloading";

	buttons.forEach((button) => (button.disabled = !videoId || isDownloading));
	progress.hidden = !isDownloading;
	if (job?.percent) progress.value = job.percent;
	else progress.removeAttribute("value");
	status.textContent = job ? statusTexts[job.status](job) : "";
}

buttons.forEach((button) =>
	button.addEventListener("click", () =>
		chrome.runtime.sendMessage({
			videoId,
			format: button.dataset.format,
			height: Number(quality.value),
			...getSection(),
		}),
	),
);

quality.addEventListener("change", () =>
	chrome.storage.local.set({ height: quality.value }),
);

section.addEventListener("input", () =>
	chrome.storage.session.set({ [videoId]: getSection() }),
);

chrome.storage.session.onChanged.addListener(({ job }) => job && render(job.newValue));

title.textContent = videoId ? tab.title : "Open a YouTube video to download it.";
quality.value = (await chrome.storage.local.get("height")).height ?? quality.value;
render((await chrome.storage.session.get("job")).job);

const duration = videoId && (await getDuration(tab.id, videoId));
if (duration) {
	const stored = await chrome.storage.session.get(videoId);
	showSection(duration, stored[videoId]);
}
