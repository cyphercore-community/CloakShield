"""
EXPERIMENTAL BASELINE, NOT REAL PROTECTION.
Adds faint random noise. It has not been shown to stop face recognition,
deepfakes or voice cloning. It only proves the pipeline works end to end.
"""
import io

import numpy as np
import soundfile as sf
from PIL import Image, ImageOps

IMAGE_STRENGTH = 3       # max change per pixel channel (0-255)
AUDIO_STRENGTH = 0.002   # max change per sample (-1.0 to 1.0)


def protect_image(image_bytes: bytes) -> bytes:
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes))).convert("RGBA")
    pixels = np.array(img).astype(np.int16)
    noise = np.random.randint(-IMAGE_STRENGTH, IMAGE_STRENGTH + 1, pixels[..., :3].shape)
    pixels[..., :3] = np.clip(pixels[..., :3] + noise, 0, 255)

    clean = Image.fromarray(pixels.astype(np.uint8), "RGBA")  # carries no metadata
    out = io.BytesIO()
    clean.save(out, format="PNG")
    return out.getvalue()


def protect_audio(audio_bytes: bytes) -> bytes:
    data, rate = sf.read(io.BytesIO(audio_bytes), dtype="float32")
    noise = np.random.uniform(-AUDIO_STRENGTH, AUDIO_STRENGTH, data.shape)
    out = io.BytesIO()
    sf.write(out, np.clip(data + noise, -1.0, 1.0), rate, format="WAV", subtype="PCM_16")
    return out.getvalue()