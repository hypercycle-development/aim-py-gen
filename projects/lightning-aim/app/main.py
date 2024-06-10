import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.diffusers import SdXlLightning
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class LightningAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = SdXlLightning()
        self.manifest = json.loads("""{
            "name": "SdXlLightning", 
            "short_name": "lightning", 
            "version": "0.1", 
            "documentation_url": "https://huggingface.co/ByteDance/SDXL-Lightning", 
            "license": "Open", 
            "terms_of_service": "https://example.com/tos"
        }""")

    @aim_uri(uri="/generate", methods=["POST"], 
        endpoint_manifest={
            "documentation": "Generate an image from a prompt",
            "example_calls": [
                {
                    "method": "POST",
                    "body": {
                        "prompt": "A cute cat",
                    },
                    "output": {
                        "image": "base64 encoded image",
                        "num_tokens": 100
                    }
                }
            ]
        }
    )
    async def generate(self, request):
        data = await request.json()
        prompt = data.get("prompt", None)
        if prompt is None:
            return JSONResponseCORS({"error": "Prompt is required"}, status_code=400)
        width = data.get("width", 256)
        height = data.get("height", 256)
        img_str, num_tokens = self.model.generate(prompt, width=width, height=height)
        if img_str is None or num_tokens is None:
            return JSONResponseCORS({"error": "Failed to generate image"}, status_code=500)
        return JSONResponseCORS({
            "image": img_str,
            "num_tokens": num_tokens
        })
    

def main():
    app = LightningAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()