import base64
import json
import subprocess
import base64
import requests
import shims


def detect_test():
    resp = requests.post(
        "http://localhost:4000/detection",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"image_url":})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "results" in body
    print(body["results"])


if __name__ =='__main__':
    detect_test()
