import base64
import gc
import os
import subprocess
import tempfile
import json

import torch
import shims

from shims.transformers import ChatModel,AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "9002"))
model_name = "Qwen/QwQ-32B"
messages = [
    {"role": "system", "content": "You are a helpful assistant. Answer concisely."},
    {"role": "user", "content": "How many people live in Buenos Aires?"},
]

class LlamaAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.manifest = json.loads('{"name": "ChatModel QWEN 2.5", "short_name": "llm", "version": "0.1", "documentation_url": "https://huggingface.co/Qwen/QwQ-32B", "license": "Open", "terms_of_service": "https://example.com/tos"}')


        # Force garbage collection before loading model
        # gc.collect()
        # torch.cuda.empty_cache()
        # Configure 8-bit quantization using BitsAndBytesConfig
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,  # Use float16 for compute
            bnb_4bit_quant_type="nf4",             # Use nf4 quantization (normal float 4-bit)
            bnb_4bit_use_double_quant=True,    
        )
         # Set memory usage limits
        torch.cuda.set_per_process_memory_fraction(0.91)  # Use at most 90% of available memory
        # self.model = AutoModelForCausalLM.from_pretrained(
        #     model_name,
        #     torch_dtype=torch.float16,  # Use half precision to save memory
        #     load_in_8bit=True, 
        #     device_map="cuda"
        # )
                # Load the model with quantization config
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16,          # Use half precision
            device_map="cuda",                  # Let the library decide optimal device mapping
            quantization_config=quantization_config,  # Use the quantization config
            low_cpu_mem_usage=True,             # Optimize CPU memory usage
            # offload_folder="offload_folder"     # Enable disk offloading if needed
        )
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)

    @aim_uri(
        uri="/chat",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Enter a question and get an answer.",
            "example_calls": [
                {
                    "method": "POST",
                    "body": {
                        "messages": messages,
                    },
                    "output": {
                        "result": [
                            {
                                "user": "How many people live in Buenos Aires?",
                                "assistant": "Buenos Aires has a population of over 3,008,217."
                            },
                            {
                                "user": "What is the most popular sport in that country?",
                                "assistant": "Football (soccer) is their favorite game! The Argentine national team was world champion three times and also won two Olympic gold metals for football at Rio de Janeiro '64 and Tokyo `65. In addition to soccer they have other great sports as hockey or golf... But we can say it with certainty; Argentina loves playing games on grass fields!!! :-)\n\\end{code}"
                            }
                        ]
                    },
                }
            ],
        },
    )
    async def Chat(self, request):
        body = await request.json()
        # costs = [
        #     {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0.1}
        # ]
        costs = [
          {
            "currency": "HyPC",
            "min": 0,
            "max": 1100000,
            "estimated_cost": 200000
          },
          {
            "currency": "ProcessingUnits",
            "min": 1,
            "max": 10,
            "estimated_cost": 2
          }
        ]
      
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        question = body["messages"]

        # Qwq 2.5 config
        # Clear cache before processing
        torch.cuda.empty_cache()
        # Log memory before operation
        print(f"Memory before processing - Allocated: {torch.cuda.memory_allocated() / 1e9:.2f}GB, Reserved: {torch.cuda.memory_reserved() / 1e9:.2f}GB")

        text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
            )   
        model_inputs = self.tokenizer([text], return_tensors="pt").to(self.model.device)


        generated_ids = self.model.generate(
            **model_inputs,
            max_new_tokens=32768
        )
        generated_ids = [
            output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
        ]               

        response = self.tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
        print(response)
        print(f"Memory after processing - Allocated: {torch.cuda.memory_allocated() / 1e9:.2f}GB")
        print(question, "QUESTION\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\")
        # response, history, cost = self.model.chat(question)
        costs[0]["estimated_cost"] = costs[0]["estimated_cost"]
        costs[0]["used"] = 0.01

         # Format history for response
        user_messages = [msg["content"] for msg in messages if msg["role"] == "user"]
        history = json.dumps([{"user": user_messages[-1] if user_messages else ""}, 
                            {"assistant": response}])
        
        return JSONResponseCORS(
             {"response": response, "history": history}, None , costs
        )
    

def main():
    app = LlamaAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()