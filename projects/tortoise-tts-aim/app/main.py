import base64
import os
import subprocess
import tempfile
import json
import shims

from tortoise.api import TextToSpeech
from tortoise.utils.audio import get_voices, load_voices
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4002"))
EXTRA_VOICES = [
    v
    for v in [
        f"{os.path.dirname(__file__)}/extra-voices/",
        os.path.abspath(f"{os.path.dirname(__file__)}/../extra-voices"),
    ]
    if os.path.isdir(v)
]
class TortoiseTtsAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = TextToSpeech(kv_cache=True, half=True)
        self.available_voices = list(get_voices(EXTRA_VOICES).keys())
        self.manifest = json.loads('{"name": "TextToSpeech", "short_name": "ttts", "version": "0.1", "documentation_url": "https://github.com/neonbjb/tortoise-tts", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    @aim_uri(
        uri="/list-voices",
        methods=["GET"],
        endpoint_manifest={
            "input_query": "",
            "input_headers": {},
            "input_body": {},
            "output_body": {"available_voices": ["<Voice>"]},
            # "currency": "HYPC",
            "documentation": "",
            # "price_per_call": {"estimated_cost": 0, "min": 0, "max": 0.1},
            # "price_per_mb": {"estimated_cost": 0, "min": 0, "max": 0.1},
            "example_calls": [
                {
                    "method": "GET",
                    "query": "",
                    "headers": "",
                }
            ],
        },
    )
    def list_voices(self, request):
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0},
            {"currency": "HyPC", "min": 0, "max": 0, "estimated_cost": 0},
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        return JSONResponseCORS(
            {"available_voices": self.available_voices}, costs=costs
        )

    @aim_uri(
        uri="/speak",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Convert text and a voice sample to the text spoken in the sample voice"
        },
    )
    async def Speak(self, request):
        body = await request.json()
        
        message = body["message"]
        
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        result = self.model.tts_with_preset(message)
        response, cost = shims.audio.torch_to_wav(result)
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"speech": response}, costs=costs
        )
    

def main():
    app = TortoiseTtsAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()