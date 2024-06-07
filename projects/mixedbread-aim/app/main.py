import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import MixedBreadAi
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class MixedbreadAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = MixedBreadAi()
        self.manifest = json.loads('{"name": "MixedBreadAi", "short_name": "mxbai", "version": "0.1", "documentation_url": "https://huggingface.co/mixedbread-ai/mxbai-embed-large-v1", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    @aim_uri(uri="/encode", methods=["POST"], 
        endpoint_manifest={
            "documentation": "Searching relevant passages and their similarity scores throuht multiple sentences.",
            "example_calls": [
                {
                    "method": "POST",
                    "query": "",
                    "headers": "",
                    "body": {
                        "prompt": "A man is eating a piece of bread",
                        "docs": [
                            "A man is eating food.",
                            "A man is eating pasta.",
                            "The girl is carrying a baby.",
                            "A man is riding a horse.",
                        ]
                    },
                    "output": {
                        "results": [0.7919578552246094,0.6369279026985168,0.16512005031108856,0.3620778024196625]
                    }
                }
            ]
        },
    )
    async def encode(self, request):
        body = await request.json()
        docs = body.get("docs")
        prompt = body.get("prompt")
        if not prompt:
            return JSONResponseCORS({"error": "prompt is required"}, status_code=400)
        if not docs:
            return JSONResponseCORS({"error": "docs is required"}, status_code=400)
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0

        documents = [self.model.transform_query(prompt)] + docs
        result = self.model.encode(documents)
        cost = 0

        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"results": result[0]}, costs=costs
        )

def main():
    app = MixedbreadAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()