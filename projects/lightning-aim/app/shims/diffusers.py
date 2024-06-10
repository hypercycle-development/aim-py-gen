import base64
import torch
import io
from diffusers import (
    AutoPipelineForText2Image,
    StableDiffusionXLPipeline,
    UNet2DConditionModel,
    EulerDiscreteScheduler
)
import base64
from PIL import Image
from diffusers import (
    StableDiffusionXLPipeline
)

from huggingface_hub import hf_hub_download
from safetensors.torch import load_file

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

class SdXlLightning():
    def __init__(self):
        self.base = "stabilityai/stable-diffusion-xl-base-1.0"
        self.repo = "ByteDance/SDXL-Lightning"
        self.ckpt = "sdxl_lightning_4step_unet.safetensors"

        self.unet = UNet2DConditionModel.from_config(
            self.base,
            subfolder="unet"
        ).to("cuda", torch.float16)
        self.unet.load_state_dict(
            load_file(
                hf_hub_download(self.repo, self.ckpt),
                device="cuda"
            )
        )
        self.model = StableDiffusionXLPipeline.from_pretrained(
            self.base,
            torch_dtype=torch.float16,
            variant="fp16"
        )
        self.model.to('cuda')
        self.model.scheduler = EulerDiscreteScheduler.from_config(
            self.model.scheduler.config, timestep_spacing="trailing"
        )

    def generate(self, prompt, width=256, height=256):
        try:
            image = self.model(prompt, num_inference_steps=4, guidance_scale=0, width=width, height=height).images[0]
            buffered = io.BytesIO()
            image.save(buffered, format="PNG")
            img_str = base64.urlsafe_b64encode(buffered.getvalue())
            return img_str.decode("utf-8"), len(prompt.split())
        except RuntimeError as e:
            print(f"An error occurred: {e}")
            if "CUDA out of memory" in str(e):
                return "Reduce the image size or use a smaller model to avoid running out of memory.", 0
            
        except Exception as e:
            print(f"An error occurred: {e}")
            return "Something happened.", 0