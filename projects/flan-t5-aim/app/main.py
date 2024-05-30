import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import FlanT5Large
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class FlanT5Aim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = FlanT5Large()
        self.manifest = json.loads('''
            {
            "name": "FlanT5Large",
            "short_name": "flan",
            "version": "0.1",
            "documentation_url": "https://huggingface.co/google/flan-t5-large",
            "license": "Open",
            "terms_of_service": "https://example.com/tos"
            }
        ''')
    
    @aim_uri(
        uri="/translate",
        methods=["POST"],
        endpoint_manifest={
            "documentation": "Translate a text to another language."
        }
    )
    async def translation(self, request):
        body = await request.json()
        prompt = body.get("prompt")
        if not prompt:
            return JSONResponseCORS({"error": "prompt is required"}, status_code=400)
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        result = self.model.generate(prompt)
        cost = 0

        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"message": result}, costs=costs
        )
    

def main():
    app = FlanT5Aim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()