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






// Simulation form
const simulationForm = document.getElementById("simulation-form");

simulationForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const requestData = {
        decibel: Number(document.getElementById("noise-level").value),
        duration_minutes: Number(document.getElementById("duration").value),
        distance: Number(document.getElementById("distance").value),
        environment: document.getElementById("environment").value,
        sound_class: document.getElementById("sound-source").value,
        measurement_type: "simulation"
    };

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(requestData)
        });

        if (!response.ok) {
            throw new Error(`Request failed: ${response.status}`);
        }

        const result = await response.json();

        console.log("Analysis result:", result);

    } catch (error) {
        console.error("Analysis error:", error);
    }

});