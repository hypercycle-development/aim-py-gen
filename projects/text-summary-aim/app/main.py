import os
import json

from shims.pipeline import Pipeline
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class TextSummaryAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = Pipeline("summarization", model="facebook/bart-large-cnn")
        self.manifest = json.loads('{"name": "Pipeline", "short_name": "summary", "version": "0.1", "documentation_url": "https://huggingface.co/facebook/bart-large-cnn", "license": "Open", "terms_of_service": "https://example.com/tos"}')


    @aim_uri(
        uri="/summarize",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Enter text and get a summary."
        },
    )
    async def Summarize(self, request):
        body = await request.json()

        message = body["message"]

        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        result, cost = self.model.generate(message)
        response = result

        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"result": response}, costs=costs
        )


def main():
    app = TextSummaryAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()
