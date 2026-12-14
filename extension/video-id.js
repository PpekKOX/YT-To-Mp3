export function getVideoId(url) {
	if (!URL.canParse(url)) return null;

	const { hostname, pathname, searchParams } = new URL(url);
	if (!/(^|\.)youtube\.com$/.test(hostname)) return null;
	if (pathname === "/watch") return searchParams.get("v");

	return pathname.match(/^\/(?:shorts|live)\/([^/]+)/)?.[1] ?? null;
}
