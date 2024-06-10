import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import FacebookMusicGenSmall
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class MusicgenSmallAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = FacebookMusicGenSmall()
        self.manifest = json.loads("""{
            "name": "FacebookMusicGenSmall",
            "short_name": "musicgen",
            "version": "0.1",
            "documentation_url": "https://huggingface.co/facebook/musicgen-small",
            "license": "Open",
            "terms_of_service": "https://example.com/tos"}
        """)
    
    @aim_uri(uri="/generate", methods=["POST"],
        endpoint_manifest={
            "documentation": "Generate a clip of a song from a prompt",
            "example_calls": [
                {
                    "method": "POST",
                    "body": {
                        "prompt": "lo-fi music with a soothing melody",
                    },
                    "output": {
                        "image": "base64 encoded wav file",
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
        tokens = data.get("tokens", 320)
        return JSONResponseCORS({"audio": self.model.generate(prompt, tokens)})
    

def main():
    app = MusicgenSmallAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()