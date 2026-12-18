from io import BytesIO

import soundfile as sf
from fastapi.responses import RedirectResponse

from fastapi import FastAPI, File, UploadFile, HTTPException

from ml.predict import predict_sound

from typing import Literal
from pydantic import BaseModel, Field
from pathlib import Path
from fastapi.staticfiles import StaticFiles

from backend.recommendations import (
    assess_exposure,
    get_sound_recommendation,
    get_distance_recommendation
)

app=FastAPI(
    title="DeciSafe AI",
    description="AI-powered acoustic analysis and noise exposure assessment",
    version="1.0.0"
)


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/app/")


@app.get("/health")
def health_check():
    return{
        "status":"healthy"
    }


@app.post("/predict")
def predict_audio(file: UploadFile = File(...)):
        # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".wav"):
        raise HTTPException(
            status_code=400,
            detail="Only .wav files are allowed."
        )

    # Limit uploaded audio to 5 MB
    max_size = 5 * 1024 * 1024
    content = file.file.read(max_size + 1)

    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 5 MB."
        )

    audio_file = BytesIO(content)

    # Validate audio format
    try:
        info = sf.info(audio_file)
    except sf.LibsndfileError:
        raise HTTPException(
            status_code=400,
            detail="Invalid audio file."
        )

    if info.format != "WAV":
        raise HTTPException(
            status_code=400,
            detail="Only WAV files are supported."
        )

    if not 0 < info.duration <= 10:
        raise HTTPException(
            status_code=400,
            detail="Audio duration must be between 0 and 10 seconds."
        )

    audio_file.seek(0)

    # Predict sound source
    prediction = predict_sound(audio_file)

    return {
        "filename": file.filename,
        "predicted_class": str(prediction),
        "status": "success"
    }


class AnalysisRequest(BaseModel):
    decibel: float = Field(ge=0, le=140)
    duration_minutes: float = Field(gt=0, le=1440)
    distance: float = Field(gt=0, le=10000)
    environment: Literal["indoor", "outdoor"]
    sound_class: Literal[
        "air_conditioner",
        "car_horn",
        "children_playing",
        "dog_bark",
        "drilling",
        "engine_idling",
        "gun_shot",
        "jackhammer",
        "siren",
        "street_music",
        "unknown"
    ]
    measurement_type: Literal["simulation", "calibrated"]


@app.post("/analyze")
def analyze_exposure(data: AnalysisRequest):

    exposure = assess_exposure(
        data.decibel,
        data.duration_minutes
    )

    sound_recommendation = get_sound_recommendation(
        data.sound_class,
        data.decibel,
        exposure["exposure_dose"]
    )

    distance_analysis = get_distance_recommendation(
        data.decibel,
        data.distance,
        data.environment
    )

    return {
        "status": "success",
        "sound_class": data.sound_class,
        "measurement_type": data.measurement_type,
        "exposure_analysis": exposure,
        "sound_recommendation": sound_recommendation,
        "distance_analysis": distance_analysis
    }



BASE_DIR =Path(__file__).resolve().parent.parent
FRONTEND_DIR=BASE_DIR / "frontend"


app.mount(
    "/app",
    StaticFiles(directory=FRONTEND_DIR,html=True),
    name="frontend"
)