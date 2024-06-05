import base64
import torch
import io
from diffusers import AutoPipelineForText2Image
from PIL import Image
import numpy as np
import datetime

from diffusers import (
    StableDiffusionXLPipeline,
    KDPM2AncestralDiscreteScheduler,
    AutoencoderKL
)


class AutoPipeline:
    def __init__(self):
        self.model = AutoPipelineForText2Image.from_pretrained(
            "runwayml/stable-diffusion-v1-5",
            torch_dtype=torch.float32,
            use_safetensors=True,
        )
    
    def generate(self, prompt):
        image = self.model(prompt, num_inference_steps=25).images[0]
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.urlsafe_b64encode(buffered.getvalue())
        return img_str.decode("utf-8"), len(' '.split(prompt))

class MobiusXLPipeline():
    def __init__(self):
        torch.backends.cudnn.benchmark = True
        torch.backends.cudnn.deterministic = False
        self.model = StableDiffusionXLPipeline.from_pretrained(
            "Corcelio/mobius",
            vae=AutoencoderKL.from_pretrained(
                "madebyollin/sdxl-vae-fp16-fix",
                torch_dtype=torch.float16
            ),
            torch_dtype=torch.float16
        )
        self.model.scheduler = KDPM2AncestralDiscreteScheduler.from_config(self.model.scheduler.config)
        self.model.to('cuda')


    def generate(self, prompt):
        try:
            image = self.model(
                prompt,
                negative_prompt="",
                width=1024,
                height=1024,
                guidance_scale=7,
                num_inference_steps=30,
                clip_skip=3
            ).images[0]

            buffered = io.BytesIO()
            image.save(buffered, format="PNG")
            img_str = base64.urlsafe_b64encode(buffered.getvalue())
            return img_str.decode("utf-8"), len(prompt.split())
        except RuntimeError as e:
            print(f"An error occurred: {e}")
            if "CUDA out of memory" in str(e):
                print("Reduce the image size or use a smaller model to avoid running out of memory.")
        except Exception as e:
            print(f"An error occurred: {e}")