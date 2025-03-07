# precache_model.py
import os
import torch
import shims

from shims.transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig


CACHE_DIR = "/opt/aim/huggingface"


def precache_model():
    print("Pre-caching the model...")
    MODEL_NAME = "Qwen/QwQ-32B"
    print("CACHE_DIR:", os.getenv("CACHE_DIR", CACHE_DIR))
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,  # Use float16 for compute
        bnb_4bit_quant_type="nf4",             # Use nf4 quantization (normal float 4-bit)
        bnb_4bit_use_double_quant=True,    
    )
    AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.float16,
        use_safetensors=True,
        device_map="cuda",
        cache_dir=CACHE_DIR,
        low_cpu_mem_usage=True,
        quantization_config=quantization_config
    )
    AutoTokenizer.from_pretrained(MODEL_NAME, cache_dir=CACHE_DIR)
    print("Model pre-cached successfully.")

if __name__ == "__main__":
    precache_model()
