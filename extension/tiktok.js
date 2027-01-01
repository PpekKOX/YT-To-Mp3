export function isTikTokFeed(url) {
	if (!URL.canParse(url)) return false;

	const { hostname, pathname } = new URL(url);
	return hostname === "www.tiktok.com" && !pathname.includes("/video/");
}

export async function getFeedVideoUrl(tab) {
	if (!isTikTokFeed(tab.url)) return null;

	const [{ result }] = await chrome.scripting.executeScript({
		target: { tabId: tab.id },
		func: readVisibleVideoId,
	});
	return result ? `https://www.tiktok.com/@/video/${result}` : null;
}

function readVisibleVideoId() {
	const getVisibleHeight = (element) => {
		const { top, bottom } = element.getBoundingClientRect();
		return Math.min(bottom, innerHeight) - Math.max(top, 0);
	};
	const video = [...document.querySelectorAll("[id^='xgwrapper-'] video")]
		.filter((element) => getVisibleHeight(element) > 0)
		.sort((a, b) => getVisibleHeight(b) - getVisibleHeight(a))[0];

	return video?.closest("[id^='xgwrapper-']").id.match(/^xgwrapper-\d+-(\d+)$/)?.[1] ?? null;
}
