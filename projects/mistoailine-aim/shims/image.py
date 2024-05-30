import tempfile
import base64

def base64_to_jpg(data):
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as file:
        file.write(base64.urlsafe_b64decode(data))
    return file.name