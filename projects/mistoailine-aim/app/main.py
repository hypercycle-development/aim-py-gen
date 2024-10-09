import argparse
import base64
import os
import io
import subprocess
import tempfile
import json

import torch
from diffusers import ControlNetModel, StableDiffusionXLControlNetPipeline, AutoencoderKL
from diffusers.utils import load_image
from PIL import Image
import numpy as np
import cv2


from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri


PORT = int(os.environ.get("PORT", "4001"))

class MistoailineAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.manifest = json.loads('{"name": "ControlNetModel, StableDiffusionXLControlNetPipeline, AutoencoderKL", "short_name": "misto", "version": "0.1", "documentation_url": "https://huggingface.co/TheMistoAI/MistoLine", "license": "Open", "terms_of_service": "https://example.com/tos"}')
        # Configura el dispositivo para usar GPU si está disponible
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        
        # Inicializa los modelos
        self.controlnet_conditioning_scale = 0.5

        self.controlnet = ControlNetModel.from_pretrained(
            "TheMistoAI/MistoLine",
            torch_dtype=self.torch_dtype,
            variant="fp16",
        ).to(self.device)
        torch.cuda.empty_cache()
        
        self.vae = AutoencoderKL.from_pretrained(
            "madebyollin/sdxl-vae-fp16-fix", torch_dtype=self.torch_dtype
        ).to(self.device)
        torch.cuda.empty_cache()
        
        self.model = StableDiffusionXLControlNetPipeline.from_pretrained(
            "stabilityai/stable-diffusion-xl-base-1.0",
            controlnet=self.controlnet,
            vae=self.vae,
            torch_dtype=self.torch_dtype,
        ).to(self.device)
        torch.cuda.empty_cache()


    async def generate_image(self, prompt, image_url):
    
        # Parse the prompt flags
        parser = argparse.ArgumentParser()
        parser.add_argument("--width", type=int, default=512)
        parser.add_argument("--height", type=int, default=512)
        parser.add_argument("--steps", type=int, default=30)  # Default to 30 steps for better quality
        args, rest = parser.parse_known_args(prompt.split())

        # Extract the prompt text
        prompt_text = ' '.join(rest)
        
        image = load_image(image_url)
        image = image.resize((args.width, args.height))  # Resize image to requested dimensions
        
        # Convert image for processing
        image = np.array(image)
        image = cv2.Canny(image, 100, 200)
        image = image[:, :, None]
        image = np.concatenate([image, image, image], axis=2)
        image = Image.fromarray(image)

        # Generate the image
        generated_images = self.model(
            prompt_text,
            negative_prompt='low quality, bad quality, sketches',
            image=image,
            controlnet_conditioning_scale=self.controlnet_conditioning_scale,
            num_inference_steps=args.steps,
        ).images

        generated_image = generated_images[0]
        
        # Convert the image to a byte array and encode it as base64
        image_byte_array = io.BytesIO()
        #generated_image.save(image_byte_array, format="PNG")  # Save as PNG
        image_base64 = base64.b64encode(image_byte_array.getvalue()).decode("utf-8")

        # Return the cost and image as a base64 string
        return image_base64, 0
        

    @aim_uri(
            uri="/generate",
            methods=["POST"],
            endpoint_manifest={
                "input_headers": {},
                "documentation": "Enter a question and get an answer."
            },
        )
    async def Generate(self, request):
        body = await request.json()
        prompt = body["prompt"]
        image_url = body["image_url"]

        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        response, cost = await self.generate_image(prompt, image_url)
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"result": response}, costs=costs
        )

def main():
    app = MistoailineAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()