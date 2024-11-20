import base64
import os
import subprocess
import tempfile
import json
import shims

from whisper import load_model
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4001"))

class WhisperAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = load_model("base")
        self.manifest = json.loads('{"name": "load_model", "short_name": "wstt", "version": "0.1", "documentation_url": "https://github.com/openai/whisper", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    
    @aim_uri(
        uri="/transcribe",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": " Convert voice sound file to text"
        },
    )
    async def Transcribe(self, request):
        print(request)
        body = await request.json()
        voice = body["voice"]
        voice = shims.audio.base64_to_wav(voice)
        # costs = [
        #     {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        # ]
        costs = [
          {
            "currency": "HyPC",
            "min": 0,
            "max": 1100000,
            "estimated_cost": 200000
          },
          {
            "currency": "ProcessingUnits",
            "min": 1,
            "max": 10,
            "estimated_cost": 2
          }
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        result = self.model.transcribe(voice)
        response = result["text"]
        cost = len(response.split(" "))
        
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"text": response}, costs=costs
        )
    

def main():
    app = WhisperAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()