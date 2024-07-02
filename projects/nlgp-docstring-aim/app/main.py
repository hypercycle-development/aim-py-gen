import base64
import os
import subprocess
import tempfile
import json
import shims

from shims.transformers import NlGpNokia
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))


class NlgpDocstringAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = NlGpNokia()
        self.manifest = json.loads("""
            {
            "name": "NlGpNokia",
            "short_name": "nlgp",
            "version": "0.1",
            "documentation_url": "https://huggingface.co/Nokia/nlgp-docstring",
            "license": "Open",
            "terms_of_service": "https://example.com/tos"
            }
        """)

    @aim_uri(
        uri="/generate",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Read python code in certain code context and intent to generate a  prediction of the rest of the program.",
            "input_body": {
                "prompt": {"required": True, "type": "string"},
                "query": {"required": True, "type": "string"},
            },
            "example_calls": [
                {
                    "method": "POST",
                    "body": {
                        "prompt": "def function_name():\n",
                        "query": "#generate a function that add to numbers"
                    },
                    "output": {
                        "code_generated": "def add_numbers(x, y):\n    return x + y\nadd_numbers(1, 2)\n",
                    }
                }
            ]
        },
    )
    async def Generate(self, request):
        body = await request.json()

        prompt = body.get("prompt")
        query = body.get("query")

        if not prompt or not query:
            return JSONResponseCORS({"error": "Missing prompt or query"}, status_code=400)

        costs = [
            {"currency": "ProcessingUnits", "min": 2,
                "max": 2, "estimated_cost": 2, "used": 2}
        ]

        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})

        response = self.model.run_generation(prompt=prompt, query=query)

        cost = 2

        costs[0]["estimated_cost"] = cost
        costs[0]["used"] = cost

        return JSONResponseCORS(
            {"code_generated": response}, costs=costs
        )


def main():
    app = NlgpDocstringAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})


if __name__ == "__main__":
    main()
