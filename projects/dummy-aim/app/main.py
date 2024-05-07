import base64
import os
import subprocess
import tempfile
import json

from DummyModel import DmGenerator
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class DummyAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = DmGenerator
        self.manifest = json.loads({"name": "dummy-model", "short_name": "dm", "version": "0.1", "endpoints": [{"documentation": "call this to speak words", "input_body": "body", "input_method": "POST", "input_query": "input", "is_public": "n", "name": "speak", "output": "body", "uri": "/speak"}, {"documentation": "call this to get a list of available voices", "input_body": "body", "input_method": "GET", "input_query": "input", "is_public": "y", "name": "get_voice", "output": "body", "uri": "/get_voices"}], "documentation_url": "https://dummy.ai", "license": "Open", "terms_of_service": "https://example.com/tos"})

    
    @aim_uri(
        uri="/speak",
        methods=["POST"],
        endpoint_manifest={
            "input_query": "input",
            "input_headers": {},
            "input_body": {},
            "output_body": {"available_voices": ["<Voice>"]},
            "documentation": "call this to speak words"
        },
    )
    def speak(self, request):
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        return JSONResponseCORS(
            {"speak": self.speak}, costs=costs
        )
    
    @aim_uri(
        uri="/get_voices",
        methods=["GET"],
        endpoint_manifest={
            "input_query": "input",
            "input_headers": {},
            "input_body": {},
            "output_body": {"available_voices": ["<Voice>"]},
            "documentation": "call this to get a list of available voices"
        },
    )
    def get_voice(self, request):
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        return JSONResponseCORS(
            {"get_voice": self.get_voice}, costs=costs
        )
    

def main():
    app = DummyAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()