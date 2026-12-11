const menu = document.querySelector(".home-menu");
const nav = document.querySelector(".home-nav");
const serviceMenu = nav.querySelector(".nav-services");
const serviceToggle = serviceMenu.querySelector("summary");
const desktopNav = window.matchMedia("(min-width: 851px)");
menu.parentElement.classList.add("is-ready");

function closeMenu() {
  menu.setAttribute("aria-expanded", "false");
  nav.classList.remove("is-open");
  serviceMenu.open = false;
}

menu.addEventListener("click", () => {
  if (nav.classList.contains("is-open")) {
    closeMenu();
  } else {
    nav.classList.add("is-open");
    menu.setAttribute("aria-expanded", "true");
  }
});
nav.addEventListener("click", (event) => {
  if (event.target.closest("a")) closeMenu();
});
serviceMenu.addEventListener("focusout", (event) => {
  if (desktopNav.matches && event.relatedTarget && !serviceMenu.contains(event.relatedTarget)) {
    serviceMenu.open = false;
  }
});
document.addEventListener("pointerdown", (event) => {
  if (!event.target.closest(".home-nav-row")) closeMenu();
  else if (!event.target.closest(".nav-services")) serviceMenu.open = false;
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    if (serviceMenu.open) {
      serviceMenu.open = false;
      serviceToggle.focus();
    } else if (nav.classList.contains("is-open")) {
      closeMenu();
      menu.focus();
    }
  }
});
desktopNav.addEventListener("change", closeMenu);

const film = document.querySelector("#miraj-film");
const play = document.querySelector(".film-play");
if (film && play) {
  play.hidden = false;
  film.controls = false;
  play.addEventListener("click", () => {
    play.hidden = true;
    film.controls = true;
    film.play().catch(() => film.focus());
    film.focus();
  });
}
