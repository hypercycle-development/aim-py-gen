import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GPT2LMHeadModel, GPT2TokenizerFast
import re
import torch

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

class NlGpNokia:
    
    def __init__(self):
        self.num_spaces = [2, 4, 6, 8, 10, 12, 14, 16, 18]
        self.tokenizer = GPT2TokenizerFast.from_pretrained("Nokia/nlgp-docstring")
        self.model = GPT2LMHeadModel.from_pretrained("Nokia/nlgp-docstring")
        self.indentation_symbols = {n: f"<|{n}space|>" for n in self.num_spaces}

    def preprocess(self, context: str, query: str) -> str:
        """
        Encodes context and query as a single string and
        replaces whitespace with special tokens <|2space|>, <|4space|>, ...
        """
        input_str = f"{context}\n{query} <|endofcomment|>\n"
        match = re.match("^[ ]+", input_str)

        if not match:
            return input_str
        
        leading_whitespace = match.group(0)
        N = len(leading_whitespace)
        
        for n in self.num_spaces:
            leading_whitespace = leading_whitespace.replace(n * " ", self.indentation_symbols[n])

        return leading_whitespace + input_str[N:]
    
    def postprocess(self, output: str) -> str:
        detokenize_pattern = re.compile(fr"<\|(\d+)space\|>")
        output = output.split("<|cell|>")[0]
        def insert_space(m):
            num_spaces = int(m.group(1))
            return num_spaces * " "
        return detokenize_pattern.sub(insert_space, output)
    
    def run_generation(self, prompt: str, query: str) -> str:
        """"
        Generates code completion for the given prompt.
        """

        input_str = self.preprocess(prompt, query)
        input_ids = self.tokenizer(input_str, return_tensors="pt").input_ids

        max_length = 150 # don't generate output longer than this length
        total_max_length = min(1024 - input_ids.shape[-1], input_ids.shape[-1] + max_length)

        input_and_output = self.model.generate(
            input_ids=input_ids,
            max_length=total_max_length,
            min_length=10,
            do_sample=False,
            num_beams=4,
            early_stopping=True,
            eos_token_id=self.tokenizer.encode("<|cell|>")[0]
        )
        
        output = input_and_output[:, input_ids.shape[-1]:]
        output_str = self.tokenizer.decode(output[0])
        result = self.postprocess(output_str)
        return result