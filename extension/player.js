export async function getDuration(tabId, videoId) {
	const [{ result }] = await chrome.scripting.executeScript({
		target: { tabId },
		world: "MAIN",
		func: readDuration,
		args: [videoId],
	});
	return result;
}

function readDuration(videoId) {
	const details = [...document.querySelectorAll(".html5-video-player")]
		.map((player) => player.getPlayerResponse?.()?.videoDetails)
		.find((details) => details?.videoId === videoId);

	return Number(details?.lengthSeconds ?? 0);
}
