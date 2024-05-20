import base64
import shims.audio, shims.image, shims.text

def file_to_base64(filename):
    with open(filename, "rb") as file:
        data = file.read()
    return base64.urlsafe_b64encode(data).decode("utf-8")
