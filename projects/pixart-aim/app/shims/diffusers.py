import base64
import torch
import io
from diffusers import AutoPipelineForText2Image, PixArtSigmaPipeline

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

class PixartSigmaPipeline:
    def __init__(self):

        self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        self.weight_dtype = torch.float16

        self.model = PixArtSigmaPipeline.from_pretrained(
            "PixArt-alpha/PixArt-Sigma-XL-2-1024-MS",
            torch_dtype=self.weight_dtype,
            use_safetensors=True,
        )
        self.model.transformer = torch.compile(self.model.transformer, mode="reduce-overhead", fullgraph=True)
        self.model.enable_model_cpu_offload()
    
    def run_generation(self, prompt):
        image = self.model(prompt, height=512, width=512, num_inference_steps=10).images[0]
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.urlsafe_b64encode(buffered.getvalue())
        return img_str.decode("utf-8"), len(' '.split(prompt))