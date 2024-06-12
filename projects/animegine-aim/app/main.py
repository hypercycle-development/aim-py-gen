import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.diffusers import AnimagineXl
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class AnimegineAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = AnimagineXl()
        self.manifest = json.loads('{"name": "AnimagineXl", "short_name": "animegine", "version": "0.1", "documentation_url": "https://huggingface.co/cagliostrolab/animagine-xl-3.1", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    @aim_uri(uri="/generate", methods=["POST"],
        endpoint_manifest={
            "documentation": "Generates an image from a text prompt.",
            "example_calls": [
                {
                    "method": "POST",
                    "query": "",
                    "headers": "",
                    "body": {
                        "prompt": "A man is eating a piece of bread",
                        "negative_prompt": "nsfw, lowres, (bad), text, error, fewer, early",
                    },
                    "output": {
                        "image": "base64 encoded image",
                        "num_words": 0
                    }
                }
            ]
        }         
    )
    async def generate(self, request):
        data = await request.json()
        prompt = data.get("prompt", None)
        if prompt is None:
            return JSONResponseCORS({"error": "prompt is required."}, status_code=400)
        negative_prompt = data.get("negative_prompt", None)
        if negative_prompt is None:
            return JSONResponseCORS({"error": "negative_prompt is required."}, status_code=400)
        cost_only = data.get("cost_only", False)
        if cost_only:
            return JSONResponseCORS({"cost": 0})
        image, num_words = self.model.generate(prompt, negative_prompt)
        return JSONResponseCORS({
            "image": image,
            "num_words": num_words
        })

def main():
    app = AnimegineAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()