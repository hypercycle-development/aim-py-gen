import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import AutoModel
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class LlamaAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = AutoModel("huggyllama/llama-7b")
        self.manifest = json.loads('{"name": "AutoModel", "short_name": "llm", "version": "0.1", "documentation_url": "https://huggingface.co/huggyllama/llama-7b", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    
    @aim_uri(
        uri="/generate",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Enter a question and get an answer."
        },
    )
    async def Generate(self, request):
        body = await request.json()
        question = body["question"]
        
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        response, cost = self.model.generate(question)
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"result": response}, costs=costs
        )
    

def main():
    app = LlamaAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()