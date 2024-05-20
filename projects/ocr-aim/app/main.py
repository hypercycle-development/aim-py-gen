import base64
import os
import subprocess
import tempfile
import json
import shims

from easyocr import Reader
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class OcrAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = Reader(['en'])
        self.manifest = json.loads('{"name": "Reader", "short_name": "ocr", "version": "0.1", "documentation_url": "https://pypi.org/project/easyocr", "license": "Open", "terms_of_service": "https://example.com/tos"}')

    
    @aim_uri(
        uri="/ocr",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Convert image file to text"
        },
    )
    async def OCR(self, request):
        body = await request.json()
        
        image = body["image"]
        image = shims.image.base64_to_jpg(image)
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        response, cost = self.model.readtext(image)
        response, cost = shims.text.ocr_to_text(result)
        
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"text": response}, costs=costs
        )
    

def main():
    app = OcrAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()