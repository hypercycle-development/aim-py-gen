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
        data=json.dumps({"data":{"x": [1, 2, 3, 4, 5], "y": [1, 2, 3, 4, 5]}})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "result" in body
    print(body["result"])


if __name__ =='__main__':
    Predict_test()
