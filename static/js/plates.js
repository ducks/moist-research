const preview = document.querySelector("#preview");
const original = preview.firstElementChild;
const index = document.querySelector(".rows");
let hovered,
  focused,
  request = 0,
  current = original;
const loaded = new WeakMap();
function show(next) {
  if (current === next) return;
  const previous = current;
  current = next;
  previous.setAttribute("aria-hidden", "true");
  previous.style.opacity = 0;
  next.removeAttribute("aria-hidden");
  next.style.opacity = 0;
  preview.append(next);
  next.getBoundingClientRect();
  next.style.opacity = 1;
  setTimeout(() => {
    if (current !== previous) previous.remove();
  }, 220);
}
async function select(row) {
  const id = ++request;
  const template = row?.querySelector("template");
  if (!template) return show(original);
  if (!loaded.has(row)) {
    // Set final sources while the template is inert so decoding cannot race a placeholder load.
    const figure = template.content.firstElementChild.cloneNode(true);
    for (const img of figure.querySelectorAll("img")) {
      if (img.dataset.sizes) img.sizes = img.dataset.sizes;
      if (img.dataset.srcset) img.srcset = img.dataset.srcset;
      img.src = img.dataset.src;
    }
    loaded.set(row, document.importNode(figure, true));
  }
  const figure = loaded.get(row);
  try {
    await Promise.all(
      [...figure.querySelectorAll("img")].map((image) => image.decode()),
    );
    if (id === request) show(figure);
  } catch {
    if (id === request) show(original);
  }
}
for (const row of index.children) {
  row.addEventListener("pointerenter", (event) => {
    if (event.pointerType === "mouse") select((hovered = row));
  });
  row.addEventListener("focusin", () => select((focused = row)));
}
index.addEventListener("pointerleave", () => {
  hovered = null;
  select(focused);
});
index.addEventListener("focusout", () => {
  focused = null;
  select(hovered);
});
