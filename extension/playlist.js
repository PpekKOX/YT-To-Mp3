import { HOST_NAME } from "./host.js";
import { isMix } from "./youtube-url.js";

export function getPlaylist(tabId, playlistId) {
	return isMix(playlistId) ? readMix(tabId, playlistId) : listPlaylist(playlistId);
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

async function listPlaylist(playlistId) {
	const key = `videos:${playlistId}`;
	const cached = (await chrome.storage.session.get(key))[key];
	if (cached) return cached;

	const response = await chrome.runtime.sendNativeMessage(HOST_NAME, { playlistId });
	if (response.status === "error") throw new Error(response.message);

	const playlist = { title: response.title, videos: response.videos };
	await chrome.storage.session.set({ [key]: playlist });
	return playlist;
}
