import nltk
import ssl
import json
import os
import shims
import model

import nltk

# Download the resource if not already available
nltk.download('averaged_perceptron_tagger_eng', download_dir='/usr/local/share/nltk_data')
nltk.download('averaged_perceptron_tagger', download_dir='/usr/local/share/nltk_data')
nltk.download('cmudict', download_dir='/usr/local/share/nltk_data')


try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# nltk.download()
from melo.api import TTS
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))


class MeloTTSAIM(SimpleQueue):
    device = 'auto'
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
        
        json_data = {
            "audio": audio,
            "sample_rate": sampling_rate
        }
        json_string = json.dumps(json_data)

        return JSONResponseCORS(
            json_string, costs=costs
        )

def main():
    app = MeloTTSAIM()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()

