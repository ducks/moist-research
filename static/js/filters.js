const form = document.querySelector("form");
const rows = [...document.querySelectorAll(".rows li")];
const url = new URL(location.href);
for (const input of form.querySelectorAll("input,select"))
  input.value = url.searchParams.get(input.name) || "";
function filter() {
  const { q, status, dept } = Object.fromEntries(new FormData(form));
  for (const row of rows) {
    row.hidden = Boolean(
      (dept && row.dataset.dept !== dept) ||
      (status && row.dataset.status !== status) ||
      !row.textContent.toLowerCase().includes(q.trim().toLowerCase()),
    );
  }
  document.querySelector("#empty").hidden = rows.some((row) => !row.hidden);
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
