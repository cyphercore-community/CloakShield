import io
import json
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from app.utils import read_and_validate_file
from app.osint_shield import scan_and_clean_image
from app.ai_protect import protect_image, protect_audio

app = FastAPI(title="CloakShield API", version="1.0.0")

# Allow Rubab's frontend (localhost & Vercel) to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Privacy-Report"],
)

@app.get("/health")
def health_check():
    return {"status": "online", "service": "CloakShield"}

@app.post("/api/protect-image")
async def api_protect_image(
    file: UploadFile = File(...),
    remove_metadata: bool = Form(True),
    blur_sensitive: bool = Form(True),
    ai_protection: bool = Form(False),
):
    image_bytes = await read_and_validate_file(file, kind="image")
    cleaned_bytes, report = scan_and_clean_image(
        image_bytes,
        remove_metadata=remove_metadata,
        blur_sensitive=blur_sensitive
    )

    if ai_protection:
        cleaned_bytes = protect_image(cleaned_bytes)
        report["ai_protection_applied"] = True
    else:
        report["ai_protection_applied"] = False

    return StreamingResponse(
        io.BytesIO(cleaned_bytes),
        media_type="image/png",
        headers={
            "Content-Disposition": "attachment; filename=cloakshield_protected.png",
            "X-Privacy-Report": json.dumps(report),
        },
    )

@app.post("/api/protect-audio")
async def api_protect_audio(file: UploadFile = File(...)):
    audio_bytes = await read_and_validate_file(file, kind="audio")
    protected_bytes = protect_audio(audio_bytes)

    return StreamingResponse(
        io.BytesIO(protected_bytes),
        media_type="audio/wav",
        headers={
            "Content-Disposition": "attachment; filename=cloakshield_protected.wav"
        },
    )