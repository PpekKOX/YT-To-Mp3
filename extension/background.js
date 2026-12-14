const HOST_NAME = "com.ytmp3.host";

const setJob = (job) => chrome.storage.session.set({ job });

function startDownload(request) {
	const port = chrome.runtime.connectNative(HOST_NAME);
	let isFinished = false;

	setJob({ status: "downloading", percent: 0 });

	port.onMessage.addListener((job) => {
		isFinished = job.status !== "downloading";
		setJob(job);
	});

	port.onDisconnect.addListener(() => {
		const message = chrome.runtime.lastError?.message;
		if (!isFinished) setJob({ status: "error", message });
	});

	port.postMessage(request);
}

chrome.runtime.onMessage.addListener((request) => startDownload(request));
