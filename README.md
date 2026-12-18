<p align="center">
  <img src="assets/cover.png" alt="DeciSafe AI" width="600">
</p>

# DeciSafe AI

### AI-Powered Environmental Sound Recognition and Noise Exposure Assessment

**FRONTIER//26 — SHIP | International AI Buildathon**

DeciSafe AI is an AI-powered web application designed to help people
understand their acoustic surroundings, recognize environmental sounds
and make more informed decisions about noise exposure and hearing protection.

## Live Demo

🌐 **[Launch DeciSafe AI](https://decisafe-ai.onrender.com)**

Experience real-time sound recognition, acoustic analysis
and interactive noise exposure simulations directly
in your browser.

> **Hosting Notice**
>
> DeciSafe AI is hosted on Render's free tier.
> After 15 minutes of inactivity, the server automatically
> enters sleep mode. The first request may take approximately
> 60 seconds while the service restarts.
>
> Thank you for your patience.

## The Problem

Every day, people encounter potentially harmful noise from construction
equipment, industrial machinery, traffic, entertainment venues and
other environmental sources.

Many individuals are unaware of how sound intensity, exposure duration
and distance from a noise source can contribute to hearing damage.

Even when people have access to sound level measurements, interpreting
these values and deciding what precautions to take can be challenging.

## Our Solution

DeciSafe AI combines machine learning, acoustic signal processing
and noise exposure calculations within a single web application.

The project aims to bridge the gap between measuring sound and
understanding its potential impact on hearing health.

Users can record environmental sounds, upload audio files, identify
sound sources using AI and simulate different exposure scenarios.
The application provides practical recommendations based on the
sound source, estimated exposure dose and surrounding environment.

The long-term goal is to make noise awareness and preventive
hearing protection more accessible in everyday life and workplaces.

## Key Features

- **AI Sound Recognition** — Identifies ten environmental sound categories.
- **Microphone Analysis** — Records five-second audio samples with user permission.
- **Audio Upload** — Analyzes WAV files and identifies sound sources.
- **Live Visualization** — Displays real-time waveforms and digital sound levels.
- **Acoustic Analysis** — Calculates RMS, peak and A-weighted audio levels.
- **Reference Calibration** — Supports experimental environmental dBA estimation.
- **Exposure Simulation** — Estimates noise exposure dose using NIOSH guidelines.
- **Distance Analysis** — Estimates sound levels at different outdoor distances.
- **Protection Guidance** — Provides context-aware recommendations.

## How It Works

1. Record an environmental sound or upload a WAV file.
2. Analyze the audio using the trained machine learning model.
3. Review the predicted sound source and digital audio measurements.
4. Transfer the prediction to the exposure simulation.
5. Enter or review the environmental sound level, duration, distance and environment.
6. Explore exposure estimates and practical protective recommendations.

Users can also run simulations independently without recording audio.

## Machine Learning

The classification model was trained using the UrbanSound8K dataset,
which contains 8,732 audio samples across ten environmental sound classes.

A total of 106 acoustic features were extracted using Librosa,
including MFCCs, temporal features, spectral features and energy measurements.

Random Forest, Extra Trees and Support Vector Machine models were
evaluated during development. SVM was selected after model comparison
and hyperparameter optimization.

| Metric | Result |
|---|---:|
| Final Model | Support Vector Machine |
| Sound Classes | 10 |
| Acoustic Features | 106 |
| Test Samples | 1,653 |
| Accuracy | **76.16%** |
| Macro F1 Score | **77.11%** |

Results are based on the project's held-out test split rather than
the official ten-fold UrbanSound8K benchmark protocol.

The application performs sound classification without external AI APIs.

## Technologies

| Area | Technologies |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Frontend | HTML5, CSS3, JavaScript |
| Machine Learning | Scikit-learn, Joblib |
| Audio Processing | Librosa, SoundFile, Web Audio API |
| Data Processing | NumPy, Pandas, SciPy |
| Visualization | Canvas API, SVG, Matplotlib |
| Version Control | Git, GitHub |

## Installation

Python 3.14 is recommended.

Clone the repository and open the project directory.

```bash
git clone https://github.com/armadev-code/decisafe-ai.git
cd decisafe-ai
python -m venv .venv
```

Activate the virtual environment.

**Windows — Command Prompt**

```cmd
.venv\Scripts\activate.bat
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

Install dependencies and start the application.

```bash
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

- Application: http://127.0.0.1:8000/app/
- API Documentation: http://127.0.0.1:8000/docs

The trained model is included in the repository.
Downloading the original training dataset is unnecessary for inference.

## Privacy and Limitations

Microphone recording requires user permission and is limited to
five seconds. Audio is sent to the backend when analysis is requested.
The application does not intentionally retain recordings or use them
for model retraining.

The current model recognizes ten sound categories and may incorrectly
classify unfamiliar sounds.

Digital sound levels (dBFS) cannot independently determine actual
environmental sound pressure levels (dBA). Reference-based calibration
is experimental and has not been professionally validated.

Outdoor distance estimates assume ideal acoustic conditions.

> **Disclaimer:** DeciSafe AI is an educational and experimental
> prototype intended to promote noise awareness. It is not a certified
> sound level meter, medical device or professional occupational
> safety assessment tool.

## AI-Assisted Development

ChatGPT was used for brainstorming, programming assistance,
debugging, technical guidance, interface design and documentation.

The sound classification model was trained specifically for this
project using Scikit-learn and UrbanSound8K.

## References

- [UrbanSound8K — Zenodo](https://zenodo.org/records/1203745)
- [UrbanSound8K — Official Website](https://urbansounddataset.weebly.com/urbansound8k.html)
- [CDC/NIOSH — Understanding Noise Exposure](https://www.cdc.gov/niosh/noise/prevent/understand.html)
- [Librosa Documentation](https://librosa.org/)
- [Scikit-learn Documentation](https://scikit-learn.org/)

Salamon, J., Jacoby, C., & Bello, J. P. (2014).
*A Dataset and Taxonomy for Urban Sound Research.*
22nd ACM International Conference on Multimedia.

## License

The original source code is distributed under the MIT License.
The trained model is excluded from the MIT License.

See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md)
for licensing details and third-party acknowledgements.

## Developer

**Arda Mazlum — ArdumDev**  
Computer Engineering Student  
Selçuk University, Türkiye

Solo Developer — Machine Learning, Backend, Frontend,
Audio Processing, Testing and Documentation.

---

Developed for **FRONTIER//26 — SHIP Buildathon**.