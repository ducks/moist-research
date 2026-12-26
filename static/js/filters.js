const form = document.querySelector("form");
const cards = [...document.querySelectorAll(".cards li")];
const url = new URL(location.href);
for (const input of form.querySelectorAll("input,select"))
  input.value = url.searchParams.get(input.name) || "";
function filter() {
  const { q, status, dept } = Object.fromEntries(new FormData(form));
  for (const card of cards) {
    card.hidden = Boolean(
      (dept && card.dataset.dept !== dept) ||
      (status && card.dataset.status !== status) ||
      !(card.textContent + " " + card.dataset.search)
        .toLowerCase()
        .includes(q.trim().toLowerCase()),
    );
  }
  document.querySelector("#empty").hidden = cards.some((card) => !card.hidden);
  for (const [key, value] of Object.entries({ q, status, dept })) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  history.replaceState(null, "", url);
}
form.hidden = false;
form.addEventListener("input", filter);
form.addEventListener("reset", () => setTimeout(filter));
form.addEventListener("submit", (event) => event.preventDefault());
filter();
