import base64
import json
import subprocess
import base64
import requests
import shims

import torch
from diffusers import PixArtSigmaPipeline
import datetime
import os

def generate_image_test():
    #device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    weight_dtype = torch.float16

    pipe = PixArtSigmaPipeline.from_pretrained(
        "PixArt-alpha/PixArt-Sigma-XL-2-1024-MS",
        torch_dtype=weight_dtype,
        use_safetensors=True,
    )
    pipe.transformer = torch.compile(pipe.transformer, mode="reduce-overhead", fullgraph=True)
    pipe.enable_model_cpu_offload()

    prompt = "Gengar, un Pokémon fantasma púrpura con una sonrisa maliciosa, ojos rojos brillantes, cuerpo redondeado, patas y brazos cortos, y una atmósfera espeluznante."
    image = pipe(prompt, height=512, width=512, num_inference_steps=10).images[0]

    # Generate a unique filename using the current date and time
    current_time = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    local_image_path = f"generated_image_{current_time}.png"

    image_base64 = base64.b64encode(image.tobytes()).decode('utf-8')



if __name__ =='__main__':
    generate_image_test()
