import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import YolosObjectDetection
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))


class YolosTinyAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = YolosObjectDetection()
        self.manifest = json.loads(
            '{"name": "YolosObjectDetection", "short_name": "yolos", "version": "0.1", "documentation_url": "https://huggingface.co/hustvl/yolos-tiny", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    @aim_uri(
        uri="/detection",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "input_body": {
                "image_url": {"required": True, "type": "string"},
            },
            "documentation": "",
            "example_calls": [{
                "method": "POST",
                "query": "",
                "headers": "",
                "output": {
                    "results": [
                        {
                            "item": "person",
                            "confidence": 0.944,
                            "box": [
                                155.68,
                                69.41,
                                878.37,
                                1009.89
                            ]
                        }
                    ]
                }
            }]
        },
    )
    async def detect(self, request):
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
        result = self.model.object_recognition(image_url)
        cost = 0
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"results": result}, costs=costs,
        )


def main():
    app = YolosTinyAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})


if __name__ == "__main__":
    main()
