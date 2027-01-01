export const HOST_NAME = "com.ytmp3.host";

export async function lookUp(key, request) {
	const cached = (await chrome.storage.session.get(key))[key];
	if (cached) return cached;

	const response = await chrome.runtime.sendNativeMessage(HOST_NAME, request);
	if (response.status === "error") throw new Error(response.message);

	await chrome.storage.session.set({ [key]: response });
	return response;
}
