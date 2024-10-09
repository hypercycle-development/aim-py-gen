import nltk
import ssl
import json
import os
import shims
import model 
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# nltk.download()
from melo.api import TTS
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4002"))


class MeloTTSAIM(SimpleQueue):
    # CPU is sufficient for real-time inference.
    # You can set it manually to 'cpu' or 'cuda' or 'cuda:0' or 'mps'
    device = 'auto' # Will automatically use GPU if available
    manifest = {}
    def __init__(self):
        self.model = model.TTS(language='EN', device='auto')
        self.manifest = json.loads('{"name": "TextToSpeech", "short_name": "ttts", "version": "0.1", "documentation_url": "https://github.com/myshell-ai/OpenVoice/blob/main/docs/USAGE.md", "license": "MIT", "terms_of_service": ""}')
    @aim_uri(
        uri="/speak",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Convert text and a voice sample to the text spoken in the sample voice"
        },
    )
    async def Speak(self, request):
        # Speed is adjustable
        speed = 1.0
        body = await request.json()
        
        message = body["message"]
        
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        speaker_ids = self.model.hps.data.spk2id
        audio, sampling_rate = self.model.tts_to_file(message, speaker_ids['EN-US'], speed=speed)
        print(audio, sampling_rate)
        # response, cost = shims.audio.wav_to_base64(result)
        # costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        # costs[0]["used"] = cost
        json_data = {
            "audio": audio,
            "sample_rate": sampling_rate
        }
        json_string = json.dumps(json_data)
        print(json_string)
        return JSONResponseCORS(
            json_string, costs=costs
        )

def main():
    app = MeloTTSAIM()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()

# # English 
# text = "Did you ever hear a folk tale about a giant turtle?"
# model = TTS(language='EN', device=device)
# speaker_ids = model.hps.data.spk2id

# # American accent
# output_path = 'en-us.wav'
# model.tts_to_file(text, speaker_ids['EN-US'], output_path, speed=speed)
