import base64
import json
import subprocess
import base64
import requests
import shims


def generate_test():
    resp = requests.post(
        "http://localhost:4000/generate",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"prompt":})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "image_url" in body
    print(body["image_url"])


if __name__ =='__main__':
    generate_test()
