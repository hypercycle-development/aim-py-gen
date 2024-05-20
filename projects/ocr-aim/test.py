import base64
import json
import subprocess
import base64
import requests
import shims


def OCR_test():
    resp = requests.post(
        "http://localhost:4000/ocr",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"image":shims.file.file_to_base64("test/test_image.jpg")})
    )

    assert resp.status_code == 200
    body = resp.json()
    assert "text" in body
    print(body["text"])


if __name__ =='__main__':
    OCR_test()
