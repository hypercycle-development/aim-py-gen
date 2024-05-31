import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import BriaBackgroundRemoval
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class BriaAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = BriaBackgroundRemoval()
        self.manifest = json.loads('{"name": "BriaBackgroundRemoval", "short_name": "bria", "version": "0.1", "documentation_url": "https://huggingface.co/briaai/RMBG-1.4", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    
    @aim_uri(
        uri="/removal",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "",
            "input_body": {
                "image_url": {"required": True, "type": "string"},
            },
            "example_calls": [
                {
                    "method": "POST",
                    "output": {
                        "image": "base64:...",
                    }
                }
            ]
        },
    )
    async def removal(self, request):
        body = await request.json()
        
        image_url = body.get("image_url")
        if not image_url:
            return JSONResponseCORS({"error": "Missing image_url parameter"}, status_code=400)
        
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        
        costs[0]["used"] = 0
        result = self.model.remove_background(image_url)
        cost = 0
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        
        return JSONResponseCORS(
            {"image": result}, costs=costs
        )
    

def main():
    app = BriaAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()