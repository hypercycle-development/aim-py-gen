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
        data=json.dumps({"question":"Who was the first president of the united states?"})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "result" in body
    print(body["result"])


if __name__ =='__main__':
    Generate_test()
