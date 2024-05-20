import base64

def file_to_text(filename):
    with open(filename, "r") as file:
        data = file.read()
    return data

def file_to_base64(filename):
    with open(filename, "rb") as file:
        data = file.read()
    return base64.urlsafe_b64encode(data).decode("utf-8")

def base64_to_file(filename, data):
    with open(filename, "wb") as outf:
        outf.write(base64.urlsafe_b64decode(data))
        outf.flush()
