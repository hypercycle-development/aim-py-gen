import base64
import json
import subprocess
import base64
import requests
import shims


def Generate_test():
    resp = requests.post(
        "http://localhost:4000/generate",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"prompt":"A monkey dancing in a club"})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "result" in body
    shims.file.base64_to_file("test/monkey.png", body["result"])
    


if __name__ =='__main__':
    Generate_test()
