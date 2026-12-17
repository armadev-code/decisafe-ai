// Analysis mode selection
const modeTabs = document.querySelectorAll(".mode-tab");

let currentMode = "simulation";

modeTabs.forEach((tab) => {
    tab.addEventListener("click", () => {

        currentMode = tab.dataset.mode;

        modeTabs.forEach((button) => {
            button.setAttribute(
                "aria-pressed",
                String(button === tab)
            );
        });

        console.log("Selected mode:", currentMode);
    });
});