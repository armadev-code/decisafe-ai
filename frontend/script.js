// Analysis mode selection
const modeTabs = document.querySelectorAll(".mode-tab");

let currentMode = "simulation";

let uploadStats = null;

const uploadStatsPanel = document.getElementById("upload-stats-panel");

// Analysis panels
const simulationPanel = document.getElementById("simulation-panel");
const uploadPanel = document.getElementById("upload-panel");
const microphonePanel = document.getElementById("microphone-panel");
const soundLevelPanel = document.getElementById("sound-level-panel");
const resultsPanel = document.getElementById("results-panel");
const extraResults = document.getElementById("additional-results");

modeTabs.forEach((tab) => {
    tab.addEventListener("click", () => {

        currentMode = tab.dataset.mode;
        // Cancel recording when leaving microphone mode
if (currentMode !== "microphone") {
    clearRecordingPreview();
    recordingSession++;
    stopMicrophone();

    recordedAudio = null;
    recordingTimer.textContent = "00:05";
    recordingStatus.textContent = "Ready to record";
    recordButton.textContent = "Start Recording";
    recordButton.disabled = false;
}

        // Update visible panels
simulationPanel.hidden = currentMode !== "simulation";
uploadPanel.hidden = currentMode !== "upload";
uploadStatsPanel.hidden = currentMode !== "upload";
microphonePanel.hidden = currentMode !== "microphone";
soundLevelPanel.hidden = currentMode !== "microphone";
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


    // Handle levels below the dose threshold
    if (dose === null) {

        gauge.setAttribute("stroke-dashoffset", "100");

        doseValue.textContent = "< 80";
        doseValue.nextElementSibling.textContent = "dBA · Below Threshold";
        status.textContent = exposure.status;
        recommendation.textContent = exposure.recommendation;

        status.style.color = "var(--text-secondary)";
        status.style.borderColor = "var(--border)";

        return;
    }

    // Update gauge progress
    const progress = Math.min(Math.max(dose, 0), 100);

    gauge.setAttribute("stroke-dashoffset", 100 - progress);

    // Update displayed values
    doseValue.textContent = `${dose.toFixed(2)}%`;
    doseValue.nextElementSibling.textContent = "Reference Dose";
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


// Audio file validation
const audioFile = document.getElementById("audio-file");
const fileName = document.getElementById("file-name");
const fileError = document.getElementById("file-error");
const uploadButton = document.querySelector(
    "#upload-form button[type='submit']"
);

const MAX_FILE_SIZE = 5 * 1024 * 1024;

uploadButton.disabled = true;

audioFile.addEventListener("change", () => {
    uploadStats = null;

    document.getElementById("upload-average").textContent = "--";
    document.getElementById("upload-peak").textContent = "--";
    document.getElementById("upload-weighted").textContent = "--";

    const file = audioFile.files[0];

    fileError.hidden = true;
    fileName.textContent = "No file selected";
    uploadButton.disabled = true;

    document.getElementById("prediction-result").hidden = true;

    if (!file) {
        return;
    }

    // Validate file extension
    if (!file.name.toLowerCase().endsWith(".wav")) {
        showFileError("Only WAV files are supported.");
        return;
    }

    // Validate file size
    if (file.size > MAX_FILE_SIZE) {
        showFileError("File size must not exceed 5 MB.");
        return;
    }

    // Reject empty files
    if (file.size === 0) {
        showFileError("The selected file is empty.");
        return;
    }

    fileName.textContent = file.name;
    uploadButton.disabled = false;
});

// Display validation error
function showFileError(message) {
    fileError.textContent = message;
    fileError.hidden = false;
    audioFile.value = "";
    uploadButton.disabled = true;
}


// AI sound recognition
const uploadForm = document.getElementById("upload-form");
const predictionResult = document.getElementById("prediction-result");
const predictedClass = document.getElementById("predicted-class");
let detectedSound = null;

uploadForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const file = audioFile.files[0];

    if (!file || uploadButton.disabled) {
        return;
    }

    // Prepare audio file
    const formData = new FormData();
    formData.append("file", file);

    // Loading state
    uploadButton.disabled = true;
    audioFile.disabled = true;
    uploadButton.textContent = "Analyzing Audio...";

    predictionResult.hidden = true;
    fileError.hidden = true;

    try {
        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Audio analysis failed."
            );
        }

        // Format predicted class
        const formattedClass = result.predicted_class
            .replaceAll("_", " ")
            .replace(/\b\w/g, letter => letter.toUpperCase());

        // Display prediction
        // Analyze uploaded audio levels
        uploadStats = await calculateRecordingStats(file);

        document.getElementById("upload-average").textContent =
            uploadStats.average.toFixed(1);

        document.getElementById("upload-peak").textContent =
            uploadStats.peak.toFixed(1);

        document.getElementById("upload-weighted").textContent =
            uploadStats.weighted.toFixed(1);
        predictedClass.textContent = formattedClass;
        detectedSound = result.predicted_class;
        predictionResult.hidden = false;

        console.log("AI Prediction:", result);

    } catch (error) {

        fileError.textContent = error.message;
        fileError.hidden = false;

    } finally {

        uploadButton.disabled = false;
        audioFile.disabled = false;
        uploadButton.textContent = "Identify Sound";

    }
});


