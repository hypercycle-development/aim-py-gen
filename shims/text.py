def text_and_cost(text):
    return text, len(text.split(' '))

def ocr_to_text(data):
    rs = []
    for x in data:
        for f in x:
            if isinstance(f, str):
                rs.append(f)
    return " ".join(rs), len(rs)
