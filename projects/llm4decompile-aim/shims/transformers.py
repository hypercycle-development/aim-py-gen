import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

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

class Decompiler:
    def __init__(self, model_path):
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForCausalLM.from_pretrained(model_path, torch_dtype=torch.bfloat16).cuda()

    def decompile_function(self, asm_func):
        inputs = self.tokenizer(asm_func, return_tensors="pt").to(self.model.device)
        with torch.no_grad():
            outputs = self.model.generate(**inputs, max_new_tokens=4000)
        c_func_decompile = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return c_func_decompile

    def run(self, input_asm_string):

        asm_func = input_asm_string

        c_func_decompile = self.decompile_function(asm_func)

        if not c_func_decompile:
            print("Failed to decompile function")
            return None

        return c_func_decompile
