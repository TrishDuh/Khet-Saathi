// Active nav link + mobile toggle + minimal helpers
(function () {
  const links = document.querySelectorAll(".nav-link");
  const path = location.pathname.split("/").pop() || "index.html";
  links.forEach((a) => {
    const href = a.getAttribute("href");
    if (!href) return;
    const last = href.split("/").pop();
    if (last === path) a.classList.add("active");
  });

  const toggle = document.getElementById("nav-toggle") || document.querySelector(".nav-toggle");
  const nav = document.getElementById("main-nav") || document.querySelector(".nav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const isOpen = nav.dataset.open === "true";
      nav.dataset.open = isOpen ? "false" : "true";
      if (!isOpen) {
        nav.style.display = "flex";
        nav.style.flexDirection = "column";
        nav.style.gap = "10px";
        nav.style.position = "absolute";
        nav.style.right = "4%";
        nav.style.top = "64px";
        nav.style.background = "#fff";
        nav.style.border = "1px solid #e5e7eb";
        nav.style.borderRadius = "12px";
        nav.style.padding = "10px";
        nav.style.boxShadow = "0 10px 20px rgba(2,6,23,0.08)";
      } else {
        nav.removeAttribute("style");
      }
    });
  }
})();

// Fetch JSON helper (kept for static prototypes)
async function getJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Failed to load ${url}`);
  return res.json();
}

// Global KS namespace
window.KS = window.KS || {};
window.KS.getJSON = window.KS.getJSON || getJSON;
