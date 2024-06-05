import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import CodeQwen
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class CodeqwenAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = CodeQwen()
        self.manifest = json.loads('{"name": "CodeQwen", "short_name": "codeq", "version": "0.1", "documentation_url": "https://huggingface.co/Qwen/CodeQwen1.5-7B-Chat", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    @aim_uri(uri="/chat", methods=["POST"], endpoint_manifest={"documentation": "Chat with CodeQwen."}, example_calls=[{"prompt": "How to create a function in Python?", "messages": [{"role": "system", "content": "You are a helpful assistant."}, {"role": "user", "content": "Write a quicksort algorithm in python."}]}])
    async def chat(self, request):
        body = await request.json()
        prompt = body.get("prompt")
        messages = body.get("messages", [])
        if not prompt:
            return JSONResponseCORS({"error": "prompt is required"}, status_code=400)
        costs = [{"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        result = self.model.chat(prompt, messages)
        cost = 0

        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS({"message": result}, costs=costs)

def main():
    app = CodeqwenAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()