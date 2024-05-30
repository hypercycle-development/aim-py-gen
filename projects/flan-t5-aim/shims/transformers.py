import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, T5Tokenizer, T5ForConditionalGeneration

class AutoModel:
    def __init__(self, modelname):
        self.tokenizer = AutoTokenizer.from_pretrained(modelname, use_fast=True)
        self.model = AutoModelForCausalLM.from_pretrained(modelname,
                            use_safetensors=True, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True)
        
    def generate(self, inputdata):
        request = self.tokenizer.encode(inputdata, return_tensors="pt")
        outputs = self.model.generate(request, max_length=200, num_return_sequences=1)
        result = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return result, len(' '.split(inputdata))

class FlanT5Large():
    def __init__(self):
        self.model = T5ForConditionalGeneration.from_pretrained("google/flan-t5-large", device_map="auto")
        self.tokenizer = T5Tokenizer.from_pretrained("google/flan-t5-large")
        self.manifest = {
            "name": "FlanT5Large",
            "short_name": "flan",
            "version": "0.1",
            "documentation_url": "https://huggingface.co/google/flan-t5-large",
            "license": "Open",
            "terms_of_service": "https://example.com/tos"
        }

    def generate(self, prompt: str):
        input_ids = self.tokenizer(prompt, return_tensors="pt").input_ids.to("cuda")
        outputs = self.model.generate(input_ids)
        return self.tokenizer.decode(outputs[0])