import base64
import os
import subprocess
import tempfile
import json

from ttsModule import TextToSpeech
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class Tts1Aim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = TextToSpeech
        self.manifest = json.loads({"name": "tts", "short_name": "tts", "version": "0.1", "endpoints": [{"documentation": "Create a sound file with the spoken text", "input_body": "{ text: text, voice: voice }", "input_method": "POST", "input_query": "text={text}&voice={voice}", "is_public": "y", "name": "speak", "output": "{ file: {file} }", "uri": "/speak"}], "documentation_url": "https://tts-model.com", "license": "Open", "terms_of_service": "https://example.com/tos"})

    
    @aim_uri(
        uri="/speak",
        methods=["POST"],
        endpoint_manifest={
            "input_query": "text={text}&voice={voice}",
            "input_headers": {},
            "input_body": {},
            "output_body": {"available_voices": ["<Voice>"]},
            "documentation": "Create a sound file with the spoken text"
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
    

def main():
    app = Tts1Aim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()