import os
import torch

from typing import Any, Dict
from transformers import AutoModelForCausalLM, AutoTokenizer
from pyhypercycle_aim import SimpleQueue, JSONResponseCORS, aim_uri

PORT = os.environ.get('PORT', 4000)
MODEL_NAME = os.environ.get('MODEL_NAME', "huggyllama/llama-7b")

class LLModel(SimpleQueue):
    manifest = {
        "name": "llm",
        "short_name": "llm",
        "version": "0.1.0",
        "documentation_url": "",
        "license": "Open",
        "terms_of_service": "",
        "author": "Hypercycle"
    }

    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, use_fast=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            use_safetensors=True,
            torch_dtype=torch.float32,
            trust_remote_code=False,
            cache_dir=os.getenv("cache_dir", "./models")
        )
        if torch.cuda.is_available():
            self.device = "cuda"
            self.model.to(self.device)
        elif torch.backends.mps.is_available():
            self.device = torch.device("mps")
            self.model.to(self.device)
        else:
            self.device = "cpu"
            self.model.to(self.device)

        print(f'running on {self.device}')
        print(f"PyTorch version: {torch.__version__}")
        print(f"Is MPS (Metal Performance Shader) built? {torch.backends.mps.is_built()}")
        print(f"Is MPS available? {torch.backends.mps.is_available()}")

    @aim_uri(
        uri="/predict",
        methods=["POST"],
        endpoint_manifest={
            "input_query": "",
            "input_headers": {},
            "input_body": {"inputs": "<Text>"},
            "output": "<JSON>",
            "documentation": "Takes as input a json object with either \"text\" or \"html\", and a \"keys\" field, and returns a json document consisting of the keys and their corresponding values from the text/html given. The keys field consists of a comma separated list of key names along with a description of the key in round brackets. You can also override the the system prompt used by the parser by providing an \"override_prompt\" field, in which case, you're using the orca model directly.\n\nPricing is based on the number of words in the provided text.",
            # "currency": "HYPC",
            # "price_per_call": {"estimated_cost": 0, "min": 0, "max": 0.1},
            # "price_per_mb": {"estimated_cost": 0, "min": 0, "max": 0.1},
            "example_calls": [{
                "body": {
                    "inputs": "Who was the first president of the united states.",
                },
                "method": "POST",
                "query": "",
                "headers": "",
                "output": {"generated_text": "George Washington"}
            }]

        })
    async def predict(self, request):
        body = await request.json()
        num_words = len(body.get("inputs", "").split(" "))

        if request.headers.get("cost_only"):
            return JSONResponseCORS(
                {"min": num_words, "max": num_words, "estimated_cost": num_words, "currency": "ProcessingUnits"})

        result = await self.add_job(self.handle_request, body)
        return JSONResponseCORS(result, headers={"used": str(num_words), "currency": "ProcessingUnits"})

    def handle_request(self, data: Dict[str, Any]) -> Dict[str, str]:
        # process input
        inputs = data.pop("inputs", data)
        parameters = data.pop("parameters", None)

        # preprocess
        request = self.tokenizer(inputs, return_tensors="pt").to(self.device)
        # pass inputs with all kwargs in data
        if parameters is not None:
            outputs = self.model.generate(**request, **parameters)
        else:
            outputs = self.model.generate(**request)

        # postprocess the prediction
        prediction = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        return {"generated_text": prediction}

def main():
    print("Starting")
    app = LLModel()
    print("app loaded")
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()
 