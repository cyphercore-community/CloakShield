import io
from pathlib import Path
import numpy as np
import torch
from facenet_pytorch import InceptionResnetV1
from PIL import Image
from face_cloak import cloak, embed, to_tensor

root = Path.home() / "scikit_learn_data" / "lfw_home" / "lfw_funneled"
people = sorted(p for p in root.iterdir() if p.is_dir() and len(list(p.glob("*.jpg"))) > 1)
people = people[::len(people) // 20][:20]

attacked = InceptionResnetV1(pretrained="vggface2").eval()
unseen = InceptionResnetV1(pretrained="casia-webface").eval()

def load(path):
    return Image.open(path).convert("RGB").crop((45, 45, 205, 205))

def vector(img):
    with torch.no_grad():
        return embed(unseen, to_tensor(img))[0].numpy()

known, clean, protected = [], [], []
for person in people:
    first, second = sorted(person.glob("*.jpg"))[:2]
    img = load(first)
    arr = cloak(to_tensor(img), attacked)[0].permute(1, 2, 0) * 255
    buf = io.BytesIO()
    Image.fromarray(arr.round().byte().numpy()).save(buf, "JPEG", quality=75)
    known.append(vector(load(second)))
    clean.append(vector(img))
    protected.append(vector(Image.open(buf).convert("RGB")))
    print("done", person.name)

known = np.array(known)
scores = np.array(clean) @ known.T
threshold = np.quantile(scores[~np.eye(len(people), dtype=bool)], 0.99)
before = (np.diag(scores) > threshold).sum()
after = (np.diag(np.array(protected) @ known.T) > threshold).sum()
print(f"threshold={threshold:.3f}")
print(f"matched before protection: {before}/{len(people)}")
print(f"matched after protection + JPEG: {after}/{len(people)}")