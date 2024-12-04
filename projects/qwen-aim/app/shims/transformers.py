import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from transformers.generation import GenerationConfig


# TODO: Define bad words within the model
bad_words = ['\end{blockquote}','{blockquote}','\\end{code}', '*/', '\end{code}', 'User:', '{code}','{question}', '{answer}', '\\']

class ChatModel:
    def __init__(self, model_name):
        # Initialize model and tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
        self.model = AutoModelForCausalLM.from_pretrained(model_name, device_map="auto", trust_remote_code=True).eval()

        # Define custom special tokens
        special_tokens_dict = {
            'additional_special_tokens': bad_words
        }
        
        # Add these special tokens to the tokenizer
        # self.tokenizer.add_special_tokens(special_tokens_dict)
        # self.model.resize_token_embeddings(len(self.tokenizer))
        
        # Move model to GPU if available, otherwise use CPU
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
    

    def chat(self, messages):
        # Assign cost for the node to charge
        cost = 100000 # Cost per message
        print(messages, "messages in chat function")
        if(len(messages["history"]) == 1): 
            response, history = self.model.chat(self.tokenizer, messages["last"], history=None)
        else:
            history_pairs = []
            for i in range(0, len(messages["history"]), 2):
                if i+1 < len(messages["history"]):
                    history_pairs.append((messages["history"][i], messages["history"][i+1]))

                # for turn_query, turn_response in reversed(history_pairs):
            response, history = self.model.chat(self.tokenizer, messages["last"], history_pairs)
        print(history, "///////////////////////////////////")
        history.extend(messages["last"][0])
        print(history, "///////////////////////////////////")
        # history.append(response)
        return response, history, cost # Todo: Calculate cost based on model usage9