import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import Decompiler
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class Llm4DecompileAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model_path = "LLM4Binary/llm4decompile-6.7b-v1.5"
        self.model = Decompiler(self.model_path)
        self.manifest = json.loads('{"name": "DecompileAssembly", "short_name": "llmdecompiler", "version": "0.1", "documentation_url": "https://huggingface.co/LLM4Binary/llm4decompile-6.7b-v1.5", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    @aim_uri(
        uri="/decompile",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Enter a function and get the decompiled code."
        },
    )
    async def Generate(self, request):
        body = await request.json()
        input_asm_code = body["asm_function"]
        
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        response = self.model.run(input_asm_code)
        cost = 0
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost

        decompiled_code = self.model.run(input_asm_code)
        
        return JSONResponseCORS(
            {"decompiled_code": decompiled_code}, costs=costs
        )
    

def main():
    app = Llm4DecompileAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()