// Transfer AI prediction to simulation
const usePrediction = document.getElementById("use-prediction");

usePrediction.addEventListener("click", () => {
    const isUpload = currentMode === "upload";

    if (!detectedSound) {
        return;
    }

    const soundSource = document.getElementById("sound-source");

    // Select predicted sound source
    soundSource.value = detectedSound;

    // Switch to simulation mode
    document.querySelector('[data-mode="simulation"]').click();

    // Reset previous analysis
    document.getElementById("dose-value").textContent = "--%";

    document.getElementById("gauge-progress")
        .setAttribute("stroke-dashoffset", "100");

    const status = document.getElementById("exposure-status");

    status.textContent = "Awaiting Analysis";
    status.style.removeProperty("color");
    status.style.removeProperty("border-color");

    document.getElementById("exposure-recommendation").textContent =
        "Enter your exposure details to run a simulation.";

    // Require a new noise level
    const noiseLevel = document.getElementById("noise-level");
    noiseLevel.value = "";
    // Transfer uploaded audio measurements
    if (isUpload && uploadStats) {

        const info = document.getElementById("measurement-info");

        info.textContent =
            `Average: ${uploadStats.average.toFixed(1)} dBFS | ` +
            `Peak: ${uploadStats.peak.toFixed(1)} dBFS. ` +
            "Enter the environmental dBA level for simulation.";

        info.hidden = false;
    }
    noiseLevel.focus();

});



// Microphone recording controls
const recordButton = document.getElementById("record-button");
const recordingTimer = document.getElementById("recording-timer");
const recordingStatus = document.getElementById("recording-status");

let recordedAudio = null;
const recordingPreview = document.getElementById("recording-preview");
const audioPlayer = document.getElementById("recorded-audio");

let recordingURL = null;
let activeRecorder = null;
let microphoneStream = null;
let recordingInterval = null;
let recordingTimeout = null;
let recordingSession = 0;

// Release microphone resources
function stopMicrophone() {

    stopWaveform();
    
    clearInterval(recordingInterval);
    clearTimeout(recordingTimeout);

    if (activeRecorder?.state === "recording") {
        activeRecorder.stop();
    }

    microphoneStream?.getTracks().forEach(track => {
        track.stop();
    });

    microphoneStream = null;
    activeRecorder = null;
    
}


