import base64
import os
import subprocess
import tempfile
import json
import io
import argparse

from diffusers import StableDiffusionPipeline
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri, to_async

PORT = int(os.environ.get("PORT", "4008"))


class StableDifussionAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = StableDiffusionPipeline.from_pretrained(
            "CompVis/stable-diffusion-v1-4",)
        self.model = self.model.to("mps")#Apple Metal/GPU
        prompt = "A person is walking in the forest"
        _ = self.model(prompt, num_inference_steps=3)

        self.manifest = json.loads(
            '{"name": "StableDifussion", "short_name": "difusser", "version": "0.1", "endpoints": [], "documentation_url": "https://huggingface.co/docs/diffusers/v0.6.0/en/api/pipelines/stable_diffusion", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    @aim_uri(
        uri="/generate_image",
        methods=["POST"],
        endpoint_manifest={
            "input_query": "prompt",
            "input_headers": {},
            "input_body": {},
            "output_body": {"image_url": "<URL>"},
            "documentation": "call this to generate an image"
        },
    )
    async def generate_image(self, request):
        body = await request.json()
        prompt = body.get("prompt")
        # Parse the prompt flags
        parser = argparse.ArgumentParser()
        parser.add_argument("--width", type=int, default=512)
        parser.add_argument("--height", type=int, default=512)
        parser.add_argument("--steps", type=int, default=2)
        args, rest = parser.parse_known_args(prompt.split())

        # Extract the prompt text
        prompt_text = ' '.join(rest)

        # Generate the image using the extracted variables
        image = self.model(prompt_text, num_inference_steps=args.steps, width=args.width, height=args.height)
        image = image.images[0]
        image_byte_array = io.BytesIO()
        image.save(image_byte_array, format="PNG")  # Replace "PNG" with desired format
        # Encode byte array with base64 and decode for string representation
        image_url = base64.b64encode(image_byte_array.getvalue()).decode("utf-8")
        return JSONResponseCORS(
            {"image_url": image_url}
        )
    

def main():
    app = StableDifussionAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})


if __name__ == "__main__":
    main()
