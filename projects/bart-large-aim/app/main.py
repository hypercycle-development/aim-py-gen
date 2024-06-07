import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import BartLarge
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class BartLargeAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = BartLarge()
        self.manifest = json.loads('{"name": "BartLarge", "short_name": "bart", "version": "0.1", "documentation_url": "https://huggingface.co/mixedbread-ai/mxbai-embed-large-v1", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    @aim_uri(uri="/summarize", methods=["POST"], endpoint_manifest={"documentation": "Writes a resume from an article."})
    async def summarize(self, request):
        data = await request.json()
        inputdata = data.get("input", None)
        
        if inputdata is None:
            return JSONResponseCORS({"error": "No input provided."})
        
        result, length = self.model.summarize(inputdata)
        return JSONResponseCORS({"summary": result, "length": length})

def main():
    app = BartLargeAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()