import torch
from urllib.parse import quote
import datetime
import os
from PIL import Image
import numpy as np

from diffusers import (
    StableDiffusionXLPipeline,
    KDPM2AncestralDiscreteScheduler,
    AutoencoderKL
)


torch.backends.cudnn.benchmark = True
torch.backends.cudnn.deterministic = False

vae = AutoencoderKL.from_pretrained(
    "madebyollin/sdxl-vae-fp16-fix",
    torch_dtype=torch.float16
)

pipe = StableDiffusionXLPipeline.from_pretrained(
    "Corcelio/mobius",
    vae=vae,
    torch_dtype=torch.float16
)
pipe.scheduler = KDPM2AncestralDiscreteScheduler.from_config(pipe.scheduler.config)
pipe.to('cuda')

prompt = "a humongous cosmic godlike dog pees on the milky way while the universe unfolds around it in an explosion of color"
negative_prompt = ""

try:
    image = pipe(
        prompt,
        negative_prompt=negative_prompt,
        width=1024,
        height=1024,
        guidance_scale=7,
        num_inference_steps=30,
        clip_skip=3
    ).images[0]

    image_array = np.array(image)
    image_array = np.nan_to_num(image_array, nan=0.0, posinf=0.0, neginf=0.0)
    image_array = np.clip(image_array, 0, 255)

    image = Image.fromarray(image_array.astype(np.uint8))

    current_time = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    local_image_path = f"generated_image_{current_time}.png"

    image.save(local_image_path)

    os.remove(local_image_path)

except RuntimeError as e:
    print(f"An error occurred: {e}")
    if "CUDA out of memory" in str(e):
        print("Reduce the image size or use a smaller model to avoid running out of memory.")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
