import { getVideoId } from "./video-id.js";

const title = document.querySelector("#title");
const buttons = document.querySelectorAll("button");
const progress = document.querySelector("#progress");
const status = document.querySelector("#status");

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
		chrome.runtime.sendMessage({ videoId, format: button.dataset.format }),
	),
);

chrome.storage.session.onChanged.addListener(({ job }) => render(job.newValue));

title.textContent = videoId ? tab.title : "Open a YouTube video to download it.";
render((await chrome.storage.session.get("job")).job);
