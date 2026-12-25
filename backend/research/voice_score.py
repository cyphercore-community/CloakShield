import sys
import soundfile as sf
import torch
import torchaudio
from speechbrain.inference.speaker import SpeakerRecognition
from speechbrain.utils.fetching import LocalStrategy

model = SpeakerRecognition.from_hparams(
    source="speechbrain/spkrec-ecapa-voxceleb",
    savedir="ecapa_model",
    local_strategy=LocalStrategy.COPY,
)

def load(path):
    data, rate = sf.read(path, dtype="float32", always_2d=True)
    wav = torch.from_numpy(data.mean(axis=1))
    return torchaudio.functional.resample(wav, rate, 16000).unsqueeze(0)

score, same = model.verify_batch(load(sys.argv[1]), load(sys.argv[2]))
print(f"score={score.item():.3f} same_speaker={bool(same.item())}")