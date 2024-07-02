import base64
import json
import subprocess
import base64
import requests


def Generate_test():
    resp = requests.post(
        "http://localhost:4000/generate",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"prompt": "def function_name():\n", "query": "#generate a function that add to numbers"})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "code_generated" in body
    print(body["code_generated"])

if __name__ =='__main__':
    Generate_test()
