const PERSONAL_PLAYLIST_IDS = ["WL", "LL", "LM"];

function parseYouTubeUrl(url) {
	if (!URL.canParse(url)) return null;

	const parsed = new URL(url);
	return /(^|\.)youtube\.com$/.test(parsed.hostname) ? parsed : null;
}

export const isMix = (playlistId) => playlistId.startsWith("RD");

export function getVideoId(url) {
	const parsed = parseYouTubeUrl(url);
	if (!parsed) return null;
	if (parsed.pathname === "/watch") return parsed.searchParams.get("v");

	return parsed.pathname.match(/^\/(?:shorts|live)\/([^/]+)/)?.[1] ?? null;
}

export function getPageUrl(url) {
	if (!URL.canParse(url) || parseYouTubeUrl(url)) return null;

	return ["http:", "https:"].includes(new URL(url).protocol) ? url : null;
}

export function getPlaylistId(url) {
	const parsed = parseYouTubeUrl(url);
	if (!["/watch", "/playlist"].includes(parsed?.pathname)) return null;

	const playlistId = parsed.searchParams.get("list");
	if (!playlistId || PERSONAL_PLAYLIST_IDS.includes(playlistId)) return null;

	const hasMixPanel = parsed.hostname === "www.youtube.com" && parsed.pathname === "/watch";
	return isMix(playlistId) && !hasMixPanel ? null : playlistId;
}
