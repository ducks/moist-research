(() => {
  const root = document.documentElement;
  const meta = document.querySelector('meta[name="theme-color"]');
  const key = "moist-research-theme";
  const colors = { dark: meta.content, light: "#faf6eb" };
  function apply(theme) {
    root.dataset.theme = theme;
    meta.content = colors[theme];
  }
  try {
    if (localStorage.getItem(key) === "light") apply("light");
  } catch {
    /* Storage may be disabled. */
  }
  document.addEventListener("DOMContentLoaded", () => {
    const control = document.querySelector("#theme");
    function label() {
      const action =
        root.dataset.theme === "dark"
          ? "Switch to light mode"
          : "Switch to dark mode";
      control.setAttribute("aria-label", action);
      control.title = action;
    }
    label();
    control.hidden = false;
    control.addEventListener("click", () => {
      apply(root.dataset.theme === "dark" ? "light" : "dark");
      label();
      try {
        localStorage.setItem(key, root.dataset.theme);
      } catch {
        /* Keep this page usable. */
      }
    });
  });
})();
