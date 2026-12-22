from fastapi import UploadFile, HTTPException

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_AUDIO_SIZE = 15 * 1024 * 1024  # 15 MB

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_AUDIO_TYPES = {"audio/mpeg", "audio/wav", "audio/x-wav", "audio/ogg"}

async def read_and_validate_file(file: UploadFile, kind: str = "image") -> bytes:
    allowed = ALLOWED_IMAGE_TYPES if kind == "image" else ALLOWED_AUDIO_TYPES
    max_size = MAX_IMAGE_SIZE if kind == "image" else MAX_AUDIO_SIZE

    if file.content_type not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported {kind} type: {file.content_type}"
        )

    data = await file.read()
    if len(data) > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Max allowed is {max_size // (1024 * 1024)} MB."
        )
    return data