import base64
import json
import subprocess
import base64
import requests

from utils import audio


def speak_test():
    resp = requests.post(
        "http://localhost:4000/speak",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"message": "The quick brown fox jumped over the lazy dog"})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "speech" in body
    with open("test/speech.wav", "wb") as outf:
        outf.write(base64.urlsafe_b64decode(body["speech"]))
        outf.flush()


if __name__ =='__main__':
    speak_test()