// Start microphone recording
recordButton.addEventListener("click", async () => {

    const session = ++recordingSession;
    clearRecordingPreview();

    recordButton.disabled = true;
    recordedAudio = null;

    recordingStatus.textContent = "Requesting microphone permission...";

    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            audio: {
                echoCancellation: false,
                noiseSuppression: false,
                autoGainControl: false
            }
        });

        if (session !== recordingSession) {
            stream.getTracks().forEach(track => track.stop());
            return;
        }

        microphoneStream = stream;
        // Inspect microphone settings
        

        
        const track = stream.getAudioTracks()[0];

        console.log("Microphone:", track.label);
        console.log("Enabled:", track.enabled);
        console.log("Muted:", track.muted);
        console.log("State:", track.readyState);

        const recorder = new MediaRecorder(stream);
        activeRecorder = recorder;

        const audioChunks = [];

        recorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                audioChunks.push(event.data);
            }
        };

        recorder.onstop = () => {

            if (session !== recordingSession) return;

            recordedAudio = new Blob(audioChunks, {
                type: recorder.mimeType
            });

            recordingStatus.textContent = "Recording completed";
            recordButton.textContent = "Record Again";
            recordButton.disabled = false;

            // Preview recorded audio
            recordingURL = URL.createObjectURL(recordedAudio);

            audioPlayer.src = recordingURL;
            recordingPreview.hidden = false;



            // Display recording statistics
            calculateRecordingStats(recordedAudio)
                .then(stats => {

                    if (session !== recordingSession) return;

                    // Store latest A-weighted measurement
                    latestWeightedDbfs = stats.weighted;
                    updateEstimatedLevel();
                    updateCalibrationControls();

                    

                    document.getElementById("average-level").textContent =
                        Number.isFinite(stats.average)
                            ? stats.average.toFixed(1)
                            : "-∞";

                    document.getElementById("peak-level").textContent =
                        Number.isFinite(stats.peak)
                            ? stats.peak.toFixed(1)
                            : "-∞";

                })
                .catch(error => {
                    console.error("Statistics error:", error);
                });
        };

        recorder.onerror = () => {
            if (session !== recordingSession) return;

            recordingSession++;
            stopMicrophone();

            recordingStatus.textContent = "Recording failed.";
            recordButton.disabled = false;
            recordButton.textContent = "Try Again";
        };

        recorder.start();
        startWaveform(stream);

        let remainingSeconds = 5;

        recordingTimer.textContent = "00:05";
        recordingStatus.textContent = "Recording...";
        recordButton.textContent = "Recording...";

        recordingInterval = setInterval(() => {

            remainingSeconds--;

            recordingTimer.textContent =
                `00:0${Math.max(remainingSeconds, 0)}`;

        }, 1000);

        recordingTimeout = setTimeout(() => {

            recordingTimer.textContent = "00:00";
            stopMicrophone();

        }, 5000);

    } catch (error) {

        if (session !== recordingSession) return;

        stopMicrophone();

        recordingStatus.textContent =
            "Unable to access the microphone.";

        recordButton.textContent = "Try Again";
        recordButton.disabled = false;

        console.error("Microphone error:", error);
    }
});



// Real-time audio visualization
const waveform = document.getElementById("waveform");
const canvasContext = waveform.getContext("2d");

let audioContext = null;
let animationId = null;

function startWaveform(stream) {

    audioContext = new AudioContext();

    const analyser = audioContext.createAnalyser();
    const source = audioContext.createMediaStreamSource(stream);

    source.connect(analyser);

    analyser.fftSize = 2048;

    const dataArray = new Uint8Array(analyser.fftSize);
    // High precision audio samples
    const audioSamples = new Float32Array(analyser.fftSize);

    const liveLevel = document.getElementById("live-level-value");

    let lastUpdate = 0;

    function draw() {

        animationId = requestAnimationFrame(draw);

        analyser.getByteTimeDomainData(dataArray);
        // Update live sound level every 100 milliseconds
        const now = performance.now();

        if (now - lastUpdate >= 100) {

            analyser.getFloatTimeDomainData(audioSamples);

            const dbfs = calculateDbfs(audioSamples);

            liveLevel.textContent = Number.isFinite(dbfs)
                ? dbfs.toFixed(1)
                : "-∞";

            lastUpdate = now;
        }

        canvasContext.clearRect(
            0, 0, waveform.width, waveform.height
        );

        canvasContext.lineWidth = 2;
        canvasContext.strokeStyle = "#20e6cc";

        canvasContext.beginPath();

        const sliceWidth = waveform.width / dataArray.length;

        let x = 0;

        for (let i = 0; i < dataArray.length; i++) {

            const sensitivity = 6;

            const value = (dataArray[i] - 128) / 128;

            const amplitude = Math.max(
                -1,
                Math.min(1, value * sensitivity)
            );

            const y = (1 - amplitude) * waveform.height / 2;

            if (i === 0) {
                canvasContext.moveTo(x, y);
            } else {
                canvasContext.lineTo(x, y);
            }

            x += sliceWidth;
        }

        canvasContext.stroke();
    }

    draw();
}

