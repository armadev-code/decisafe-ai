// Analysis mode selection
const modeTabs = document.querySelectorAll(".mode-tab");

let currentMode = "simulation";

// Analysis panels
const simulationPanel = document.getElementById("simulation-panel");
const uploadPanel = document.getElementById("upload-panel");
const resultsPanel = document.getElementById("results-panel");
const extraResults = document.getElementById("additional-results");

modeTabs.forEach((tab) => {
    tab.addEventListener("click", () => {

        currentMode = tab.dataset.mode;

        // Update visible panels
simulationPanel.hidden = currentMode !== "simulation";
uploadPanel.hidden = currentMode !== "upload";
resultsPanel.hidden = currentMode !== "simulation";

// Hide previous additional results
extraResults.hidden = true;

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

        updateExposureResults(result);
        updateAdditionalResults(result);

    } catch (error) {
        console.error("Analysis error:", error);
    }

});



// Update exposure analysis results
function updateExposureResults(result) {

    const exposure = result.exposure_analysis;
    const dose = exposure.exposure_dose;

    const gauge = document.getElementById("gauge-progress");
    const doseValue = document.getElementById("dose-value");
    const status = document.getElementById("exposure-status");
    const recommendation = document.getElementById(
        "exposure-recommendation"
    );

    // Update gauge progress
    const progress = Math.min(Math.max(dose, 0), 100);

    gauge.setAttribute("stroke-dashoffset", 100 - progress);

    // Update displayed values
    doseValue.textContent = `${dose.toFixed(2)}%`;
    status.textContent = exposure.status;
    recommendation.textContent = exposure.recommendation;

    // Update colors
    let color;

    if (dose >= 100) {
        color = "var(--danger)";
    } else if (dose >= 50) {
        color = "var(--warning)";
    } else {
        color = "var(--primary)";
    }

    gauge.style.stroke = color;
    status.style.color = color;
    status.style.borderColor = color;
}


// Update distance analysis and protection guidance
function updateAdditionalResults(result) {

    const additionalResults = document.getElementById(
        "additional-results"
    );

    const distanceContainer = document.getElementById(
        "distance-estimates"
    );

    const distanceRecommendation = document.getElementById(
        "distance-recommendation"
    );

    const soundRecommendation = document.getElementById(
        "sound-recommendation"
    );

    const distanceAnalysis = result.distance_analysis;

    // Clear previous estimates
    distanceContainer.replaceChildren();

    // Create distance cards
    distanceAnalysis.estimates.forEach((estimate) => {

        const card = document.createElement("div");
        card.className = "distance-card";

        const distance = document.createElement("strong");
        distance.textContent = `${estimate.distance_meters} m`;

        const level = document.createElement("span");
        level.textContent = `${estimate.estimated_dba} dBA`;

        card.append(distance, level);
        distanceContainer.appendChild(card);
    });

    // Update recommendations
    distanceRecommendation.textContent =
        distanceAnalysis.recommendation;

    soundRecommendation.textContent =
        result.sound_recommendation;

    // Display results
    additionalResults.hidden = false;
}


// Display selected file name
const audioFile = document.getElementById("audio-file");
const fileName = document.getElementById("file-name");

audioFile.addEventListener("change", () => {

    const file = audioFile.files[0];

    fileName.textContent = file
        ? file.name
        : "No file selected";

});