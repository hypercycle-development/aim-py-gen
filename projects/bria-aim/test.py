import base64
import json
import subprocess
import base64
import requests
import shims


def /removal_test():
    resp = requests.post(
        "http://localhost:4000/removal",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"image_url":})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "image_base64" in body
    print(body["image_base64"])


if __name__ =='__main__':
    /removal_test()
