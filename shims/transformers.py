import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

class AutoModel:
    def __init__(self, modelname):
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_quant_type="nf4",
        )
        self.tokenizer = AutoTokenizer.from_pretrained(modelname, use_fast=True)

        self.model = AutoModelForCausalLM.from_pretrained(modelname,
            use_safetensors=True, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True,
            device_map='auto', quantization_config=quantization_config, trust_remote_code=True
        )

        self.model.eval()
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
    def generate(self, inputdata):

        inputs = self.tokenizer(
            inputdata,
            return_tensors="pt",
            truncation=True,
            max_length=512  # Increased for better context retention
        ).to(self.model.device)

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=512,  # Slightly increased for more complete answers
                do_sample=True,
                temperature=0.1,
                top_p=0.95,
                num_beams=1,  # Faster than beam search with 2 beams
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )

        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return response.replace(inputdata, "").strip()

