// The only script: the light/dark switch. The page itself is plain HTML, rendered by tools/build.py.
(function () {
  var root = document.documentElement, button = document.getElementById("theme");
  if (!button) return;
  function current() {
    return root.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  }
  function label() { button.setAttribute("aria-label", current() === "dark" ? "Switch to light theme" : "Switch to dark theme"); }
  button.addEventListener("click", function () {
    var next = current() === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (e) { /* storage blocked: theme still switches for this visit */ }
    label();
  });
  label();
})();
