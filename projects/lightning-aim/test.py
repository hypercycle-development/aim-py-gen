import torch
from diffusers import StableDiffusionXLPipeline, UNet2DConditionModel, EulerDiscreteScheduler
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file
from urllib.parse import quote
import datetime
import os
from PIL import Image

# Cargar modelo
base = "stabilityai/stable-diffusion-xl-base-1.0"
repo = "ByteDance/SDXL-Lightning"
ckpt = "sdxl_lightning_4step_unet.safetensors"  # Usar el ckpt correcto para tu configuración de pasos

# Cargar el modelo UNet
unet = UNet2DConditionModel.from_config(base, subfolder="unet").to("cuda", torch.float16)
unet.load_state_dict(load_file(hf_hub_download(repo, ckpt), device="cuda"))

# Configurar el pipeline
pipe = StableDiffusionXLPipeline.from_pretrained(base, unet=unet, torch_dtype=torch.float16, variant="fp16").to("cuda")

# Asegurarse de que el scheduler usa "trailing" timesteps
pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")

# Definir prompt y generar imagen
prompt = "gato negro programador y hipster"

try:
    # Generar imagen
    image = pipe(prompt, num_inference_steps=4, guidance_scale=0).images[0]

    # Generar un nombre de archivo único usando la fecha y hora actual
    current_time = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    local_image_path = f"generated_image_{current_time}.png"

    # Guardar la imagen localmente
    image.save(local_image_path)

    # Limpiar archivo local
    #os.remove(local_image_path)
except RuntimeError as e:
    print(f"An error occurred: {e}")
    if "CUDA out of memory" in str(e):
        print("Reduce the image size or use a smaller model to avoid running out of memory.")
except Exception as e:
    print(f"An unexpected error occurred: {e}")