import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.pipeline import Pipeline
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class SentimentAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = Pipeline("sentiment-analysis")
        self.manifest = json.loads('{"name": "Pipeline", "short_name": "sa", "version": "0.1", "documentation_url": "https://huggingface.co/blog/sentiment-analysis-python", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    
    @aim_uri(
        uri="/predict",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Enter text and get whether is is positive or negative."
        },
    )
    async def Predict(self, request):
        body = await request.json()
        
        message = body["message"]
        
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        response, cost = self.model.generate(message)
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"result": response}, costs=costs
        )
    

def main():
    app = SentimentAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()