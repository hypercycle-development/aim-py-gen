import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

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

class BartLarge(AutoModel):
    def __init__(self):
        self.model = pipeline("summarization", model="facebook/bart-large-cnn")

    def summarize(self, inputdata):
        result = self.model(inputdata, max_length=130, min_length=30, do_sample=False)
        return result, len(' '.split(inputdata))