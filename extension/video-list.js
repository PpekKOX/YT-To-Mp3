const all = document.querySelector("#all-videos");
const count = document.querySelector("#video-count");
const list = document.querySelector("#video-list");

const getBoxes = () => [...list.querySelectorAll("input")];

function renderCount() {
	const boxes = getBoxes();
	const selected = boxes.filter((box) => box.checked).length;
	count.textContent = `${selected} of ${boxes.length} selected`;
	all.checked = selected === boxes.length;
	all.indeterminate = selected > 0 && selected < boxes.length;
}

function createItem({ id, title }, position, checked) {
	const text = title ?? "Unavailable video";
	const box = Object.assign(document.createElement("input"), { type: "checkbox", value: id, checked });
	const number = Object.assign(document.createElement("span"), { className: "position", textContent: position });
	const name = Object.assign(document.createElement("span"), { className: "name", textContent: text, title: text });
	const item = document.createElement("label");
	item.append(box, number, name);
	return item;
}

all.addEventListener("change", () => {
	getBoxes().forEach((box) => (box.checked = all.checked));
	renderCount();
});

list.addEventListener("change", renderCount);

export function showMessage(text) {
	list.replaceChildren();
	count.textContent = text;
	all.checked = false;
	all.disabled = true;
}

export function showVideos(videos, excluded) {
	list.replaceChildren(
		...videos.map((video, index) =>
			createItem(video, index + 1, Boolean(video.title) && !excluded.includes(video.id)),
		),
	);
	all.disabled = false;
	renderCount();
}

export function getSelection() {
	const boxes = getBoxes();
	return {
		items: boxes.flatMap((box, index) => (box.checked ? [index + 1] : [])),
		excluded: boxes.filter((box) => !box.checked).map((box) => box.value),
	};
}
