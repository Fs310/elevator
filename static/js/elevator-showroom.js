document.addEventListener("DOMContentLoaded", () => {
    const menuItems = [...document.querySelectorAll("[data-showroom-index]")];
    const slides = [...document.querySelectorAll("[data-showroom-slide]")];
    const panels = [...document.querySelectorAll("[data-showroom-panel]")];
    const counter = document.querySelector(".sana-showroom__current");
    const prev = document.querySelector("[data-showroom-prev]");
    const next = document.querySelector("[data-showroom-next]");

    if (!menuItems.length || !slides.length || !panels.length) {
        return;
    }

    let current = 0;

    const setActive = (index) => {
        current = (index + menuItems.length) % menuItems.length;

        menuItems.forEach((item, i) => {
            const active = i === current;
            item.classList.toggle("is-active", active);
            item.setAttribute("aria-selected", String(active));
        });

        slides.forEach((slide, i) => {
            const active = i === current;
            slide.classList.toggle("is-active", active);
            slide.setAttribute("aria-hidden", String(!active));
        });

        panels.forEach((panel, i) => {
            const active = i === current;
            panel.classList.toggle("is-active", active);
            panel.setAttribute("aria-hidden", String(!active));
        });

        if (counter) {
            counter.textContent = String(current + 1).padStart(2, "0");
        }
    };

    menuItems.forEach((item) => {
        item.addEventListener("click", () => {
            const index = Number(item.dataset.showroomIndex);
            if (Number.isInteger(index)) {
                setActive(index);
            }
        });
    });

    prev?.addEventListener("click", () => setActive(current - 1));
    next?.addEventListener("click", () => setActive(current + 1));

    setActive(0);
});
