"""Run face_cloak on every photo in a folder. Usage: python research/batch_test.py photos"""
import csv, io, sys
from pathlib import Path
import torch
from facenet_pytorch import InceptionResnetV1
from PIL import Image, ImageOps
from face_cloak import cloak, embed, to_tensor

attacked = InceptionResnetV1(pretrained="vggface2").eval()
unseen = InceptionResnetV1(pretrained="casia-webface").eval()
out_dir = Path("cloaked_photos")
out_dir.mkdir(exist_ok=True)

with open("results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "attacked_png", "unseen_png", "unseen_jpeg75"])
    for path in sorted(Path(sys.argv[1]).iterdir()):
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        arr = cloak(to_tensor(img), attacked)[0].permute(1, 2, 0) * 255
        out = Image.fromarray(arr.round().byte().numpy())
        out.save(out_dir / f"{path.stem}.png")
        buf = io.BytesIO()
        out.save(buf, "JPEG", quality=75)
        jpg = Image.open(buf).convert("RGB")
        with torch.no_grad():
            def score(model, version):
                return round((embed(model, to_tensor(version)) * embed(model, to_tensor(img))).sum().item(), 3)
            row = [path.name, score(attacked, out), score(unseen, out), score(unseen, jpg)]
        w.writerow(row)
        print(row)