// Stop audio visualization
function stopWaveform() {

    cancelAnimationFrame(animationId);

    if (audioContext) {
        audioContext.close();
        audioContext = null;
    }

    canvasContext.clearRect(
        0, 0, waveform.width, waveform.height
    );
}

// Release previous audio preview
function clearRecordingPreview() {
    document.getElementById("estimated-level").hidden = true;

    latestWeightedDbfs = null;
    referenceLevel.value = "";
    updateCalibrationControls();

    // Reset sound level measurements
    document.getElementById("live-level-value").textContent = "--";
    document.getElementById("average-level").textContent = "--";
    document.getElementById("peak-level").textContent = "--";

    microphoneResult.hidden = true;
    microphonePrediction = null;

    audioPlayer.pause();
    audioPlayer.removeAttribute("src");
    audioPlayer.load();

    if (recordingURL) {
        URL.revokeObjectURL(recordingURL);
        recordingURL = null;
    }

    recordingPreview.hidden = true;
}


// Stop recording when the browser tab becomes hidden
document.addEventListener("visibilitychange", () => {

    if (document.hidden) {

        audioPlayer.pause();

        if (recordButton.disabled) {
            recordingSession++;
            stopMicrophone();

            recordedAudio = null;

            recordingTimer.textContent = "00:05";
            recordingStatus.textContent = "Recording cancelled";
            recordButton.textContent = "Start Recording";
            recordButton.disabled = false;
        }
    }
});



// Convert recorded audio to WAV format
async function convertToWav(audioBlob) {

    const arrayBuffer = await audioBlob.arrayBuffer();

    const context = new OfflineAudioContext(1, 1, 22050);

    const audioBuffer = await context.decodeAudioData(arrayBuffer);

    const samples = audioBuffer.getChannelData(0);
    const sampleRate = audioBuffer.sampleRate;

    const buffer = new ArrayBuffer(44 + samples.length * 2);
    const view = new DataView(buffer);

    function writeString(offset, text) {
        for (let i = 0; i < text.length; i++) {
            view.setUint8(offset + i, text.charCodeAt(i));
        }
    }

    // WAV file header
    writeString(0, "RIFF");
    view.setUint32(4, 36 + samples.length * 2, true);
    writeString(8, "WAVE");
    writeString(12, "fmt ");

    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);

    writeString(36, "data");
    view.setUint32(40, samples.length * 2, true);

    // Convert samples to 16-bit PCM
    let offset = 44;

    for (let i = 0; i < samples.length; i++) {

        const sample = Math.max(-1, Math.min(1, samples[i]));

        view.setInt16(
            offset,
            sample < 0 ? sample * 32768 : sample * 32767,
            true
        );

        offset += 2;
    }

    return new Blob([buffer], {
        type: "audio/wav"
    });
}


// Microphone AI analysis
const analyzeRecording = document.getElementById("analyze-recording");
const microphoneResult = document.getElementById("microphone-result");
const microphoneClass = document.getElementById("microphone-class");

let microphonePrediction = null;

