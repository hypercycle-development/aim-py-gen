import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.diffusers import PixartSigmaPipeline
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class PixartAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = PixartSigmaPipeline()
        self.manifest = json.loads('{"name": "PixartSigma", "short_name": "pix", "version": "0.1", "documentation_url": "https://huggingface.co/PixArt-alpha/PixArt-Sigma-XL-2-1024-MS", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    
    @aim_uri(
        uri="/generate",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": ""
        },
    )
    async def generate_image(self, request):
        body = await request.json()
        
        prompt = body["prompt"]
        
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        result = self.model.run_generation(prompt)
        response = result
        cost = 0
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"image_url": response}, costs=costs
        )
    

def main():
    app = PixartAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()