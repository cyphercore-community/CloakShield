"""EXPERIMENTAL face cloaking. Not proven protection, and not tested against deepfakes."""
import io
import os
from functools import lru_cache

import numpy as np
import torch
import torch.nn.functional as F
from facenet_pytorch import MTCNN, InceptionResnetV1
from fastapi import HTTPException
from PIL import Image, ImageOps

EPS, STEP, STEPS = 8 / 255, 2 / 255, 20
# facenet-pytorch weights are pickle files: only use the official downloads.
os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"


@lru_cache(maxsize=1)
def _models():
    return MTCNN(keep_all=True), InceptionResnetV1(pretrained="vggface2").eval()


def _embed(model, x):
    x = F.interpolate(x, size=(160, 160), mode="bilinear", align_corners=False)
    return F.normalize(model((x * 255 - 127.5) / 128.0), dim=1)


def _cloak(x, model):
    with torch.no_grad():
        original = _embed(model, x)
    start = torch.empty_like(x).uniform_(-EPS, EPS)
    delta = ((x + start).clamp(0, 1) - x).requires_grad_(True)
    for _ in range(STEPS):
        similarity = (_embed(model, x + delta) * original).sum()
        grad = torch.autograd.grad(similarity, delta)[0]
        with torch.no_grad():
            delta -= STEP * grad.sign()
            delta.clamp_(-EPS, EPS)
            delta.copy_((x + delta).clamp(0, 1) - x)
    return (x + delta).detach()


def protect_image(image_bytes: bytes) -> bytes:
    detector, model = _models()
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes))).convert("RGB")
    boxes, _ = detector.detect(img)
    if boxes is None:
        raise HTTPException(422, "No face found. Turn off AI protection for this image.")
    out = img.copy()
    for box in boxes:
        left, top, right, bottom = (int(v) for v in box)
        area = (max(left, 0), max(top, 0), min(right, img.width), min(bottom, img.height))
        x = torch.from_numpy(np.array(img.crop(area))).permute(2, 0, 1).float()[None] / 255
        face = _cloak(x, model)[0].permute(1, 2, 0) * 255
        out.paste(Image.fromarray(face.round().byte().numpy()), area[:2])
    out.info = {}  # drop metadata
    buf = io.BytesIO()
    out.save(buf, "PNG")
    return buf.getvalue()


def protect_audio(audio_bytes: bytes) -> bytes:
    raise HTTPException(501, "Audio protection is not available yet.")