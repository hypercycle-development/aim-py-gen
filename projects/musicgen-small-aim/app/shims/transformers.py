import base64
import datetime
import os
import scipy
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

class AutoModel:
    def __init__(self, modelname):
        self.tokenizer = AutoTokenizer.from_pretrained(modelname, use_fast=True)
        self.model = AutoModelForCausalLM.from_pretrained(modelname,
                            use_safetensors=True, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True)
        
    def generate(self, inputdata):
        request = self.tokenizer.encode(inputdata, return_tensors="pt")
        outputs = self.model.generate(request, max_length=200, num_return_sequences=1)
        result = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return result, len(' '.split(inputdata))

class FacebookMusicGenSmall():
    def __init__(self):
        self.model_id = "facebook/musicgen-small"
        self.model = pipeline("text-to-audio", self.model_id)
        
    def generate(self, prompt, tokens=320) -> str:
        music = self.model(prompt, forward_params={"do_sample": True, "max_new_tokens": tokens})
        # Save the generated audio to a local file
        current_time = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        local_audio_path = f"generated_{current_time}.wav"
        scipy.io.wavfile.write(local_audio_path, rate=music["sampling_rate"], data=music["audio"])

        # Encode the audio file to base64
        with open(local_audio_path, "rb") as audio_file:
            encoded_string = base64.b64encode(audio_file.read()).decode('utf-8')

        os.remove(local_audio_path)
        
        return encoded_string

    