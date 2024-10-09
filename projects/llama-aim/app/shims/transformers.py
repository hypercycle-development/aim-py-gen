import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

class AutoModel:
    def __init__(self, modelname):

        self.device = torch.device("cuda" if torch.cuda.is_available else "cpu")
        print(f"Using device: {self.device}")

        # Initialize the tokenizer with fast tokenization
        self.tokenizer = AutoTokenizer.from_pretrained(modelname, use_fast=True)

         # Set up 8-bit quantization for optimized speed and memory usage
        quantization_config = BitsAndBytesConfig(llm_int8_enable_fp32_cpu_offload=True)
        
        # self.model = AutoModelForCausalLM.from_pretrained(modelname, load_in_8bit=True,
        #                     use_safetensors=True, torch_dtype=torch.bfloat16, quantization_config=quantization_config,
        #                     low_cpu_mem_usage=True,   device_map="auto")  # Automatically distribute across available GPUs
        self.model = AutoModelForCausalLM.from_pretrained(modelname,
                            use_safetensors=True, torch_dtype=torch.bfloat16, quantization_config=quantization_config,
                            low_cpu_mem_usage=True,   device_map="auto")  # Automatically distribute across available GPUs
        
    def generate(self, inputdata):
        request = self.tokenizer.encode(inputdata, return_tensors="pt").to(self.device)
        outputs = self.model.generate(request, max_length=200, num_return_sequences=1)
        result = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return result, len(' '.split(inputdata))
