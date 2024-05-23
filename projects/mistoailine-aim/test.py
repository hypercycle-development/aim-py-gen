from diffusers import ControlNetModel, StableDiffusionXLControlNetPipeline, AutoencoderKL
from diffusers.utils import load_image
from PIL import Image
import torch
import numpy as np
import cv2

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

prompt = "a portrait of a valkyrie with armor and wings, standing in a dark forest, moonlight shining through the trees"
negative_prompt = 'low quality, bad quality, sketches'

image = load_image("https://media.glamour.com/photos/65bfd5acd3d3095e6f23cf10/master/w_2560%2Cc_limit/1463248133")
max_size = 128
image = image.resize((max_size, int(image.size[1] * (max_size / image.size[0]))))
controlnet_conditioning_scale = 0.5

controlnet = ControlNetModel.from_pretrained(
    "TheMistoAI/MistoLine",
    torch_dtype=torch.float32,
    variant="fp16",
).to(device)

vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float32).to(device)

pipe = StableDiffusionXLControlNetPipeline.from_pretrained(
    "stabilityai/stable-diffusion-xl-base-1.0",
    controlnet=controlnet,
    vae=vae,
    torch_dtype=torch.float32,
).to(device)

image = np.array(image)
image = cv2.Canny(image, 100, 200)
image = image[:, :, None]
image = np.concatenate([image, image, image], axis=2)
image = Image.fromarray(image)

images = pipe(
    prompt,
    negative_prompt=negative_prompt,
    image=image,
    controlnet_conditioning_scale=controlnet_conditioning_scale,
    num_inference_steps=3,
).images

images[0].save(f"hug_lab.png")