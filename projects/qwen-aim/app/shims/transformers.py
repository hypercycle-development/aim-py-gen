import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from transformers.generation import GenerationConfig

bad_words = ['\end{blockquote}','{blockquote}','\\end{code}', '*/', '\end{code}', 'User:', '{code}','{question}', '{answer}', '\\']

class ChatModel:
    def __init__(self, model_name):
        # Initialize model and tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
       
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            device_map="auto",
            trust_remote_code=True
        ).eval()

        # Define custom special tokens
        special_tokens_dict = {
            'additional_special_tokens': bad_words
        }
    

    def chat(self, messages):
        # Assign cost for the node to charge
        cost = 100000 # Cost per message

        if(len(messages["history"]) == 1): 
            response, history = self.model.chat(self.tokenizer, messages["last"], history=None)
        else:
            response, history = self.model.chat(self.tokenizer, messages["last"], history=set(messages["history"]))
        return response,history, cost # Todo: Calculate cost based on model usage