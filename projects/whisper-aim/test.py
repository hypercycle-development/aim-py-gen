import base64
import json
import subprocess
import base64
import requests
import shims


def Transcribe_test():
    resp = requests.post(
        "http://localhost:4000/transcribe",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"voice":shims.audio.wav_to_base64("test/speech.wav")})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "text" in body
    print(body["text"])


if __name__ =='__main__':
    Transcribe_test()
