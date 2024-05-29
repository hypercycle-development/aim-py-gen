import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import Phi3Mini
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class Phi3MiniAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = Phi3Mini()
        self.manifest = json.loads('{"name": "Phi3Mini", "short_name": "phi3-mini", "version": "0.1", "documentation_url": "https://huggingface.co/microsoft/Phi-3-mini-128k-instruct", "license": "Open", "terms_of_service": "https://example.com/tos"}')


    @aim_uri("/generate", methods=["POST"], endpoint_manifest={
        "input_headers": {
            "messages": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "role": {"type": "string"},
                        "content": {"type": "string"}
                    }
                }
            }
        }, "documentation": "Enter a system prompt containing instructions and user text to process."
    })
    async def generate(self, request):
        data = await request.json()
        if "messages" not in data:
            return JSONResponseCORS({"error": "Invalid request. 'messages' field is missing."}, status_code=400)
        inputdata = data["messages"]
        if not isinstance(inputdata, list):
            return JSONResponseCORS({"error": "Invalid request. 'messages' field should be a list."}, status_code=400)
        response = self.model.generate(inputdata)
        return JSONResponseCORS(response)

def main():
    app = Phi3MiniAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()