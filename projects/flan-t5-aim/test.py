import base64
import json
import subprocess
import base64
import requests
import shims


def translation_test():
    resp = requests.post(
        "http://localhost:4000/translate",
        headers={"Content-Type": "application/json"},
        data=json.dumps({})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "n" in body
    print(body["n"])


if __name__ =='__main__':
    translation_test()
