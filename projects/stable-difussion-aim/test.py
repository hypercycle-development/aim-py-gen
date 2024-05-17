import json
import argparse
from diffusers import StableDiffusionPipeline
import time

def run_model():
    model = StableDiffusionPipeline.from_pretrained(
        "CompVis/stable-diffusion-v1-4",)
    model = model.to("mps")  # Apple Metal/GPU
    prompt = "A person is walking in the forest"
    _ = model(prompt, num_inference_steps=3)
    return model

def test_arguments(prompt):
    prompt = "A person is walking in the forest --steps 7 --width 512"
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=int, default=512)
    parser.add_argument("--steps", type=int, default=2)
    args, rest = parser.parse_known_args(prompt.split())
    # Extract the prompt text
    prompt_text = ' '.join(rest)
    model = run_model()
    image = model(prompt_text, num_inference_steps=args.steps, width=args.width).images[0]
    image.save("image_test.png")

if __name__ == '__main__':
    start_time = time.time()
    # Parse the prompt flags
    test_arguments("A person is walking in the forest --steps 7 --width 512")
    end_time = time.time()

    execution_time = end_time - start_time
    print(f"Execution time: {execution_time} seconds")