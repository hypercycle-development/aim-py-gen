import base64
import os
import subprocess
import tempfile
import json

from utils import audio

from tortoise.api import TextToSpeech
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class TortoiseTtsAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = TextToSpeech(kv_cache=True, half=True)
        self.manifest = json.loads('{"name": "tortoise-tts", "short_name": "ttts", "version": "0.1", "endpoints": [{"documentation": "Convert text and a voice sample to the text spoken in the sample voice", "input_method": "POST", "is_public": "y", "method": "tts_with_preset", "name": "speak", "output": {"array": "n", "label": "", "name": "speech", "test": "test/speech.wav", "type": "audio.torch_to_wav"}, "request_parameters": [{"label": "", "name": "message", "test": "The quick brown fox jumped over the lazy dog", "type": "text"}], "uri": "/speak"}], "documentation_url": "https://tortoise.ai", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    
    @aim_uri(
        uri="/speak",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Convert text and a voice sample to the text spoken in the sample voice"
        },
    )
    async def speak(self, request):
        body = await request.json()
        message = body["message"]
        
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        result = self.model.tts_with_preset(message)
        spoken, duration = audio.torch_to_wav(result)
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], duration * 4)
        costs[0]["used"] = duration * 4
        return JSONResponseCORS(
            {"speech": spoken}, costs=costs
        )
    

def main():
    app = TortoiseTtsAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()