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
        self.manifest = json.loads("""{
            "name": "AnimagineXl",
            "short_name": "animegine",
            "version": "0.1",
            "documentation_url": "https://huggingface.co/cagliostrolab/animagine-xl-3.1",
            "license": "Open",
            "terms_of_service": "https://example.com/tos"
        }""")

    @aim_uri(uri="/generate", methods=["POST"],
        endpoint_manifest={
            "documentation": "Generates an anime image from a text prompt.",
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
        negative_prompt = data.get("negative_prompt", None)
        
        if not prompt:
            return JSONResponseCORS({"error": "prompt is required."}, status_code=400)
        
        num_words = len(prompt.split(" "))
        
        costs = [{
            "min": num_words,
            "max": num_words,
            "estimated_cost": num_words,
            "currency": "ProcessingUnits",
        }]
        
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        
        costs[0]["used"] = num_words
        
        if negative_prompt:
            image = self.model.generate(prompt=prompt, negative_prompt=negative_prompt)
        else:
            image = self.model.generate(prompt=prompt)
        
        return JSONResponseCORS({
            "image": image,
            "num_words": num_words
        }, costs=costs)


def main():
    app = AnimegineAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})


if __name__ == "__main__":
    main()
