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

# TODO: Define bad words within the model
bad_words = ['\end{blockquote}','{blockquote}','\\end{code}', '*/', '\end{code}', 'User:', '{code}','{question}', '{answer}', '\\']

class ChatModel:
    def __init__(self, model_name):
        # Initialize model and tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16,
            low_cpu_mem_usage=True
        )

        # Define custom special tokens
        special_tokens_dict = {
            'additional_special_tokens': bad_words
        }
        
        # Add these special tokens to the tokenizer
        self.tokenizer.add_special_tokens(special_tokens_dict)
        self.model.resize_token_embeddings(len(self.tokenizer))
        
        # Move model to GPU if available, otherwise use CPU
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
    
    def format_prompt(self, messages, add_generation_prompt=True):
        # Extract and format conversation messages
        system_message = ""
        if messages[0]['role'] == 'system':
            system_message = messages[0]['content']
            loop_messages = messages[1:]
        else:
            loop_messages = messages

        prompt = system_message + "\n " if system_message else ""
        
        for idx, message in enumerate(loop_messages):
            if (message['role'] == 'user') != (idx % 2 == 0):
                raise Exception('Conversation roles must alternate user/assistant/user/assistant/...')

            if message['role'] == 'user':
                prompt += f"\n\n User: {message['content'].strip()}"
            elif message['role'] == 'assistant':
                prompt += f"\n\n Assistant: {message['content'].strip()}"

        if add_generation_prompt:
            prompt += "\n\nAssistant:"

        return prompt # example: "User: Hello\nAssistant: Hi\nUser: How are you?\nAssistant: I'm good, thanks!"

    def generate_response(self, formatted_prompt):
        # Tokenize input and generate model output
        inputs = self.tokenizer(formatted_prompt, return_tensors="pt").to(self.device)
        
        # Define tokens to avoid during generation
        bad_words_ids = [self.tokenizer.encode(bad_word, add_special_tokens=False) for bad_word in bad_words]

        # Generate output while avoiding specific tokens
        outputs = self.model.generate(
            inputs["input_ids"],
            max_new_tokens=150,
            pad_token_id=self.tokenizer.eos_token_id,
            eos_token_id=self.tokenizer.eos_token_id,
            do_sample=True,
            temperature=0.6,
            top_k=10,
            repetition_penalty=1.3,
            bad_words_ids=bad_words_ids  # Exclude bad words
        )
        
        # Decode the output and skip special tokens
        result = self.tokenizer.decode(outputs[0], skip_special_tokens=True).strip()
        return result

    def chat(self, messages):

        def clean_response(response):
            for bad_word in bad_words:
                response = response.replace(bad_word, "")
            return response.strip()

        # Format prompt based on the conversation history
        formatted_prompt = self.format_prompt(messages)
        
        # Generate response from the model
        full_response = self.generate_response(formatted_prompt)
        assistant_response = clean_response(full_response).split("Assistant:")[-1].strip()

        # Prepare the updated conversation history
        conversation_history = []
        for message in messages[1:]:  # Skip system message for history
            if message['role'] == 'user':
                conversation_history.append({'user': message['content']})
            elif message['role'] == 'assistant':
                if conversation_history and 'user' in conversation_history[-1]:
                    conversation_history[-1]['assistant'] = message['content']

        # Append the new response
        conversation_history[-1]['assistant'] = assistant_response

        cost = 0.05 # Cost per message

        return conversation_history, cost # Todo: Calculate cost based on model usage