import base64
import torch
import io
from diffusers import AutoPipelineForText2Image, DiffusionPipeline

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

class AnimagineXl():
    def __init__(self):
        self.model = DiffusionPipeline.from_pretrained(
            "cagliostrolab/animagine-xl-3.1",
            torch_dtype=torch.float16,
            use_safetensors=True,
        )
        self.model.to('cuda')

    
    def generate(self, prompt, 
        negative_prompt="nsfw, lowres, (bad), text, error, fewer, extra, missing, worst quality, jpeg artifacts, low quality, watermark, unfinished, displeasing, oldest, early, chromatic aberration, signature, extra digits, artistic error, username, scan, [abstract]"
    ):
        image = self.model(
            prompt,
            negative_prompt=negative_prompt,
            width=832,
            height=1216,
            guidance_scale=7,
            num_inference_steps=30,
            clip_skip=3
        ).images[0]

        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.urlsafe_b64encode(buffered.getvalue())
        return img_str.decode("utf-8"), len(' '.split(prompt))