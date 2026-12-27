import { HOST_NAME } from "./host.js";

let activePort = null;

const setJob = (job) => chrome.storage.session.set({ job });

function startDownload(request) {
	const port = chrome.runtime.connectNative(HOST_NAME);
	activePort = port;

	setJob({ status: "downloading", percent: 0 });

	port.onMessage.addListener((job) => {
		if (port !== activePort) return;
		if (job.status !== "downloading") activePort = null;
		setJob(job);
	});

	port.onDisconnect.addListener(() => {
		const message = chrome.runtime.lastError?.message;
		if (port !== activePort) return;
		activePort = null;
		setJob({ status: "error", message });
	});

	port.postMessage(request);
}

function cancelDownload() {
	if (!activePort) return;

	activePort.disconnect();
	activePort = null;
	setJob({ status: "cancelled" });
}

const actions = { download: startDownload, cancel: cancelDownload };

chrome.runtime.onMessage.addListener(({ action, request }) => actions[action](request));
