from transformers import pipeline
import scipy
import base64
from urllib.parse import quote
import datetime

# Generate the audio using the text-to-audio pipeline
synthesiser = pipeline("text-to-audio", "facebook/musicgen-small")
music = synthesiser("lo-fi music with a soothing melody", forward_params={"do_sample": True})

# Save the generated audio to a local file
current_time = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
local_audio_path = f"generated_{current_time}.wav"
scipy.io.wavfile.write(local_audio_path, rate=music["sampling_rate"], data=music["audio"])

# Encode the audio file to base64
with open(local_audio_path, "rb") as audio_file:
    encoded_string = base64.b64encode(audio_file.read()).decode('utf-8')

# Print the base64 encoded audio
print(f"Base64 Encoded Audio: {encoded_string}")