import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.diffusers import MobiusXLPipeline
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class MobiusAim(SimpleQueue):
    manifest = {}

    @aim_uri(uri="/generate", methods=["POST"], endpoint_manifest={"documentation": "Generate an image from a prompt."})
    async def generate(self, request):
        body = await request.json()
        prompt = body.get("prompt", "")
        
        if not prompt:
            return JSONResponseCORS({"error": "Prompt is missing."}, status_code=400)
        
        image = self.model.generate(prompt)
        return JSONResponseCORS(
            {
                "image": image,
                "num_tokens": 0
            }
        )

def main():
    app = MobiusAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()