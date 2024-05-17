# precache_model.py
import os
from diffusers import StableDiffusionPipeline

def precache_model():
    print("Pre-caching the model...")
    MODEL_NAME = "CompVis/stable-diffusion-v1-4"
    print("CACHE_DIR:", os.getenv("CACHE_DIR", "./models"))
    StableDiffusionPipeline.from_pretrained(
        MODEL_NAME
    )
    print("Model pre-cached successfully.")

if __name__ == "__main__":
    precache_model()