import base64
import os
import subprocess
import tempfile
import json

from llm import Generator
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class LlmAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = Generator
        self.manifest = json.loads({"name": "llm", "short_name": "llm", "version": "0.1", "endpoints": [{"documentation": "call this api method to generate a text from your keywords", "input_body": "text", "input_method": "POST", "input_query": "text={keywords}", "is_public": "y", "name": "generate", "output": "text", "uri": "/gen"}], "documentation_url": "https://llm.ai", "license": "Open", "terms_of_service": "https://example.com/tos"})

    
    @aim_uri(
        uri="/gen",
        methods=["POST"],
        endpoint_manifest={
            "input_query": "text={keywords}",
            "input_headers": {},
            "input_body": {},
            "output_body": {"available_voices": ["<Voice>"]},
            "documentation": "call this api method to generate a text from your keywords"
        },
    )
    def generate(self, request):
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        return JSONResponseCORS(
            {"generate": self.generate}, costs=costs
        )
    

def main():
    app = LlmAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()