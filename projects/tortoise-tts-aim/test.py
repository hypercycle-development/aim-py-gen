import base64
import json
import subprocess
import base64
import requests
import shims


def Speak_test():
    resp = requests.post(
        "http://localhost:4000/speak",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"message":"The quick brown fox jumped over the lazy dog"})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "speech" in body
    shims.file.base64_to_file("test/speech.wav", body["speech"])
    


if __name__ =='__main__':
    Speak_test()