analyzeRecording.addEventListener("click", async () => {

    if (!recordedAudio) return;

    const recording = recordedAudio;

    analyzeRecording.disabled = true;
    analyzeRecording.textContent = "Analyzing Audio...";
    microphoneResult.hidden = true;

    try {

        // Convert recording to WAV
        const wavFile = await convertToWav(recording);

        if (recording !== recordedAudio) return;

        const formData = new FormData();
        formData.append("file", wavFile, "recording.wav");

        // Send recording to the AI model
        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (recording !== recordedAudio) return;

        if (!response.ok) {
            throw new Error(result.detail || "Analysis failed.");
        }

        microphonePrediction = result.predicted_class;

        microphoneClass.textContent = microphonePrediction
            .replaceAll("_", " ")
            .replace(/\b\w/g, letter => letter.toUpperCase());

        microphoneResult.hidden = false;

        recordingStatus.textContent = "Analysis completed";

    } catch (error) {

        if (recording !== recordedAudio) return;

        recordingStatus.textContent = "Unable to analyze recording.";
        console.error("Microphone analysis error:", error);

    } finally {

        analyzeRecording.disabled = false;
        analyzeRecording.textContent = "Analyze Recording";
    }
});



// Transfer microphone prediction to simulation
const useMicrophonePrediction = document.getElementById(
    "use-microphone-prediction"
);

// Transfer microphone prediction and estimated sound level
useMicrophonePrediction.addEventListener("click", () => {

    if (!microphonePrediction) return;

    // Calculate before switching modes
    const estimatedDba = estimateDba(
        latestWeightedDbfs,
        calibrationOffset
    );

    detectedSound = microphonePrediction;

    // Switch to simulation
    usePrediction.click();

    const noiseInput = document.getElementById("noise-level");

    const measurementInfo = document.getElementById(
        "measurement-info"
    );

    // Transfer estimated level when supported
    if (
        estimatedDba !== null &&
        estimatedDba >= 0 &&
        estimatedDba <= 140
    ) {

        noiseInput.value = estimatedDba.toFixed(1);

        measurementInfo.textContent =
            "Unverified microphone estimate. For simulation only.";

    } else if (estimatedDba !== null) {

        measurementInfo.textContent =
            `Estimated level: ${estimatedDba.toFixed(1)} dBA. ` +
            "Outside the supported simulation range (0–140 dBA).";

    } else {

        measurementInfo.textContent =
            "No calibration available. Enter a reference noise level.";
    }

    measurementInfo.hidden = false;

    // Clear previous simulation inputs
    document.getElementById("duration").value = "";
    document.getElementById("distance").value = "";

    if (noiseInput.value) {
        document.getElementById("duration").focus();
    } else {
        noiseInput.focus();
    }
});



// Calculate RMS sound level in dBFS
function calculateDbfs(samples) {

    let sumSquares = 0;

    for (let i = 0; i < samples.length; i++) {
        sumSquares += samples[i] * samples[i];
    }

    const rms = Math.sqrt(sumSquares / samples.length);

    if (rms === 0) {
        return -Infinity;
    }

    return 20 * Math.log10(rms);
}


// Calculate recording statistics
// Calculate recording statistics
async function calculateRecordingStats(blob) {

    const buffer = await blob.arrayBuffer();

    const context = new AudioContext({
        sampleRate: 48000
    });

    try {

        const audio = await context.decodeAudioData(buffer);

        let sumSquares = 0;
        let weightedSumSquares = 0;
        let peak = 0;

        for (let channel = 0; channel < audio.numberOfChannels; channel++) {

            const samples = audio.getChannelData(channel);

            // Apply A-weighting
            const weightedSamples = applyAWeighting(
                samples,
                audio.sampleRate
            );

            for (let i = 0; i < samples.length; i++) {

                sumSquares += samples[i] * samples[i];

                weightedSumSquares +=
                    weightedSamples[i] * weightedSamples[i];

                peak = Math.max(peak, Math.abs(samples[i]));
            }
        }

        const totalSamples = audio.length * audio.numberOfChannels;

        const rms = Math.sqrt(sumSquares / totalSamples);

        const weightedRms = Math.sqrt(
            weightedSumSquares / totalSamples
        );

        const averageDbfs = 20 * Math.log10(rms);
        const peakDbfs = 20 * Math.log10(peak);
        const weightedDbfs = 20 * Math.log10(weightedRms);

        return {
            average: averageDbfs,
            peak: peakDbfs,
            weighted: weightedDbfs
        };

    } finally {
        await context.close();
    }
}


