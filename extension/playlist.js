import { lookUp } from "./host.js";
import { isMix } from "./youtube-url.js";

export function getPlaylist(tabId, playlistId) {
	return isMix(playlistId) ? readMix(tabId, playlistId) : lookUp(`videos:${playlistId}`, { playlistId });
}

async function readMix(tabId, playlistId) {
	const [{ result }] = await chrome.scripting.executeScript({
		target: { tabId },
		world: "MAIN",
		func: readMixPanel,
		args: [playlistId],
	});
	if (!result) throw new Error("The mix could not be read from the page.");
	return result;
}

function readMixPanel(playlistId) {
	const data = [...document.querySelectorAll("ytd-playlist-panel-renderer")]
		.map((panel) => panel.data)
		.find((data) => data?.playlistId === playlistId);

	return data && {
		title: data.title ?? "Mix",
		videos: data.contents
			.map(({ playlistPanelVideoRenderer: video }) => video && { id: video.videoId, title: video.title?.simpleText })
			.filter(Boolean),
	};
}
