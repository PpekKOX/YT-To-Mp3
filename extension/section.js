import { formatTime, parseTime } from "./time.js";

const section = document.querySelector("#section");
const start = document.querySelector("#start");
const end = document.querySelector("#end");
const startTime = document.querySelector("#start-time");
const endTime = document.querySelector("#end-time");

function renderSlider() {
	section.style.setProperty("--start", start.value / start.max);
	section.style.setProperty("--end", end.value / end.max);
	start.style.zIndex = start.value > start.max / 2 ? 1 : 0;
	start.ariaValueText = formatTime(start.value);
	end.ariaValueText = formatTime(end.value);
}

function renderTimes() {
	startTime.value = formatTime(start.value);
	endTime.value = formatTime(end.value);
}

function setStart(seconds) {
	start.value = Math.min(seconds, end.value - 1);
	renderSlider();
}

function setEnd(seconds) {
	end.value = Math.max(seconds, Number(start.value) + 1);
	renderSlider();
}

start.addEventListener("input", () => {
	setStart(start.value);
	renderTimes();
});

end.addEventListener("input", () => {
	setEnd(end.value);
	renderTimes();
});

startTime.addEventListener("input", () => {
	const seconds = parseTime(startTime.value);
	if (seconds === null) return;
	if (seconds >= end.value) end.value = end.max;
	setStart(seconds);
});

endTime.addEventListener("input", () => {
	const seconds = parseTime(endTime.value);
	if (seconds !== null) setEnd(seconds);
});

startTime.addEventListener("change", renderTimes);
endTime.addEventListener("change", renderTimes);

export function showSection(duration, selected = { start: 0, end: null }) {
	start.max = duration;
	end.max = duration;
	start.value = selected.start;
	end.value = selected.end ?? duration;
	section.hidden = false;
	renderSlider();
	renderTimes();
}

export function getSection() {
	return {
		start: Number(start.value),
		end: end.value === end.max ? null : Number(end.value),
	};
}
