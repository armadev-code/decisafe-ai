from io import BytesIO

import soundfile as sf

from fastapi import FastAPI, File, UploadFile, HTTPException

from ml.predict import predict_sound

app=FastAPI(
    title="DeciSafe AI",
    description="AI-powered acoustic analysis and noise exposure assessment",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "project":"DeciSafe AI",
        "status":"running",
        "version":"1.0.0"
    }


@app.get("/health")
def health_check():
    return{
        "status":"healthy"
    }


@app.post("/predict")
def predict_audio(file: UploadFile = File(...)):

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