// Approximate A-weighting filter for 48 kHz audio
function applyAWeighting(samples, sampleRate) {

    if (sampleRate !== 48000) {
        throw new Error("A-weighting requires 48 kHz audio.");
    }

    const data = Float64Array.from(samples);

    // Digital filter coefficients
    const sections = [
        [1.9946144559930215, 0.9946217070140843, -2],
        [1.8938704947230707, 0.8951597690946617, -2],
        [0.22455845805977914, 0.012606625271546396, 2]
    ];

    for (const [a, b, c] of sections) {

        let x1 = 0;
        let x2 = 0;
        let y1 = 0;
        let y2 = 0;

        for (let i = 0; i < data.length; i++) {

            const x = data[i];

            const y = x + c * x1 + x2
                + a * y1 - b * y2;

            data[i] = y;

            x2 = x1;
            x1 = x;

            y2 = y1;
            y1 = y;
        }
    }

    // Normalize gain at 1 kHz
    return data.map(value => value * 0.23418304260356643);
}


// Calibration controls
const referenceLevel = document.getElementById("reference-level");
const calibrateButton = document.getElementById("calibrate-button");
const resetCalibration = document.getElementById("reset-calibration");
const calibrationStatus = document.getElementById("calibration-status");
const calibrationMessage = document.getElementById("calibration-message");

// Calibration state
let calibrationOffset = null;
let latestWeightedDbfs = null;

// Calculate calibration offset
function calculateCalibrationOffset(referenceDba, measuredDbfs) {

    if (!Number.isFinite(referenceDba) ||
        !Number.isFinite(measuredDbfs)) {
        throw new Error("Invalid calibration values.");
    }

    return referenceDba - measuredDbfs;
}

// Estimate environmental sound level
function estimateDba(weightedDbfs, offset) {

    if (!Number.isFinite(weightedDbfs) ||
        !Number.isFinite(offset)) {
        return null;
    }

    return weightedDbfs + offset;
}




// Validate calibration input
function updateCalibrationControls() {

    const hasMeasurement = Number.isFinite(latestWeightedDbfs);

    const hasReference =
        referenceLevel.value !== "" &&
        referenceLevel.checkValidity();

    calibrateButton.disabled = !(hasMeasurement && hasReference);

    resetCalibration.disabled = calibrationOffset === null;
}

referenceLevel.addEventListener("input", updateCalibrationControls);

// Apply calibration
calibrateButton.addEventListener("click", () => {

    if (calibrateButton.disabled) return;

    document.getElementById("estimated-level").hidden = true;

    const reference = Number(referenceLevel.value);

    calibrationOffset = calculateCalibrationOffset(
        reference,
        latestWeightedDbfs
    );

    calibrationStatus.textContent = "Reference Applied";
    calibrationStatus.style.color = "var(--primary)";

    calibrationMessage.textContent =
        `Offset: ${calibrationOffset.toFixed(2)} dB (unverified)`;

    updateCalibrationControls();
});

// Reset calibration
resetCalibration.addEventListener("click", () => {

    document.getElementById("estimated-level").hidden = true;

    calibrationOffset = null;
    referenceLevel.value = "";

    calibrationStatus.textContent = "Uncalibrated";
    calibrationStatus.style.removeProperty("color");

    calibrationMessage.textContent = "Calibration reset.";

    updateCalibrationControls();
});

// Display estimated sound level
function updateEstimatedLevel() {

    const panel = document.getElementById("estimated-level");
    const value = document.getElementById("estimated-dba");

    const estimated = estimateDba(
        latestWeightedDbfs,
        calibrationOffset
    );

    if (estimated === null) {
        panel.hidden = true;
        return;
    }

    value.textContent = estimated.toFixed(1);
    panel.hidden = false;
}


// How It Works dialog
const helpButton = document.getElementById("help-button");
const helpDialog = document.getElementById("help-dialog");
const closeHelp = document.getElementById("close-help");

helpButton.addEventListener("click", () => {
    helpDialog.showModal();
});

closeHelp.addEventListener("click", () => {
    helpDialog.close();
});

// Hide previous measurement information
document.getElementById("noise-level")
    .addEventListener("input", () => {
        document.getElementById("measurement-info").hidden = true;
    });