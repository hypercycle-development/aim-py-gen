import torch
import torchaudio
import subprocess
import base64
import numpy as np
import tempfile
from scipy.io.wavfile import read

def base64_to_wav(data):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as file:
        file.write(base64.urlsafe_b64decode(data))
    return file.name

def wav_to_base64(filename):
    with open(filename, "rb") as file:
        data = file.read()
    return base64.urlsafe_b64encode(data).decode("utf-8")

def wav_to_torch(data):
    sampling_rate, data = read(base64_to_wav(data))
    if data.dtype == np.int32:
        norm_fix = 2 ** 31
    elif data.dtype == np.int16:
        norm_fix = 2 ** 15
    elif data.dtype == np.float16 or data.dtype == np.float32:
        norm_fix = 1.
    else:
        raise NotImplemented(f"Provided data dtype not supported: {data.dtype}")
    audio = torch.FloatTensor(data.astype(np.float32)) / norm_fix
    return audio.unsqueeze(0), None

def torch_to_wav(result):
    with tempfile.NamedTemporaryFile(suffix=".wav") as file:
        torchaudio.save(file.name, result.squeeze(0).cpu(), 24000)
        duration = float(subprocess.check_output(["soxi", "-D", file.name]))
        return base64.urlsafe_b64encode(file.read()).decode("utf-8"), duration * 4

def base64_to_file(filename, data):
    with open(filename, "wb") as outf:
        outf.write(base64.urlsafe_b64decode(data))
        outf.flush()