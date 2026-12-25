from pathlib import Path
from PIL import Image
from sklearn.datasets import fetch_lfw_people

fetch_lfw_people()  # downloads the dataset on the first run
root = Path.home() / "scikit_learn_data" / "lfw_home" / "lfw_funneled"
people = sorted(p for p in root.iterdir() if p.is_dir())

Path("photos").mkdir(exist_ok=True)
for i, person in enumerate(people[::len(people) // 20][:20], 1):
    img = Image.open(sorted(person.glob("*.jpg"))[0])
    img.crop((45, 45, 205, 205)).save(f"photos/face{i}.jpg", quality=95)
print("Saved 20 faces")