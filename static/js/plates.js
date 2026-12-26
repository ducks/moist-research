const choices = [...document.querySelectorAll("template[data-experiment]")];
if (choices.length) {
  let previous;
  try {
    previous = sessionStorage.getItem("lastExperiment");
  } catch {
    // Storage is optional.
  }
  const others = choices.filter((t) => t.dataset.experiment !== previous);
  const pool = others.length ? others : choices;
  const selected = pool[Math.floor(Math.random() * pool.length)];
  const content = selected.content;
  // Firefox preloads srcset candidates even inside inert templates.
  for (const image of content.querySelectorAll("img")) {
    if (image.dataset.sizes) image.sizes = image.dataset.sizes;
    if (image.dataset.srcset) image.srcset = image.dataset.srcset;
    image.src = image.dataset.src;
  }
  const feature = content.querySelector(".feature");
  if (feature) document.querySelector(".feature").replaceWith(feature);
  document.querySelector("#preview").replaceChildren(content);
  try {
    sessionStorage.setItem("lastExperiment", selected.dataset.experiment);
  } catch {
    // The next page load can still choose independently.
  }
}
