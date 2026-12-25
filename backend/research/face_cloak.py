"""Research experiment only: small PGD perturbation against a face recognizer.
Usage: python research/face_cloak.py photo.jpg   (close-up photo, one centred face)"""
import io
import os
import sys

import numpy as np
import torch
import torch.nn.functional as F
from facenet_pytorch import InceptionResnetV1
from PIL import Image, ImageOps

EPS, STEP, STEPS = 8 / 255, 2 / 255, 20
# facenet-pytorch weights are an old pickle format. Loading pickle can run code,
# so only use this with the weights downloaded from the official package.
os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"


def embed(model, x):
    x = F.interpolate(x, size=(160, 160), mode="bilinear", align_corners=False)
    return F.normalize(model((x * 255 - 127.5) / 128.0), dim=1)


def to_tensor(img):
    return torch.from_numpy(np.array(img)).permute(2, 0, 1).float()[None] / 255


def cloak(x, model):
    with torch.no_grad():
        original = embed(model, x)
    start = torch.empty_like(x).uniform_(-EPS, EPS)
    delta = ((x + start).clamp(0, 1) - x).requires_grad_(True)
    for _ in range(STEPS):
        similarity = (embed(model, x + delta) * original).sum()
        grad = torch.autograd.grad(similarity, delta)[0]
        with torch.no_grad():
            delta -= STEP * grad.sign()
            delta.clamp_(-EPS, EPS)
            delta.copy_((x + delta).clamp(0, 1) - x)
    return (x + delta).detach()


def main(path):
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    attacked = InceptionResnetV1(pretrained="vggface2").eval()
    other = InceptionResnetV1(pretrained="casia-webface").eval()

    result = cloak(to_tensor(img), attacked)
    out = Image.fromarray((result[0].permute(1, 2, 0) * 255).round().byte().numpy())
    out.save("cloaked.png")
    buf = io.BytesIO()
    out.save(buf, "JPEG", quality=75)
    jpeg = Image.open(buf).convert("RGB")

    print("Similarity to original (1.0 = same, lower = more disrupted)")
    with torch.no_grad():
        for name, model in [("attacked model", attacked), ("unseen model", other)]:
            base = embed(model, to_tensor(img))
            for label, version in [("PNG", out), ("JPEG 75", jpeg)]:
                score = (embed(model, to_tensor(version)) * base).sum().item()
                print(f"  {name:15} {label:8} {score:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])