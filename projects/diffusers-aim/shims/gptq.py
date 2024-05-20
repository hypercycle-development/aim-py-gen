import torch
from transformers import AutoTokenizer
from auto_gptq import AutoGPTQForCausalLM, BaseQuantizeConfig

class AutoGPTQ:
    def __init__(self, modelname, basename):
        self.tokenizer = AutoTokenizer.from_pretrained(modelname, use_fast=True)
        self.model = AutoGPTQForCausalLM.from_quantized(modelname,
            model_basename=basename,
            dtype=torch.float16,
            use_safetensors=True,
            use_triton=False,
            quantize_config=None)
    
    def generate(self, system_prompt, user_prompt):
        prompt = f'''### System:
{system_prompt}

## User:
{user_prompt}

### Input:

### Response:
'''
        input_ids = self.tokenizer(prompt, return_tensors="pt").input_ids
        outputs = self.model.generate(inputs=input_ids, temperature=0.7, max_new_tokens=512)
        result = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return result, len(' '.split(user_prompt))
