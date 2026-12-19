export function formatTime(totalSeconds) {
	const hours = Math.floor(totalSeconds / 3600);
	const minutes = Math.floor(totalSeconds / 60) % 60;
	const seconds = String(totalSeconds % 60).padStart(2, "0");

	return hours
		? `${hours}:${String(minutes).padStart(2, "0")}:${seconds}`
		: `${minutes}:${seconds}`;
}

export function parseTime(text) {
	if (!/^\d+(:[0-5]?\d){0,2}$/.test(text.trim())) return null;

	return text.split(":").reduce((total, part) => total * 60 + Number(part), 0);
}
