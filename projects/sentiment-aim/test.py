import base64
import json
import subprocess
import base64
import requests
import shims


def Predict_test():
    resp = requests.post(
        "http://localhost:4000/predict",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"message":"I am very angry with you!"})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "result" in body
    print(body["result"])


if __name__ =='__main__':
    Predict_test()
