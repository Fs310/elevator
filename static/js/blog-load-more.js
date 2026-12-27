document.addEventListener("DOMContentLoaded", () => {
    const button = document.getElementById("load-more-btn");
    const container = document.getElementById("articles-container");

    if (!button || !container) return;

    let loading = false;
    let nextPage = Number.parseInt(button.dataset.page, 10);
    let hasNext = Number.isInteger(nextPage) && nextPage > 0;

    // متن عادی دکمه
    const updateButtonText = () => {
        button.innerHTML = `
            <span>نمایش مقالات بیشتر</span>
            <i class="bi bi-chevron-down" aria-hidden="true"></i>
        `;
    };

    // نمایش کارت‌های جدید
    const showCard = (card, index = 0) => {
        card.hidden = false;
        card.style.removeProperty("display");

        card.classList.add("fade-card");
        card.style.animationDelay = `${index * 100}ms`;
    };

    // مدیریت وضعیت دکمه
    const syncButton = () => {
        if (hasNext) {
            button.disabled = false;
            button.style.display = "";
            updateButtonText();
        } else {
            button.remove();
        }
    };

    // دریافت مقالات صفحه بعد
    const fetchNextPage = async (page) => {
        const url = new URL(window.location.href);
        url.searchParams.set("page", page);

        const response = await fetch(url.toString(), {
            method: "GET",
            headers: {
                "X-Requested-With": "XMLHttpRequest"
            }
        });

        if (!response.ok) {
            throw new Error(`Server Error: ${response.status}`);
        }

        const data = await response.json();

        if (typeof data.html !== "string") {
            throw new Error("Invalid response: HTML not found");
        }

        const temp = document.createElement("div");
        temp.innerHTML = data.html;

        // دریافت کارت‌ها از Partial
        const newCards = [
            ...temp.querySelectorAll(".blog-card")
        ];

        if (newCards.length === 0) {
            if (data.has_next) {
                throw new Error("No blog cards found in response");
            }

            return {
                cards: [],
                hasNext: false
            };
        }

        return {
            cards: newCards,
            hasNext: Boolean(data.has_next)
        };
    };

    // وضعیت اولیه
    if (!hasNext) {
        button.remove();
        return;
    }

    syncButton();

    // کلیک روی نمایش بیشتر
    button.addEventListener("click", async () => {
        if (loading || !hasNext) return;

        loading = true;
        button.disabled = true;

        button.innerHTML = `
            <span class="spinner-border spinner-border-sm"
                  aria-hidden="true"></span>
            <span>در حال بارگذاری...</span>
        `;

        try {
            const result = await fetchNextPage(nextPage);

            // اضافه کردن کارت‌های جدید به انتهای لیست
            result.cards.forEach((card, index) => {
                container.appendChild(card);
                showCard(card, index);
            });

            // بروزرسانی وضعیت صفحه بعد
            hasNext = result.hasNext;

            if (hasNext) {
                nextPage += 1;
                button.dataset.page = String(nextPage);
            }

            syncButton();

        } catch (error) {
            console.error("Load More Error:", error);

            button.disabled = false;
            button.innerHTML = `
                <span>خطا در بارگذاری؛ تلاش مجدد</span>
                <i class="bi bi-arrow-clockwise"
                   aria-hidden="true"></i>
            `;

        } finally {
            loading = false;
        }
    });
});
